#!/usr/bin/env python3
"""Measures how a candidate's motion flows: whether it keeps one continuous
pace, or changes speed with what is happening, and never strings long pauses
between sudden jolts.

USAGE
  python3 check-flow.py <url or file> --out DIR [--fps N] [--pause-ms MS]
        [--jolt-ratio R] [--view-cm CM] [--quiet MS] [--wait SEL]
        [--date YYYY-MM-DD] [--timeout MS] [--viewport WxH]
  python3 check-flow.py <url or file> --out DIR --records [--parts FILE]
        [--brief loop=SELECTOR] [--table FILE]
        [--date YYYY-MM-DD] [--timeout MS] [--viewport WxH]
        [--jobs N]

It opens the page in the machine-wide Python Playwright and plays it frame by
frame on Chromium's virtual time, so its clock moves only when the check draws a
frame and a busy machine cannot change the answer, unless a request stays open
past 5 s, when frames follow real time. It lets the page play
until every animation has finished, every script timer (setTimeout) has fired
and nothing new has started for --quiet ms since its first frame, then scrolls
the page through once. Then it pauses every Web Animations API animation the
page made, seeks them all to each frame in turn, and reads the box and the
animated properties of each moving element. It prints:

- the pauses: spells over --pause-ms (250) after the first move where nothing
  on the page moves. A box is still below the lower of 1% of its top speed and
  1 minute of arc a second seen from --view-cm (60) cm;
- the jolts: a move from rest whose first or last frame runs at or over its
  jolt line, the share of the move's top speed JOLT_BAND sets, lower for a
  longer move and absent for one under 200 ms; --jolt-ratio R sets one line at
  every length. A move that turns back, still for no longer than --pause-ms,
  starts from the speed it turned at, and one still for two frames or fewer
  has not stopped;
- the jumps: a move from rest whose first frame carries its box 0.26° of
  visual angle or more seen from --view-cm, about 10 px at 60 cm, whatever its
  share. A start or stop the viewer never sees at rest, outside the viewport,
  outside a box that clips it or at zero opacity, is judged neither way, and
  is listed where it would have been a jolt or jump;
- the speed steps: a move that holds one speed for three frames, then within
  one to three frames changes 1.3-fold or more beyond the trend of the frames
  either side, at a fifth or more of its top speed, carrying on the same way;
- the length of the motion: from its first move to the last animation's end.

and writes DIR/speed.svg, a speed-over-time chart for each element, and
DIR/flow.json, every sample behind it.

IT MEASURES WEB ANIMATIONS API MOTION: `element.animate()`, CSS animations and
CSS transitions. It also measures a morph, a path whose `d` a script rewrites
frame by frame: it records the `d` written at each frame while the page plays,
measures the morph's speed only between the frames the browser drew it in, and
writes every frame's `d` to DIR/morph.svg for check-curves.js. A page that also
moves another
way gets no list of findings. It says it cannot measure, and names why: a
canvas, a video, an embedded document, SVG SMIL, shadow DOM, a scroll-driven
timeline, an animation played in reverse or seeked by hand from a script, one
CSS animation-play-state holds paused, an element other than a path's `d` that
a script rewrites frame by frame, a morph that scrolling drives, whose command
structure changes or whose frame loop never stops, or animations that start, or
are released, when the page is scrolled, or keep starting. An animated GIF is
not detected.

Time zero is the page's first frame. --quiet, --timeout and script timers count
the time the page has played. On each clock the check stops, a script that
reads performance.now(), Date.now() or new Date() over and over while it stands
still moves the page's time on (stepped.py), so a busy-wait ends. A script that
loops without reading them never returns, and the check exits 7.

--records answers the motion rule records instead: each line of
check-flow.table, or --table FILE, names a record, a check of
motion-records.py and the value from that record, and each check runs on a
load of its own at --viewport, the carousel's also at check-layout.py's phone
width. A wheel turn over the window's middle must move the page by the turn,
and a Page Down and a touch drag must move it, none cancelled
(vault.native-scroll). The page is scrolled down a step at a time, back up and
down again: an element moving at a rate neither the page's nor none for the
table's run of steps is parallax, a fault on text or a control, and a parallax
layer whose animation or transition runs again on the second way down replays,
unless it also runs with the page at rest (vault.parallax). Each stop is read
once what its scroll started has ended, or 3 s later: its animations, and each
setTimeout due within 0.5 s of the scroll that is set in the two frames after
it, outside any timer's callback, or from the callback of another such timeout.
It is rated by where the page then stands. Motion from a later timer, a
setInterval or a promise the callback awaits is not waited for. The declared
carousel is watched on the page's clock, which moves only by the check's
own steps: it must not advance at phone width, under the record's, and at
--viewport, which must be no narrower than that, each frame must hold the
record's time for its words and stay put while hovered, while focused and
after its next or previous control is clicked (vault.carousel-timing). Each
screen is filmed frame by frame on virtual time at the table's screen size
(stepped.py), and is not judged where a video plays. A
one-second window fails where the cells holding more than three flashes'
transitions, general or red, cover more than a quarter of some 10° field
(vault.flash-limit, WCAG 2.2's 2.3.1 thresholds).
Each declared bottom sheet and card is dragged slowly to find where it rests,
then flung: it must settle on the rest its projection picks, set off the way
it was thrown and not overshoot (vault.drag-release). Each link, button and
menu item is hovered and pressed, and each control that opens a list, menu or
palette (aria-expanded, aria-haspopup, a summary, a popovertarget) is opened
from the keyboard, by Enter or a combobox's Down, as is each control by the
first shortcut its aria-keyshortcuts names; the motion each starts, on the
control or on what its aria-controls or popovertarget names, else on its
parent, must end inside the record's time
(vault.motion-frequency). Every animation and transition rule
must sit inside @media (update: fast), and no script animation may run once
matchMedia says the screen updates slowly (vault.slow-update). Every style rule
that moves something must sit where only prefers-reduced-motion: no-preference
turns it on, and with reduce set no script may move anything on load or on
scroll, where a part a script rewrites counts only if 5 rewrites come each
within 250 ms of the last, in a set page time of 100 ms a scroll stop and an 11 s
dwell, or if an inline transition carries it. So a slide that starts in that time
counts, however seldom, and a straight cut to the next frame does not; a
transition of `all`, or of a moving property listed beside colours, counts only
where a rule for a state of the same element moves it or the page
moves it on load or scroll (vault.motion-base). In the flash check's films no
part, however small, may flicker faster than its rate past its luminance or
red limits (vault.flicker-contrast). Each repeating CSS or script animation
must end inside the record's time and not come to rest hidden; one --brief
loop=SELECTOR names may go on, but not off screen nor once document.hidden is
true. A loop drawn frame by frame, or inside the declared carousel, is not read
(vault.loop-end). Each part that
animates in on load or scroll must reach the same opacity and place with
script off, again with every animation and transition removed, and again under
reduced motion; a part that is on the page only once script has run, or not
under reduced motion, or there gives way to a twin showing its text, is not
judged there, nor is a property that comes to rest off its zero, such as a
margin of 16px (vault.entrance-visible).
A record whose part the declaration does not give is not judged, and a part it
gives null is one the page does not have. It prints each fault with its fix,
writes DIR/motion.json and exits 0 with no fault, 1 with one.

EXITS 0 measured, no pause, jolt, jump or step / 1 measured, one or more (each
printed) / 2 the arguments are wrong / 3 Playwright or its browser is missing,
or, for --records, numpy or Pillow / 4 the page did not render in time / 5 the
browser refused the page / 6 the page cannot be measured / 7 a call hung that
would never return, or its renderer died. Exits 0, 1 and 6 are results and
print on stdout; the rest print on stderr.
An exception it does not handle exits 2, its traceback on stderr.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import crash_exit  # noqa: E402

crash_exit.guard(__name__)

import argparse  # noqa: E402
import concurrent.futures  # noqa: E402
import collections  # noqa: E402
import functools  # noqa: E402
import importlib  # noqa: E402
import itertools  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import re  # noqa: E402
import time  # noqa: E402
import siblings  # noqa: E402
from fail_open import fail_open  # noqa: E402

page_reading = siblings.load(HERE, "page-reading.py")

QUIET_MS = 2000  # guess, #141
POLL_MS = 100  # guess, #182


STATUS_JS = (
    r"""
() => {
  """
    + page_reading.LOOP_JS
    + r"""
  const f = window.__flow;
  f.scan();
  let running = 0;
  for (const a of f.seen.keys()) {
    const t = a.effect && a.effect.getComputedTiming();
    if (a.playState === 'running' && a.timeline === document.timeline && t && t.endTime !== Infinity) running++;
  }
  const now = performance.now();
  const timers = [...f.pending.values()].map((t) => Math.max(0, t.due - now));
  const morphLogs = [...f.morphs.values()];
  const morphed = morphLogs.some(loop);
  // #469
  const rewriteLogs = [...f.rewrites.values()];
  const looped = rewriteLogs.some(loop);
  const rewriting = rewriteLogs.some((log) => {
    const [last, prev] = log.slice(-2).reverse();
    return last.frame === f.frame && (!prev || prev.frame === last.frame - 1);
  });
  return { now, firstFrame: f.firstFrame, lastNew: f.lastNew, running, timer: timers.length ? Math.max(...timers) : null,
    framing: morphed && f.lastPageFrame >= f.frame, looped, rewriting };
}
"""
)


UNSEEKABLE_JS = (
    r"""
({ before, shown }) => {
  """
    + page_reading.LABEL_JS
    + page_reading.NAMING_JS
    + page_reading.LOOP_JS
    + page_reading.DRAWN_JS
    + page_reading.CSS_PAUSED_JS
    + r"""
  const f = window.__flow;
  f.scan();
  f.stopped = true;
  const reasons = drawn(f, { shown, morphs: false });
  const scrolled = [...f.seen.keys()].filter((a) => a.timeline !== document.timeline);
  if (scrolled.length) reasons.push('drives ' + scrolled.length + ' animation(s) by scroll position, not time');
  const reversed = [...f.seen.keys()].filter((a) => a.playbackRate <= 0);
  if (reversed.length) reasons.push('plays ' + reversed.length + ' animation(s) in reverse or at zero speed');
  const paused = f.neverStarted();
  const held = paused.filter(cssPaused);
  const seeked = paused.filter((a) => !held.includes(a));
  if (seeked.length) reasons.push('holds ' + seeked.length + ' paused animation(s) that a script seeks by hand');
  if (held.length) reasons.push('holds ' + held.length + ' animation(s) CSS animation-play-state keeps paused (' + animationNames(held, shown) + '), which play only once something such as a scroll or a click releases them');
  f.morphing = looping(f.morphs);
  const scrollMorphed = f.morphing.filter((e) => f.morphs.get(e).some((w) => w.at >= f.sweptFrom));
  if (scrollMorphed.length) reasons.push('rewrites the d of ' + scrollMorphed.length + ' path(s) when the page is scrolled (' + listing(scrollMorphed, shown) + ')');
  const started = before === null ? 0 : f.seen.size - before + f.pausedAtSweep.filter((a) => !paused.includes(a)).length;
  if (started) reasons.push('starts ' + started + ' animation(s) when the page is scrolled');
  return reasons;
}
"""
)

PREPARE_JS = (
    r"""
() => {
  """
    + page_reading.LABEL_JS
    + r"""
  const f = window.__flow;
  const anims = [];
  for (const [a, rec] of f.seen) {
    const start = a.startTime !== null ? a.startTime : rec.start;
    if (start === null || !a.effect) continue;
    anims.push({ a, start, rate: a.playbackRate });
  }
  // #72
  const morphs = f.morphing.map((el) => ({ el, writes: f.morphs.get(el).filter((w) => w.frameAt !== null) }));
  if (!anims.length && !morphs.length) return { anims: 0, morphs: [] };
  const t0 = Math.min(f.firstFrame === null ? Infinity : f.firstFrame, ...anims.map((x) => x.start),
    ...morphs.map((m) => m.writes[0].frameAt));
  let end = 0;
  let infinite = false;
  let first = Infinity;
  const edges = [];
  const starts = [];
  for (const m of morphs) {
    const w0 = m.writes[0];
    first = Math.min(first, (w0.prevFrameAt === null ? w0.frameAt : w0.prevFrameAt) - t0);
    end = Math.max(end, m.writes[m.writes.length - 1].frameAt - t0);
  }
  for (const x of anims) {
    x.a.pause();
    const t = x.a.effect.getComputedTiming();
    const off = x.start - t0;
    const movesAt = off + Math.max(0, t.delay) / x.rate;
    starts.push([off, movesAt]);
    first = Math.min(first, movesAt);
    x.loops = t.endTime === Infinity;
    if (x.loops) {
      infinite = true;
      end = Math.max(end, off + (t.delay + t.duration) / x.rate);
    } else {
      end = Math.max(end, off + t.endTime / x.rate);
      edges.push(off + (t.delay + t.activeDuration) / x.rate);
    }
    edges.push(off + t.delay / x.rate);
    if (t.easing === 'linear' && t.duration > 0) {
      const offsets = x.a.effect.getKeyframes().map((k) => k.computedOffset);
      // guess, #501
      const passes = Math.min(x.loops ? 1 : t.iterations, 100);
      for (let i = 0; i < passes; i++) {
        const back = t.direction === 'reverse' || (t.direction === 'alternate' && i % 2 === 1) ||
          (t.direction === 'alternate-reverse' && i % 2 === 0);
        for (const o of offsets) edges.push(off + (t.delay + t.duration * (i + (back ? 1 - o : o))) / x.rate);
      }
    }
    x.off = off;
  }
  const length = infinite ? null : end - first;
  const SKIP = new Set(['offset', 'computedOffset', 'easing', 'composite']);
  const byEl = new Map();
  for (const x of anims) {
    const el = x.a.effect.target;
    if (!el) continue;
    const pseudo = x.a.effect.pseudoElement || null;
    if (!byEl.has(el)) byEl.set(el, new Map());
    const entry = byEl.get(el);
    if (!entry.has(pseudo)) entry.set(pseudo, { props: new Set(), loops: false });
    const slot = entry.get(pseudo);
    slot.loops = slot.loops || x.loops;
    for (const kf of x.a.effect.getKeyframes()) for (const p of Object.keys(kf)) if (!SKIP.has(p)) slot.props.add(p);
  }
  const elements = [];
  for (const [el, entry] of byEl) for (const [pseudo, slot] of entry) {
    elements.push({ el, pseudo, props: [...slot.props], loops: slot.loops, label: label(el, pseudo), channels: {}, seen: [] });
  }
  f.sampling = { anims, elements };
  const rel = (t) => (t === null ? null : t - t0);
  return { anims: anims.length, first, length, infinite, end, edges, starts, morphs: morphs.map((m) => ({
    label: label(m.el), writes: m.writes.map((w) => ({ ms: rel(w.frameAt), prev_ms: rel(w.prevFrameAt), old: w.old, value: w.value })),
  })) };
}
"""
)


SEEN_JS = (
    page_reading.CLIP_JS
    + r"""
const shown = (el) => {
  const r = el.getBoundingClientRect();
  let [l, t, rt, b] = [Math.max(r.left, 0), Math.max(r.top, 0), Math.min(r.right, innerWidth), Math.min(r.bottom, innerHeight)];
  const ecs = getComputedStyle(el);
  const own = insetBox(el, ecs, r);
  if (own) [l, t, rt, b] = [Math.max(l, own.left), Math.max(t, own.top), Math.min(rt, own.right), Math.min(b, own.bottom)];
  let pos = ecs.position;
  for (let p = el.parentElement; p && p !== document.body && p !== document.documentElement; p = p.parentElement) {
    const cs = getComputedStyle(p);
    const holds = pos === 'fixed' ? cs.transform !== 'none'
      : pos === 'absolute' ? cs.position !== 'static' || cs.transform !== 'none' : true;
    const all = cs.clipPath !== 'none' || (cs.maskImage || cs.webkitMaskImage || 'none') !== 'none' ||
      /paint|strict|content/.test(cs.contain);
    const cx = all || (holds && cs.overflowX !== 'visible');
    const cy = all || (holds && cs.overflowY !== 'visible');
    if (cx || cy) {
      const box = p.getBoundingClientRect();
      const c = insetBox(p, cs, box) || box;
      if (cx) { l = Math.max(l, c.left); rt = Math.min(rt, c.right); }
      if (cy) { t = Math.max(t, c.top); b = Math.min(b, c.bottom); }
    }
    if (holds) pos = cs.position;
  }
  // #297
  return (rt > l || (r.width === 0 && rt === l)) && (b > t || (r.height === 0 && b === t));
};
const seen = (el) => {
  if (getComputedStyle(el).visibility !== 'visible') return false;
  if (el instanceof HTMLElement && !el.getClientRects().length) return false;
  for (let p = el; p; p = p.parentElement) if (Number(getComputedStyle(p).opacity) === 0) return false;
  return shown(el) || [...el.querySelectorAll('*')].some(shown);
};
"""
)

SAMPLE_JS = (
    r"""
(times) => {
  """
    + SEEN_JS
    + r"""
  const { anims, elements } = window.__flow.sampling;
  for (const t of times) {
    // #326
    for (const x of anims) x.a.currentTime = (t - x.off) * x.rate;
    for (const e of elements) {
      const push = (n, v) => (e.channels[n] = e.channels[n] || []).push(v);
      if (!e.pseudo) {
        const r = e.el.getBoundingClientRect();
        push('position', [r.x + r.width / 2, r.y + r.height / 2]);
        push('size', [r.width, r.height]);
      }
      const cs = getComputedStyle(e.el, e.pseudo);
      for (const p of e.props) push(p, p.startsWith('--') ? cs.getPropertyValue(p) : cs[p]);
      e.seen.push(seen(e.el));
    }
  }
  return elements.map((e) => ({ label: e.label, loops: e.loops, channels: e.channels, seen: e.seen }));
}
"""
)


def morph_svg(morphs):
    out = ['<svg xmlns="http://www.w3.org/2000/svg">']
    for m in morphs:
        slug = re.sub(r"[^A-Za-z0-9_-]+", "-", m["label"]).strip("-")
        shapes = [("before", m["writes"][0]["old"])] if m["writes"][0]["old"] else []
        shapes += [(f"at-{w['ms']:.0f}ms", w["value"]) for w in m["writes"]]
        for when, d in shapes:
            out.append(f'<path id="{slug}-{when}" d="{esc(d)}"/>')
    out.append("</svg>")
    return "\n".join(out)


PALETTE = ["#2563eb", "#d97706", "#059669", "#db2777", "#7c3aed", "#0891b2", "#65a30d"]


def chart(sample, result, pause_ms):
    times = sample["times"]
    span = max(times[-1], 1)
    # guess, #501
    w, left, right, panel, gap, top = 960, 230, 20, 90, 18, 40
    plot_w = w - left - right
    els = result["elements"]
    h = top + len(els) * (panel + gap) + 30

    def x(t):
        return left + plot_w * t / span

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" font-family="sans-serif" font-size="11">',
        f'<rect width="{w}" height="{h}" fill="#fff"/>',
        f'<text x="{left}" y="18" font-size="13">Speed over time, each line scaled to its own top speed. '
        f"Grey: a pause over {pause_ms} ms. Red circle: a jolt. Red triangle: a jump. Red square: a speed step.</text>",
    ]
    for p in result["pauses"]:
        out.append(
            f'<rect x="{x(p["start"]):.1f}" y="{top - 6}" width="{x(p["end"]) - x(p["start"]):.1f}" '
            f'height="{h - top - 24}" fill="#9ca3af" fill-opacity="0.25"/>'
        )
    for n, el in enumerate(els):
        y0 = top + n * (panel + gap)
        base = y0 + panel
        out.append(
            f'<text x="8" y="{y0 + 12}" font-weight="bold">{esc(el["label"][:34])}</text>'
        )
        out.append(
            f'<line x1="{left}" y1="{base}" x2="{w - right}" y2="{base}" stroke="#d1d5db"/>'
        )
        for c, (name, ch) in enumerate(el["channels"].items()):
            colour = PALETTE[c % len(PALETTE)]
            pts = " ".join(
                f"{x(t):.1f},{base - panel * v / ch['peak']:.1f}"
                for t, v in zip(
                    [(a + b) / 2 for a, b in itertools.pairwise(ch["times"])],
                    ch["rates"],
                    strict=True,
                )
            )
            out.append(
                f'<polyline points="{pts}" fill="none" stroke="{colour}" stroke-width="1.5"/>'
            )
            unit = " px/s" if name in pace.PX_CHANNELS else "/s"
            out.append(
                f'<text x="8" y="{y0 + 28 + 13 * c}" fill="{colour}">{esc(name[:18])}: top {ch["peak"]:.0f}{unit}</text>'
            )
        for j in result["jolts"]:
            if j["element"] == el["label"]:
                out.append(
                    f'<circle cx="{x(j["at"]):.1f}" cy="{base - panel / 2}" r="5" fill="none" stroke="#dc2626" stroke-width="2"/>'
                )
        for j in result["jumps"]:
            if j["element"] == el["label"]:
                cx, cy = x(j["at"]), base - panel / 2
                out.append(
                    f'<path d="M{cx:.1f} {cy - 6:.1f}L{cx + 6:.1f} {cy + 5:.1f}H{cx - 6:.1f}Z" fill="none" stroke="#dc2626" stroke-width="2"/>'
                )
        for st in result["steps"]:
            if st["element"] == el["label"]:
                out.append(
                    f'<rect x="{x(st["at"]) - 5:.1f}" y="{base - panel / 2 - 5}" width="10" height="10" fill="none" stroke="#dc2626" stroke-width="2"/>'
                )
    step = nice_step(span)
    t = 0
    while t <= span + 1e-6:
        out.append(
            f'<text x="{x(t):.1f}" y="{h - 10}" text-anchor="middle" fill="#6b7280">{t / 1000:g} s</text>'
        )
        t += step
    out.append("</svg>")
    return "\n".join(out)


def nice_step(span):
    # guess, #501
    for s in (100, 250, 500, 1000, 2000, 5000, 10000, 30000, 60000):
        if span / s <= 12:
            return s
    return span / 10


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def settle(player, at):
    waited = 0
    while True:
        s = player.page.evaluate(STATUS_JS)
        if pace.settled(s, at.quiet):
            return s
        if waited >= at.timeout and s["firstFrame"] is None:
            raise runner.PageTimeoutError("no frame drawn")
        if s["timer"] is not None and waited + s["timer"] > at.timeout:
            raise runner.UnmeasurableError(
                [
                    f"sets a script timer that fires {s['timer']:.0f} ms from now, past --timeout; "
                    "raise --timeout to measure what it starts"
                ]
            )
        if waited >= at.timeout and s["framing"]:
            raise runner.UnmeasurableError(
                [
                    f"keeps the frame loop that morphs a path running after {at.timeout} ms, "
                    "so its morph has no end to measure"
                ]
            )
        if waited >= at.timeout:
            raise runner.UnmeasurableError(
                [
                    f"keeps starting or running animations, or rewriting a path's d, after {at.timeout} ms, "
                    "so its motion has no end to measure"
                ]
            )
        player.play(POLL_MS)
        waited += POLL_MS


def sweep(player):
    page = player.page
    height = page.evaluate("() => document.documentElement.scrollHeight - innerHeight")
    if height <= 0:
        return
    # guess, #501
    step = max(100, height / 40)
    stops = [min(height, step * k) for k in range(1, math.ceil(height / step) + 1)]
    # #135
    for y in stops + stops[-2::-1] + [0]:
        page.evaluate("(y) => { scrollTo({ top: y, behavior: 'instant' }); }", y)
        player.frame()
    player.play(300)


def _await_faces(player, timeout):
    player.until(
        lambda: player.page.evaluate(conditions.FACES_SETTLED_JS),
        timeout,
        "its web faces never finished loading",
    )


def measure(at, launch=None):
    if launch and not set(stepped.ARGS) <= set(launch.args):
        raise ValueError("a launch given to measure() needs stepped.ARGS")
    with (
        conditions.chromium(
            at, args=() if launch else stepped.ARGS, launch=launch
        ) as browser,
        runner.new_context(
            browser,
            viewport=at.viewport_size,
        ) as context,
    ):
        context.set_default_timeout(at.timeout)
        context.add_init_script(page_reading.COLLECTOR_JS)
        player = stepped.Stepped(context)
        page = player.page
        player.load(at.url, at.timeout)
        if at.wait:
            player.until(
                lambda: page.is_visible(at.wait),
                at.timeout,
                f"waiting for {at.wait}",
            )
        looped = settle(player, at)["looped"]
        before = None
        if not looped:
            before = page.evaluate("() => window.__flow.markSweep()")
            sweep(player)
        reasons = page.evaluate(
            UNSEEKABLE_JS,
            {
                "before": before,
                "shown": page_reading.NAMES_SHOWN,
            },
        )
        _await_faces(player, at.timeout)
        reasons += conditions.failed_faces(page)
        if reasons:
            raise runner.UnmeasurableError(reasons)
        sample = page.evaluate(PREPARE_JS)
        if sample["anims"] or sample["morphs"]:
            sample["times"] = pace.sample_times(
                sample["end"],
                sample["edges"],
                at.fps,
                sample["starts"],
            )
            sample["elements"] = page.evaluate(SAMPLE_JS, sample["times"])
    if not sample["anims"] and not sample["morphs"]:
        raise runner.UnmeasurableError(
            ["has no Web Animations API animation and no path a script morphs"]
        )
    pace.add_morphs(sample)
    return sample


def report(at, sample, result, *, svg_path, json_path, morph_path):
    lines = [f"check-flow: {at.url}"]
    n = len(sample["elements"])
    lines.append(
        f"measured {sample['end']:.0f} ms at {at.fps} fps: {n} moving element(s), {sample['anims']} animation(s), "
        f"{len(sample['morphs'])} morph(s)"
    )
    if sample["infinite"]:
        lines.append(
            f"length: loops forever; one pass of every loop ends at {sample['end']:.0f} ms"
        )
    else:
        lines.append(
            f"length: {sample['length']:.0f} ms, from the first move at {sample['first']:.0f} ms"
        )
    pauses, jolts = result["pauses"], result["jolts"]
    lines.append(
        f"pauses, nothing moving for over {at.pause_ms} ms: {len(pauses) or 'none'}"
    )
    for p in pauses:
        lines.append(
            f"  {p['start']}–{p['end']} ms ({p['ms']} ms)"
            + (f", {p['where']}" if p["where"] else "")
        )
    line_text = (
        f"{at.jolt_ratio:.0%}"
        if at.jolt_ratio is not None
        else "its line, a share that falls as the move lengthens"
    )
    lines.append(
        f"jolts, a move from rest, or out of a turn, that starts or stops at {line_text} or more of its top speed: {len(jolts) or 'none'}"
    )
    for j in jolts:
        if j.get("turn"):
            lines.append(
                f"  {j['element']} turns and starts back at {j['at']} ms {j['share']:.0%} of its top speed faster than it turned, "
                f"line {j['line']:.0%} ({', '.join(j['channels'])})"
            )
        else:
            lines.append(
                f"  {j['element']} {j['edge']} at {j['at']} ms at {j['share']:.0%} of its top speed, line {j['line']:.0%} ({', '.join(j['channels'])})"
            )
    jumps = result["jumps"]
    lines.append(
        f"jumps, a move from rest whose first frame carries its box {pace.jump_px(at.view_cm):.0f} px ({pace.JUMP_DEG}° from {at.view_cm:g} cm) or more: {len(jumps) or 'none'}"
    )
    for j in jumps:
        lines.append(
            f"  {j['element']} starts at {j['at']} ms, {j['px']:g} px in its first frame"
        )
    unseen = result["unseen"]
    if unseen:
        lines.append(
            "not judged, where the viewer never sees the element at rest (outside the viewport, clipped or at zero opacity):"
        )
        for u in unseen:
            lines.append(
                f"  {u['element']} {u['edge']} at {u['at']} ms, which would be a {' and a '.join(u['would_be'])} ({', '.join(u['channels'])})"
            )
    steps = result["steps"]
    lines.append(
        f"speed steps, a move whose held speed changes {pace.STEP_RATIO:g}-fold or more within {pace.STEP_SPREAD} frames, beyond the trend either side: {len(steps) or 'none'}"
    )
    for st in steps:
        lines.append(
            f"  {st['element']} steps {st['way']} at {st['at']} ms, from {st['from']:.0%} to {st['to']:.0%} of its top speed ({', '.join(st['channels'])})"
        )
    lines.append(f"chart: {svg_path}  samples: {json_path}")
    if morph_path:
        lines.append(
            f"every frame's d of each morph: {morph_path}; run check-curves.js on it"
        )
    return "\n".join(lines)


TABLE = os.path.join(HERE, "check-flow.table")


pace = siblings.load(HERE, "flow-pace.py")
records = siblings.load(HERE, "motion-records.py")
motion_access = siblings.load(HERE, "motion-access.py")
pointer = siblings.load(HERE, "drive-pointer.py")
runner = siblings.load(HERE, "runner.py")
conditions = siblings.load(HERE, "conditions.py")
stepped = siblings.load(HERE, "stepped.py")
answers_file = siblings.load(HERE, "answers-file.py")
sheets = siblings.load(HERE, "sheets.py")
progress = siblings.load(HERE, "progress.py")

TRACK_CAP = 400  # guess, #318
STOP_CAP = 80  # guess, #318
CONTROL_CAP = 30  # guess, #318
MEDIA_INIT = r"""
(() => {
  const note = (e) => { if (e.target instanceof HTMLVideoElement) window.__vaultPlayed?.(); };
  const listen = (root) => root.addEventListener('play', note, true);
  listen(document);
  const { attachShadow } = Element.prototype;
  Element.prototype.attachShadow = function (init) {
    const root = attachShadow.call(this, init);
    listen(root);
    return root;
  };
  const { play } = HTMLMediaElement.prototype;
  HTMLMediaElement.prototype.play = function () {
    note({ target: this });
    return play.call(this);
  };
})();
"""
CELL_PX = 4  # guess under WCAG's 0.1° fine-pattern limit, about 4 px at 60 cm, #318
SETTLE_MS = 3000  # guess, #318
CLOCK_STEP_MS = 100  # guess, #318
STILL_MS = 300  # guess, #318
SCROLL_QUIET_FRAMES = 10  # guess, #696
SLOW_DRAGS = (-200, -80, 80, 200)  # guess, #318
PROBE_DRAG = -80
PATH_CAP_MS = 3000  # guess, #318
FLING_PX = 40  # guess, #318
FLING_FRAMES = 3
TOUCH_MOVES = 10  # guess, #318
DRAG_FRAME_MS = 16  # guess, #318
RELEASE_HORIZON_MS = 100  # measured: Android VelocityTracker's 100 ms HORIZON, #478
FLING_TRIES = 3  # guess, #478


class Opener:
    def __init__(self, browser, at):
        self.browser, self.at, self.contexts = browser, at, []

    def __call__(self, viewport, *, extra=None, init=(), clock=False):
        ctx = runner.new_context(
            self.browser, viewport=viewport, steps_clock=clock, **(extra or {})
        )
        self.contexts.append(ctx)
        if clock:
            start = runner.start_time(self.browser)
            ctx.clock.install(time=start)
            ctx.clock.pause_at(start)
            ctx.add_init_script(stepped.MOVE_ON_JS)
            ctx.add_init_script(SCROLL_ASKED_INIT)
        for js in init:
            ctx.add_init_script(js)
        page = ctx.new_page()
        page.set_default_timeout(self.at.timeout)
        page.goto(self.at.url, wait_until="load", timeout=runner.LOAD_TIMEOUT_MS)
        if (extra or {}).get("java_script_enabled", True):
            conditions.refuse_failed_faces(page)
        return page

    def stepping(self, viewport):
        ctx = runner.new_context(self.browser, viewport=viewport)
        self.contexts.append(ctx)
        played = []
        ctx.expose_binding("__vaultPlayed", lambda source: played.append(True))
        ctx.add_init_script(MEDIA_INIT)
        player = stepped.Stepped(ctx)
        player.played = played
        player.page.set_default_timeout(self.at.timeout)
        player.load(self.at.url, runner.LOAD_TIMEOUT_MS)
        _await_faces(player, self.at.timeout)
        conditions.refuse_failed_faces(player.page)
        return player

    def close(self):
        for ctx in self.contexts:
            ctx.close()
        self.contexts = []


def _settle(page):
    page.evaluate(records.SETTLE_JS, SETTLE_MS)


def _touch_point(page, v):
    size = page.viewport_size
    return size["width"] / 2, size["height"] / 2 + v["wheel"] / 2


def _scroll_once(page, name, v):
    if name == "wheel":
        pointer.wheel(page, None, dy=v["wheel"])
    elif name == "key":
        page.keyboard.press("PageDown")
    else:
        x, y = _touch_point(page, v)
        cdp = page.context.new_cdp_session(page)

        def touch(kind, at):
            cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": at})

        touch("touchStart", [{"x": x, "y": y}])
        for i in range(1, TOUCH_MOVES + 1):
            page.wait_for_timeout(DRAG_FRAME_MS)
            touch("touchMove", [{"x": x, "y": y - v["wheel"] * i / TOUCH_MOVES}])
        touch("touchEnd", [])
    page.evaluate(records.SCROLLED_JS, [STILL_MS, SETTLE_MS])


def native_scroll_check(open_page, at, values, phone):
    v = values["native-scroll"]
    got = {}
    for name in records.SCROLL_INPUTS:
        extra = {"has_touch": True} if name == "touch" else None
        page = open_page(at.viewport_size, extra=extra, init=[records.CANCEL_INIT])
        _settle(page)
        before = page.evaluate(records.ROOM_JS)
        if before["nested"]:
            why = f"the window's middle lies over {before['nested']}, which scrolls itself"
            return {"native-scroll": records.Answer(None, False, why)}
        if name == "touch" and page.evaluate(
            records.PANS_ITSELF_JS, _touch_point(page, v)
        ):
            continue
        _scroll_once(page, name, v)
        after = page.evaluate(records.ROOM_JS)
        got[name] = {
            "before": before["y"],
            "after": after["y"],
            "room": before["room"],
            "cancelled": after["cancelled"],
        }
    found = records.native_scroll_faults(got, v)
    return {"native-scroll": records.Answer(found or [], found is not None, None)}


def parallax_check(open_page, at, values, phone):
    v = values["parallax"]
    page = open_page(at.viewport_size, init=[records.TIMERS_INIT])
    _settle(page)
    els = page.evaluate(
        records.with_label(records.TRACK_JS, page_reading.LABEL_JS), TRACK_CAP
    )
    height = page.evaluate("() => document.scrollingElement.scrollHeight - innerHeight")
    if height <= 0 or not els:
        none = records.Answer([], False, None)
        return {"parallax": none, "replay": none}
    step = v["step"]
    stops = sorted(
        {min(height, k * step) for k in range(math.ceil(height / step) + 1)}
    )[:STOP_CAP]

    def sweep(ys, phase):
        return page.evaluate(records.SWEEP_JS, [ys, phase, SETTLE_MS])

    started = time_ms()
    down = sweep(stops, "down")
    page.evaluate("(p) => { window.__phase = p; window.__ran.idle = {}; }", "idle")
    page.wait_for_timeout(time_ms() - started)
    sweep(stops[::-1], "up")
    sweep(stops, "again")
    first, again = records.replays(page.evaluate("() => window.__ran"))
    track = {
        "scrolls": [d["y"] for d in down],
        "elements": [
            {**el, "tops": [d["tops"][i] for d in down]} for i, el in enumerate(els)
        ],
    }
    faults, layers = records.parallax_faults(track, v)
    return {
        "parallax": records.Answer(faults, bool(layers), None),
        "replay": records.Answer(
            records.replay_faults(first, again, layers),
            bool(set(first) & set(layers)),
            None,
        ),
    }


def time_ms():
    return time.monotonic() * 1000


# #696
SCROLL_ASKED_INIT = r"""
(() => {
  let asked = 0;
  window.__scrollAsked = () => asked;
  const count = (proto, name) => {
    const d = Object.getOwnPropertyDescriptor(proto, name);
    if (d.set) Object.defineProperty(proto, name, { ...d, set(v) { asked++; d.set.call(this, v); } });
    else proto[name] = function (...a) { asked++; return d.value.apply(this, a); };
  };
  for (const name of ['scroll', 'scrollTo', 'scrollBy', 'scrollIntoView', 'scrollLeft', 'scrollTop']) count(Element.prototype, name);
  for (const name of ['scroll', 'scrollTo', 'scrollBy']) count(window, name);
})();
"""

CLOCK_JS = r"""
const clock = globalThis.__pwClock && globalThis.__pwClock.controller;
if (!clock || typeof clock.runFor !== 'function' || typeof clock.fastForward !== 'function') {
  throw new Error("check-flow steps Playwright's in-page clock, globalThis.__pwClock.controller's runFor and fastForward, which this Playwright lacks");
}
const real = globalThis.__pwClock.builtins;
const runPastPageErrors = (ms) => clock.runFor(ms).catch(() => {});
"""

# #696
SCROLLED_JS = r"""
const scrolled = async ([quiet, cap]) => {
  let ended = false, still = 0;
  const moved = () => { still = 0; };
  const end = () => { ended = true; };
  document.addEventListener('scroll', moved, true);
  document.addEventListener('scrollend', end, true);
  const stop = real.performance.now() + cap;
  try {
    while (!ended && still < quiet && real.performance.now() < stop) {
      still++;
      await new Promise((done) => real.requestAnimationFrame(done));
    }
  } finally {
    document.removeEventListener('scroll', moved, true);
    document.removeEventListener('scrollend', end, true);
  }
};
"""

CAROUSEL_WATCH_JS = (
    "async ([sel, steps, step, still]) => {"
    + CLOCK_JS
    + SCROLLED_JS
    + f"const frame = {records.FRAME_JS}; const finish = {records.FINISH_JS};"
    + r"""
  const changes = [];
  let last = frame(sel);
  for (let i = 0; i < steps; i++) {
    const asked = window.__scrollAsked();
    await runPastPageErrors(step);
    if (window.__scrollAsked() !== asked) await scrolled(still);
    finish();
    const now = frame(sel);
    if (now.at !== last.at) changes.push([performance.now(), now]);
    last = now;
  }
  return changes;
}
"""
)

CAROUSEL_BUILT_JS = (
    "async ([sel, steps, step]) => {"
    + CLOCK_JS
    + f"const frame = {records.FRAME_JS};"
    + r"""
  let got = frame(sel);
  for (let i = 0; i < steps && !(got && got.slides >= 2); i++) {
    await runPastPageErrors(step);
    await new Promise((done) => real.setTimeout(done, step));
    got = frame(sel);
  }
  return got;
}
"""
)


# #1111
ADVANCE_JS = (
    "async ([ms, stride]) => {"
    + CLOCK_JS
    + " if (!stride) return runPastPageErrors(ms);"
    + f" const look = {page_reading.REWRITE_SPAN_MS};"
    + " for (let gone = 0; gone < ms; gone += stride) {"
    + " await clock.fastForward(stride).catch(() => {});"
    + " if (performance.now() - window.__motionLog.movedAt >= stride) continue;"
    + " await runPastPageErrors(look); gone += look; } }"
)

HUNG_LOADING = f"it hung loading on a stopped clock, where {stepped.LOOPS_BLIND}"


def _open_clocked(open_at, instead, **how):
    from playwright.sync_api import TimeoutError as PlaywrightTimeout

    try:
        return open_at(clock=True, **how)
    except PlaywrightTimeout as exc:  # ruling:R1096-1
        fail_open(exc, instead)  # ruling:R1096-1
        return None


def _clock_steps(sel, ms):
    return [sel, math.ceil(ms / CLOCK_STEP_MS), CLOCK_STEP_MS]


def _watch(page, sel, ms):
    return page.evaluate(
        CAROUSEL_WATCH_JS, [*_clock_steps(sel, ms), [SCROLL_QUIET_FRAMES, SETTLE_MS]]
    )


def _built_frame(page, sel):
    return page.evaluate(CAROUSEL_BUILT_JS, _clock_steps(sel, SETTLE_MS))


def carousel_check(open_page, at, values, phone):
    v = values["carousel"]
    sel = at.parts["carousel"]
    if sel is None:
        return {"carousel": records.Answer([], False, None)}
    width, height, touch = phone
    why = records.carousel_widths(width, at.viewport_size["width"], v)
    if why:
        return {"carousel": records.Answer(None, False, why)}
    instead = "the carousel is not judged"
    hung = {"carousel": records.Answer(None, False, HUNG_LOADING)}
    on_phone = functools.partial(open_page, {"width": width, "height": height})
    page = _open_clocked(on_phone, instead, extra=touch)
    if page is None:
        return hung
    first = _built_frame(page, sel)
    if first is None:
        why = f"the carousel part's selector {sel} matches nothing"
        return {"carousel": records.Answer(None, False, why)}
    if first["slides"] < 2:
        return {"carousel": records.Answer([], False, None)}
    watch = v["watch"] * 1000
    phone_advances = bool(_watch(page, sel, watch))
    wide = functools.partial(open_page, at.viewport_size)
    page = _open_clocked(wide, instead)
    if page is None:
        return hung
    first = _built_frame(page, sel)
    frames = [{"from": 0, "words": first["words"]}] + [
        {"from": t, "words": f["words"]} for t, f in _watch(page, sel, watch)
    ]
    got = {
        "label": sel,
        "phone_advances": phone_advances,
        "phone_width": width,
        "frames": frames,
        "hovered": False,
        "focused": False,
        "after_change": False,
        "control": None,
    }
    if len(frames) > 1:
        page.mouse.move(*page.evaluate(records.CENTRE_JS, [sel, True]))
        got["hovered"] = bool(_watch(page, sel, watch))
        page.mouse.move(0, 0)
        if page.evaluate(records.FOCUS_JS, sel):
            got["focused"] = bool(_watch(page, sel, watch))
            pointer.blur(page)
        got["control"] = page.evaluate(
            records.with_label(records.CHANGE_JS, page_reading.LABEL_JS), sel
        )
        if got["control"]:
            page.evaluate(records.FINISH_JS)
            got["after_change"] = bool(_watch(page, sel, watch))
    faults = records.carousel_faults(got, v, CLOCK_STEP_MS / 1000)
    return {"carousel": records.Answer(faults, True, None)}


def _film(player, seconds):
    pictures = []
    try:
        for _ in range(player.frames_in(seconds * 1000)):
            pictures.append(player.picture())
    except runner.HungCallError as exc:  # ruling:R1096-1
        fail_open(exc, "only the pictures taken before a hung frame are judged")
        return pictures, exc
    return pictures, None


def _has_video(player, hung):
    if player.played or hung:
        return bool(player.played)
    nodes = [player.cdp.send("DOM.getDocument", {"depth": -1, "pierce": True})["root"]]
    while nodes:
        node = nodes.pop()
        if (
            node["nodeName"] == "VIDEO"
            and "autoplay" in node.get("attributes", [])[::2]
        ):
            return True
        nodes += node.get("children", []) + node.get("shadowRoots", [])
        if "contentDocument" in node:
            nodes.append(node["contentDocument"])
    return False


# #750
def flash_check(open_page, at, values, phone):
    v = values["flash"]
    size = {"width": int(v["screen_w"]), "height": int(v["screen_h"])}
    scroll = "(k) => { scrollTo({ top: k * innerHeight, behavior: 'instant' }); }"
    point = records.with_label(records.POINT_JS, page_reading.LABEL_JS)
    faults, flickers, passed, unseen = [], [], [], []
    k, screens = 0, 1
    while k < screens:
        try:
            player = open_page.stepping(size)
        except runner.HungCallError as exc:  # ruling:R1096-1
            fail_open(exc, f"screen {k + 1} is not judged")
            unseen.append(f"screen {k + 1} hung while loading frame by frame: {exc}")
            if k + 1 < screens:
                unseen.append(f"no screen after {k + 1} was filmed")
            break
        page = player.page
        if k == 0:
            screens = page.evaluate(
                "() => Math.ceil(document.scrollingElement.scrollHeight / innerHeight)"
            )
        k += 1
        page.evaluate(scroll, k - 1)
        page.evaluate("() => { window.__filmed = true; }")
        pictures, hung = _film(player, v["watch"])
        if hung:
            unseen.append(
                f"screen {k} hung during its film, so only what came before was judged: {hung}"
            )
            if k < screens:
                unseen.append(f"no screen after {k} was filmed")
        elif not page.evaluate("() => window.__filmed === true"):
            unseen.append(f"screen {k} left its page during its film")
        if _has_video(player, hung):
            unseen.append(
                f"screen {k} was filmed beside a playing video, which plays in "
                "real time and not frame by frame"
            )
            if hung:
                break
            open_page.close()
            continue
        rgb, times = records.read_pictures(pictures, size, CELL_PX, stepped.FRAME_MS)
        if not times:
            unseen.append(f"screen {k} gave no frame")
        if len(times) >= 2:
            kinds = records.transitions(rgb, v)
            for f in records.flash_faults(kinds, times, CELL_PX, v):
                x, y, w, h = f["box"]
                faults.append(
                    records.fault(
                        "flash",
                        f"the field at {x},{y}"
                        if hung
                        else page.evaluate(point, [x + w / 2, y + h / 2]),
                        f"{f['kind']} flashing: {f['transitions']} transitions within one second from "
                        f"{f['from_s']:.1f} s, over {f['share']:.0%} of the {v['field_w']:.0f}x{v['field_h']:.0f} px field at {x},{y} "
                        f"(screen {k})",
                        f"flash at most {v['flashes']:.0f} times in any second, or keep the flashing under "
                        f"{v['share']:.0%} of a {v['field_w']:.0f}x{v['field_h']:.0f} px field",
                    )
                )
            if "flicker" in values and hung:
                for flicker in records.flickers(kinds, times, CELL_PX, v)[0]:
                    names = [f"the field at {x},{y}" for x, y in flicker["points"]]
                    flickers += records.flicker_faults(flicker, names, k, v)
            elif "flicker" in values:
                steady, sliding = records.flickers(kinds, times, CELL_PX, v)
                under = records.with_label(records.UNDER_JS, page_reading.LABEL_JS)
                with sheets.held_css(page, "* { pointer-events: auto !important; }"):
                    for flicker in steady:
                        names = page.evaluate(under, flicker["points"])
                        flickers += records.flicker_faults(flicker, names, k, v)
                    if sliding:
                        passed.append(
                            f"{page_reading.listed(page.evaluate(under, sliding))} on screen {k}"
                        )
        open_page.close()
        if hung:
            break
    out = {"flash": records.Answer(faults, True, "; ".join(unseen) or None)}
    if "flicker" in values:
        why = list(unseen)
        if passed:
            why.append(
                f"light and dark pass too fast by moving, at {'; '.join(passed)}"
            )
        out["flicker"] = records.Answer(flickers, True, "; ".join(why) or None)
    return out


def _rest(page, sel, axis):
    page.evaluate(records.PATH_JS, [sel, axis, STILL_MS, PATH_CAP_MS])
    page.wait_for_function("() => window.__path")
    return page.evaluate("() => window.__path")


def _fling(page, sel, axis, *, way, along):
    dx, dy = along
    x0, y0 = page.evaluate(records.CENTRE_JS, [sel, False])
    page.evaluate(
        "(w) => { window.__watch = w; window.__path = null; }",
        [sel, axis, STILL_MS, PATH_CAP_MS],
    )
    cdp = page.context.new_cdp_session(page)
    frame = DRAG_FRAME_MS / 1000
    t0 = time.time() - (FLING_FRAMES + 1) * frame

    def send(kind, i, buttons):
        cdp.send(
            "Input.dispatchMouseEvent",
            {
                "type": kind,
                "x": x0 + dx * way * FLING_PX * min(i, FLING_FRAMES) / FLING_FRAMES,
                "y": y0 + dy * way * FLING_PX * min(i, FLING_FRAMES) / FLING_FRAMES,
                "button": "left",
                "buttons": buttons,
                "clickCount": 1,
                "timestamp": t0 + i * frame,
            },
        )

    send("mouseMoved", 0, 0)
    send("mousePressed", 0, 1)
    for i in range(1, FLING_FRAMES + 1):
        send("mouseMoved", i, 1)
    send("mouseReleased", FLING_FRAMES + 1, 0)
    cdp.detach()
    page.wait_for_function("() => window.__path")
    path, release = page.evaluate("() => [window.__path, window.__release]")
    return {
        "at": path[0],
        "velocity": records.release_velocity(release, axis, RELEASE_HORIZON_MS),
        "path": path,
    }


def drag_check(open_page, at, values, phone):
    v = values["drag-release"]
    parts = [(n, at.parts[n]) for n in records.DRAG_PARTS if at.parts.get(n)]
    if not parts:
        undeclared = [n for n in records.DRAG_PARTS if n not in at.parts]
        if not undeclared:
            return {"drag-release": records.Answer([], False, None)}
        why = (
            f"no {' or '.join(undeclared)} part declared, by selector or null (--parts)"
        )
        return {"drag-release": records.Answer(None, False, why)}
    faults, seen, too_slow = [], False, []
    for name, sel in parts:
        for axis, along in (("top", (0, 1)), ("left", (1, 0))):
            dx, dy = along
            page = open_page(at.viewport_size, init=[records.RELEASE_INIT])
            if not page.query_selector(sel):
                continue
            start = page.evaluate(records.WHERE_JS, [sel, axis])
            pointer.drag(
                page, sel, (dx * PROBE_DRAG, dy * PROBE_DRAG), hold=True, wait=False
            )
            held = _rest(page, sel, axis)[-1]
            page.mouse.up()
            if abs(held - start) <= v["slack"]:
                continue
            seen = True
            rests = [start, _rest(page, sel, axis)[-1]]
            for off in SLOW_DRAGS:
                pointer.drag(page, sel, (dx * off, dy * off), hold=True, wait=False)
                _rest(page, sel, axis)
                page.mouse.up()
                rests.append(_rest(page, sel, axis)[-1])
            snaps = records.snap_points(rests, v["slack"])
            label = f"{name} {sel}, dragged along its {'height' if axis == 'top' else 'width'}"
            for _ in range(FLING_TRIES):
                here = page.evaluate(records.WHERE_JS, [sel, axis])
                fling = _fling(
                    page, sel, axis, way=records.fling_way(snaps, here), along=along
                )
                if records.picks_another_snap(snaps, fling, v["rate"]):
                    break
            else:
                too_slow.append(label)
            faults += records.drag_faults(
                {"label": label, "snaps": snaps, "fling": fling}, v
            )
    why = (
        f"no fling of {', '.join(too_slow)} was let go fast enough to pick another snap point"
        if too_slow
        else None
    )
    return {"drag-release": records.Answer(faults, seen, why)}


def shortcut_key(shortcut):
    *mods, key = shortcut.split("+")
    if len(key) == 1 and "Shift" not in mods:
        key = key.lower()
    return "+".join([*mods, key])


def frequent_check(open_page, at, values, phone):
    v = values["frequent"]
    page = open_page(at.viewport_size)
    _settle(page)
    labels = page.evaluate(
        records.with_label(records.CONTROLS_JS, page_reading.LABEL_JS), CONTROL_CAP
    )
    changes = []
    for i, name in enumerate(labels):
        for state in ("hover", "press"):
            x, y = page.evaluate(records.CONTROL_AT_JS, i)
            if state == "hover":
                page.mouse.move(x, y)
            else:
                page.mouse.down()
            started = page.evaluate(records.STARTED_JS)
            if state == "press":
                page.mouse.move(0, 0)
                page.mouse.up()
            if started["motion"] != records.NO_MOTION:
                changes.append({"label": name, "state": state, **started})
        page.mouse.move(0, 0)
        _settle(page)
    openers = page.evaluate(
        records.with_label(records.OPENERS_JS, page_reading.LABEL_JS), CONTROL_CAP
    )
    for i, opener in enumerate(openers):
        page.evaluate(records.OPENER_AT_JS, i)
        key = (
            shortcut_key(opener["shortcut"])
            if opener["shortcut"]
            else ("ArrowDown" if opener["combobox"] else "Enter")
        )
        if opener["shortcut"]:
            pointer.blur(page)
        page.keyboard.press(key)
        started = page.evaluate(records.STARTED_JS)
        if started["motion"] != records.NO_MOTION:
            changes.append({"label": opener["label"], "state": "keyboard", **started})
        page.keyboard.press("Escape")
        if page.evaluate(records.STILL_OPEN_JS, i):
            page.evaluate(records.OPENER_AT_JS, i)
            page.keyboard.press(key)
        _settle(page)
    faults = records.frequent_faults(changes, v)
    return {"frequent": records.Answer(faults, bool(changes), None)}


def slow_update_check(open_page, at, values, phone):
    page = open_page(at.viewport_size, init=[records.SLOW_INIT])
    _settle(page)
    got = page.evaluate(records.with_label(records.SLOW_JS, page_reading.LABEL_JS))
    faults = records.slow_update_faults(got)
    if got["unread"] and not faults:
        why = f"cannot read the stylesheet(s) {', '.join(got['unread'])}"
        return {"slow-update": records.Answer(None, False, why)}
    return {"slow-update": records.Answer(faults, got["any"], None)}


FirstLoad = collections.namedtuple(
    "FirstLoad", "page read last answer advance", defaults=(None,)
)


def motion_base_load(open_page, at, values, phone):
    def opened(**how):
        return open_page(at.viewport_size, init=[motion_access.LOG_INIT], **how)

    # #1111
    instead = "the page's scripts are not judged under reduced motion"
    page = _open_clocked(opened, instead, extra={"reduced_motion": "reduce"})
    if page:

        def advance(ms, stride=0):
            page.evaluate(ADVANCE_JS, [ms, stride])

    else:
        page, advance = opened(extra={"reduced_motion": "reduce"}), None

    def last(p):
        return p.evaluate(
            records.with_label(motion_access.BASE_RULES_JS, page_reading.LABEL_JS),
            page_reading.REWRITE_FRAMES,
        )

    def answer(got):
        absent = [r["selector"] for r in got["rules"] if r["absent"]]
        if absent:
            again = opened()
            motion_access.sweep(again, SETTLE_MS)
            present = again.evaluate(motion_access.PRESENT_JS, absent)
            gated = {s for s, there in zip(absent, present, strict=True) if there}
            got["rules"] = [r for r in got["rules"] if r["selector"] not in gated]
        why = [
            f"cannot {verb} {', '.join(names)}"
            for verb, names in (
                ("read the stylesheet(s)", got["unread"]),
                ("match the selector(s)", got["odd"]),
            )
            if names
        ]
        if not advance:
            got["scripted"] = []
            why.append(f"its scripts' moves are not judged: {HUNG_LOADING}")
        faults = motion_access.base_faults(got)
        seen = got["any"] or bool(faults)
        return {"motion-base": records.Answer(faults, seen, "; ".join(why) or None)}

    return FirstLoad(page, lambda p: None, last, answer, advance)


class BadSelectorError(Exception):
    pass


def loop_end_load(open_page, at, values, phone):
    v = values["loop-end"]
    named = at.brief.get("loop")
    page = open_page(at.viewport_size, init=[motion_access.LOG_INIT])
    if named and not page.evaluate(
        "(s) => { try { document.querySelector(s); return true; } catch (e) { return false; } }",
        named,
    ):
        raise BadSelectorError(named)

    def read(p):
        p.evaluate(motion_access.LOOPS_JS)

    def answer(_):
        loops = page.evaluate(
            records.with_label(motion_access.LOOPS_END_JS, page_reading.LABEL_JS),
            [
                v["most"] * 1000,
                motion_access.LOOPS_CAP,
                motion_access.STOPPED_MS,
                named,
                at.parts.get("carousel"),
            ],
        )
        carousel = [loop["label"] for loop in loops if loop["inCarousel"]]
        loops = [loop for loop in loops if not loop["inCarousel"]]
        untested = [loop["label"] for loop in loops if loop["untested"]]
        why = []
        if carousel:
            why.append(
                f"{page_reading.listed(carousel)} in the carousel, which vault.carousel-timing times"
            )
        if untested:
            why.append(
                f"{page_reading.listed(untested)} not tried off screen or in a hidden tab, past the first {motion_access.LOOPS_CAP} long loops"
            )
        faults = motion_access.loop_faults(loops, v)
        return {"loop-end": records.Answer(faults, bool(loops), "; ".join(why) or None)}

    return FirstLoad(page, read, read, answer)


def _matched(entered, how):
    asked = [entered, "reduced_motion" in how.get("extra", {})]
    return lambda page: page.evaluate(motion_access.MATCHED_JS, asked)


def entrance_load(open_page, at, values, phone):
    asked = [
        page_reading.REWRITE_FRAMES,
        motion_access.ENTRANCE_RUNS,
        at.parts.get("carousel"),
    ]
    page = open_page(at.viewport_size, init=[motion_access.LOG_INIT])

    def read(p):
        p.evaluate(motion_access.ENTRANCES_JS, asked)

    def last(p):
        read(p)
        return p.evaluate(
            records.with_label(motion_access.ENTERED_JS, page_reading.LABEL_JS)
        )

    def answer(entered):
        if not entered:
            return {"entrance": records.Answer([], False, None)}
        faults, why = [], []
        shown = "leave it visible in the base styles, and let only the code that plays its entrance set the hidden start"
        replays = (
            ("with script off", {"extra": {"java_script_enabled": False}}, shown),
            (
                "with every animation and transition removed",
                {"init": [motion_access.NO_MOTION_INIT, motion_access.LOG_INIT]},
                shown,
            ),
            (
                "under reduced motion",
                {
                    "extra": {"reduced_motion": "reduce"},
                    "init": [motion_access.LOG_INIT],
                },
                "show the part when the entrance is skipped",
            ),
        )
        read = motion_access.sweep_together(
            (
                (open_page(at.viewport_size, **how), _matched(entered, how))
                for _, how, _ in replays
            ),
            SETTLE_MS,
        )
        for (when, _, fix), got in zip(replays, read, strict=True):
            short, absent = motion_access.entrance_faults(entered, got, when, fix)
            faults += short
            if absent:
                why.append(
                    f"{page_reading.listed(absent)} cannot be found on the page {when}"
                )
        return {"entrance": records.Answer(faults, True, "; ".join(why) or None)}

    return FirstLoad(page, read, last, answer)


RUNS = {
    "native-scroll": native_scroll_check,
    "parallax": parallax_check,
    "replay": parallax_check,
    "carousel": carousel_check,
    "flash": flash_check,
    "drag-release": drag_check,
    "frequent": frequent_check,
    "slow-update": slow_update_check,
    "motion-base": motion_base_load,
    "flicker": flash_check,
    "loop-end": loop_end_load,
    "entrance": entrance_load,
}


# #1095
FILMED = {flash_check}


# #1066
SWEPT = (motion_base_load, entrance_load, loop_end_load)


def swept_answers(open_page, at, values, phone, *, checks):
    openers = [Opener(open_page.browser, at) for _ in checks]
    answers = []

    def loads():
        for check, opener in zip(checks, openers, strict=True):
            page, read, last, answer, advance = check(opener, at, values, phone)
            answers.append(answer)
            yield page, read, last, advance

    got = {}
    try:
        read_back = motion_access.sweep_together(loads(), SETTLE_MS)
        for answer, last, opener in reversed(
            list(zip(answers, read_back, openers, strict=True))
        ):
            got.update(answer(last))
            opener.close()
    finally:
        for opener in openers:
            opener.close()
    return got


def grouped(checks):
    swept = [check for check in SWEPT if check in checks]
    rest = [check for check in checks if check not in SWEPT]
    return ([functools.partial(swept_answers, checks=swept)] if swept else []) + rest


def film_beside(film, others, jobs, take):
    slots = take(1, runner.RECORD_BROWSER_MB) if film and jobs > 1 else []

    def filming_in_its_slot():
        try:
            return film()
        finally:
            for slot in slots:
                slot.close()

    with concurrent.futures.ThreadPoolExecutor(1) as pool:
        filming = pool.submit(filming_in_its_slot) if film else None
        if filming and not slots:
            filming.result()
        answered = others(jobs - len(slots))
    return (filming.result() if filming else []) + answered


def run_records(at, launch=None):
    phone = (conditions.PHONE_WIDTH, conditions.HEIGHTS[0], conditions.PHONE)
    values = {line.mode: line.value for line in at.lines}
    out, checks = {}, {}
    for mode in values:
        why = records.missing(mode, at.parts)
        if why:
            out[mode] = records.Answer(None, False, why)
        else:
            checks[RUNS[mode]] = None

    def share(browser, mine, step):
        open_page = Opener(browser, at)
        got = []
        try:
            for check in mine:
                got.append(check(open_page, at, values, phone))
                open_page.close()
                step()
        finally:
            open_page.close()
        return got

    filmed = [check for check in checks if check in FILMED]
    together = [check for check in checks if check not in FILMED]

    def film():
        with conditions.chromium(at, args=stepped.ARGS) as browser:
            return share(browser, filmed, lambda: None)

    def others(jobs):
        with conditions.chromium(at, launch=launch) as browser:
            return runner.spread_records(
                browser,
                grouped(together),
                share,
                jobs=jobs,
                args=launch.args if launch else (),
                tick=progress.Progress("flow").tick,
            )

    for got in film_beside(
        film if filmed else None,
        others,
        at.jobs if together else 1,
        runner.extra_slots,
    ):
        out.update(got)
    return out


def records_main(at, launch=None):
    when, json_path = answers_file.start(at.out, "motion.json")
    importlib.import_module("numpy")
    importlib.import_module("PIL")
    try:
        got, code = runner.run_browser(
            lambda: run_records(at, launch),
            at.timeout,
            at.url,
            (
                f"cannot check {at.url}, because this page:",
                "No motion record is answered.",
            ),
        )
    except BadSelectorError as exc:
        print(
            f"check-flow.py: --brief loop= is not a CSS selector: {exc}",
            file=sys.stderr,
        )
        return 2
    if code:
        return code
    answer = records.answers(at.lines, got)
    by_record = {}
    for line in at.lines:
        rec = by_record.setdefault(
            line.id, {"answer": answer[line.id], "faults": [], "not_judged": []}
        )
        mode_answer = got[line.mode]
        rec["faults"] += mode_answer.faults or []
        if mode_answer.unmet:
            rec["not_judged"].append(f"{line.mode}: {mode_answer.unmet}")
    answers_file.write(
        json_path,
        at.url,
        when,
        answers={rid: rec["answer"] for rid, rec in by_record.items()},
        table=at.table,
        records=by_record,
    )
    lines = [f"motion records, by {at.table}'s lines:"]
    for rid, rec in by_record.items():
        lines.append(f"  {rid}: {rec['answer']}")
        lines += [
            f"    - {f['subject']}: {f['detail']}. Fix: {f['fix']}."
            for f in rec["faults"]
        ]
        lines += [f"    - not judged, {why}" for why in rec["not_judged"]]
    lines.append(f"wrote {json_path}")
    print("\n".join(lines))
    print(conditions.shown_line(at))
    return 1 if any(a.faults for a in got.values()) else 0


def parse(argv):
    p = argparse.ArgumentParser(
        prog="check-flow.py",
        description="Measure the pauses, jolts, jumps and speed steps in a page's WAAPI motion and path morphs.",
    )
    p.add_argument("url", help="an http(s) URL, or a local HTML file")
    p.add_argument(
        "--out",
        required=True,
        metavar="DIR",
        help="where speed.svg, flow.json and any morph.svg go",
    )
    p.add_argument("--fps", type=int, default=pace.FPS)
    p.add_argument("--pause-ms", type=int, default=pace.PAUSE_MS, metavar="MS")
    p.add_argument(
        "--jolt-ratio",
        type=float,
        metavar="R",
        help="one jolt line at every move length, in place of the line that falls as a move lengthens",
    )
    p.add_argument(
        "--view-cm",
        type=float,
        default=pace.VIEW_CM,
        metavar="CM",
        help="the viewer's distance from the screen, which sets the slowest box speed that counts as motion",
    )
    p.add_argument(
        "--quiet",
        type=int,
        default=QUIET_MS,
        metavar="MS",
        help="how long nothing new must start, from the page's first frame, before measuring",
    )
    p.add_argument("--wait", metavar="SELECTOR")
    p.add_argument("--timeout", type=int, default=runner.PLAY_TIMEOUT_MS, metavar="MS")
    p.add_argument("--viewport", default=conditions.DESKTOP, metavar="WxH")
    p.add_argument(
        "--records",
        action="store_true",
        help="answer the motion rule records check-flow.table names, in place of the flow measures",
    )
    p.add_argument(
        "--parts",
        dest="parts_file",
        metavar="FILE",
        help="with --records: the building session's parts declaration, for the records that read a part",
    )
    p.add_argument(
        "--brief",
        metavar="loop=SELECTOR",
        help="with --records: the loops the brief names, which may repeat without end",
    )
    p.add_argument(
        "--table", default=TABLE, metavar="FILE", help="with --records: the rule table"
    )
    runner.jobs_argument(p, "with --records: answer the records")
    conditions.add_date(p)
    at = p.parse_args(argv)
    if (
        at.fps < 1
        or not (at.jolt_ratio is None or 0 < at.jolt_ratio <= 1)
        or not at.view_cm > 0
    ):
        p.error(
            "--fps wants 1 or more, --jolt-ratio a number in (0, 1], --view-cm a number above 0"
        )
    at.viewport_size = conditions.size_arg(p, "--viewport", at.viewport)
    at.url = runner.page_url(p, at.url)
    if at.parts_file and not at.records:
        p.error("--parts goes with --records")
    loop = re.fullmatch(r"loop=(.*\S)", at.brief or "")
    if at.brief and not (at.records and loop):
        p.error("--brief wants loop=SELECTOR, and goes with --records")
    at.brief = {"loop": loop[1]} if loop else {}
    if at.records:
        try:
            with open(at.table, encoding="utf8") as fh:
                at.lines = records.parse_table(fh.read())
        except (OSError, records.TableError) as exc:
            p.error(f"{at.table}: {exc}")
        at.parts = {}
        if at.parts_file:
            probe = siblings.load(HERE, "probe.py")
            try:
                with open(at.parts_file, encoding="utf8") as fh:
                    at.parts = probe.merged_parts(fh.read())
            except (OSError, probe.DeclarationError) as exc:
                p.error(f"--parts {at.parts_file}: {exc}")
    return at


def main(argv, launch=None):
    at = parse(argv)
    if at.records:
        return records_main(at, launch)
    _, json_path = answers_file.start(at.out, "flow.json", "speed.svg", "morph.svg")
    sample, code = runner.run_browser(
        lambda: measure(at, launch),
        at.timeout,
        at.url,
        (
            f"cannot measure {at.url}. It measures Web Animations API motion and path morphs only, and this page:",
            "Check this page's flow by hand: the timeline table and a scrub at 0.25x.",
        ),
    )
    if code:
        return code
    result = pace.analyse(sample, at.pause_ms, at.jolt_ratio, at.view_cm, fps=at.fps)
    svg_path = os.path.join(at.out, "speed.svg")
    with open(svg_path, "w", encoding="utf8") as fh:
        fh.write(chart(sample, result, at.pause_ms))
    with open(json_path, "w", encoding="utf8") as fh:
        json.dump(
            {
                "url": at.url,
                "fps": at.fps,
                "pause_ms": at.pause_ms,
                "jolt_ratio": at.jolt_ratio,
                "view_cm": at.view_cm,
                "first_move_ms": sample["first"],
                "length_ms": sample["length"],
                "end_ms": sample["end"],
                "edges_ms": sorted(sample["edges"]),
                "pauses": result["pauses"],
                "jolts": result["jolts"],
                "jumps": result["jumps"],
                "unseen": result["unseen"],
                "steps": result["steps"],
                "times": sample["times"],
                "elements": sample["elements"],
            },
            fh,
        )
    morph_path = None
    if sample["morphs"]:
        morph_path = os.path.join(at.out, "morph.svg")
        with open(morph_path, "w", encoding="utf8") as fh:
            fh.write(morph_svg(sample["morphs"]))
    print(
        report(
            at,
            sample,
            result,
            svg_path=svg_path,
            json_path=json_path,
            morph_path=morph_path,
        )
    )
    print(conditions.shown_line(at))
    return (
        1
        if result["pauses"] or result["jolts"] or result["jumps"] or result["steps"]
        else 0
    )


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
