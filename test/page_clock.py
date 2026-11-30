import math


# Playwright's clock: https://playwright.dev/python/docs/clock
class PageClock:
    origin_js = "window.__clockOrigin"
    page_scripts = (f"{origin_js} = performance.now();",)
    STEP_JS = r"""(ms) => {
  for (const a of document.getAnimations())
    if (a.playState === 'running' && a.timeline === document.timeline) a.currentTime += ms * a.playbackRate;
}"""

    def install(self, context):
        context.clock.install()
        context.access_clock = self

    def now(self, page):
        return page.evaluate("() => performance.now()")

    def wait(self, page, ms):
        ms = math.ceil(max(0, ms))
        page.clock.run_for(ms)
        for each in page.context.pages:
            each.evaluate(self.STEP_JS, ms)

    def origin(self, page):
        return page.evaluate(f"() => {self.origin_js}")
