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
    # #768
    NEXT_TIMER_JS = r"""() => {
  const c = window.__pwClock.controller;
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
        while left > 0:
            due = min(
                frame.evaluate(self.NEXT_TIMER_JS)
                for each in page.context.pages
                for frame in each.frames
            )
            step = left if due >= left else max(1, math.ceil(due))
            page.clock.fast_forward(step)
            left -= step
        for each in page.context.pages:
            each.evaluate(self.STEP_JS, ms)

    def origin(self, page):
        return page.evaluate(f"() => {self.origin_js}")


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
