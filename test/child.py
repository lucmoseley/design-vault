import collections
import contextlib
import dataclasses
import functools
import importlib.metadata
import io
import json
import os
import pathlib
import re
import signal
import subprocess
import sys
import threading
import time
import traceback
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CRASH_EXIT = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "crash_exit.py"
)  # #562
sys.path.append(os.path.dirname(CRASH_EXIT))
import crash_exit  # noqa: E402

SITE = os.path.join(HERE, "child-site")
# guess, #430
DUMP_S, GRACE_S = 2, 10
# guess, #431
WATCH_S = 0.1
# measured, #1051: over all 10 lander shards, mean suite step 228 s on 4 workers, 200 and 208 s on 8, 216 s on 12
CHROMIUM_WORKERS = 8 if os.environ.get("GITHUB_ACTIONS") else 4
# guess, #431
SLACK_S = 1
# guess, #431
JOURNAL_S = 10
# guess, #742
STDERR_TAIL_LINES = 40
RENDERER = b"--type=renderer"
EARLYOOM = "earlyoom"
# earlyoom v1.7's kill line under `journalctl -o short-unix`: https://github.com/rfjakob/earlyoom
KILL_LINE = re.compile(
    r"^(\d+\.\d+) \S+ [^:]+: sending SIG(?:TERM|KILL) to process (\d+) ", re.MULTILINE
)


class StallError(subprocess.TimeoutExpired):
    def __init__(self, cmd, timeout, output, stderr, *, tree):
        super().__init__(cmd, timeout, output, stderr)
        self.tree = tree

    def __str__(self):
        return (
            f"{super().__str__()}\n"
            f"--- its stderr, ending in its stacks ---\n{self.stderr or ''}\n"
            f"--- its process tree when it stalled ---\n{self.tree}"
        )


# Field 22 of /proc/<pid>/stat, in clock ticks since boot: https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html
STARTED = 19


def listed():
    return (int(name) for name in os.listdir("/proc") if name.isdigit())


def stat(pid):
    with open(f"/proc/{pid}/stat", encoding="utf8", errors="replace") as fh:
        # comm may hold spaces and parentheses: https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html
        return fh.read().rsplit(")", 1)[1].split()


def proc(pid):
    try:
        fields = stat(pid)
        with open(f"/proc/{pid}/wchan", encoding="utf8") as fh:
            wchan = fh.read() or "-"
        with open(f"/proc/{pid}/cmdline", "rb") as fh:
            args = fh.read().replace(b"\0", b" ").decode(errors="replace").strip()
    except OSError:
        return None
    state, ppid, cpu, rss = (
        fields[0],
        int(fields[1]),
        int(fields[11]) + int(fields[12]),
        fields[21],
    )
    return f"{pid} {ppid} {state} {cpu} {rss} {wchan} {args}"


def subtree(root, ppid_of):
    under, grew = {root}, True
    while grew:
        more = {pid for pid, ppid in ppid_of.items() if ppid in under} - under
        under |= more
        grew = bool(more)
    return under


def started(pid):
    try:
        return int(stat(pid)[STARTED])
    except OSError:
        return None


def starts_under(root):
    got = {}
    for pid in listed():
        with contextlib.suppress(OSError):
            got[pid] = stat(pid)
    ppid_of = {pid: int(fields[1]) for pid, fields in got.items()}
    return {pid: int(got[pid][STARTED]) for pid in subtree(root, ppid_of) if pid in got}


def wall(ticks):
    return (
        time.time()
        - time.clock_gettime(time.CLOCK_BOOTTIME)
        + ticks / os.sysconf("SC_CLK_TCK")
    )


def renderer(pid):
    try:
        with open(f"/proc/{pid}/cmdline", "rb") as fh:
            # Chromium rewrites a helper's argv as one string: https://chromium.googlesource.com/chromium/src/+/main/base/process/set_process_title_linux.cc
            return RENDERER in fh.read()
    except OSError:
        return False


def tree(root):
    starts = starts_under(root)
    rows = {pid: row for pid in sorted(starts) if (row := proc(pid))}
    return {pid: starts[pid] for pid in rows}, (
        "PID PPID STATE CPU_TICKS RSS_PAGES WCHAN ARGS\n" + "\n".join(rows.values())
    )


def kill_tree(root, began, first):
    later = starts_under(root) if started(root) == began else {}
    for pid, start in {**first, **later}.items():
        if pid != root and started(pid) == start:
            with contextlib.suppress(ProcessLookupError):
                os.kill(pid, signal.SIGKILL)


def text(got):
    return got.decode(errors="replace") if isinstance(got, bytes) else got or ""


def stalled(child, argv, timeout):
    began, first = started(child.pid), {}
    try:
        first, table = tree(child.pid)
        child.send_signal(signal.SIGUSR2)
        child.send_signal(signal.SIGUSR1)
        time.sleep(DUMP_S)
    finally:
        # #430, #690
        kill_tree(child.pid, began, first)
        child.kill()
    try:
        out, err = child.communicate(timeout=GRACE_S)
    except subprocess.TimeoutExpired as late:
        out, err = (
            text(late.output),
            f"{text(late.stderr)}\n(its pipes stayed open past the kill)",
        )
    return StallError(argv, timeout, out, err, tree=table)


@dataclasses.dataclass
class Life:
    seen: float
    gone: float | None
    began: float


def watch(root, lives, done):
    while True:
        now = time.time()
        here = {pid: s for pid, s in starts_under(root).items() if renderer(pid)}
        for pid, start in here.items():
            lives.setdefault(pid, Life(now, None, wall(start)))
        for pid, life in lives.items():
            if life.gone is None and pid not in here:
                life.gone = now
        if done.wait(WATCH_S):
            break
    for life in lives.values():
        if life.gone is None:
            life.gone = time.time()


def earlyoom_kills(since, tag=EARLYOOM):
    try:
        got = subprocess.run(
            ["journalctl", "-t", tag, "--since", f"@{int(since)}"]
            + ["-o", "short-unix", "--no-pager"],
            capture_output=True,
            text=True,
            timeout=JOURNAL_S,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(
            f"test/child.py: no re-run, earlyoom's journal unread: {exc}",
            file=sys.stderr,
        )
        return []
    if got.returncode or got.stderr.strip():
        print(
            f"test/child.py: earlyoom's journal read with exit {got.returncode}: {got.stderr.strip()}",
            file=sys.stderr,
        )
    return [(float(t), int(pid)) for t, pid in KILL_LINE.findall(got.stdout)]


def crash(said):
    wordings = (*crash_exit.RENDERER_DIED, crash_exit.DIED)
    return next((wording for wording in wordings if wording in said), None)


def killed_renderers(lives, kills):
    return {
        pid
        for t, pid in kills
        if pid in lives
        and max(lives[pid].seen - SLACK_S, lives[pid].began)
        <= t
        <= lives[pid].gone + SLACK_S
    }


RERUN_RENDERERS = set()


def output_json(done, path, before=None):
    path = pathlib.Path(path)
    try:
        now = path.stat()
    except FileNotFoundError:
        now = None
    if now is None or (
        before and (now.st_ino, now.st_mtime_ns) == (before.st_ino, before.st_mtime_ns)
    ):
        tail = "\n".join(text(done.stderr).splitlines()[-STDERR_TAIL_LINES:])
        raise AssertionError(
            f"{done.args} exited {done.returncode} and wrote no {path}; "
            f"the last {STDERR_TAIL_LINES} lines of its stderr:\n{tail}"
        )
    return json.loads(path.read_text())


def run(argv, *, timeout, kills=earlyoom_kills):
    began = time.time()
    result, lives = once(argv, timeout=timeout)
    if (said := crash(result.stderr)) and (
        killed := killed_renderers(lives, kills(began))
    ):
        print(
            f"test/child.py: earlyoom killed renderer {', '.join(map(str, sorted(killed)))} of {argv}, "
            f"which then failed with {said!r}; running it once more (#431)",
            file=sys.stderr,
        )
        result, again = once(argv, timeout=timeout)
        RERUN_RENDERERS.update(lives, again)
    return result


def once(argv, *, timeout):
    env = {
        **os.environ,
        "PYTHONPATH": os.pathsep.join(
            filter(None, [SITE, os.environ.get("PYTHONPATH")])
        ),
    }
    with (
        subprocess.Popen(
            argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env
        ) as child,
        watching(child.pid) as lives,
    ):
        try:
            out, err = child.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            raise stalled(child, argv, timeout) from None
        except BaseException:
            child.kill()
            raise
    return subprocess.CompletedProcess(argv, child.returncode, out, err), lives


REPORT_CALLS = {
    "startTest",
    "stopTest",
    "addSuccess",
    "addError",
    "addFailure",
    "addSkip",
    "addExpectedFailure",
    "addUnexpectedSuccess",
    "addSubTest",
    "addDuration",
}


@contextlib.contextmanager
def watching(root):
    lives, done = {}, threading.Event()
    watcher = threading.Thread(target=watch, args=(root, lives, done), daemon=True)
    watcher.start()
    try:
        yield lives
    finally:
        done.set()
        watcher.join()


class HeldResult:
    def __init__(self, result):
        self.result, self.told = result, []

    def __getattr__(self, name):
        got = getattr(self.result, name)
        if name not in REPORT_CALLS:
            return got
        return lambda *args: self.told.append((name, args))

    def crash(self):
        return next(
            (
                said
                for name, args in self.told
                if name in ("addError", "addFailure", "addSubTest")
                and args[-1] is not None
                if (said := crash("".join(traceback.format_exception(*args[-1]))))
            ),
            None,
        )

    def replay(self):
        for name, args in self.told:
            getattr(self.result, name)(*args)


def rerun(case, run_once, result=None, *, kills):
    if result is None:
        return run_once(result)
    began, held = time.time(), HeldResult(result)
    RERUN_RENDERERS.clear()
    with watching(os.getpid()) as lives:
        run_once(held)
    fresh = {pid: life for pid, life in lives.items() if pid not in RERUN_RENDERERS}
    if (said := held.crash()) and (killed := killed_renderers(fresh, kills(began))):
        print(
            f"test/child.py: earlyoom killed renderer {', '.join(map(str, sorted(killed)))} under {case.id()}, "
            f"which then failed with {said!r}; running it once more (#438)",
            file=sys.stderr,
        )
        return run_once(result)
    held.replay()
    return result


def raise_if_crashed(stderr):
    if crash(stderr):
        raise RuntimeError(stderr)


def rerunning(tests, kills=earlyoom_kills):
    for test in tests:
        if isinstance(test, unittest.TestSuite):
            rerunning(test, kills)
        elif isinstance(test, unittest.TestCase):
            test.run = functools.partial(rerun, test, test.run, kills=kills)
    return tests


class Runner(unittest.TextTestRunner):
    def run(self, test):
        return super().run(rerunning(test))


WORKER = "VAULT_TEST_WORKER"


def cases(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from cases(test)
        else:
            yield test


def case_name(case):
    return case.id().split(".", 1)[1]


def has_fixture(cls):
    return any(
        getattr(cls, hook).__func__ is not getattr(unittest.TestCase, hook).__func__
        for hook in ("setUpClass", "tearDownClass")
    )


def work_items(suite):
    by_class = collections.defaultdict(list)
    for case in cases(suite):
        by_class[type(case)].append(case_name(case))
    for cls, names in by_class.items():
        if has_fixture(cls):
            yield names
        else:
            yield from ([n] for n in names)


CLOSED_BY_MAIN = contextlib.ExitStack()


def per_process(opening):
    # #752
    @functools.cache
    def resource():
        return CLOSED_BY_MAIN.enter_context(opening())

    return resource


def serve(module):
    del os.environ[WORKER]
    orders, reply = os.fdopen(os.dup(0)), os.fdopen(os.dup(1), "w")
    os.dup2(os.open(os.devnull, os.O_RDONLY), 0)
    os.dup2(2, 1)
    loader = unittest.TestLoader()
    warnings = None if sys.warnoptions else "default"
    for line in orders:
        stream = io.StringIO()
        result = Runner(stream=stream, warnings=warnings).run(
            loader.loadTestsFromNames(json.loads(line), module)
        )
        counts = {
            "ran": result.testsRun,
            "skipped": len(result.skipped),
            "expected failures": len(result.expectedFailures),
        }
        told = {"counts": counts, "ok": result.wasSuccessful()}
        print(json.dumps({**told, "out": stream.getvalue()}), file=reply, flush=True)


def spread(module, workers, tests):
    if hasattr(module, "setUpModule") or hasattr(module, "tearDownModule"):
        raise ValueError(
            "a module fixture would run once per item a worker takes: "
            "move it into setUpClass, or run this file with workers=1"
        )
    queue = collections.deque(work_items(tests))
    lock, failed, began = threading.Lock(), [], time.time()
    counts = collections.Counter()
    env = {**os.environ, WORKER: "1"}

    def feed():
        argv = [sys.executable, module.__file__]
        with subprocess.Popen(
            argv, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env
        ) as worker:
            while True:
                with lock:
                    if not queue:
                        break
                    names = queue.popleft()
                try:
                    worker.stdin.write(json.dumps(names) + "\n")
                    worker.stdin.flush()
                    got = json.loads(worker.stdout.readline())
                except (OSError, ValueError):
                    with contextlib.suppress(BrokenPipeError):
                        worker.stdin.close()
                    try:
                        code = worker.wait(GRACE_S)
                    except subprocess.TimeoutExpired:
                        worker.kill()
                        code = worker.wait()
                    with lock:
                        failed.append(
                            f"its worker exited {code} running {', '.join(names)}\n"
                        )
                    return
                with lock:
                    counts.update(got["counts"])
                    if not got["ok"]:
                        failed.append(got["out"])
            worker.stdin.close()
            if code := worker.wait():
                with lock:
                    failed.append(f"a worker exited {code} after its last case\n")

    feeds = [threading.Thread(target=feed) for _ in range(workers)]
    for t in feeds:
        t.start()
    for t in feeds:
        t.join()
    if queue:
        failed.append(f"no worker left to run {sum(map(len, queue))} tests\n")
    for out in failed:
        sys.stderr.write(out)
    if not counts["ran"] and not failed:
        sys.stderr.write("\nRan 0 tests\n\nNO TESTS RAN\n")
        return 5
    extra = ", ".join(f"{k}={n}" for k, n in counts.items() if k != "ran" and n)
    sys.stderr.write(
        f"\nRan {counts['ran']} tests in {time.time() - began:.3f}s on {workers} workers\n\n"
        + (f"FAILED (items={len(failed)})" if failed else "OK")
        + (f" ({extra})" if extra else "")
        + "\n"
    )
    return 1 if failed else 0


def say_off_pin():
    pin = re.search(
        r"^playwright==(\S+)$", crash_exit.REQUIREMENTS.read_text(), re.MULTILINE
    )[1]
    try:
        installed = importlib.metadata.version("playwright")
    except importlib.metadata.PackageNotFoundError:
        return
    if installed != pin:
        print(
            f"test/child.py: Playwright {installed} is installed, not the pinned {pin} the lander runs, "
            f"so a browser test may differ there; to match it: {crash_exit.PIP_INSTALL} && "
            "python3 -m playwright install chromium",
            file=sys.stderr,
        )


PART = re.compile(r"--part=([1-9]\d*)/([1-9]\d*)")


def part_names(tests, k, n):
    return [name for item in list(work_items(tests))[k - 1 :: n] for name in item]


SELECTED = []


class Fetched(dict):
    def __init__(self, fetch, known=None, ahead=()):
        super().__init__()
        self.fetch, self.known, self.ahead = fetch, known, ahead

    def __missing__(self, key):
        if self.known is not None and key not in self.known:
            raise KeyError(key)
        if SELECTED and key not in self.ahead:
            print(f"test/child.py: {key} launched late", file=sys.stderr)
        self[key] = self.fetch(key)
        return self[key]


def held_by(obj):
    if isinstance(obj, dict):
        return (*obj, *obj.values())
    if isinstance(obj, (tuple, list, set, frozenset)):
        return obj
    if isinstance(obj, types.CodeType):
        return obj.co_consts
    return ()


def reached(selected, skip):
    seen, strings = {}, set()
    todo = [
        (getattr(type(case), name), type(case))
        for case in selected
        for name in (case._testMethodName, "setUp", "setUpClass")
    ]
    while todo:
        obj, cls = todo.pop()
        obj = getattr(obj, "__func__", obj)
        if isinstance(obj, str):
            strings.add(obj)
        elif obj is not skip and id(obj) not in seen:
            seen[id(obj)] = obj
            todo += [(held, cls) for held in held_by(obj)]
            if isinstance(obj, types.FunctionType):
                cells = [cell.cell_contents for cell in obj.__closure__ or ()]
                todo += [(held, cls) for held in (obj.__code__, *cells)]
            if isinstance(obj, types.CodeType):
                names = sys.modules[cls.__module__].__dict__
                todo += [(names[n], cls) for n in obj.co_names if n in names]
                own = cls.__mro__[: cls.__mro__.index(unittest.TestCase)]
                todo += [
                    (k.__dict__[n], cls)
                    for n in obj.co_names
                    for k in own
                    if n in k.__dict__
                ]
    return seen, strings


def wanted(runs):
    if not SELECTED:
        return list(runs)
    seen, strings = reached(SELECTED, runs)
    return [r for r in runs if (r in strings if isinstance(r, str) else id(r) in seen)]


def main(*, workers=1, tests=None, **kwargs):
    module = sys.modules["__main__"]
    try:
        if os.environ.get(WORKER):
            serve(module)
            return
        say_off_pin()
        argv = sys.argv
        part = PART.fullmatch(argv[1]) if len(argv) == 2 else None
        if part or (workers > 1 and len(argv) == 1):
            loader = unittest.TestLoader()
            if tests is None:
                tests = loader.loadTestsFromModule(module)
            if part:
                names = part_names(tests, int(part[1]), int(part[2]))
                if int(part[1]) > int(part[2]) or not names:
                    sys.exit(
                        f"test/child.py: {argv[1]} holds no case: "
                        "name --part=k/n with k at most n and n at most the suite's cases"
                    )
                tests = loader.loadTestsFromNames(names, module)
                SELECTED[:] = cases(tests)
                argv = [argv[0], *names]
            if workers > 1:
                sys.exit(spread(module, workers, tests))
        unittest.main(module="__main__", testRunner=Runner, argv=argv, **kwargs)
    finally:
        CLOSED_BY_MAIN.close()
