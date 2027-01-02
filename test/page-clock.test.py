# #768
import contextlib
import itertools
import os
import pathlib
import sys
import time
import unittest
import urllib.parse
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
import child
import page_clock

LATENCY_S = 0.08  # guess, #768
INTERVAL = """<script>
  window.fired = [];
  setInterval(() => fired.push(performance.now()), 250);
</script>"""
FRAMES = """<iframe srcdoc="<p>gone"></iframe>
<script>
  window.fired = [];
  setTimeout(() => {
    document.querySelector('iframe').remove();
    const added = document.createElement('iframe');
    added.srcdoc = '<script>setInterval(() => parent.fired.push(performance.now()), 50)<' + '/script>';
    document.body.append(added);
  }, 100);
</script>"""


def late(call):
    def slowed(*args, **kwargs):
        time.sleep(LATENCY_S)
        return call(*args, **kwargs)

    return slowed

SCRIPTS = pathlib.Path(
    os.path.dirname(__file__), "..", "plugin", "skills", "design-round", "scripts"
)


class Wait(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from playwright.sync_api import sync_playwright

        cls.playwright = sync_playwright().start()
        cls.browser = cls.playwright.chromium.launch()

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.playwright.stop()

    def fired(self, html, ms, *patches):
        context = self.browser.new_context()
        try:
            clock = page_clock.PageClock()
            clock.install(context)
            page = context.new_page()
            page.goto("data:text/html," + urllib.parse.quote(html))
            start = page.evaluate("() => performance.now()")
            clock_type = type(page.clock)
            with contextlib.ExitStack() as stack:
                for name in patches:
                    stack.enter_context(
                        mock.patch.object(
                            clock_type, name, late(getattr(clock_type, name))
                        )
                    )
                clock.wait(page, ms)
            return [
                at for at in page.evaluate("() => fired") if start < at <= start + ms
            ]
        finally:
            context.close()

    def test_fires_each_timer_on_time_however_slow_each_clock_call(self):
        times = self.fired(INTERVAL, 2000, "fast_forward", "pause_at")
        self.assertEqual(len(times), 8, times)
        self.assertEqual({b - a for a, b in itertools.pairwise(times)}, {250}, times)

    def test_steps_the_frames_a_wait_adds_and_drops(self):
        times = self.fired(FRAMES, 1000)
        self.assertGreaterEqual(len(times), 17, times)
        self.assertEqual({b - a for a, b in itertools.pairwise(times)}, {50}, times)


class OneWayToSetAClock(unittest.TestCase):
    def test_1130_only_the_shared_function_installs_a_design_round_clock(self):
        setters = [
            f"{script.name}:{number}"
            for script in sorted(SCRIPTS.rglob("*"))
            if script.suffix in (".py", ".js", ".mjs", ".mts", ".ts")
            and "node_modules" not in script.parts
            for number, line in enumerate(script.read_text().splitlines(), 1)
            if "clock.install" in line
        ]
        self.assertEqual(
            [s.split(":")[0] for s in setters], ["stepped.py"], setters
        )


if __name__ == "__main__":
    child.main()
