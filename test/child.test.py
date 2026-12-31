import contextlib
import io
import os
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import child  # noqa: E402

REQUIREMENTS = os.path.realpath(os.path.join(HERE, "..", "plugin", "requirements.txt"))

# guess, #430
STALL_S = 3
FOREVER_S = STALL_S + 3 * child.GRACE_S
STALLS = f"""
import subprocess, time, greenlet
subprocess.Popen(["sh", "-c", "sleep {FOREVER_S} & echo $!; wait"], start_new_session=True)
def dispatches():
    time.sleep({FOREVER_S})
loop = greenlet.greenlet(dispatches)
def waits_on_the_browser():
    loop.switch()
waits_on_the_browser()
"""


def alive(pid):
    try:
        with open(f"/proc/{pid}/stat", encoding="utf8") as fh:
            return fh.read().rsplit(")", 1)[1].split()[0] != "Z"
    except OSError:
        return False


def dies(pid):
    deadline = time.monotonic() + child.GRACE_S
    while alive(pid) and time.monotonic() < deadline:
        time.sleep(child.WATCH_S)
    return not alive(pid)


def kill(pid):
    with contextlib.suppress(ProcessLookupError):
        os.kill(pid, signal.SIGKILL)


def kill_started(pid, start):
    if child.started(pid) == start:
        kill(pid)


# guess, #438
RENDERER_S, HELD_S = 30, 10 * child.WATCH_S
# guess, #690
BEFORE_S, WALL_OFF_S, SPAWN_IN_WAIT_S = child.SLACK_S / 2, 0.25, child.DUMP_S / 2
# What `playwright==1.66.1` raised for a killed renderer, measured in #984; the trailing space is its own.
PLAYWRIGHT_SAID = {
    "Page.evaluate: Target crashed ": "Target crashed",
    "Page.goto: Page crashed": "Page crashed",
    "Page.wait_for_url: Navigation failed because page crashed!": "Navigation failed because page crashed!",
}
SAID = {
    **PLAYWRIGHT_SAID,
    f"'Page.goto: net::ERR_ABORTED' as {child.crash_exit.DIED}; run it again": child.crash_exit.DIED,
}
DEFAULT_SAID = next(iter(SAID))
OTHER_SAID = {said: wording for said, wording in SAID.items() if said != DEFAULT_SAID}
CRASHES = f"""
import subprocess, sys, time
runs, crash_on, kind, said = sys.argv[1], sys.argv[2].split(","), sys.argv[3], sys.argv[4]
flag = ["headless_shell " + {child.RENDERER.decode()!r}] if kind == "renderer" else []
began = time.time()
grandchild = subprocess.Popen([sys.executable, "-c", "import time; time.sleep({RENDERER_S})", *flag])
time.sleep({HELD_S})
with open(runs, "a") as fh:
    print(grandchild.pid, time.time(), began, file=fh)
grandchild.kill()
with open(runs) as fh:
    n = len(fh.read().splitlines())
if str(n) in crash_on:
    sys.exit(said)
print("passed on run", n)
"""


class Kills:
    def setUp(self):
        fd, self.runs = tempfile.mkstemp()
        os.close(fd)
        self.addCleanup(os.unlink, self.runs)

    def forget(self):
        open(self.runs, "w", encoding="utf8").close()

    def rows(self):
        with open(self.runs, encoding="utf8") as fh:
            return [line.split() for line in fh]

    def killed(self):
        return [(float(t), int(pid)) for pid, t, *_ in self.rows()]

    def began(self):
        return [(float(b), int(pid)) for pid, _, b in self.rows()]


class Rerun(Kills, unittest.TestCase):
    def run_with(self, crash_on, kills, kind="renderer", said=DEFAULT_SAID):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            r = child.run(
                [sys.executable, "-c", CRASHES, self.runs, crash_on, kind, said],
                timeout=FOREVER_S,
                kills=kills,
            )
        return r, err.getvalue()

    def test_a_crash_after_earlyoom_killed_its_renderer_is_run_once_more_431(self):
        r, err = self.run_with("1", lambda since: self.killed()[:1])
        self.assertEqual((r.returncode, r.stdout), (0, "passed on run 2\n"))
        self.assertEqual(len(self.killed()), 2)
        self.assertRegex(
            err, rf"earlyoom killed renderer {self.killed()[0][1]} of .*once more"
        )
        self.assertIn(self.killed()[0][1], child.RERUN_RENDERERS)

    def test_each_wording_playwright_gives_a_killed_renderer_is_run_once_more(self):
        for said, wording in OTHER_SAID.items():
            with self.subTest(said=said):
                self.forget()
                r, err = self.run_with("1", lambda since: self.killed()[:1], said=said)
                self.assertEqual((r.returncode, len(self.killed())), (0, 2))
                self.assertIn(f"failed with {wording!r}", err)

    def test_a_crash_of_another_wording_is_not_run_again(self):
        r, _ = self.run_with(
            "1", lambda since: self.killed(), said="Page.goto: net::ERR_ABORTED"
        )
        self.assertEqual((r.returncode, len(self.killed())), (1, 1))

    def test_it_is_run_once_more_only_once(self):
        r, _ = self.run_with("1,2", lambda since: self.killed())
        self.assertIn(DEFAULT_SAID, r.stderr)
        self.assertEqual(len(self.killed()), 2)

    def test_a_crash_with_no_kill_of_its_own_tree_is_not_run_again(self):
        r, err = self.run_with("1", lambda since: [(time.time(), os.getpid())])
        self.assertIn(DEFAULT_SAID, r.stderr)
        self.assertEqual((len(self.killed()), err), (1, ""))

    def test_a_kill_of_a_process_that_is_no_renderer_is_not_run_again(self):
        r, _ = self.run_with("1", lambda since: self.killed(), kind="gpu")
        self.assertIn(DEFAULT_SAID, r.stderr)
        self.assertEqual(len(self.killed()), 1)

    def test_a_kill_of_its_pid_after_the_renderer_ended_is_not_run_again(self):
        r, _ = self.run_with(
            "1", lambda since: [(t + 60, pid) for t, pid in self.killed()]
        )
        self.assertIn(DEFAULT_SAID, r.stderr)
        self.assertEqual(len(self.killed()), 1)

    def test_a_kill_of_its_pid_before_the_renderer_began_is_not_run_again_690_paired_with_test_a_crash_after_earlyoom_killed_its_renderer_is_run_once_more_431(
        self,
    ):
        r, _ = self.run_with(
            "1", lambda since: [(b - BEFORE_S, pid) for b, pid in self.began()]
        )
        self.assertIn(DEFAULT_SAID, r.stderr)
        self.assertEqual(len(self.killed()), 1)

    def test_a_kill_with_no_crash_is_not_run_again(self):
        r, _ = self.run_with("", lambda since: self.killed())
        self.assertEqual((r.returncode, len(self.killed())), (0, 1))

    def test_the_kills_are_read_from_the_run_start_on(self):
        asked = []
        before = time.time()
        self.run_with("1", lambda since: asked.append(since) or [])
        self.assertEqual(len(asked), 1)
        self.assertTrue(before <= asked[0] <= self.killed()[0][0])

    def test_earlyooms_own_lines_give_the_time_and_pid_it_signalled(self):
        journal = (
            "1794788743.103118 Luctop earlyoom[167]: low memory! at or below SIGTERM limits: mem  8.00%\n"
            '1794788743.103118 Luctop earlyoom[167]: sending SIGTERM to process 3823486 uid 1000 "headless_shell": '
            "badness 806, VmRSS 123 MiB\n"
            '1794788743.361809 Luctop earlyoom[167]: sending SIGKILL to process 3824121 uid 1000 "headless_shell": '
            "badness 806, VmRSS 120 MiB\n"
        )
        self.assertEqual(
            [(float(t), int(p)) for t, p in child.KILL_LINE.findall(journal)],
            [(1794788743.103118, 3823486), (1794788743.361809, 3824121)],
        )

    @unittest.skipUnless(
        shutil.which("journalctl") and shutil.which("logger"), "no journal here"
    )
    def test_the_journal_is_read_as_earlyoom_writes_it(self):
        tag, since = f"child-test-{os.getpid()}", time.time()
        line = 'sending SIGTERM to process 42 uid 1000 "headless_shell": badness 1, VmRSS 1 MiB'
        subprocess.run(["logger", "-t", tag, line], check=True)
        deadline, got = time.monotonic() + child.JOURNAL_S, []
        while not got and time.monotonic() < deadline:
            got = child.earlyoom_kills(since, tag)
            time.sleep(0.2)
        self.assertEqual([pid for _, pid in got], [42])
        self.assertTrue(since - child.SLACK_S <= got[0][0] <= time.time())


class Run(unittest.TestCase):
    def test_a_finished_child_returns_as_subprocess_run_does(self):
        r = child.run(
            [
                sys.executable,
                "-c",
                "import sys; print('out'); print('err', file=sys.stderr); sys.exit(3)",
            ],
            timeout=FOREVER_S,
        )
        self.assertEqual((r.returncode, r.stdout, r.stderr), (3, "out\n", "err\n"))

    def test_a_stall_leaves_with_its_stack_and_tree_and_the_tree_killed_430(self):
        with self.assertRaises(child.StallError) as caught:
            child.run([sys.executable, "-c", STALLS], timeout=STALL_S)
        stall = caught.exception
        self.assertTrue(stall.output, "the child printed no grandchild pid")
        grandchild = int(stall.output.split()[0])
        self.assertRegex(stall.stderr, r"Current thread.*\n(.*\n)*.*dispatches")
        self.assertRegex(
            stall.stderr, r"suspended greenlet .*\n(.*\n)*.*waits_on_the_browser"
        )
        self.assertRegex(stall.tree, rf"(?m)^{grandchild} .*sleep {FOREVER_S}")
        self.assertIn("waits_on_the_browser", str(stall))
        self.assertTrue(dies(grandchild), "the grandchild outlived the stall")

    # #742
    def test_a_child_that_writes_no_file_fails_naming_its_exit_and_stderr_tail(self):
        noisy = "import sys; [print(f'line {i}', file=sys.stderr) for i in range(100)]; sys.exit(4)"
        r = child.run([sys.executable, "-c", noisy], timeout=FOREVER_S)
        with tempfile.TemporaryDirectory() as out:
            missing = os.path.join(out, "state.json")
            with self.assertRaises(AssertionError) as caught:
                child.output_json(r, missing)
        said = str(caught.exception)
        self.assertIn(f"exited 4 and wrote no {missing}", said)
        self.assertIn("line 99", said)
        self.assertIn(f"line {100 - child.STDERR_TAIL_LINES}\n", said)
        self.assertNotIn(f"line {99 - child.STDERR_TAIL_LINES}\n", said)

    def test_a_file_left_from_before_the_run_counts_as_not_written(self):
        r = child.run(
            [sys.executable, "-c", "import sys; sys.exit(2)"], timeout=FOREVER_S
        )
        with tempfile.TemporaryDirectory() as out:
            stale = os.path.join(out, "state.json")
            with open(stale, "w", encoding="utf8") as fh:
                fh.write("{}")
            with self.assertRaises(AssertionError) as caught:
                child.output_json(r, stale, os.stat(stale))
        self.assertIn(f"exited 2 and wrote no {stale}", str(caught.exception))

    def test_a_written_file_is_read_as_json(self):
        r = child.run([sys.executable, "-c", "pass"], timeout=FOREVER_S)
        with tempfile.TemporaryDirectory() as out:
            path = os.path.join(out, "state.json")
            with open(path, "w", encoding="utf8") as fh:
                fh.write('{"a": 1}')
            before = os.stat(path)
            os.remove(path)
            with open(path, "w", encoding="utf8") as fh:
                fh.write('{"a": 1}')
            self.assertEqual(child.output_json(r, path, before), {"a": 1})

    def test_a_descendant_begun_in_the_dump_wait_is_killed_690_paired_with_test_a_stall_leaves_with_its_stack_and_tree_and_the_tree_killed_430(
        self,
    ):
        with self.assertRaises(child.StallError) as caught:
            child.run([sys.executable, "-c", SPAWNS_IN_THE_WAIT], timeout=STALL_S)
        out = caught.exception.output
        self.assertTrue(out, "the child printed no late pid")
        late = int(out.split()[0])
        self.addCleanup(kill, late)
        self.assertTrue(
            dies(late), "a descendant begun in the dump wait outlived the stall"
        )

    def test_a_stall_is_a_timeout_to_code_that_catches_one(self):
        self.assertTrue(issubclass(child.StallError, child.subprocess.TimeoutExpired))


SPAWNS_IN_THE_WAIT = f"""
import signal, subprocess, time
def late(*_):
    time.sleep({SPAWN_IN_WAIT_S})
    p = subprocess.Popen(["sleep", "{FOREVER_S}"], start_new_session=True)
    print(p.pid, flush=True)
signal.signal(signal.SIGUSR1, late)
time.sleep({FOREVER_S})
"""
# Only a process's own threads may write its comm: https://man7.org/linux/man-pages/man5/proc_pid_comm.5.html
NAMES_ITSELF = f"""
import time
with open("/proc/self/comm", "wb") as fh:
    fh.write(b"\\xff\\xfe")
print(flush=True)
time.sleep({FOREVER_S})
"""
SPAWNS_LATE = f"""
import subprocess, sys
sys.stdin.readline()
late = subprocess.Popen(["sleep", "{FOREVER_S}"], start_new_session=True)
print(late.pid, flush=True)
sys.stdin.readline()
late.terminate()
print(late.wait(), flush=True)
"""


class KillTree(unittest.TestCase):
    def sleeper(self):
        p = subprocess.Popen(["sleep", str(FOREVER_S)])
        self.addCleanup(p.wait)
        self.addCleanup(p.kill)
        return p

    def spawns_late(self):
        root = subprocess.Popen(
            [sys.executable, "-c", SPAWNS_LATE],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            text=True,
        )
        self.addCleanup(root.__exit__, None, None, None)
        self.addCleanup(root.kill)
        began, (first, _) = child.started(root.pid), child.tree(root.pid)
        root.stdin.write("\n")
        root.stdin.flush()
        late = int(root.stdout.readline())
        self.addCleanup(kill_started, late, child.started(late))
        return root, began, first, late

    def test_a_descendant_begun_after_the_first_read_is_killed_690(self):
        root, began, first, late = self.spawns_late()
        self.assertNotIn(late, first)
        child.kill_tree(root.pid, began, first)
        self.assertTrue(dies(late), "the late descendant outlived the kill")
        # #761
        root.terminate()
        self.assertEqual(
            root.wait(timeout=child.GRACE_S),
            -signal.SIGTERM,
            "the root is the caller's to kill",
        )

    def test_a_late_descendant_is_killed_when_the_first_read_held_nothing_690(self):
        root, began, _, late = self.spawns_late()
        child.kill_tree(root.pid, began, {})
        self.assertTrue(dies(late), "the late descendant outlived the kill")

    def test_a_descendant_of_a_reused_root_pid_is_not_killed_690_paired_with_test_a_descendant_begun_after_the_first_read_is_killed_690(
        self,
    ):
        root, began, first, late = self.spawns_late()
        child.kill_tree(root.pid, began - 1, first)
        # #761
        said, _ = root.communicate("\n", timeout=child.GRACE_S)
        self.assertEqual(
            int(said), -signal.SIGTERM, "a descendant of a reused root pid was killed"
        )

    def test_a_recorded_pid_whose_start_time_differs_is_not_killed_690_paired_with_test_a_recorded_pid_that_left_the_tree_is_killed_by_its_start_time_690(
        self,
    ):
        root, other = self.sleeper(), self.sleeper()
        child.kill_tree(
            root.pid, child.started(root.pid), {other.pid: child.started(other.pid) - 1}
        )
        # #761
        other.terminate()
        self.assertEqual(
            other.wait(timeout=child.GRACE_S),
            -signal.SIGTERM,
            "a reused pid was killed",
        )

    def test_a_recorded_pid_that_left_the_tree_is_killed_by_its_start_time_690(self):
        root, other = self.sleeper(), self.sleeper()
        child.kill_tree(
            root.pid, child.started(root.pid), {other.pid: child.started(other.pid)}
        )
        # #690
        self.assertEqual(other.wait(timeout=child.GRACE_S), -signal.SIGKILL)

    def test_a_process_named_in_bytes_that_are_not_utf8_is_read_690(self):
        p = subprocess.Popen(
            [sys.executable, "-c", NAMES_ITSELF], stdout=subprocess.PIPE, text=True
        )
        self.addCleanup(p.__exit__, None, None, None)
        self.addCleanup(p.kill)
        p.stdout.readline()
        self.assertIsInstance(child.started(p.pid), int)

    def test_a_wall_clock_start_is_when_it_began_690(self):
        before = time.time()
        p = self.sleeper()
        start = child.wall(child.started(p.pid))
        self.assertTrue(before - WALL_OFF_S <= start <= time.time(), (before, start))


class RaiseIfCrashed(unittest.TestCase):
    def test_a_captured_crash_is_raised_with_its_stderr(self):
        for said in SAID:
            with self.subTest(said=said):
                with self.assertRaises(RuntimeError) as raised:
                    child.raise_if_crashed(f"Traceback:\n{said}\n")
                self.assertIn(said, str(raised.exception))

    def test_each_wording_is_found_in_what_playwright_raised(self):
        for said, wording in SAID.items():
            with self.subTest(said=said):
                self.assertEqual(child.crash(f"Traceback:\n{said}\n"), wording)

    def test_a_capture_with_no_crash_is_kept(self):
        self.assertIsNone(child.raise_if_crashed("Traceback: a fault of its own"))


class InProcess(Kills, unittest.TestCase):
    def outcome(
        self, crash_on, kills, *, said=None, how="raise", foreign=False, spent=False
    ):
        runs, flag = self.runs, ["headless_shell " + child.RENDERER.decode()]
        said = DEFAULT_SAID if said is None else said

        class Drives(unittest.TestCase):
            def test_it(self):
                argv = [
                    sys.executable,
                    "-c",
                    f"import time; time.sleep({RENDERER_S})",
                    *flag,
                ]
                started = None
                if foreign:
                    pid = int(
                        subprocess.run(
                            ["sh", "-c", '"$@" >/dev/null 2>&1 & echo $!', "sh", *argv],
                            capture_output=True,
                            text=True,
                            check=True,
                        ).stdout
                    )
                else:
                    started = subprocess.Popen(argv)
                    pid = started.pid
                time.sleep(HELD_S)
                with open(runs, "a", encoding="utf8") as fh:
                    print(pid, time.time(), file=fh)
                os.kill(pid, signal.SIGKILL)
                if started:
                    started.wait()
                if spent:
                    child.RERUN_RENDERERS.add(pid)
                with open(runs, encoding="utf8") as fh:
                    n = len(fh.read().splitlines())
                if n not in crash_on:
                    return
                if how == "skip":
                    self.skipTest(said)
                if how == "subtest":
                    with self.subTest(n=n):
                        raise RuntimeError(said)
                    return
                raise RuntimeError(said)

        stream, err = io.StringIO(), io.StringIO()
        suite = child.rerunning(
            unittest.TestLoader().loadTestsFromTestCase(Drives), kills
        )
        with contextlib.redirect_stderr(err):
            result = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
        return result, err.getvalue(), stream.getvalue()

    def test_a_crash_after_earlyoom_killed_its_renderer_is_run_once_more_438(self):
        result, err, shown = self.outcome({1}, lambda since: self.killed()[:1])
        self.assertTrue(result.wasSuccessful(), shown)
        self.assertEqual((result.testsRun, len(self.killed())), (1, 2))
        self.assertRegex(
            err,
            rf"earlyoom killed renderer {self.killed()[0][1]} under .*test_it.*once more",
        )
        self.assertEqual(shown.count(" ... "), 1, shown)

    def test_each_wording_playwright_gives_a_killed_renderer_is_run_once_more(self):
        for said, wording in OTHER_SAID.items():
            with self.subTest(said=said):
                self.forget()
                result, err, shown = self.outcome(
                    {1}, lambda since: self.killed()[:1], said=said
                )
                self.assertTrue(result.wasSuccessful(), shown)
                self.assertEqual(len(self.killed()), 2)
                self.assertIn(f"failed with {wording!r}", err)

    def test_a_crash_in_a_subtest_is_run_once_more(self):
        result, _, shown = self.outcome(
            {1}, lambda since: self.killed()[:1], how="subtest"
        )
        self.assertTrue(result.wasSuccessful(), shown)
        self.assertEqual(len(self.killed()), 2)

    def test_it_is_run_once_more_only_once(self):
        result, _, _ = self.outcome({1, 2}, lambda since: self.killed())
        self.assertEqual((len(result.errors), len(self.killed())), (1, 2))
        self.assertIn(DEFAULT_SAID, result.errors[0][1])

    def test_a_kill_child_run_already_ran_once_more_for_is_not_run_again(self):
        result, err, _ = self.outcome({1}, lambda since: self.killed(), spent=True)
        self.assertEqual((len(result.errors), len(self.killed()), err), (1, 1, ""))

    def test_a_kill_of_a_renderer_outside_its_tree_is_not_run_again(self):
        result, err, _ = self.outcome({1}, lambda since: self.killed(), foreign=True)
        self.assertEqual((len(result.errors), len(self.killed()), err), (1, 1, ""))

    def test_a_kill_with_a_failure_of_another_kind_is_not_run_again(self):
        result, _, _ = self.outcome(
            {1}, lambda since: self.killed(), said="a fault of its own"
        )
        self.assertEqual((len(result.errors), len(self.killed())), (1, 1))

    def test_a_passing_test_is_reported_once_as_it_ran(self):
        result, err, shown = self.outcome(set(), lambda since: self.killed())
        self.assertTrue(result.wasSuccessful())
        self.assertEqual((result.testsRun, len(self.killed()), err), (1, 1, ""))
        self.assertRegex(shown, r"test_it .*\.\.\. ok")

    def test_a_skip_is_reported_as_it_ran(self):
        result, _, shown = self.outcome({1}, lambda since: [], how="skip")
        self.assertEqual((len(result.skipped), len(self.killed())), (1, 1))
        self.assertRegex(shown, r"test_it .*\.\.\. skipped")
        self.assertEqual(shown.count(" ... "), 1, shown)


WORKERS_MODULE = """
import os, sys, time, unittest
sys.path.insert(0, {here!r})
import child
LOG, MEET = {log!r}, {meet!r}
MEET_S = 10  # guess, #725


def note(what):
    with open(LOG, "a", encoding="utf8") as fh:
        print(what, file=fh)


def meet(me, other):
    open(os.path.join(MEET, me), "w").close()
    deadline = time.time() + MEET_S
    while time.time() < deadline:
        if os.path.exists(os.path.join(MEET, other)):
            return
        time.sleep(0.1)
    raise AssertionError(me + " ran alone")


class Held(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        note("setUpClass")

    def test_one(self):
        note("Held.test_one")

    def test_two(self):
        note("Held.test_two")


class Free(unittest.TestCase):
    def test_a(self):
        meet("a", "b")
        note("Free.test_a")

    def test_b(self):
        meet("b", "a")
        note("Free.test_b")

    def test_c(self):
        print("a case's own stdout", flush=True)
        note(f"Free.test_c {{sys.stdin.read()!r}} {{os.environ.get(child.WORKER)!r}}")
{extra}

if __name__ == "__main__":
    child.main(workers={workers})
"""
PARTS_MODULE = """
import sys, unittest
sys.path.insert(0, {here!r})
import child


def note(what):
    with open({log!r}, "a", encoding="utf8") as fh:
        print(what, file=fh)


class Held(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        note("setUpClass")

    def test_one(self):
        note("Held.test_one")

    def test_two(self):
        note("Held.test_two")


class Free(unittest.TestCase):
    def test_a(self):
        note("Free.test_a")

    def test_b(self):
        note("Free.test_b")


if __name__ == "__main__":
    child.main(workers={workers})
"""
WANTED_MODULE = """
import functools, sys, unittest
sys.path.insert(0, {here!r})
import child

RUNS = ("built", "classwide", "direct", "helper", "method", "table", "unread", "wrapped")
TABLE = {{"table": 1}}


class Thing:
    def __init__(self, name):
        self.name = name


THINGS = [Thing("used"), Thing("idle")]


def note(line):
    with open({log!r}, "a", encoding="utf8") as fh:
        print(line, file=fh)


def fetch(name):
    note(name)
    return name


DONE = child.Fetched(fetch, RUNS, ahead=("table",))


def setUpModule():
    for name in child.wanted(RUNS):
        if name not in ("built", "table"):
            DONE[name]
    for thing in child.wanted(THINGS):
        note(thing.name)
    note("--")


def helper():
    return DONE["helper"]


def reading(value):
    def wrap(test):
        @functools.wraps(test)
        def case(self):
            return test(self, value)

        return case

    return wrap


class Base(unittest.TestCase):
    def own(self):
        return DONE["method"]


class Cases(Base):
    def test_a(self):
        DONE["direct"]

    def test_b(self):
        helper()

    def test_c(self):
        self.own()

    def test_d(self):
        for name in TABLE:
            DONE[name]

    @reading("wrapped")
    def test_e(self, name):
        DONE[name]

    def test_f(self):
        self.assertIn(DONE["".join(("bu", "ilt"))], RUNS)
        with self.assertRaises(KeyError):
            DONE["".join(("ty", "po"))]

    @reading(THINGS[0])
    def test_g(self, thing):
        self.assertEqual(thing.name, "used")


class Classy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        DONE["classwide"]

    def test_h(self):
        pass


if __name__ == "__main__":
    child.main()
"""
PASSED = [
    "Free.test_a",
    "Free.test_b",
    "Free.test_c '' None",
    "Held.test_one",
    "Held.test_two",
    "setUpClass",
]
FAILS = """
class Fails(unittest.TestCase):
    def test_it(self):
        self.fail("planted fault")
"""
DIES = """
class Dies(unittest.TestCase):
    def test_it(self):
        os._exit(3)
"""
DIES_LAST = """
import atexit
if os.environ.get(child.WORKER):
    atexit.register(os._exit, 4)
"""
MODULE_FIXTURE = """
def tearDownModule():
    note("tearDownModule")
"""
HOLDS = """
import contextlib
@contextlib.contextmanager
def noting():
    note("opened")
    yield
    note("closed")
held = child.per_process(noting)
class Holds(unittest.TestCase):
    def test_it(self):
        held()
        held()
"""
UNCLOSABLE = """
import contextlib
@contextlib.contextmanager
def unclosable():
    yield
    raise OSError("planted close fault")
held = child.per_process(unclosable)
class Holds(unittest.TestCase):
    def test_it(self):
        held()
"""


# guess, #725
WORKERS_RUN_S = 60
SKIPS = """
class Skips(unittest.TestCase):
    def test_it(self):
        self.skipTest("planted skip")
"""

WARNS = """
import warnings
class Warns(unittest.TestCase):
    def test_it(self):
        warnings.warn("planted resource", ResourceWarning)
"""


class Workers(unittest.TestCase):
    def spread(
        self, extra="", *names, workers=2, playwright=None, module=WORKERS_MODULE
    ):
        with tempfile.TemporaryDirectory() as d:
            log, meet = os.path.join(d, "log"), os.path.join(d, "meet")
            os.mkdir(meet)
            path = os.path.join(d, "cases.py")
            with open(path, "w", encoding="utf8") as fh:
                fh.write(
                    module.format(
                        here=HERE, log=log, meet=meet, extra=extra, workers=workers
                    )
                )
            if playwright:
                info = os.path.join(d, f"playwright-{playwright}.dist-info")
                os.mkdir(info)
                with open(os.path.join(info, "METADATA"), "w", encoding="utf8") as fh:
                    fh.write(f"Name: playwright\nVersion: {playwright}\n")
            done = subprocess.run(
                [sys.executable, path, *names],
                capture_output=True,
                text=True,
                timeout=WORKERS_RUN_S,
                check=False,
            )
            noted = []
            if os.path.exists(log):
                with open(log, encoding="utf8") as fh:
                    noted = sorted(fh.read().splitlines())
            return done, noted

    def test_each_case_runs_once_side_by_side_and_a_fixture_class_sets_up_once_725(
        self,
    ):
        done, noted = self.spread()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(noted, PASSED, done.stderr)
        self.assertRegex(done.stderr, r"Ran 5 tests in [\d.]+s on 2 workers\n\nOK\n$")

    def test_a_failure_fails_the_run_with_its_traceback_and_the_rest_still_run_725(
        self,
    ):
        done, noted = self.spread(FAILS)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("AssertionError: planted fault", done.stderr)
        self.assertIn("Ran 6 tests", done.stderr)
        self.assertIn("FAILED (items=1)", done.stderr)
        self.assertEqual(noted, PASSED)

    def test_a_worker_that_dies_fails_the_run_naming_its_case_and_the_rest_still_run_725(
        self,
    ):
        done, noted = self.spread(DIES, workers=3)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("its worker exited 3 running Dies.test_it", done.stderr)
        self.assertEqual(noted, PASSED)

    def test_a_module_fixture_is_refused_725(self):
        done, noted = self.spread(MODULE_FIXTURE)
        self.assertEqual(done.returncode, 1)
        self.assertIn(
            "move it into setUpClass, or run this file with workers=1", done.stderr
        )
        self.assertEqual(noted, [])

    def test_a_skip_is_counted_beside_ok_725(self):
        done, _ = self.spread(SKIPS)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertRegex(
            done.stderr, r"Ran 6 tests in [\d.]+s on 2 workers\n\nOK \(skipped=1\)\n$"
        )

    def test_a_worker_that_dies_after_its_last_case_fails_the_run_725(self):
        done, noted = self.spread(DIES_LAST)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("a worker exited 4 after its last case", done.stderr)
        self.assertEqual(noted, PASSED)

    def test_a_resource_warning_prints_as_under_unittest_main_725(self):
        done, _ = self.spread(WARNS)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("ResourceWarning: planted resource", done.stderr)

    def test_a_spread_with_no_cases_fails_as_unittest_does_751(self):
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            code = child.spread(sys.modules[__name__], 2, unittest.TestSuite())
        self.assertEqual(code, 5)
        self.assertIn("NO TESTS RAN", err.getvalue())

    def test_a_resource_opens_on_first_use_and_closes_before_exit_764(self):
        for names in (("Holds",), ()):
            with self.subTest(names=names):
                done, noted = self.spread(HOLDS, *names)
                self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(noted.count("opened"), 1, noted)
                self.assertEqual(noted.count("closed"), 1, noted)

    def test_a_resource_that_fails_to_close_fails_the_run_764(self):
        for names, said in (
            (("Holds",), "OK"),
            ((), "a worker exited 1 after its last case"),
        ):
            with self.subTest(names=names):
                done, _ = self.spread(UNCLOSABLE, *names)
                self.assertEqual(done.returncode, 1, done.stderr)
                self.assertIn("OSError: planted close fault", done.stderr)
                self.assertIn(said, done.stderr)

    def test_a_suite_off_the_playwright_pin_says_so_once_and_still_runs_984(self):
        with open(REQUIREMENTS, encoding="utf8") as fh:
            (pin,) = (
                line.strip().removeprefix("playwright==")
                for line in fh
                if line.startswith("playwright==")
            )
        for names in ((), ("Held",)):
            with self.subTest(names=names):
                done, _ = self.spread("", *names, playwright="0.0.1")
                self.assertEqual(done.returncode, 0, done.stderr)
                (said,) = (
                    line for line in done.stderr.splitlines() if "Playwright" in line
                )
                self.assertIn(
                    f"Playwright 0.0.1 is installed, not the pinned {pin}", said
                )
                self.assertIn(
                    f"-r {REQUIREMENTS} && python3 -m playwright install chromium", said
                )
        done, _ = self.spread("", "Held", playwright=pin)
        self.assertNotIn("Playwright", done.stderr)

    def test_named_cases_run_in_one_process_725(self):
        done, noted = self.spread("", "Held")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(noted, ["Held.test_one", "Held.test_two", "setUpClass"])
        self.assertNotIn("workers", done.stderr)

    def part(self, part, workers):
        return self.spread("", f"--part={part}", workers=workers, module=PARTS_MODULE)

    def test_the_parts_of_a_suite_run_each_case_once_and_keep_a_fixture_class_whole_1005(
        self,
    ):
        for workers in (1, 2):
            with self.subTest(workers=workers):
                first, second = self.part("1/2", workers), self.part("2/2", workers)
                for done, _ in (first, second):
                    self.assertEqual(done.returncode, 0, done.stderr)
                self.assertEqual(
                    first[1],
                    ["Free.test_a", "Held.test_one", "Held.test_two", "setUpClass"],
                )
                self.assertEqual(second[1], ["Free.test_b"])

    def test_a_part_launches_what_its_cases_read_and_the_rest_on_demand_1005(self):
        with tempfile.TemporaryDirectory() as d:
            log, path = os.path.join(d, "log"), os.path.join(d, "cases.py")
            with open(path, "w", encoding="utf8") as fh:
                fh.write(WANTED_MODULE.format(here=HERE, log=log))
            every = "classwide direct helper method unread wrapped used idle"
            for argv, ahead, late in (
                ((), every, ["table", "built"]),
                (("--part=1/2",), "direct method wrapped used", []),
                (("--part=2/2",), "classwide helper", ["table", "built"]),
            ):
                with self.subTest(argv=argv):
                    done = subprocess.run(
                        [sys.executable, path, *argv],
                        capture_output=True,
                        text=True,
                        timeout=WORKERS_RUN_S,
                        check=False,
                    )
                    self.assertEqual(done.returncode, 0, done.stderr)
                    with open(log, encoding="utf8") as fh:
                        noted = fh.read().split()
                    os.remove(log)
                    self.assertEqual(noted, [*ahead.split(), "--", *late], done.stderr)
                    self.assertEqual(
                        "built launched late" in done.stderr, argv == ("--part=2/2",)
                    )
                    self.assertNotIn("table launched late", done.stderr)

    def test_a_part_holding_no_case_fails_1005(self):
        done, noted = self.part("4/4", 1)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertIn("--part=4/4 holds no case: name --part=k/n", done.stderr)
        self.assertEqual(noted, [])


# measured 43 s on one, 8 s on 12, #751
WORKERS = 12


def spread_cases():
    by_class = unittest.TestLoader().loadTestsFromModule(sys.modules[__name__])
    classes = [s for s in by_class if not isinstance(next(iter(s), None), Workers)]
    # #751
    classes.sort(key=lambda s: not isinstance(next(iter(s), None), Run))
    return unittest.TestSuite(classes)


if __name__ == "__main__":
    if len(sys.argv) == 1 and not os.environ.get(child.WORKER):
        # #751
        graded = unittest.TextTestRunner().run(
            unittest.TestLoader().loadTestsFromTestCase(Workers)
        )
        if not graded.wasSuccessful():
            sys.exit(1)
    child.main(workers=WORKERS, tests=spread_cases())
