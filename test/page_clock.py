import math
import os
import sys


# Playwright's clock: https://playwright.dev/python/docs/clock
class PageClock:
    origin_js = "window.__clockOrigin"
    page_scripts = (f"{origin_js} = performance.now();",)
    STEP_JS = r"""(ms) => {
  for (const a of document.getAnimations())
    if (a.playState === 'running' && a.timeline === document.timeline) a.currentTime += ms * a.playbackRate;
}"""
    PAUSE_TRIES = 2  # measured, #768
    # #768
    UNTIL_NEXT_JS = r"""() => {
  const c = globalThis.__pwClock && globalThis.__pwClock.controller;
  if (!c || !(c._timers instanceof Map) || typeof c._now?.ticks !== 'number')
    throw new Error("PageClock steps by Playwright's in-page clock, globalThis.__pwClock.controller._timers, which this Playwright lacks");
  let next = Infinity;
  for (const t of c._timers.values()) if (t.type !== 'AnimationFrame') next = Math.min(next, t.callAt);
  return next - c._now.ticks;
}"""

    def install(self, context):
        context.clock.install()
        context.access_clock = self

    def now(self, page):
        return page.evaluate("() => performance.now()")

    def wait(self, page, ms):
        ms = left = math.ceil(max(0, ms))
        try:
            self._pause(page)
            while left > 0:
                until_next = min(
                    frame.evaluate(self.UNTIL_NEXT_JS) for frame in live_frames(page)
                )
                step = math.ceil(max(1, min(left, until_next)))
                page.clock.fast_forward(step)
                left -= step
        finally:
            page.clock.resume()
        for each in page.context.pages:
            each.evaluate(self.STEP_JS, ms)

    def _pause(self, page):
        from playwright.sync_api import Error as PlaywrightError

        for _ in range(self.PAUSE_TRIES):
            at = max(frame.evaluate("() => Date.now()") for frame in live_frames(page))
            try:
                page.clock.pause_at((math.ceil(at) + 1) / 1000)
                return
            except PlaywrightError as exc:
                if "Cannot fast-forward to the past" not in exc.message:
                    raise
        raise RuntimeError(
            f"PageClock could not pause the page clock in {self.PAUSE_TRIES} tries"
        )

    def origin(self, page):
        return page.evaluate(f"() => {self.origin_js}")


class HeldClockBrowser:  # #843
    def __init__(self, browser):
        self.browser = browser

    def new_context(self, **options):
        context = self.browser.new_context(**options)
        context.clock.install(time=0)
        context.clock.pause_at(0)
        new_page = context.new_page

        def held_page():
            page = new_page()
            page.wait_for_timeout = page.clock.run_for
            return page

        context.new_page = held_page
        return context


def live_frames(page):
    return [
        frame
        for each in page.context.pages
        for frame in each.frames
        if not frame.is_detached()
    ]


# #732
_CLOCKED_SOURCE = (
    "import runpy, sys; sys.path[:0] = sys.argv[1:3]; import siblings, page_clock; "
    "prelude = siblings.load(sys.argv[1], 'access-page.py'); prelude.CLOCK = page_clock.PageClock(); "
    "sys.argv = sys.argv[3:]; runpy.run_path(sys.argv[0], run_name='__main__')"
)


def clocked_command(script, *args):
    here = os.path.dirname(os.path.abspath(__file__))
    return [
        sys.executable,
        "-c",
        _CLOCKED_SOURCE,
        os.path.dirname(script),
        here,
        script,
        *args,
    ]
