# #432 #733
import base64
import contextlib
import datetime
import importlib.util
import io
import os
import pathlib
import shutil
import signal
import subprocess
import sys
import tempfile
import threading
import time
import types
import typing
import unittest
from unittest import mock

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import child  # noqa: E402
import localhost  # noqa: E402
import roomy  # noqa: E402

RUNNER = os.path.join(
    HERE, "..", "plugin", "skills", "design-round", "scripts", "runner.py"
)
SCRIPTS = os.path.dirname(RUNNER)
REQUIREMENTS = os.path.join(HERE, "..", "plugin", "requirements.txt")
sys.path.insert(0, SCRIPTS)
import call_owner  # noqa: E402
import proc_tree  # noqa: E402
import siblings  # noqa: E402

runner = siblings.load(SCRIPTS, os.path.basename(RUNNER))
sheets = siblings.load(SCRIPTS, "sheets.py")


class Spread(unittest.TestCase):
    def setUp(self):
        self.slots = roomy.browsers(self)

    def test_a_sweep_takes_only_the_slots_no_other_sweep_holds_833(self):
        with open(os.path.join(self.slots, "0.lock"), "w") as other:
            runner.fcntl.flock(other, runner.fcntl.LOCK_EX | runner.fcntl.LOCK_NB)
            held = runner.extra_slots(runner.EXTRA_SLOTS + 1)
        self.assertEqual(
            [os.path.basename(slot.name) for slot in held],
            [f"{n}.lock" for n in range(1, runner.EXTRA_SLOTS)],
        )
        for slot in held:
            slot.close()

    def test_no_extra_browser_starts_without_its_memory_free_833(self):
        with open(os.environ["DESIGN_VAULT_MEMINFO"], "w") as info:
            info.write(
                f"MemAvailable: {(runner.SPARE_MB + runner.BROWSER_MB - 1) * 1024} kB\n"
            )
        self.assertEqual(runner.extra_slots(2), [])

    def test_no_extra_browser_starts_past_its_cgroups_memory_833(self):
        groups = os.environ["DESIGN_VAULT_CGROUP_ROOT"]
        for name, value in (
            ("memory.max", str(8 << 30)),
            (
                "memory.current",
                str((8 << 30) - ((runner.SPARE_MB + runner.BROWSER_MB - 1) << 20)),
            ),
        ):
            with open(os.path.join(groups, name), "w") as fh:
                fh.write(value)
        self.assertEqual(runner.extra_slots(2), [])
        with open(os.path.join(groups, "memory.current"), "w") as fh:
            fh.write("0")
        held = runner.extra_slots(2)
        self.assertEqual(len(held), 2)
        for slot in held:
            slot.close()

    def test_a_cgroups_idle_file_cache_counts_as_free_924(self):
        groups = os.environ["DESIGN_VAULT_CGROUP_ROOT"]
        for name, value in (
            ("memory.max", str(8 << 30)),
            ("memory.current", str(8 << 30)),
            (
                "memory.stat",
                f"anon 0\ninactive_file {(runner.SPARE_MB + runner.BROWSER_MB) << 20}\n",
            ),
        ):
            with open(os.path.join(groups, name), "w") as fh:
                fh.write(value)
        held = runner.extra_slots(2)
        self.assertEqual(len(held), 1)
        for slot in held:
            slot.close()

    def test_a_slot_it_cannot_open_leaves_the_sweep_fewer_browsers_833(self):
        os.environ["DESIGN_VAULT_BROWSER_SLOTS"] = os.environ["DESIGN_VAULT_MEMINFO"]
        self.assertEqual(runner.extra_slots(2), [])

    def test_each_browser_sweeps_every_jobsth_item_and_all_come_back_in_order_833(self):
        mine, ticks = object(), []
        err = io.StringIO()
        with contextlib.redirect_stderr(err):
            got = runner.spread(
                mine,
                list(range(7)),
                lambda browser, share, step: [
                    (browser is mine, item, step()) for item in share
                ],
                jobs=3,
                tick=lambda width: ticks.append(width),
            )
        self.assertEqual([item for _, item, _ in got], list(range(7)))
        self.assertEqual([item for own, item, _ in got if own], [0, 3, 6])
        self.assertEqual(sorted(ticks), [(n, 7) for n in range(1, 8)])
        self.assertNotIn("no call watch", err.getvalue())

    def test_a_queued_browser_takes_the_next_item_when_it_is_free_901(self):
        mine, rest_done = object(), threading.Event()

        def work(browser, share, step):
            got = []
            for item in share:
                if browser is mine:
                    self.assertTrue(rest_done.wait(CASE_LIMIT_S))
                elif item == 6:
                    rest_done.set()
                got.append((browser is mine, item))
            return got

        got = runner.spread(mine, list(range(7)), work, jobs=2, queued=True)
        self.assertEqual([item for _, item in got], list(range(7)))
        self.assertEqual(sum(own for own, _ in got), 1)

    def test_a_smaller_browser_starts_in_less_memory_901(self):
        with open(os.environ["DESIGN_VAULT_MEMINFO"], "w") as info:
            info.write(
                f"MemAvailable: {(runner.SPARE_MB + runner.RECORD_BROWSER_MB) * 1024} kB\n"
            )
        self.assertEqual(runner.extra_slots(2), [])
        got = runner.spread(
            None,
            [0, 1],
            lambda browser, share, step: [browser is None for _ in share],
            jobs=2,
            mb=runner.RECORD_BROWSER_MB,
        )
        self.assertEqual(got, [True, False])

    def test_a_share_that_raises_raises_once_every_browser_is_done_833(self):
        def work(browser, share, step):
            if share == [1]:
                raise ValueError(share)
            return share

        with self.assertRaises(ValueError):
            runner.spread(None, [0, 1], work, jobs=2)
        self.assertEqual(
            len(runner.extra_slots(runner.EXTRA_SLOTS)), runner.EXTRA_SLOTS
        )

    def test_a_hung_call_in_another_browser_outranks_the_error_it_causes_833(self):
        def work(browser, share, step):
            if share == [1]:
                raise runner.HungCallError("hung")
            raise ValueError("the renderer died")

        with self.assertRaises(runner.HungCallError):
            runner.spread(None, [0, 1], work, jobs=2)


class GoneProcess(unittest.TestCase):
    def test_an_exited_process_reads_as_empty_432_464(self):
        gone = subprocess.Popen(["true"])
        gone.wait()
        self.assertEqual(proc_tree.process_args(gone.pid), [])
        self.assertEqual(proc_tree.descendants(gone.pid), [])
        self.assertIsNone(proc_tree.driver_pid(gone.pid))


class BrowserPids(unittest.TestCase):
    def alive(self, script):
        proc = subprocess.Popen(
            [
                sys.executable,
                "-c",
                f"import os, time\n{script}print(flush=True)\ntime.sleep({CASE_LIMIT_S})\n",
                "--remote-debugging-pipe",
            ],
            stdout=subprocess.PIPE,
            start_new_session=True,
        )
        self.addCleanup(proc.stdout.close)
        self.addCleanup(proc.wait)
        self.addCleanup(lambda: os.killpg(proc.pid, signal.SIGKILL))
        proc.stdout.readline()
        return proc.pid

    def test_a_fork_the_browser_has_not_yet_execd_is_not_a_second_browser_662(self):
        browser = self.alive(
            f"if os.fork() == 0:\n    time.sleep({CASE_LIMIT_S})\n    os._exit(0)\n"
        )
        (fork,) = proc_tree.descendants(browser)
        self.assertIn("--remote-debugging-pipe", proc_tree.process_args(fork))
        self.assertEqual(proc_tree.browser_pids([browser, fork]), [browser])

    def test_two_browsers_neither_the_others_child_are_both_kept_662(self):
        browsers = [self.alive(""), self.alive("")]
        self.assertEqual(proc_tree.browser_pids(browsers), browsers)


def raises(exc):
    def work():
        raise exc

    return work


class RunBrowser(unittest.TestCase):
    def exits(self, work, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            got = runner.run_browser(work, 5000, *args)
        return got, out.getvalue(), err.getvalue()

    def test_a_result_returns_with_no_exit_code(self):
        self.assertEqual(self.exits(lambda: 7, "file:///p.html"), ((7, None), "", ""))

    def test_the_hint_names_the_plugins_pinned_requirements(self):
        self.assertEqual(
            os.path.realpath(runner.REQUIREMENTS), os.path.realpath(REQUIREMENTS)
        )
        self.assertIn(f"-r {runner.REQUIREMENTS}\n", runner.INSTALL_HINT)
        with open(REQUIREMENTS, encoding="utf-8") as f:
            pins = [
                line.split("==")
                for line in f
                if line.strip() and not line.startswith("#")
            ]
        self.assertEqual(
            sorted(name for name, _ in pins),
            ["Pillow", "av", "numpy", "playwright", "scipy"],
        )

    def test_each_failure_exits_with_its_code_and_message_131(self):
        url = "file:///p.html"
        for exc, code, said in [
            (
                ImportError("no playwright"),
                3,
                "Playwright is not importable here.\n" + runner.INSTALL_HINT,
            ),
            (
                runner.NoBrowserError("no chromium"),
                3,
                "its browser is not: no chromium\n" + runner.INSTALL_HINT,
            ),
            (
                runner.RefusedError("net::ERR"),
                5,
                f"the browser could not load {url}: net::ERR",
            ),
            (
                runner.PageTimeoutError("goto"),
                4,
                f"timed out after 5000ms on {url}: goto",
            ),
        ]:
            with self.subTest(exc=exc):
                got, out, err = self.exits(raises(exc), url)
                self.assertEqual(got, (None, code))
                self.assertIn(said, err)
                self.assertEqual(out, "")

    def test_with_no_url_a_refusal_and_a_timeout_name_none(self):
        _, _, err = self.exits(raises(runner.RefusedError("mark.svg: bad image")))
        self.assertEqual(err, "the browser could not draw mark.svg: bad image\n")
        _, _, err = self.exits(raises(runner.PageTimeoutError("decode")))
        self.assertEqual(err, "timed out after 5000ms: decode\n")

    def test_an_unmeasurable_page_prints_its_reasons_between_the_two_lines_on_stdout(
        self,
    ):
        got, out, err = self.exits(
            raises(runner.UnmeasurableError(["a", "b"])), "u", ("head", "tail")
        )
        self.assertEqual((got, out, err), ((None, 6), "head\n  - a\n  - b\ntail\n", ""))

    def test_an_unmeasurable_page_where_the_script_names_no_lines_is_not_swallowed(
        self,
    ):
        with self.assertRaises(runner.UnmeasurableError):
            self.exits(raises(runner.UnmeasurableError(["a"])), "u")


TEST_WINDOW_S = 1  # guess, #459
TEST_UNWOUND_S = 2.5  # guess above a measured under-0.3 s unwind, #733
PAST_WINDOW_S = 2.5  # guess, #432
KILL_POLL_S = 0.05  # guess, #432
CASE_LIMIT_S = 60  # guess, #432
PAUSED_AT_START = ["--renderer-startup-dialog"]


def renderer_pids(root=None):
    return [
        pid
        for pid in proc_tree.descendants(root or os.getpid())
        if "--type=renderer" in proc_tree.process_args(pid)
    ]


@contextlib.contextmanager
def renderers_killed():
    stop = threading.Event()

    def kill():
        while not stop.wait(KILL_POLL_S):
            for pid in renderer_pids():
                with contextlib.suppress(ProcessLookupError):
                    os.kill(pid, signal.SIGTERM)

    killer = threading.Thread(target=kill, daemon=True)
    killer.start()
    try:
        yield
    finally:
        stop.set()
        killer.join()


def renderers_ended(root=None):
    end = time.monotonic() + CASE_LIMIT_S
    while running := renderer_pids(root):
        if time.monotonic() > end:
            raise AssertionError(f"renderers {running} still running")
        for pid in running:
            with contextlib.suppress(ProcessLookupError):
                os.kill(pid, signal.SIGTERM)
        time.sleep(KILL_POLL_S)


def with_second_browser(browser, folder):
    (first,) = proc_tree.browsers_under(os.getpid())
    other = browser.browser_type.launch_persistent_context(folder)
    (second,) = {*proc_tree.browsers_under(os.getpid())} - {first}
    return first, second, other


def renderers_frozen():
    for pid in renderer_pids():
        os.kill(pid, signal.SIGSTOP)


class HungCalls(unittest.TestCase):
    def exits(self, work):
        done, err = {}, io.StringIO()

        def run():
            with contextlib.redirect_stderr(err):
                done["got"] = runner.run_browser(work, runner.LOAD_TIMEOUT_MS)

        thread = threading.Thread(target=run, daemon=True)
        with mock.patch.multiple(
            runner,
            RENDERER_GONE_S=TEST_WINDOW_S,
            UNANSWERED_S=TEST_WINDOW_S,
            UNWOUND_S=TEST_UNWOUND_S,
        ):
            thread.start()
            thread.join(CASE_LIMIT_S)
        if thread.is_alive():
            self.fail(
                f"run_browser still running after {CASE_LIMIT_S} s; "
                f"stderr so far: {err.getvalue()!r}"
            )
        return done["got"], err.getvalue()

    def test_a_renderer_killed_as_it_starts_exits_7_naming_the_call_432_472(self):
        def work():
            with runner.chromium(PAUSED_AT_START) as browser:
                browser.new_context().new_page()

        with renderers_killed():
            got, err = self.exits(work)
        self.assertEqual(got, (None, 7), err)
        self.assertRegex(
            err,
            r"^BrowserContext\.new_page at runner\.test\.py:\d+ "
            rf"(waited {TEST_WINDOW_S} s|raised .*) "
            "with the browser running no renderer",
        )

    def ran_server(self):
        ran = threading.Event()

        class Seen(localhost.Quiet):
            @typing.override
            def do_GET(self):
                if self.path == "/ran":
                    ran.set()
                self.send_response(200)
                self.end_headers()

        return self.enterContext(localhost.served(Seen)), ran

    def assert_waited_as_renderers_died(self, work, call):
        got, err = self.exits(work)
        self.assertEqual(got, (None, 7), err)
        self.assertRegex(
            err,
            rf"^Page\.evaluate at runner\.test\.py:{call['line']} "
            rf"waited {TEST_WINDOW_S} s with the browser running no renderer",
        )

    def test_a_call_waiting_as_its_renderer_dies_exits_7_naming_the_call_432_472(self):
        url, ran = self.ran_server()

        def kill():
            if ran.wait(CASE_LIMIT_S):
                renderers_ended()

        def work():
            with runner.chromium() as browser:
                page = browser.new_page()
                page.goto(f"{url}/")
                threading.Thread(target=kill, daemon=True).start()
                call["line"] = sys._getframe().f_lineno + 1
                page.evaluate(f"fetch('{url}/ran'); new Promise(() => {{}})")

        call = {}
        self.assert_waited_as_renderers_died(work, call)

    def test_a_call_in_the_first_browser_exits_7_as_its_renderer_dies_with_the_seconds_alive_739(
        self,
    ):
        self.waits_in_one_browser_as_its_renderers_die(second_waits=False)

    def test_a_call_in_the_second_browser_exits_7_as_its_renderer_dies_with_the_firsts_alive_739(
        self,
    ):
        self.waits_in_one_browser_as_its_renderers_die(second_waits=True)

    def waits_in_one_browser_as_its_renderers_die(self, second_waits):
        url, ran = self.ran_server()
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)

        def kill(dying, alive):
            if ran.wait(CASE_LIMIT_S):
                renderers_ended(dying)
                renderer_pids(alive) or masked_by_none.set()

        def work():
            with runner.chromium() as browser:
                first_page = browser.new_page()
                first, second, other = with_second_browser(browser, folder)
                second_page = other.new_page()
                page, dying, alive = (
                    (second_page, second, first)
                    if second_waits
                    else (first_page, first, second)
                )
                page.goto(f"{url}/")
                threading.Thread(target=kill, args=(dying, alive), daemon=True).start()
                call["line"] = sys._getframe().f_lineno + 1
                page.evaluate(f"fetch('{url}/ran'); new Promise(() => {{}})")

        call, masked_by_none = {}, threading.Event()
        self.assert_waited_as_renderers_died(work, call)
        self.assertFalse(masked_by_none.is_set(), "the other browser ran no renderer")

    def test_860_a_touch_page_whose_renderer_dies_exits_7_with_a_third_browsers_alive(
        self,
    ):
        url, ran = self.ran_server()
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)

        def kill(dying):
            if ran.wait(CASE_LIMIT_S):
                renderers_ended(dying)

        def work():
            with runner.chromium() as browser:
                _, _, other = with_second_browser(browser, folder)
                other.new_page()
                before = {*proc_tree.browsers_under(os.getpid())}
                page = runner.new_context(browser, has_touch=True).new_page()
                (touch,) = {*proc_tree.browsers_under(os.getpid())} - before
                page.goto(f"{url}/")
                threading.Thread(target=kill, args=(touch,), daemon=True).start()
                call["line"] = sys._getframe().f_lineno + 1
                page.evaluate(f"fetch('{url}/ran'); new Promise(() => {{}})")

        call = {}
        self.assert_waited_as_renderers_died(work, call)

    def test_860_a_browser_slow_to_launch_is_left_to_finish(self):
        def work():
            with runner.chromium() as browser:
                (pid,) = proc_tree.browsers_under(os.getpid())
                slow = os.path.join(folder, "slow")
                with open(slow, "w") as f:
                    f.write(
                        f"#!/bin/sh\nsleep {PAST_WINDOW_S}\n"
                        f'exec "{os.readlink(f"/proc/{pid}/exe")}" "$@"\n'
                    )
                os.chmod(slow, 0o755)
                other = browser.browser_type.launch(executable_path=slow)
                got = other.new_page().evaluate("1 + 1")
                other.close()
                return got

        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        self.assertEqual(self.exits(work), ((2, None), ""))

    def test_short_calls_never_add_up_to_a_hang_unlike_one_waiting_call_813(self):
        calls, short_ms = 5, TEST_WINDOW_S * 400  # guess, #813
        opened = threading.Event()

        def work():
            with runner.chromium() as browser:
                page = browser.new_page()
                opened.set()
                for _ in range(calls):
                    page.evaluate(f"new Promise(done => setTimeout(done, {short_ms}))")

        # #813
        with mock.patch.object(
            runner.CallWatch, "_rendering", side_effect=lambda _: not opened.is_set()
        ):
            got, err = self.exits(work)
        self.assertEqual(got, (None, None), err)

    def test_a_wait_on_a_second_browser_from_its_driver_exits_7_naming_it_729(self):
        answer, asked = threading.Event(), threading.Event()

        class Held(localhost.Quiet):
            @typing.override
            def do_GET(self):
                if self.path == "/held":
                    asked.set()
                    answer.wait(CASE_LIMIT_S)
                    return
                # #813
                answer.wait(PAST_WINDOW_S)
                self.send_response(200)
                self.send_header("content-type", "text/html")
                self.end_headers()
                self.wfile.write(b'<a href="/held">held</a>')

        origin = self.enterContext(localhost.served(Held))
        self.addCleanup(answer.set)
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)

        def work():
            with runner.chromium() as browser:
                second = browser.browser_type.launch_persistent_context(folder)
                page = second.new_page()
                page.goto(f"{origin}/")
                call["line"] = sys._getframe().f_lineno + 1
                with page.expect_navigation():
                    page.click("a", no_wait_after=True)

        call = {}
        # #729
        with mock.patch.object(
            runner.CallWatch, "_rendering", side_effect=lambda _: not asked.is_set()
        ):
            got, err = self.exits(work)
        self.assertEqual(got, (None, 7), err)
        self.assertRegex(
            err,
            rf"^EventContextManager\.__exit__ at runner\.test\.py:{call['line']} "
            rf"waited {TEST_WINDOW_S} s with the browser running no renderer",
        )
        self.assertEqual(proc_tree.browsers_under(os.getpid()), [])

    def test_a_call_on_a_page_whose_renderer_died_exits_7_naming_the_call_472(self):
        def work():
            with runner.chromium() as browser:
                page = browser.new_page()
                with page.expect_event("crash"):
                    renderers_ended()
                call["line"] = sys._getframe().f_lineno + 1
                page.evaluate("1 + 1")

        call = {}
        got, err = self.exits(work)
        self.assertEqual(got, (None, 7), err)
        self.assertRegex(
            err,
            rf"^Page\.evaluate at runner\.test\.py:{call['line']} raised .* "
            "with the browser running no renderer",
        )

    def test_a_call_raising_as_its_renderer_died_with_a_second_browsers_alive_exits_7_739(
        self,
    ):
        self.raises_in_one_browser_as_its_renderers_die(second_raises=False)

    def test_a_call_raising_in_a_second_browser_with_no_first_page_open_exits_7_739(
        self,
    ):
        self.raises_in_one_browser_as_its_renderers_die(second_raises=True)

    def raises_in_one_browser_as_its_renderers_die(self, second_raises):
        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)

        def work():
            with runner.chromium() as browser:
                first_page = None if second_raises else browser.new_page()
                first, second, other = with_second_browser(browser, folder)
                second_page = other.new_page()
                page, dying = (
                    (second_page, second) if second_raises else (first_page, first)
                )
                with page.expect_event("crash"):
                    renderers_ended(dying)
                call["line"] = sys._getframe().f_lineno + 1
                page.evaluate("1 + 1")

        call = {}
        got, err = self.exits(work)
        self.assertEqual(got, (None, 7), err)
        self.assertRegex(
            err,
            rf"^Page\.evaluate at runner\.test\.py:{call['line']} raised .* "
            "with the browser running no renderer",
        )

    def test_a_refused_load_with_its_renderer_alive_exits_5_naming_the_call(self):
        def work():
            with runner.chromium() as browser:
                browser.new_page().goto("http://127.0.0.1:1/")

        got, err = self.exits(work)
        self.assertEqual(got, (None, 5), err)
        self.assertRegex(err, r"^the browser could not draw Page\.goto")

    def test_a_call_after_its_browser_died_exits_5_naming_the_call(self):
        def work():
            with runner.chromium() as browser:
                page = browser.new_page()
                (pid,) = proc_tree.browsers_under(os.getpid())
                os.kill(pid, signal.SIGKILL)
                end = time.monotonic() + CASE_LIMIT_S
                while proc_tree.process_args(pid):
                    if time.monotonic() > end:
                        raise AssertionError(f"browser {pid} still running")
                    time.sleep(KILL_POLL_S)
                page.evaluate("1 + 1")

        got, err = self.exits(work)
        self.assertEqual(got, (None, 5), err)
        self.assertRegex(err, r"^the browser could not draw Page\.evaluate")

    def test_a_call_on_a_page_it_closed_exits_5_naming_the_call(self):
        def work():
            with runner.chromium() as browser:
                page = browser.new_page()
                page.close()
                renderers_ended()
                page.evaluate("1 + 1")

        got, err = self.exits(work)
        self.assertEqual(got, (None, 5), err)
        self.assertRegex(err, r"^the browser could not draw Page\.evaluate")

    def test_a_long_call_with_its_renderer_alive_is_left_to_finish(self):
        def work():
            with runner.chromium() as browser:
                page = browser.new_page()
                page.wait_for_timeout(PAST_WINDOW_S * 1000)
                return page.evaluate("1 + 1")

        self.assertEqual(self.exits(work), ((2, None), ""))

    def test_a_call_rendering_in_a_second_browser_is_left_to_finish_unlike_a_dying_renderer_727(
        self,
    ):
        def work():
            with runner.chromium() as browser:
                folder = tempfile.mkdtemp()
                try:
                    other = browser.browser_type.launch_persistent_context(folder)
                    page = other.new_page()
                    page.wait_for_timeout(PAST_WINDOW_S * 1000)
                    got = page.evaluate("1 + 1")
                    other.close()
                    return got
                finally:
                    shutil.rmtree(folder, ignore_errors=True)

        self.assertEqual(self.exits(work), ((2, None), ""))

    def test_with_no_browser_found_in_proc_it_says_no_watch_runs(self):
        def work():
            # #741
            with mock.patch.object(proc_tree, "browser_pids", return_value=[]):
                with runner.chromium() as browser:
                    return browser.new_page().evaluate("1 + 1")

        got, err = self.exits(work)
        self.assertEqual(got, (2, None))
        self.assertRegex(err, r"^no call watch: /proc shows 0 new browser processes")

    def test_a_resize_its_live_renderer_never_answers_exits_7_naming_the_call_459(self):
        def work():
            with runner.chromium() as browser:
                page = browser.new_page()
                renderers_frozen()
                page.set_viewport_size({"width": 500, "height": 500})

        got, err = self.exits(work)
        self.assertEqual(got, (None, 7), err)
        self.assertRegex(
            err,
            r"^Page\.set_viewport_size at runner\.test\.py:\d+ "
            rf"waited {TEST_WINDOW_S} s for a renderer that is alive but never answered",
        )

    def test_a_collection_its_live_renderer_never_answers_exits_7_naming_the_call(self):
        def work():
            with runner.chromium() as browser:
                page = browser.new_page()
                renderers_frozen()
                page.request_gc()

        got, err = self.exits(work)
        self.assertEqual(got, (None, 7), err)
        self.assertRegex(err, r"^Page\.request_gc at runner\.test\.py:\d+ ")

    def test_resizes_one_after_another_past_the_window_are_left_to_finish(self):
        def work():
            with runner.chromium() as browser:
                page = browser.new_page()
                end = time.monotonic() + PAST_WINDOW_S
                width = 400
                while time.monotonic() < end:
                    width = 900 - width
                    page.set_viewport_size({"width": width, "height": 500})
                return page.evaluate("1 + 1")

        self.assertEqual(self.exits(work), ((2, None), ""))

    def test_a_cdp_send_its_live_renderer_never_answers_exits_7_naming_the_call_464(
        self,
    ):
        def work():
            with runner.chromium() as browser:
                page = browser.new_page()
                cdp = page.context.new_cdp_session(page)
                renderers_frozen()
                cdp.send("Page.setFontSizes", {"fontSizes": {"standard": 20}})

        got, err = self.exits(work)
        self.assertEqual(got, (None, 7), err)
        self.assertRegex(
            err,
            r"^CDPSession\.send at runner\.test\.py:\d+ "
            rf"waited {TEST_WINDOW_S} s for a renderer that is alive but never answered",
        )

    def test_cdp_sends_made_together_that_are_never_answered_exit_7_901(self):
        def work():
            with runner.chromium() as browser:
                page = browser.new_page()
                cdp = page.context.new_cdp_session(page)
                renderers_frozen()
                size = {"fontSizes": {"standard": 20}}
                runner.send_all(cdp, "Page.setFontSizes", [size, size])

        got, err = self.exits(work)
        self.assertEqual(got, (None, 7), err)
        self.assertRegex(
            err,
            r"^CDPSession\._sync at runner\.py:\d+ "
            rf"waited {TEST_WINDOW_S} s for a renderer that is alive but never answered",
        )

    def test_cdp_sends_made_together_answer_in_the_order_asked_901(self):
        with runner.chromium() as browser:
            page = browser.new_page()
            cdp = page.context.new_cdp_session(page)
            got = runner.send_all(
                cdp, "Runtime.evaluate", [{"expression": str(n)} for n in range(50)]
            )
        self.assertEqual([a["result"]["value"] for a in got], list(range(50)))

    def test_a_script_working_with_no_page_open_is_left_to_finish(self):
        def work():
            with runner.chromium() as browser:
                browser.new_page().close()
                time.sleep(PAST_WINDOW_S)
                return browser.new_page().evaluate("1 + 1")

        self.assertEqual(self.exits(work), ((2, None), ""))


class TouchContexts(unittest.TestCase):
    POINTERS = (
        "['coarse', 'fine'].filter((p) => matchMedia(`(any-pointer: ${p})`).matches)"
    )

    def pointers(self, browser):
        page = browser.new_context().new_page()
        return page.evaluate(self.POINTERS)

    def test_860_touch_contexts_share_one_coarse_browser_with_the_same_args(self):
        with runner.chromium(["--disable-threaded-animation"]) as browser:
            plain = runner.new_context(browser)
            self.assertIs(plain.browser, browser)
            self.assertEqual(len(proc_tree.browsers_under(os.getpid())), 1)
            touch = runner.new_context(browser, has_touch=True).browser
            self.assertIs(runner.new_context(browser, has_touch=True).browser, touch)
            self.assertEqual(self.pointers(touch), ["coarse"])
            self.assertEqual(self.pointers(browser), ["fine"])
            pids = proc_tree.browsers_under(os.getpid())
            self.assertEqual(len(pids), 2)
            for pid in pids:
                self.assertIn(
                    "--disable-threaded-animation", proc_tree.process_args(pid)
                )
        self.assertEqual(proc_tree.browsers_under(os.getpid()), [])
        for closed in (browser, touch):
            with self.assertRaisesRegex(ValueError, "runner.py launched"):
                runner.new_context(closed, has_touch=True)

    def test_860_an_untouched_context_asked_of_the_touch_browser_is_a_desktops(self):
        with runner.chromium() as browser:
            touch = runner.new_context(browser, has_touch=True).browser
            self.assertIs(runner.new_context(touch).browser, browser)

    def test_860_a_touch_context_in_a_browser_runner_never_launched_is_refused(self):
        with self.assertRaisesRegex(ValueError, "runner.py launched"):
            runner.new_context(types.SimpleNamespace, has_touch=True)


class DatedPages(unittest.TestCase):
    DAY = datetime.date(2027, 1, 20)
    LOAD_JS = """() => {
      performance.mark('here');
      return {
        status: performance.getEntriesByType('navigation')[0].responseStatus,
        marks: performance.getEntriesByName('here').length,
        young: [performance.timeOrigin, performance.timing.navigationStart]
          .map((at) => Date.now() - at).every((age) => age >= 0 && age < 60000),
        unset: performance.timing.unloadEventStart,
      };
    }"""
    DATES_JS = """() => {
      class Day extends Date {}
      const now = new Date(), format = new Intl.DateTimeFormat('en', { year: 'numeric' });
      return {
        years: [
          now.getFullYear(),
          new Date(Date.now()).getFullYear(),
          new now.constructor().getFullYear(),
          new Day().getFullYear(),
          Number(Date().split(' ')[3]),
          Number(format.format()),
          Number(format.formatToParts()[0].value),
          Temporal.Now.instant().toZonedDateTimeISO('UTC').year,
          Temporal.Now.zonedDateTimeISO().year,
          Temporal.Now.plainDateTimeISO('Asia/Tokyo').year,
          Temporal.Now.plainDateISO().year,
        ],
        noon: Temporal.Now.plainTimeISO().hour,
        given: [new Date(2020, 1, 2).getFullYear(), Number(format.format(new Date(2020, 1, 2)))],
        kinds: [now instanceof Date, new Day() instanceof Day, Date.UTC(1970, 0, 2)],
      };
    }"""
    COOKIES_JS = """() => {
      const ends = (days) => new Date(Date.now() + days * 86400000).toUTCString();
      document.cookie = `kept=1; expires=${ends(7)}; path=/`;
      document.cookie = 'plain=1; path=/';
      document.cookie = `gone=1; expires=${ends(-1)}; path=/`;
      return document.cookie;
    }"""
    CLOCK_AGE_MS = 200  # guess, #928
    WORKER_JS = """() => new Promise((told) => {
      const code = new Blob(['postMessage(new Date().getFullYear())']);
      new Worker(URL.createObjectURL(code)).onmessage = (e) => told(e.data);
    })"""
    FRAME_JS = """() => new Promise((done) =>
      requestAnimationFrame((at) => done(at - document.timeline.currentTime)))"""

    def test_a_dated_page_is_on_its_date_and_keeps_the_record_of_its_own_load_928(self):
        with (
            localhost.served() as url,
            runner.chromium(date=self.DAY) as browser,
            contextlib.closing(runner.new_context(browser)) as context,
        ):
            page = context.new_page()
            page.goto(url + "/none")
            self.assertEqual(
                page.evaluate(self.LOAD_JS),
                {"status": 404, "marks": 1, "young": True, "unset": 0},
            )
            self.assertEqual(runner.day_shown(browser), self.DAY)

    def test_every_way_a_page_reads_now_is_dated_and_a_given_date_is_kept_928(self):
        with (
            runner.chromium(date=self.DAY) as browser,
            contextlib.closing(runner.new_context(browser)) as context,
        ):
            read = context.new_page().evaluate(self.DATES_JS)
        self.assertEqual(
            read,
            {
                "years": [2027] * 11,
                "noon": 12,
                "given": [2020, 2020],
                "kinds": [True, True, 86400000],
            },
        )

    def test_a_dated_page_s_cookies_end_by_its_own_date_928(self):
        for year in (2020, 2040):
            with (
                self.subTest(year),
                localhost.served() as url,
                runner.chromium(date=datetime.date(year, 6, 1)) as browser,
                contextlib.closing(runner.new_context(browser)) as context,
            ):
                page = context.new_page()
                page.goto(url + "/none")
                self.assertEqual(page.evaluate(self.COOKIES_JS), "kept=1; plain=1")

    def test_a_dated_page_s_web_worker_keeps_the_machine_s_date_928(self):
        with (
            localhost.served() as url,
            runner.chromium(date=datetime.date(2040, 6, 1)) as browser,
            contextlib.closing(runner.new_context(browser)) as context,
        ):
            page = context.new_page()
            page.goto(url + "/none")
            year = page.evaluate(self.WORKER_JS)
        self.assertEqual(year, datetime.datetime.now().astimezone().year)

    def test_a_dated_page_s_frames_keep_time_with_its_animations_928(self):
        with (
            runner.chromium(date=self.DAY) as browser,
            contextlib.closing(runner.new_context(browser)) as context,
        ):
            context.new_page().wait_for_timeout(self.CLOCK_AGE_MS)
            apart = context.new_page().evaluate(self.FRAME_JS)
        self.assertAlmostEqual(apart, 0, places=3)

    def test_the_browsers_a_dated_one_adds_for_touch_or_a_sweep_share_its_date_928(
        self,
    ):
        roomy.browsers(self)

        def days(browser, share, step):
            with contextlib.closing(
                runner.new_context(browser, has_touch=True)
            ) as context:
                seen = context.new_page().evaluate(runner.TODAY_JS)
            return [(runner.day_shown(browser), datetime.date(*seen)) for _ in share]

        with runner.chromium(date=self.DAY) as browser:
            got = runner.spread(browser, [0, 1], days, jobs=2)
        self.assertEqual(got, [(self.DAY, self.DAY)] * 2)

    def test_a_dated_page_s_linked_sheet_is_read_until_it_is_edited_928(self):
        with tempfile.TemporaryDirectory() as folder:
            page, sheet = pathlib.Path(folder, "p.html"), pathlib.Path(folder, "p.css")
            page.write_text('<!doctype html><meta charset="utf-8">', encoding="utf8")
            href = sheet.as_uri()
            for year in (2020, 2040):
                sheet.write_text("p { color: red }", encoding="utf8")
                with (
                    self.subTest(year),
                    runner.chromium(date=datetime.date(year, 6, 1)) as browser,
                    contextlib.closing(runner.new_context(browser)) as context,
                ):
                    opened = context.new_page()
                    opened.goto(page.as_uri())
                    held = sheets.as_loaded(opened, [href])
                    self.assertEqual(held, {href: "p { color: red }"})
                    sheet.write_text("p { color: blue }", encoding="utf8")
                    self.assertEqual(sheets.as_loaded(opened, [href]), {href: None})

    def test_an_undated_page_is_on_today_928(self):
        with runner.chromium() as browser:
            before = datetime.datetime.now().astimezone().date()
            shown = runner.day_shown(browser)
            after = datetime.datetime.now().astimezone().date()
            self.assertIn(shown, (before, after))


class UnhintedText(unittest.TestCase):
    FONT = pathlib.Path(HERE, "fixtures", "text", "quicksand.ttf")
    ADVANCE = """async (font) => {
      const face = new FontFace('web', `url(data:font/ttf;base64,${font})`);
      document.fonts.add(await face.load());
      const run = document.createElement('span');
      run.style.font = '16px web';
      run.textContent = 'n';
      document.body.append(run);
      return run.getBoundingClientRect().width;
    }"""

    def fraction(self, page):
        font = base64.b64encode(self.FONT.read_bytes()).decode()
        return page.evaluate(self.ADVANCE, font) % 1

    def test_861_a_glyph_advance_keeps_its_fraction_of_a_pixel(self):
        with runner.chromium() as browser:
            for touch in (False, True):
                with self.subTest(touch=touch):
                    context = runner.new_context(browser, has_touch=touch)
                    self.assertNotEqual(self.fraction(context.new_page()), 0)


class OwningBrowser(unittest.TestCase):
    def test_each_kind_of_waiting_object_names_the_browser_it_hangs_from_739(self):
        from playwright.sync_api import sync_playwright

        folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, folder, ignore_errors=True)
        with sync_playwright() as play:
            browser = play.chromium.launch()
            other = browser.browser_type.launch_persistent_context(folder)
            try:
                kind = type(browser._impl_obj)
                for owner in (browser, other):
                    page = owner.new_page()
                    waiting = page.expect_event("console")
                    for obj in (
                        page,
                        page.context,
                        page.locator("body"),
                        page.main_frame,
                        page.mouse,
                        page.keyboard,
                        page.touchscreen,
                        page.context.clock,
                        page.context.new_cdp_session(page),
                        waiting,
                    ):
                        with self.subTest(owner=owner, obj=type(obj).__name__):
                            self.assertIs(
                                call_owner.owning_browser(obj, kind),
                                page.context.browser._impl_obj,
                            )
                    with waiting:
                        page.evaluate("console.log(1)")
                self.assertIsNot(other.browser, browser)
                self.assertIsNone(call_owner.owning_browser(play.chromium, kind))
            finally:
                other.close()
                browser.close()


END_HUNG = """
import sys, threading
sys.path.insert(0, sys.argv[1])
import siblings
runner = siblings.load(sys.argv[1], "runner.py")
unwound = threading.Event()
if sys.argv[3] == "unwound":
    unwound.set()
print("printed before")
runner.end_hung("Page.evaluate at x.py:1 waited", int(sys.argv[2]) or None, unwound, 0)
"""


class EndHung(unittest.TestCase):
    def ends(self, driver, unwound=""):
        return subprocess.run(
            [sys.executable, "-c", END_HUNG, SCRIPTS, str(driver), unwound],
            capture_output=True,
            text=True,
            timeout=CASE_LIMIT_S,
        )

    def assert_exits_7(self, got):
        self.assertEqual(got.returncode, 7, got.stderr)
        self.assertEqual(got.stdout, "printed before\n")
        self.assertEqual(got.stderr, "Page.evaluate at x.py:1 waited\n")

    def test_a_call_still_waiting_once_the_driver_is_killed_exits_7_naming_it_729(
        self,
    ):
        driver = subprocess.Popen(["sleep", str(CASE_LIMIT_S)])
        self.addCleanup(driver.wait)
        self.addCleanup(driver.kill)
        self.assert_exits_7(self.ends(driver.pid))
        self.assertEqual(driver.wait(CASE_LIMIT_S), -signal.SIGKILL)

    def test_a_call_still_waiting_with_no_driver_found_exits_7_naming_it_729(self):
        self.assert_exits_7(self.ends(0))

    def test_a_call_that_unwound_is_left_to_its_own_exit_729(self):
        got = self.ends(0, "unwound")
        self.assertEqual((got.returncode, got.stderr), (0, ""))


class RendererDeath(unittest.TestCase):
    def death(self, method, page_open):
        import greenlet

        package = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, package)
        path = os.path.join(package, "api.py")
        with open(path, "w") as f:
            f.write(
                f"class BrowserContext:\n    def {method}(self):\n"
                "        raise RuntimeError('Target page, context or browser has been closed')\n"
            )
        # #606
        spec = importlib.util.spec_from_file_location("api", path)
        api = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(api)
        browser = subprocess.Popen(
            [sys.executable, "-c", f"import time; time.sleep({CASE_LIMIT_S})"]
        )
        self.addCleanup(browser.wait)
        self.addCleanup(browser.kill)
        try:
            getattr(api.BrowserContext(), method)()
        except RuntimeError as exc:
            raised = exc
        pages = [types.SimpleNamespace(pages=[object()])] if page_open else []
        watch = runner.CallWatch(
            browser.pid,
            types.SimpleNamespace(contexts=pages),
            greenlet.getcurrent(),
            package + os.sep,
            started_pids={},
        )
        try:
            return watch.renderer_death(raised)
        finally:
            watch.stop()

    def test_new_page_raising_with_no_page_open_is_a_renderer_death_472(self):
        self.assertRegex(
            self.death("new_page", page_open=False) or "",
            r"^BrowserContext\.new_page at runner\.test\.py:\d+ raised "
            "'Target page, context or browser has been closed' with the browser running no renderer",
        )

    def test_another_call_raising_with_no_page_open_is_not(self):
        self.assertIsNone(self.death("new_cdp_session", page_open=False))

    def test_another_call_raising_with_a_page_open_is_a_renderer_death_naming_the_call(
        self,
    ):
        self.assertRegex(
            self.death("new_cdp_session", page_open=True) or "",
            r"^BrowserContext\.new_cdp_session at runner\.test\.py:\d+ raised ",
        )


if __name__ == "__main__":
    child.main(workers=child.CHROMIUM_WORKERS)
