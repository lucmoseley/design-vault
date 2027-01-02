import argparse
import asyncio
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
import crash_exit  # noqa: E402
import proc_tree  # noqa: E402

# Playwright's default CDPScreenshotNewSurface copies a frame without waiting for it to be drawn,
# and on a busy machine Chromium refuses the capture: https://github.com/microsoft/playwright/issues/44327
os.environ["PLAYWRIGHT_LEGACY_SCREENSHOT"] = "1"

PLAY_TIMEOUT_MS = 60000  # guess, #141
LOAD_TIMEOUT_MS = 30000  # measured: Playwright's own default, #141
UNTIMED_CALLS = frozenset(
    {
        "Page.set_viewport_size",
        "Page.request_gc",
        "CDPSession.send",
        "CDPSession._sync",
        "CDPSession.detach",
    }
)
UNANSWERED_S = 30  # guess above a measured 72 ms worst resize, #459
OPENING_CALLS = frozenset({"Browser.new_page", "BrowserContext.new_page"})
UNOPENED_S = 30  # guess, #1097 ruling:R1097-1
CRASH_PROBE_MS = 1  # guess, #984
WATCH_POLL_S = 0.25  # guess, #432
KILLED_GONE_S = 10  # guess, #464
UNWOUND_S = 10  # guess above a measured ~1 s unwind, #729
BROWSER_MB = 765  # measured: 700 sweeping a 38,000 px page (#833), 65 for its forced-colours browser, #984
# measured: 317 one browser at its peak, answering records on a page of 5,800 text nodes (#901)
RECORD_BROWSER_MB = 350
SPARE_MB = 2048  # guess, #833
JOBS_MOST = 3  # measured: 3 browsers swept 40 widths 2x faster than 1, #833
EXTRA_SLOTS = 2  # guess: the extra browsers every sweep on the machine shares, #833
# #861
HINTING_ARGS = ("--font-render-hinting=none",) if sys.platform == "linux" else ()
# #984
FORCED_COLOURS_ARG = "--blink-settings=inForcedColors=true"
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
  document.addEventListener('load', draw, true);
  document.addEventListener('DOMContentLoaded', draw);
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


def kill_browsers():
    browsers = proc_tree.browsers_under(os.getpid())
    pids = [p for b in browsers for p in (b, *proc_tree.descendants(b))]
    for p in pids:
        with contextlib.suppress(ProcessLookupError):
            os.kill(p, signal.SIGKILL)
    # #464
    end = time.monotonic() + KILLED_GONE_S
    while any(map(proc_tree.process_args, pids)) and time.monotonic() < end:
        time.sleep(WATCH_POLL_S)


def kill_drivers():
    for p in proc_tree.descendants(os.getpid()):
        if "run-driver" in proc_tree.process_args(p):
            with contextlib.suppress(ProcessLookupError):
                os.kill(p, signal.SIGKILL)


def unstick(unwound, wait_s):
    kill_browsers()
    if unwound.wait(wait_s):
        return True
    # #1097
    kill_drivers()
    return unwound.wait(wait_s)


def end_hung(why, unwound, wait_s):
    # #729
    if unstick(unwound, wait_s):
        return
    sys.stdout.flush()
    print(why, file=sys.stderr, flush=True)
    os._exit(7)


class WaitingCall(typing.NamedTuple):
    name: str
    where: str
    frame: object


def line_of(frame, line):
    return f"{os.path.basename(frame.f_code.co_filename)}:{line}"


def waiting_call(main, package_dir):
    stack = []
    frame = main.gr_frame
    while frame is not None:
        stack.append((frame, frame.f_lineno))
        frame = frame.f_back
    stack.reverse()
    for caller, (frame, _) in itertools.pairwise(stack):
        if frame.f_code.co_filename.startswith(package_dir):
            owner = frame.f_locals.get("self")
            name = frame.f_code.co_name
            if owner is not None:
                name = f"{type(owner).__name__}.{name}"
            return WaitingCall(name, line_of(*caller), frame)
    return None


class CallWatch:
    def __init__(self, main, package_dir):
        self.main, self.package_dir = main, package_dir
        self.fired = None
        self._stop = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _run(self):
        held = began = None
        while not self._stop.wait(WATCH_POLL_S):
            call = waiting_call(self.main, self.package_dir)
            if call is None or call.name not in UNTIMED_CALLS | OPENING_CALLS:
                held = None
                continue
            wait_s = UNOPENED_S if call.name in OPENING_CALLS else UNANSWERED_S
            now = time.monotonic()
            if call.frame is not held:
                held, began = call.frame, now
            if now - began >= wait_s:
                self.fired = (
                    f"{call.name} at {call.where} waited {wait_s} s for a renderer "
                    "that never answered, and Playwright gives it no timeout, so it would "
                    "never have returned (#459, #464); run it again"
                )
                end_hung(self.fired, self._stop, UNWOUND_S)
                return

    def stop(self):
        self._stop.set()
        self._thread.join()


def crashed(page):
    from playwright.sync_api import Error as PlaywrightError

    try:
        # #984
        page.wait_for_timeout(CRASH_PROBE_MS)
    except PlaywrightError as exc:
        return says_crashed(exc)
    return False


def says_crashed(exc):
    return any(wording in first_line(exc) for wording in crash_exit.RENDERER_DIED)


def renderer_death(exc, launch, package_dir):
    # #984
    probed = any(map(crashed, launch.pages()))
    if not (says_crashed(exc) or probed or launch.renderer_died):
        return None
    *_, caller = itertools.takewhile(
        lambda at: not at[0].f_code.co_filename.startswith(package_dir),
        traceback.walk_tb(exc.__traceback__),
    )
    return (
        f"{line_of(*caller)} raised {first_line(exc)!r} as {crash_exit.DIED}; "
        "an out-of-memory kill of the renderer causes this (#430), so run it again "
        "once memory is free"
    )


def start_browser(browser_type, args):
    from playwright.sync_api import Error as PlaywrightError

    try:
        return browser_type.launch(args=[*args, *HINTING_ARGS])
    except PlaywrightError as exc:
        raise NoBrowserError(first_line(exc)) from exc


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


class Launch:
    def __init__(self, browser, args, date=None):
        self.browser, self.args, self.hung = browser, args, False
        self.date = date
        self.forced = None
        self.renderer_died = False
        self.hold(browser)

    def hold(self, browser):
        LAUNCHES[browser] = self
        browser.on("context", self._watch_context)

    def _watch_context(self, context):
        context.on("page", lambda page: page.on("crash", self._note_crash))

    def _note_crash(self, _page):
        self.renderer_died = True

    def for_forced_colours(self):
        if self.forced is None:
            self.forced = start_browser(
                self.browser.browser_type, (*self.args, FORCED_COLOURS_ARG)
            )
            self.hold(self.forced)
        return self.forced

    @functools.cached_property
    def noon(self):
        with contextlib.closing(self.browser.new_page()) as page:
            return page.evaluate(NOON_JS, self.date.isoformat()) / 1000

    def browsers(self):
        return [b for b in (self.forced, self.browser) if b]

    def pages(self):
        return [p for b in self.browsers() for c in b.contexts for p in c.pages]

    def close(self):
        for browser in self.browsers():
            del LAUNCHES[browser]
            # #464
            if not self.hung:
                browser.close()


@contextlib.contextmanager
def launched(args=(), date=None):
    from playwright.sync_api import sync_playwright

    browser_room.rerun_when_room()
    with sync_playwright() as play:
        launch = Launch(start_browser(play.chromium, args), tuple(args), date)
        try:
            yield launch
        finally:
            launch.close()


def new_context(browser, *, steps_clock=False, **options):
    launch, forced = LAUNCHES.get(browser), options.get("forced_colors") == "active"
    if launch:
        browser = launch.for_forced_colours() if forced else launch.browser
    elif forced:
        raise ValueError("a forced-colours context needs a browser runner.py launched")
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
    return date_of(LAUNCHES.get(browser)) or datetime.datetime.now().astimezone().date()


@contextlib.contextmanager
def guarded(launch):
    import greenlet
    import playwright
    from playwright.sync_api import Error as PlaywrightError
    from playwright.sync_api import TimeoutError as PlaywrightTimeout

    package_dir = os.path.dirname(playwright.__file__) + os.sep
    watch = CallWatch(greenlet.getcurrent(), package_dir)
    launch.renderer_died = False
    try:
        yield launch.browser
    except Exception as exc:
        if watch.fired:
            raise HungCallError(watch.fired) from exc
        if isinstance(exc, PlaywrightTimeout):
            raise PageTimeoutError(first_line(exc)) from exc
        if isinstance(exc, PlaywrightError):
            if why := renderer_death(exc, launch, package_dir):
                raise HungCallError(why) from exc
            raise RefusedError(first_line(exc)) from exc
        raise
    else:
        if watch.fired:
            raise HungCallError(watch.fired)
    finally:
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

    async def all_sent():
        return await asyncio.gather(
            *(send(method, params, timeout=None) for params in asked)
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


def call_site(exc):
    here = os.path.realpath(HERE)
    lines = [
        line_of(frame, line)
        for frame, line in traceback.walk_tb(exc and exc.__traceback__)
        if os.path.dirname(os.path.realpath(frame.f_code.co_filename)) == here
        and os.path.basename(frame.f_code.co_filename) != "page-shot.py"
    ]
    return f" (at {lines[-1]})" if lines else ""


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
        what = f"load {url}:" if url else "draw"
        print(
            f"the browser could not {what} {exc}{call_site(exc.__cause__)}",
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
