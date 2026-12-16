# #768
import itertools
import os
import sys
import time
import unittest
import urllib.parse
from unittest import mock

sys.path.insert(0, os.path.dirname(__file__))
import child
import page_clock

LATENCY_S = 0.08  # guess, #768
PAGE = """<script>
  window.fired = [];
  setInterval(() => fired.push(performance.now()), 250);
</script>"""


def late(call):
    def slowed(*args, **kwargs):
        time.sleep(LATENCY_S)
        return call(*args, **kwargs)

    return slowed


class Wait(unittest.TestCase):
    def test_fires_each_timer_on_time_however_slow_each_clock_call(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                context = browser.new_context()
                clock = page_clock.PageClock()
                clock.install(context)
                page = context.new_page()
                page.goto("data:text/html," + urllib.parse.quote(PAGE))
                fired = page.evaluate("() => fired.length")
                kind = type(page.clock)
                with (
                    mock.patch.object(kind, "fast_forward", late(kind.fast_forward)),
                    mock.patch.object(kind, "run_for", late(kind.run_for)),
                    mock.patch.object(kind, "pause_at", late(kind.pause_at)),
                ):
                    clock.wait(page, 2000)
                times = page.evaluate("(n) => fired.slice(n)", fired)
            finally:
                browser.close()
        self.assertEqual(len(times), 8, times)
        self.assertEqual({b - a for a, b in itertools.pairwise(times)}, {250}, times)


if __name__ == "__main__":
    child.main()
