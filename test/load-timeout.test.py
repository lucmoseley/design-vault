import contextlib
import http.server
import os
import sys
import tempfile
import threading
import time
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import child  # noqa: E402

SCRIPTS = os.path.join(HERE, "..", "plugin", "skills", "design-round", "scripts")
sys.path.insert(0, SCRIPTS)
import siblings  # noqa: E402

runner = siblings.load(SCRIPTS, "runner.py")
probe = siblings.load(SCRIPTS, "probe.py")
pointing = siblings.load(SCRIPTS, "access-pointer.py")
dom = siblings.load(SCRIPTS, "check-dom.py")
style = siblings.load(SCRIPTS, "check-style.py")
state = siblings.load(SCRIPTS, "check-state.py")
cross = siblings.load(SCRIPTS, "check-cross.py")

TIMEOUT_MS = 1500  # guess, #692
HOLD_S = 8  # guess, #692
RUN_S = 120  # guess, #692
PAGE = b'<!doctype html><title>t</title><img src="/hang">'

STACK = contextlib.ExitStack()
BROWSER = None
URL = None
FIRST = threading.Event()


class Hanging(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/hang":
            if not FIRST.is_set():
                FIRST.set()
                time.sleep(HOLD_S)  # #692
            self.send_response(404)
            self.end_headers()
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        self.wfile.write(PAGE)

    def log_message(self, *args):
        pass


def setUpModule():
    global BROWSER, URL
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Hanging)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    STACK.callback(server.server_close)
    STACK.callback(server.shutdown)
    URL = f"http://127.0.0.1:{server.server_address[1]}/"
    BROWSER = STACK.enter_context(runner.chromium())


def tearDownModule():
    STACK.close()


class TimeoutBoundsTheLoad(unittest.TestCase):
    def setUp(self):
        FIRST.clear()

    def assert_bounded(self, call):
        with self.assertRaisesRegex(Exception, f"Timeout {TIMEOUT_MS}ms"):
            call()

    def checker(self):
        return state.Run(
            BROWSER, URL, parts={}, absent=[], handover=[], timeout=TIMEOUT_MS
        )

    def test_692_probe_times_out_a_stalled_first_load_at_its_timeout(self):
        self.assert_bounded(
            lambda: probe.sweep(BROWSER, URL, [], widths=[320], timeout=TIMEOUT_MS)
        )

    def test_692_the_pointer_mode_times_out_a_stalled_first_load_at_its_timeout(self):
        at = types.SimpleNamespace(url=URL, timeout=TIMEOUT_MS, pointer_floor={})
        self.assert_bounded(lambda: pointing.run(BROWSER, at))

    def test_692_check_dom_times_out_a_stalled_first_load_at_its_timeout(self):
        block = types.SimpleNamespace(load=dom.PAGE, when=None, rules=[])
        self.assert_bounded(
            lambda: dom.run(
                BROWSER, URL, [block], parts={}, unset=set(), timeout=TIMEOUT_MS
            )
        )

    def test_692_an_across_block_times_out_a_stalled_first_load_at_its_timeout(self):
        blocks = style.parse("across pages\nA | css:p | text | present")
        self.assert_bounded(
            lambda: style.run(
                BROWSER,
                URL,
                blocks,
                widths=[320],
                heights=(),
                parts={},
                brief={},
                timeout=TIMEOUT_MS,
            )
        )

    def test_692_the_crawl_times_out_a_stalled_first_load_at_its_timeout(self):
        self.assert_bounded(lambda: cross.crawl(BROWSER, URL, timeout=TIMEOUT_MS))

    def test_692_a_flow_walk_times_out_a_stalled_first_load_at_its_timeout(self):
        self.assert_bounded(lambda: cross.walk(BROWSER, URL, timeout=TIMEOUT_MS))

    def test_692_the_phone_read_times_out_a_stalled_load_at_its_timeout(self):
        self.assert_bounded(
            lambda: cross.phone_urls(BROWSER, [URL], {}, timeout=TIMEOUT_MS)
        )

    def test_692_a_state_page_times_out_a_stalled_first_load_at_its_timeout(self):
        def call():
            with self.checker().page():
                pass

        self.assert_bounded(call)

    def test_692_the_visited_check_times_out_a_stalled_load_at_its_timeout(self):
        line = types.SimpleNamespace(value={"ratio": 3})
        self.assert_bounded(lambda: state.check_visited(self.checker(), line, None))

    def test_692_a_timed_state_times_out_a_stalled_load_at_its_timeout(self):
        self.assert_bounded(lambda: state._timed(self.checker(), 1000))

    def test_692_check_state_exits_4_naming_its_timeout_on_a_stalled_first_load(
        self,
    ):
        script = os.path.join(SCRIPTS, "check-state.py")
        with tempfile.TemporaryDirectory() as out:
            r = child.run(
                [
                    sys.executable,
                    script,
                    URL,
                    "--out",
                    out,
                    "--timeout",
                    str(TIMEOUT_MS),
                ],
                timeout=RUN_S,
            )
        self.assertEqual(r.returncode, 4)
        self.assertRegex(
            r.stderr,
            rf"timed out after {TIMEOUT_MS}ms on {URL}: .*Timeout {TIMEOUT_MS}ms",
        )


if __name__ == "__main__":
    child.main(verbosity=2)
