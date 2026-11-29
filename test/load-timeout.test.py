import contextlib
import tempfile
import http.server
import os
import sys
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

# guess: far under Playwright's 30 s default, long enough to open a context, #692
TIMEOUT_MS = 1500
# guess: well past TIMEOUT_MS, so a load the timeout misses ends in no timeout, #692
HOLD_S = 8
# guess: a check-state run on the one-element page, with room to spare, #692
RUN_S = 120
PAGE = b'<!doctype html><title>t</title><img src="/hang">'

STACK = contextlib.ExitStack()
BROWSER = None
URL = None
# #692
FIRST = threading.Event()


class Hanging(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/hang":
            if not FIRST.is_set():
                FIRST.set()
                time.sleep(HOLD_S)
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

    def test_probe(self):
        self.assert_bounded(
            lambda: probe.sweep(BROWSER, URL, [], widths=[320], timeout=TIMEOUT_MS)
        )

    def test_access_pointer(self):
        at = types.SimpleNamespace(url=URL, timeout=TIMEOUT_MS, pointer_floor={})
        self.assert_bounded(lambda: pointing.run(BROWSER, at))

    def test_check_dom(self):
        block = types.SimpleNamespace(load=dom.PAGE, when=None, rules=[])
        self.assert_bounded(
            lambda: dom.run(
                BROWSER, URL, [block], parts={}, unset=set(), timeout=TIMEOUT_MS
            )
        )

    def test_check_style_across(self):
        block = types.SimpleNamespace(rules=[])
        self.assert_bounded(
            lambda: style._across(BROWSER, URL, block, parts={}, timeout=TIMEOUT_MS)
        )

    def checker(self):
        return state.Run(
            BROWSER, URL, parts={}, absent=[], handover=[], timeout=TIMEOUT_MS
        )

    def test_check_state_page(self):
        def call():
            with self.checker().page():
                pass

        self.assert_bounded(call)

    def test_check_state_visited(self):
        line = types.SimpleNamespace(value={"ratio": 3})
        self.assert_bounded(lambda: state.check_visited(self.checker(), line, None))

    def test_check_state_first_load(self):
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
        self.assertEqual(
            (r.returncode, f"Timeout {TIMEOUT_MS}ms" in r.stderr), (4, True)
        )


if __name__ == "__main__":
    child.main(verbosity=2)
