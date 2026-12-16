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
    APPROACH_MS = 50  # guess, #768
    # #768
    TIMERS_JS = r"""() => {
  const c = globalThis.__pwClock && globalThis.__pwClock.controller;
  if (!c || !(c._timers instanceof Map) || typeof c._now?.ticks !== 'number')
    throw new Error("PageClock steps by Playwright's in-page clock, globalThis.__pwClock.controller._timers, which this Playwright lacks");
  let next = Infinity;
  for (const t of c._timers.values()) if (t.type !== 'AnimationFrame') next = Math.min(next, t.callAt);
  return { now: c._now.ticks, untilNext: next - c._now.ticks };
}"""

    def install(self, context):
        context.clock.install()
        context.access_clock = self

    def now(self, page):
        return page.evaluate("() => performance.now()")

    def wait(self, page, ms):
        ms = math.ceil(max(0, ms))
        target = page.main_frame.evaluate(self.TIMERS_JS)["now"] + ms
        while True:
            read = {
                frame: frame.evaluate(self.TIMERS_JS)
                for each in page.context.pages
                for frame in each.frames
            }
            left = target - read[page.main_frame]["now"]
            if left <= 0:
                break
            until_next = min(r["untilNext"] for r in read.values())
            ahead = min(left, until_next) - self.APPROACH_MS
            if ahead >= 1:
                page.clock.fast_forward(math.floor(ahead))
            else:
                page.clock.run_for(math.ceil(min(left, self.APPROACH_MS)))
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
