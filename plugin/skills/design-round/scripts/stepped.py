import asyncio
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

runner = siblings.load(HERE, "runner.py")
pace = siblings.load(HERE, "flow-pace.py")

ARGS = (
    "--enable-begin-frame-control",
    "--run-all-compositor-stages-before-draw",
    "--disable-threaded-animation",
    "--disable-threaded-scrolling",
    "--disable-checker-imaging",
    "--disable-new-content-rendering-timeout",
)
FRAME_MS = 1000 / pace.FPS
SKEW_US = 500  # measured: at 0, jittered times at step edges moved flips, #1096
TICK_US = 100  # measured: off this step, animation times differ by run, #1120
FETCH_WAIT_S = 5  # guess, #1095 ruling:R1095-1
PROBE_S = runner.UNANSWERED_S - 2 * FETCH_WAIT_S - 2  # guess, #1095 ruling:R1095-1
LOOPS_BLIND = (
    "a script that loops without reading performance.now(), Date.now() or "
    "new Date() never ends"
)
STUCK = f"a frame never ended: {LOOPS_BLIND}"
# measured: at 1000, a page reading 1300 times a frame lost its slide's fault, #1127 ruling:R1127-1
MOVE_ON_JS = r"""(() => {
  const MOST = 100000, STEP = 1;
  const perf = performance.now.bind(performance);
  let at = -1, reads = 0, ahead = 0, last = 0, stamp = 0;
  const now = () => {
    const t = perf();
    if (t !== at) { at = t; reads = 0; ahead = Math.max(0, last - t); }
    if (++reads > MOST) ahead += STEP;
    last = Math.max(last, t + ahead);
    return last;
  };
  performance.now = now;
  const D = Date, realNow = D.now.bind(D), Native = D.prototype.constructor;
  const date = () => {
    now();
    stamp = Math.max(stamp, realNow() + Math.floor(ahead));
    return stamp;
  };
  const counted = new Proxy(D, {
    construct: (_, args, target) =>
      Reflect.construct(Native, args.length ? args : [date()], target === counted ? Native : target),
    apply: () => new Native(date()).toString(),
  });
  D.now = date;
  D.prototype.constructor = counted;
  globalThis.Date = counted;
})()"""


def set_clock(context, start, *, paused=False, lead_s=0):
    """Install the context's clock `lead_s` before `start`, paused at `start`
    where asked, with MOVE_ON_JS, which does nothing unless added after it."""
    context.clock.install(time=start - lead_s)
    if paused:
        context.clock.pause_at(start)
    context.add_init_script(MOVE_ON_JS)


class Stepped:
    def __init__(self, context):
        context.add_init_script(MOVE_ON_JS)
        self.page = context.new_page()
        self.cdp = context.new_cdp_session(self.page)
        paused = self.cdp.send("Emulation.setVirtualTimePolicy", {"policy": "pause"})
        self.base_us = round(paused["virtualTimeTicksBase"] * 1000)
        self.frames = 0
        self.policy = "pauseIfNetworkFetchesPending"

    def load(self, url, timeout):
        self.page.goto(url, wait_until="commit", timeout=timeout)
        self.until(
            lambda: self.page.evaluate("() => document.readyState === 'complete'"),
            timeout,
            "the page never finished loading",
        )

    def until(self, ready, timeout, why):
        played = 0
        while not ready():
            if played >= timeout:
                raise runner.PageTimeoutError(why)
            self.frame()
            played += FRAME_MS

    def frames_in(self, ms):
        return math.ceil(ms / FRAME_MS - pace.FRAME_SLACK)

    def play(self, ms):
        for _ in range(self.frames_in(ms)):
            self.frame()

    def ticks(self, skew_us):
        since_us = round((self.frames * FRAME_MS * 1000 + skew_us) / TICK_US) * TICK_US
        return (self.base_us + since_us + 0.5) / 1000

    def frame(self):
        self.frames += 1
        self.cdp._sync(self._frame(0, {}))

    def picture(self):
        self.frames += 1
        drawn = self.cdp._sync(
            self._frame(
                SKEW_US, {"screenshot": {"format": "png", "optimizeForSpeed": True}}
            )
        )
        return drawn.get("screenshotData")

    # The order of Chromium's own test helper, headless/test/data/protocol/helpers/virtual-time-controller.js:
    # https://chromium.googlesource.com/chromium/src/+/main/headless/test/data/protocol/helpers/virtual-time-controller.js
    async def _frame(self, skew_us, asked):
        session = self.cdp._impl_obj
        spent = asyncio.get_running_loop().create_future()

        def expired(*_):
            if not spent.done():
                spent.set_result(None)

        def send(method, params):
            return session.send(method, params, timeout=None)

        def grant():
            return send(
                "Emulation.setVirtualTimePolicy",
                {"policy": self.policy, "budget": FRAME_MS},
            )

        async def drawn():
            loop = asyncio.get_running_loop()
            began = loop.time()
            await grant()
            await spent
            if self.policy == "advance":
                await asyncio.sleep(began + FRAME_MS / 1000 - loop.time())
            return await send(
                "HeadlessExperimental.beginFrame",
                {
                    "frameTimeTicks": self.ticks(skew_us),
                    "interval": FRAME_MS,
                    **asked,
                },
            )

        session.once("Emulation.virtualTimeBudgetExpired", expired)
        task = asyncio.ensure_future(drawn())
        try:
            done, _ = await asyncio.wait({task}, timeout=FETCH_WAIT_S)
            if not done:
                try:
                    await asyncio.wait_for(
                        send("Runtime.evaluate", {"expression": "1"}), PROBE_S
                    )
                except TimeoutError:
                    raise runner.HungCallError(STUCK) from None
                if not spent.done():
                    self.policy = "advance"
                    await grant()
                done, _ = await asyncio.wait({task}, timeout=FETCH_WAIT_S)
                if not done:
                    raise runner.HungCallError(STUCK)
            return task.result()
        finally:
            task.cancel()
            session.remove_listener("Emulation.virtualTimeBudgetExpired", expired)
