"""Run by hand, never by the gate:
    python3 test/load/renderer-kill.py [runs=54] [busy=16]

Opens a page through runner.py and drives it, killing every renderer 0 to 300 ms after the first one starts, by
SIGKILL and SIGTERM in turn, through check-overlay-shot.py's loop(). A run may end "7" or "survived", the page moving
to a new renderer; any other exit, "waited", the runner's watch ending the call, or "hung", is printed and fails.
"""

import contextlib
import importlib.util
import itertools
import os
import signal
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))


# #606
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


RUNNER = os.path.join(
    HERE, "..", "..", "plugin", "skills", "design-round", "scripts", "runner.py"
)
SCRIPTS = os.path.dirname(RUNNER)  # #562
sys.path.insert(0, SCRIPTS)
import proc_tree  # noqa: E402
import siblings  # noqa: E402

runner = siblings.load(SCRIPTS, "runner.py")

DELAYS_MS = (0, 2, 5, 10, 20, 40, 80, 150, 300)  # guess, #984
SIGNALS = (signal.SIGKILL, signal.SIGTERM)
RUNS, ROUNDS = 54, 4  # guess, #984
POLL_S = 0.001  # guess, #472
HUNG_S = 2 * runner.UNANSWERED_S  # guess, #984
WAITED = tuple(f"waited {s} s" for s in (runner.UNANSWERED_S, runner.UNOPENED_S))
DRAWN_JS = "document.fonts.ready.then(() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(() => done(1)))))"


def renderers():
    return [
        pid
        for pid in proc_tree.descendants(os.getpid())
        if "--type=renderer" in proc_tree.process_args(pid)
    ]


def one(delay_ms, sig):
    def kill():
        while not renderers():
            time.sleep(POLL_S)
        time.sleep(delay_ms / 1000)
        for pid in renderers():
            with contextlib.suppress(ProcessLookupError):
                os.kill(pid, sig)

    def work():
        with runner.chromium() as browser:
            threading.Thread(target=kill, daemon=True).start()
            page = runner.new_context(browser).new_page()
            page.goto("data:text/html,<h1>hi")
            for n in range(ROUNDS):
                page.evaluate(DRAWN_JS)
                page.set_viewport_size({"width": 500 + n, "height": 900})
                page.screenshot()

    return runner.run_browser(work, runner.LOAD_TIMEOUT_MS)[1] or 0


def main(runs=RUNS, busy=None):
    shot = load("check_overlay_shot", os.path.join(HERE, "check-overlay-shot.py"))
    cases = itertools.cycle(itertools.product(DELAYS_MS, SIGNALS))

    def run():
        delay_ms, sig = next(cases)
        argv = [sys.executable, __file__, "--one", str(delay_ms), str(int(sig))]
        env = {**os.environ, "DESIGN_VAULT_NO_BROWSER_WAIT": "1"}
        try:
            done = subprocess.run(
                argv, capture_output=True, text=True, timeout=HUNG_S, env=env
            )
        except subprocess.TimeoutExpired:
            print(f"{sig.name} at {delay_ms} ms")
            return "hung"
        print(f"{sig.name} at {delay_ms} ms: {done.stderr}")
        if any(waited in done.stderr for waited in WAITED):
            return "waited"
        return "survived" if done.returncode == 0 else str(done.returncode)

    return shot.loop(run, {"7", "survived"}, runs, shot.BUSY if busy is None else busy)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--one"]:
        sys.exit(one(int(sys.argv[2]), int(sys.argv[3])))
    sys.exit(main(*(int(a) for a in sys.argv[1:3])))
