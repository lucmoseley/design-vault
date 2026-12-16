# #768
import itertools
import os
import sys
import unittest
import urllib.parse

sys.path.insert(0, os.path.dirname(__file__))
import page_clock

JITTER_MS = 5  # measured 1-2 ms, #768
PAGE = """<script>
  window.fired = [];
  setInterval(() => fired.push(performance.now()), 250);
</script>"""


class Wait(unittest.TestCase):
    def test_fires_each_timer_on_time(self):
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
                clock.wait(page, 2000)
                times = page.evaluate("(n) => fired.slice(n)", fired)
            finally:
                browser.close()
        self.assertGreaterEqual(len(times), 8)
        for a, b in itertools.pairwise(times):
            self.assertAlmostEqual(b - a, 250, delta=JITTER_MS, msg=times)


if __name__ == "__main__":
    unittest.main()
