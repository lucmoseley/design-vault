import argparse
import asyncio
import inspect
import concurrent.futures
import contextlib
import datetime
import fcntl
import functools
import itertools
import os
import pathlib
import re
import signal
import sys
import tempfile
import threading
import time
import weakref
import traceback
import typing

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import browser_room  # noqa: E402
import call_owner  # noqa: E402
import crash_exit  # noqa: E402
import proc_tree  # noqa: E402

PLAY_TIMEOUT_MS = 60000  # guess, #141
LOAD_TIMEOUT_MS = 30000  # measured: Playwright's own default, #141
RENDERER_GONE_S = 10  # guess, #432
UNTIMED_CALLS = frozenset(
    {
        "Page.set_viewport_size",
        "Page.request_gc",
        "CDPSession.send",
        "CDPSession._sync",
    }
)
UNANSWERED_S = 30  # guess above a measured 72 ms worst resize, #459
WATCH_POLL_S = 0.25  # guess, #432
KILLED_GONE_S = 10  # guess, #464
UNWOUND_S = 10  # guess above a measured ~1 s unwind, #729
BROWSER_MB = 830  # measured: 700 sweeping a 38,000 px page (#833), 130 for its touch browser, #860
# measured: 317 one browser at its peak, answering records on a page of 5,800 text nodes (#901)
RECORD_BROWSER_MB = 350
SPARE_MB = 2048  # guess, #833
JOBS_MOST = 3  # measured: 3 browsers swept 40 widths 2x faster than 1, #833
EXTRA_SLOTS = 2  # guess: the extra browsers every sweep on the machine shares, #833
LAUNCHING = threading.Lock()
# #861
HINTING_ARGS = ("--font-render-hinting=none",) if sys.platform == "linux" else ()
# a `playwright` full_page shot of a page taller than the viewport resets
# touch emulation to the browser's own pointer and hover
TOUCH_ARG = "--blink-settings=primaryPointerType=2,availablePointerTypes=2,primaryHoverType=1,availableHoverTypes=1"
LAUNCHES = {}
SHIFTS = weakref.WeakKeyDictionary()
# An optional or fallback face that loads too late is never drawn on that load:
# https://www.w3.org/TR/css-fonts-4/#font-display-desc
DRAW_LATE_FACES_JS = """
(() => {
  const nextFrame = requestAnimationFrame.bind(window);
  const draw = () => {
    for (const f of document.fonts) {
      const written = f.display;
      if (!['optional', 'fallback'].includes(written) || Object.hasOwn(f, 'display')) continue;
      f.display = 'block';
      Object.defineProperty(f, 'display', { value: written });
    }
    if (document.fonts.status === 'loading') nextFrame(draw);
  };
  document.fonts.addEventListener('loading', draw);
})();
"""

REQUIREMENTS = crash_exit.REQUIREMENTS
PIP_INSTALL = crash_exit.PIP_INSTALL
missing = crash_exit.missing

INSTALL_HINT = (
    "Playwright is a Python package installed once per machine, at the\n"
    "versions the plugin pins:\n"
    f"    {PIP_INSTALL}\n"
    "    python3 -m playwright install chromium"
)


def first_line(exc):
    for line in str(exc).splitlines():
        if line.strip():
            return line.strip()
    return exc.__class__.__name__


class PageTimeoutError(Exception):
    pass


class NoBrowserError(Exception):
    pass


class RefusedError(Exception):
    pass


class UnmeasurableError(Exception):
    pass


class HungCallError(Exception):
    pass


def page_url(p, url):
    if re.match(r"^[a-z]+://", url):
        return url
    path = pathlib.Path(url)
    if not path.is_file():
        p.error(f"no such file: {url}")
    return path.resolve().as_uri()


def kill_and_wait(pids):
    for p in pids:
        with contextlib.suppress(ProcessLookupError):
            os.kill(p, signal.SIGKILL)
    # #464
    end = time.monotonic() + KILLED_GONE_S
    while any(map(proc_tree.process_args, pids)) and time.monotonic() < end:
        time.sleep(WATCH_POLL_S)


def kill_browsers():
    browsers = proc_tree.browsers_under(os.getpid())
    kill_and_wait([p for b in browsers for p in (b, *proc_tree.descendants(b))])


def end_hung(why, driver, unwound, wait_s):
    # #729
    kill_browsers()
    if unwound.wait(wait_s):
        return
    if driver:
        # #464
        kill_and_wait([driver])
        if unwound.wait(wait_s):
            return
    sys.stdout.flush()
    print(why, file=sys.stderr, flush=True)
    os._exit(7)


class WaitingCall(typing.NamedTuple):
    name: str
    where: str
    frame: object
    receiver: object


def playwright_call(stack, package_dir):
    for (caller, line), (frame, _) in itertools.pairwise(stack):
        if frame.f_code.co_filename.startswith(package_dir):
            owner = frame.f_locals.get("self")
            name = frame.f_code.co_name
            if owner is not None:
                name = f"{type(owner).__name__}.{name}"
            return WaitingCall(
                name,
                f"{os.path.basename(caller.f_code.co_filename)}:{line}",
                frame,
                owner,
            )
    return None


def waiting_call(main, package_dir):
    stack = []
    frame = main.gr_frame
    while frame is not None:
        stack.append((frame, frame.f_lineno))
        frame = frame.f_back
    stack.reverse()
    return playwright_call(stack, package_dir)


def raising_call(exc, package_dir):
    return playwright_call(list(traceback.walk_tb(exc.__traceback__)), package_dir)


class CallWatch:
    def __init__(self, browser, browser_impl, main, package_dir, *, started_pids):
        self.browser, self.driver = browser, proc_tree.driver_pid(browser)
        self.browser_impl = browser_impl
        self.main, self.package_dir = main, package_dir
        self.started_pids = started_pids
        self.fired = None
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _browser_of(self, call):
        return call_owner.owning_browser(call.receiver, type(self.browser_impl))

    def _rendering(self, owning):
        if owning is self.browser_impl:
            roots = [self.browser]
        elif owning is None:
            # #727
            roots = [self.driver or self.browser]
        elif owning in self.started_pids:
            roots = [self.started_pids[owning]]
        else:
            roots = [
                b for b in proc_tree.browsers_under(os.getpid()) if b != self.browser
            ]
        return any(
            "--type=renderer" in proc_tree.process_args(p)
            for root in roots
            for p in proc_tree.descendants(root)
        )

    def _hung(self, call, since, began, now):
        name, where = call.name, call.where
        if since is not None and now - since >= RENDERER_GONE_S:
            return (
                f"{name} at {where} waited {RENDERER_GONE_S} s with the browser "
                "running no renderer, so it would never have returned; an "
                "out-of-memory kill of the page's renderer causes this (#430), "
                "so run it again once memory is free"
            )
        if name in UNTIMED_CALLS and now - began >= UNANSWERED_S:
            return (
                f"{name} at {where} waited {UNANSWERED_S} s for a renderer that is "
                "alive but never answered, and Playwright gives it no timeout, so "
                "it would never have returned (#459, #464); run it again"
            )
        return None

    def _run(self):
        since = held = began = None
        while not self._stop.wait(WATCH_POLL_S):
            call = waiting_call(self.main, self.package_dir)
            # `playwright` times a launch out itself
            if call is None or call.name == "BrowserType.launch":
                since = held = None
                continue
            now = time.monotonic()
            if held is None or call.frame is not held:
                since, held, began = None, call.frame, now
            if self._rendering(self._browser_of(call)):
                since = None
            else:
                since = now if since is None else since
            if why := self._hung(call, since, began, now):
                self.fired = why
                end_hung(why, self.driver, self._stop, UNWOUND_S)
                return

    def renderer_death(self, exc):
        call = raising_call(exc, self.package_dir)
        if call is None or self._rendering(owning := self._browser_of(call)):
            return None
        page_open = any(c.pages for c in (owning or self.browser_impl).contexts)
        if not page_open and not call.name.endswith(".new_page"):
            return None
        return (
            f"{call.name} at {call.where} raised {first_line(exc)!r} with the "
            "browser running no renderer; an out-of-memory kill of the page's "
            "renderer causes this (#430), so run it again once memory is free"
        )

    def stop(self):
        self._stop.set()
        self._thread.join()


def start_browser(browser_type, args):
    from playwright.sync_api import Error as PlaywrightError

    with LAUNCHING:
        before = set(proc_tree.descendants(os.getpid()))
        try:
            browser = browser_type.launch(args=[*args, *HINTING_ARGS])
        except PlaywrightError as exc:
            raise NoBrowserError(first_line(exc)) from exc
        pids = proc_tree.browser_pids(set(proc_tree.descendants(os.getpid())) - before)
    if len(pids) != 1:
        print(
            f"no call watch: /proc shows {len(pids)} new browser processes, "
            "not one, so a hung call can wait for ever (#432, #459)",
            file=sys.stderr,
        )
    return browser, pids[0] if len(pids) == 1 else None


NOON_JS = "(day) => new Date(day + 'T12:00:00').getTime()"
SHIFT_DATE_JS = r"""(() => {
  const { now: realNow } = Date;
  const now = () => realNow.call(Date) + SHIFT_MS;
  const dated = new Proxy(Date, {
    construct: (real, args, made) => Reflect.construct(real, args.length ? args : [now()], made),
    apply: (real) => new real(now()).toString(),
  });
  Date.now = now;
  Date.prototype.constructor = dated;
  globalThis.Date = dated;
  const shown = Intl.DateTimeFormat.prototype;
  const { get: formatOf } = Object.getOwnPropertyDescriptor(shown, 'format');
  const { formatToParts } = shown;
  Object.defineProperty(shown, 'format', {
    configurable: true,
    get() {
      const format = formatOf.call(this);
      return (day = now()) => format(day);
    },
  });
  shown.formatToParts = function (day = now()) { return formatToParts.call(this, day); };
  const redefine = (kind, key, change) => {
    const real = Object.getOwnPropertyDescriptor(kind.prototype, key);
    Object.defineProperty(kind.prototype, key, { ...real, ...change(real) });
  };
  const later = ({ get }) => ({ get() { return (at => at && at + SHIFT_MS)(get.call(this)); } });
  redefine(Performance, 'timeOrigin', later);
  for (const key of Object.keys(PerformanceTiming.prototype)) {
    if (key !== 'toJSON') redefine(PerformanceTiming, key, later);
  }
  redefine(Document, 'cookie', ({ set }) => ({
    set(cookie) {
      set.call(this, `${cookie}`.replace(/(;\s*expires\s*=)([^;]*)/i, (whole, name, day) => {
        const ends = Date.parse(day) - SHIFT_MS;
        return Number.isNaN(ends) ? whole : name + new Date(ends).toUTCString();
      }));
    },
  }));
  const { Temporal } = globalThis;
  if (!Temporal) return;
  const clock = Temporal.Now;
  const { instant, timeZoneId } = clock;
  clock.instant = () => instant().add({ milliseconds: SHIFT_MS });
  clock.zonedDateTimeISO = (zone = timeZoneId()) => clock.instant().toZonedDateTimeISO(zone);
  clock.plainDateTimeISO = (zone) => clock.zonedDateTimeISO(zone).toPlainDateTime();
  clock.plainDateISO = (zone) => clock.zonedDateTimeISO(zone).toPlainDate();
  clock.plainTimeISO = (zone) => clock.zonedDateTimeISO(zone).toPlainTime();
})()"""
TODAY_JS = "() => { const d = new Date(); return [d.getFullYear(), d.getMonth() + 1, d.getDate()]; }"


class Launch:
    def __init__(self, browser, pid, args, date=None):
        self.browser, self.pid, self.args, self.hung = browser, pid, args, False
        self.date = date
        self.touch, self.started_pids = None, {}
        LAUNCHES[browser] = self

    def for_touch(self):
        if self.touch is None:
            self.touch, pid = start_browser(
                self.browser.browser_type, (*self.args, TOUCH_ARG)
            )
            LAUNCHES[self.touch] = self
            if pid is not None:
                self.started_pids[self.touch._impl_obj] = pid
        return self.touch

    @functools.cached_property
    def noon(self):
        with contextlib.closing(self.browser.new_page()) as page:
            return page.evaluate(NOON_JS, self.date.isoformat()) / 1000

    def close(self):
        for browser in filter(None, (self.touch, self.browser)):
            del LAUNCHES[browser]
            # #464
            if not self.hung:
                browser.close()


@contextlib.contextmanager
def launched(args=(), date=None):
    from playwright.sync_api import sync_playwright

    browser_room.rerun_when_room()
    with sync_playwright() as play:
        launch = Launch(*start_browser(play.chromium, args), tuple(args), date)
        try:
            yield launch
        finally:
            launch.close()


def new_context(browser, *, steps_clock=False, **options):
    launch, touch = LAUNCHES.get(browser), options.get("has_touch")
    if launch:
        browser = launch.for_touch() if touch else launch.browser
    elif touch:
        raise ValueError("a touch context needs a browser runner.py launched")
    context = browser.new_context(**options)
    context.add_init_script(DRAW_LATE_FACES_JS)
    if not steps_clock:
        set_date(context, browser)
    return context


def set_date(context, browser):
    launch = LAUNCHES.get(browser)
    if date_of(launch):
        shift = SHIFTS[context] = round((launch.noon - time.time()) * 1000)
        context.add_init_script(SHIFT_DATE_JS.replace("SHIFT_MS", str(shift)))


def shift_ms(context):
    return SHIFTS.get(context, 0)


def date_of(launch):
    return launch.date if launch else None


def start_time(browser):
    launch = LAUNCHES.get(browser)
    return launch.noon if date_of(launch) else time.time()


def day_shown(browser):
    context = new_context(browser)
    try:
        return datetime.date(*context.new_page().evaluate(TODAY_JS))
    finally:
        context.close()


@contextlib.contextmanager
def guarded(launch):
    import greenlet
    import playwright
    from playwright.sync_api import Error as PlaywrightError
    from playwright.sync_api import TimeoutError as PlaywrightTimeout

    watch = None
    if launch.pid is not None:
        watch = CallWatch(
            launch.pid,
            launch.browser._impl_obj,
            greenlet.getcurrent(),
            os.path.dirname(playwright.__file__) + os.sep,
            started_pids=launch.started_pids,
        )
    try:
        yield launch.browser
    except Exception as exc:
        if watch and watch.fired:
            raise HungCallError(watch.fired) from exc
        if (
            watch
            and isinstance(exc, PlaywrightError)
            and not isinstance(exc, PlaywrightTimeout)
            and (why := watch.renderer_death(exc))
        ):
            raise HungCallError(why) from exc
        if isinstance(exc, PlaywrightTimeout):
            raise PageTimeoutError(first_line(exc)) from exc
        if isinstance(exc, PlaywrightError):
            raise RefusedError(first_line(exc)) from exc
        raise
    else:
        if watch and watch.fired:
            raise HungCallError(watch.fired)
    finally:
        if watch:
            watch.stop()
            launch.hung = launch.hung or bool(watch.fired)


@contextlib.contextmanager
def chromium(args=(), launch=None, date=None):
    if launch is not None and (args or date):
        raise ValueError(
            "a launch given to chromium() already carries its args and date"
        )
    with contextlib.ExitStack() as stack:
        launch = launch or stack.enter_context(launched(args, date))
        yield stack.enter_context(guarded(launch))


def free_mb():
    return min(_machine_free_mb(), _group_free_mb())


def _machine_free_mb():
    try:
        with open(os.environ.get("DESIGN_VAULT_MEMINFO", "/proc/meminfo")) as info:
            return next(
                int(line.split()[1]) // 1024
                for line in info
                if line.startswith("MemAvailable:")
            )
    except (OSError, StopIteration, ValueError):
        return 0


def _group_free_mb():
    root = os.environ.get("DESIGN_VAULT_CGROUP_ROOT", "/sys/fs/cgroup")
    try:
        with open(os.environ.get("DESIGN_VAULT_CGROUP", "/proc/self/cgroup")) as own:
            path = next(line[3:].strip() for line in own if line.startswith("0::"))
    except (OSError, StopIteration):
        return float("inf")
    free = float("inf")
    group = pathlib.PurePosixPath(path)
    for at in (group, *group.parents):
        here = os.path.join(root, str(at).lstrip("/"))
        try:
            with open(os.path.join(here, "memory.max")) as most:
                limit = most.read().strip()
            with open(os.path.join(here, "memory.current")) as used:
                current = int(used.read())
        except (OSError, ValueError):
            continue
        if limit != "max":
            free = min(free, (int(limit) - current + _idle_cache(here)) // (1 << 20))
    return free


def _idle_cache(group):
    try:
        with open(os.path.join(group, "memory.stat")) as stat:
            return next(
                int(line.split()[1])
                for line in stat
                if line.startswith("inactive_file ")
            )
    except (OSError, StopIteration, ValueError):
        return 0


def slots_dir():
    return os.environ.get(
        "DESIGN_VAULT_BROWSER_SLOTS",
        os.path.join(tempfile.gettempdir(), "design-vault-browsers"),
    )


def extra_slots(wanted, mb=BROWSER_MB):
    held = []
    wanted = min(wanted, max(0, (free_mb() - SPARE_MB) // mb))
    for n in range(EXTRA_SLOTS):
        if len(held) >= wanted:
            break
        try:
            os.makedirs(slots_dir(), exist_ok=True)
            slot = open(os.path.join(slots_dir(), f"{n}.lock"), "w")
        except OSError:
            continue
        try:
            fcntl.flock(slot, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            slot.close()
        else:
            held.append(slot)
    return held


def spread_records(browser, items, work, *, jobs, args=(), tick=None):
    return spread(
        browser,
        items,
        work,
        jobs=jobs,
        args=args,
        tick=tick,
        unit="check",
        mb=RECORD_BROWSER_MB,
        queued=True,
    )


def send_all(session, method, asked):
    send = session._impl_obj.send
    takes_timeout = "timeout" in inspect.signature(send).parameters
    unbounded = {"timeout": None} if takes_timeout else {}

    async def all_sent():
        return await asyncio.gather(
            *(send(method, params, **unbounded) for params in asked)
        )

    return session._sync(all_sent())


def count_of_browsers(text):
    if not text.isdigit() or int(text) < 1:
        raise argparse.ArgumentTypeError(f"wants a whole number from 1, got {text!r}")
    return int(text)


def jobs_argument(p, read):
    p.add_argument(
        "--jobs",
        type=count_of_browsers,
        metavar="N",
        default=JOBS_MOST,
        help=f"browsers to {read} with at once, {JOBS_MOST} by default; past the first, each takes free memory and one of {EXTRA_SLOTS} slots the machine's sweeps share, or the run goes on without it",
    )


def spread(
    browser,
    items,
    work,
    *,
    jobs,
    args=(),
    tick=None,
    unit="width",
    mb=BROWSER_MB,
    queued=False,
):
    slots = extra_slots(min(jobs, len(items)) - 1, mb)
    try:
        return _spread(
            browser,
            items,
            work,
            jobs=len(slots) + 1,
            args=args,
            tick=tick,
            unit=unit,
            queued=queued,
        )
    finally:
        for slot in slots:
            slot.close()


def _spread(browser, items, work, *, jobs, args, tick, unit, queued):
    browsers = range(min(jobs, len(items)))
    done, counting = itertools.count(1), threading.Lock()
    if queued:
        left = iter(range(len(items)))
        taken = [[] for _ in browsers]

        def queue_for(mine):
            while True:
                with counting:
                    i = next(left, None)
                if i is None:
                    return
                mine.append(i)
                yield items[i]

        shares = [queue_for(mine) for mine in taken]
    else:
        taken = [range(n, len(items), jobs) for n in browsers]
        shares = [items[n::jobs] for n in browsers]

    def step():
        if tick:
            with counting:
                tick(**{unit: (next(done), len(items))})

    date = date_of(LAUNCHES.get(browser))

    def other(share):
        with chromium(args, date=date) as own:
            return work(own, share, step)

    answered = [[] for _ in browsers]
    with concurrent.futures.ThreadPoolExecutor(max(1, len(shares) - 1)) as pool:
        others = [pool.submit(other, share) for share in shares[1:]]
        try:
            if shares:
                answered[0] = work(browser, shares[0], step)
        finally:
            concurrent.futures.wait(others)
            hung = [
                f.exception()
                for f in others
                if isinstance(f.exception(), HungCallError)
            ]
            if hung:
                raise hung[0]
        for n, done_share in enumerate(others, 1):
            answered[n] = done_share.result()
    got = [None] * len(items)
    for mine, answers in zip(taken, answered, strict=True):
        for i, answer in zip(mine, answers, strict=True):
            got[i] = answer
    return got


def run_browser(work, timeout, url=None, unmeasurable=None):
    try:
        return work(), None
    except ImportError:
        print(f"Playwright is not importable here.\n{INSTALL_HINT}", file=sys.stderr)
        return None, 3
    except NoBrowserError as exc:
        print(
            f"Playwright is installed but its browser is not: {exc}\n{INSTALL_HINT}",
            file=sys.stderr,
        )
        return None, 3
    except RefusedError as exc:
        print(
            f"the browser could not load {url}: {exc}"
            if url
            else f"the browser could not draw {exc}",
            file=sys.stderr,
        )
        return None, 5
    except PageTimeoutError as exc:
        print(
            f"timed out after {timeout}ms{f' on {url}' if url else ''}: {exc}",
            file=sys.stderr,
        )
        return None, 4
    except HungCallError as exc:
        print(exc, file=sys.stderr)
        return None, 7
    except UnmeasurableError as exc:
        if unmeasurable is None:
            raise
        print(unmeasurable[0])
        for r in exc.args[0]:
            print(f"  - {r}")
        print(unmeasurable[1])
        return None, 6
