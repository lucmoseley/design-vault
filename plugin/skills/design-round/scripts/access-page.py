import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

details = siblings.load(HERE, "drive-details.py")
page_reading = siblings.load(HERE, "page-reading.py")
maths = siblings.load(HERE, "access-pixels.py")

# G183 asks 3:1 contrast between a link and the text around it:
# https://www.w3.org/WAI/WCAG22/Techniques/general/G183
LINK_RATIO = 3.0
# WCAG 2.5.8 sets a pointer target's minimum at 24 by 24 CSS px:
# https://www.w3.org/TR/WCAG22/#target-size-minimum
MIN_TARGET = 24
BOLD_CUE = 600  # guess, #501
WRAP, WRAPPERS = 12, 3  # guess, #501
FOCUS_REACH = 8  # guess, #501
OPAQUE = 0.9  # guess, #501
# WCAG 2.2.2 covers moving content that starts automatically and lasts more than five seconds:
# https://www.w3.org/TR/WCAG22/#pause-stop-hide
LONG_MS = 5000
PAUSE_TRIES = 6  # guess, #501
# Frames a pause control has to hold still in before it counts as moving (#536): a guess.
PAUSE_FRAMES = 10
# Frames since the page last asked for one in which its frame loop counts as running (#545): a guess.
PAGE_LOOP_FRAMES = 2
ACT_EVENTS = (
    "click",
    "dblclick",
    "mousedown",
    "mouseup",
    "pointerdown",
    "pointerup",
    "touchstart",
    "touchend",
)
REACT_PROPS = (
    "onClick",
    "onDoubleClick",
    "onMouseDown",
    "onMouseUp",
    "onPointerDown",
    "onPointerUp",
    "onTouchStart",
    "onTouchEnd",
)
DATE_PARTS = 6  # measured 6 Tab stops in a datetime-local, #501

ROOTS_JS = r"""
const openRoots = () => {
  const roots = [document];
  for (let i = 0; i < roots.length; i++)
    for (const el of roots[i].querySelectorAll('*')) if (el.shadowRoot) roots.push(el.shadowRoot);
  return roots;
};
"""

ACTION_ROLES = (
    "button",
    "link",
    "checkbox",
    "radio",
    "switch",
    "tab",
    "menuitem",
    "menuitemcheckbox",
    "menuitemradio",
    "option",
    "treeitem",
    "combobox",
    "slider",
    "spinbutton",
    "scrollbar",
    "textbox",
    "searchbox",
)
NAMED_TARGET = ", ".join(
    (
        "a[href]",
        "button",
        "input:not([type=hidden])",
        "select",
        "textarea",
        "summary",
        "[onclick]",
        *(f"[role={role}]" for role in ACTION_ROLES),
    )
)
# A tree's child items sit in a group inside their parent item:
# https://www.w3.org/WAI/ARIA/apg/patterns/treeview/
TREE_JS = r"""
const inChildGroup = (inner, outer) => {
  if (!inner.matches('[role=treeitem]') || !outer.matches('[role=treeitem]')) return false;
  const group = inner.parentElement.closest('[role=group]');
  return !!group && group !== outer && outer.contains(group);
};
"""

CUE_JS = (
    details.HOLDS_JS
    + page_reading.LUM_JS
    + ROOTS_JS
    + TREE_JS
    + r"""
const inScope = (node) => !window.__scope || window.__scope.some((d) => holds(d, node));
const css = (el) => getComputedStyle(el);
const badSelectors = (list) => list.filter((s) => { try { document.querySelector(s); return false; } catch (e) { return true; } });
const ink = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
const rgbaCache = new Map();
const rgba = (c) => {
  if (!rgbaCache.has(c)) {
    ink.clearRect(0, 0, 1, 1);
    ink.fillStyle = '#000';
    ink.fillStyle = c;
    ink.fillRect(0, 0, 1, 1);
    const [r, g, b, a] = ink.getImageData(0, 0, 1, 1).data;
    rgbaCache.set(c, [r, g, b, a / 255]);
  }
  return rgbaCache.get(c);
};
const painted = (c) => rgba(c)[3] > 0;
const backdrop = (el) => {
  for (let e = el; e; e = e.parentElement) if (painted(css(e).backgroundColor)) return rgba(css(e).backgroundColor);
  return [255, 255, 255, 1];
};
const shadowed = (s) => s !== 'none' && s.split(/,(?![^(]*\))/).some((layer) => {
  const c = (layer.match(/rgba?\([^)]*\)/) || ['transparent'])[0];
  return painted(c) && /[1-9]/.test(layer.replace(c, ''));
});
const ringed = (cs) => shadowed(cs.boxShadow)
  || (cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) > 0 && painted(cs.outlineColor));
const bold = (cs) => parseInt(cs.fontWeight, 10) >= BOLD_CUE;
const italic = (cs) => cs.fontStyle !== 'normal';
const textBesideOf = (a) => {
  const block = blockOf(a);
  for (let e = a.parentElement; e && e !== block; e = e.parentElement)
    if ([...e.childNodes].some((n) => n.nodeType === Node.TEXT_NODE && /\S/.test(n.data))) return e;
  return block;
};
const cued = (a) => {
  const parent = css(textBesideOf(a));
  return [a, ...a.querySelectorAll('*')].some((e) => {
    const cs = css(e);
    return (/underline|overline/.test(cs.textDecorationLine) && painted(cs.textDecorationColor)) ||
      (parseFloat(cs.borderBottomWidth) > 0 && !/none|hidden/.test(cs.borderBottomStyle) && painted(cs.borderBottomColor)) ||
      ringed(cs) ||
      (painted(cs.backgroundColor) && backdrop(e).join() !== backdrop(e.parentElement).join()) || cs.backgroundImage !== 'none' ||
      bold(cs) !== bold(parent) || italic(cs) !== italic(parent);
  });
};
const contrast = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
const DATED = /^(date|datetime-local|month|week|time)$/;
const NAMED_TARGET = NAMED_TARGET_JSON;
const TARGET = NAMED_TARGET + ', [tabindex]:not([tabindex="-1"])';
// checkVisibility() is false for an element with no box, display: contents included, though that one draws what it holds:
// https://drafts.csswg.org/cssom-view-1/#dom-element-checkvisibility
const shown = (node) => {
  if (css(node.nodeType === 1 ? node : node.parentElement).visibility !== 'visible') return false;
  let n = node;
  while (n.nodeType !== 1 || css(n).display === 'contents') {
    const holder = n.parentElement;
    if (shutIn(holder, n) || css(holder).contentVisibility === 'hidden') return false;
    n = holder;
  }
  return n.checkVisibility({ opacityProperty: true });
};
const drawsOwnText = (el) => [...el.childNodes].some((n) => n.nodeType === 3 && /\S/.test(n.data) && shown(n));
const shutBy = (el) => {
  for (let e = el; e.parentElement; e = e.parentElement) if (shutIn(e.parentElement, e) && shown(e.parentElement)) return e.parentElement;
  return null;
};
const opacity = (el) => { let o = 1; for (let e = el; e && e.nodeType === 1; e = e.parentElement) o *= parseFloat(css(e).opacity); return o; };
const ancestorsOf = (el) => { const out = []; for (let e = el.parentElement; e && e !== document.body; e = e.parentElement) out.push(e); return out; };
const disabled = (el) => !!el.closest(':disabled, [aria-disabled="true"]');
const box = (r) => [r.left, r.top, r.right, r.bottom];
const meet = (a, b) => [Math.max(a[0], b[0]), Math.max(a[1], b[1]), Math.min(a[2], b[2]), Math.min(a[3], b[3])];
// guess, #501
const DRAWN_PX = 2;
const empty = (r) => r[2] - r[0] < DRAWN_PX || r[3] - r[1] < DRAWN_PX;
const stillMotion = () => {
  const live = document.getAnimations().filter((a) => a.playState === 'running' || a.playState === 'paused');
  const endless = (a) => a.effect && a.effect.getComputedTiming().iterations === Infinity;
  for (const a of live) if (!endless(a)) a.finish();
  const held = live.filter(endless).map((a) => [a, a.currentTime, a.playState]);
  for (const [a] of held) a.cancel();
  return () => {
    for (const [a, t, state] of held) {
      a.currentTime = t;
      if (state === 'running') a.play();
    }
  };
};
const onScreen = (el) => shown(el) && !empty(box(el.getBoundingClientRect()));
const clips = (cs) => cs.overflowX !== 'visible' || cs.overflowY !== 'visible' || cs.clipPath !== 'none' || cs.clip !== 'auto';
const contentBox = (el) => {
  const r = el.getBoundingClientRect(), cs = css(el), px = (k) => parseFloat(cs[k]);
  return [r.left + px('borderLeftWidth') + px('paddingLeft'), r.top + px('borderTopWidth') + px('paddingTop'),
    r.right - px('borderRightWidth') - px('paddingRight'), r.bottom - px('borderBottomWidth') - px('paddingBottom')];
};
const focused = () => {
  let el = document.activeElement;
  while (el && el.shadowRoot && el.shadowRoot.activeElement) el = el.shadowRoot.activeElement;
  return el;
};
const finished = (animations) => {
  for (const a of animations) {
    try { if (a.effect.getComputedTiming().endTime !== Infinity) a.finish(); } catch (e) {}
  }
};
const settled = async () => {
  finished(openRoots().flatMap((r) => r.getAnimations()));
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
};
const blockOf = (el) => {
  for (let e = el; e; e = e.parentElement) { const d = css(e).display; if (d !== 'inline' && d !== 'contents') return e; }
  return document.body;
};
const inText = (el) => {
  if (css(el).display !== 'inline') return false;
  const block = blockOf(el);
  const around = document.createTreeWalker(block, NodeFilter.SHOW_TEXT);
  for (let n = around.nextNode(); n; n = around.nextNode()) {
    const holder = n.parentElement.closest(TARGET);
    // A tree item or a text box holds running text, a link in it included.
    const running = !holder || (holder !== el && holder.contains(el) && holder.matches('[role=treeitem], [role=textbox]'));
    if (/\S/.test(n.data) && running && blockOf(n.parentElement) === block) return true;
  }
  return false;
};
// guess, #501
const FINDABLE = 0.5;
const pointerTargets = (skip) => [...document.querySelectorAll(TARGET)].filter((el) => {
  if (!shown(el) || disabled(el) || skip(el)) return false;
  const r = el.getBoundingClientRect();
  return r.width >= FINDABLE && r.height >= FINDABLE && r.right > 0 && r.bottom > 0;
});
// #421
const restingStops = () => {
  const shownByFocus = (el) => {
    el.focus({ preventScroll: true });
    finished(el.getAnimations({ subtree: true }));
    const on = drawnOnPage(el);
    el.blur();
    finished(el.getAnimations({ subtree: true }));
    return on;
  };
  const atRest = (el) => {
    const r = box(el.getBoundingClientRect());
    return (r[2] - r[0] < DRAWN_PX && r[3] - r[1] < DRAWN_PX) || (!drawnOnPage(el) && shownByFocus(el));
  };
  return [...document.querySelectorAll(TARGET)]
    .filter((el) => el.tabIndex >= 0 && el.getClientRects().length && shown(el) && !disabled(el) && atRest(el));
};
const clipTo = (r, e) => {
  const cs = css(e), q = box(e.getBoundingClientRect()), shape = cs.clipPath !== 'none' || cs.clip !== 'auto';
  const across = shape || cs.overflowX !== 'visible', down = shape || cs.overflowY !== 'visible';
  return meet(r, [across ? q[0] : -Infinity, down ? q[1] : -Infinity, across ? q[2] : Infinity, down ? q[3] : Infinity]);
};
const holderOf = (e) => {
  const { position } = css(e);
  if (position === 'fixed') return null;
  let p = e.parentElement;
  if (position === 'absolute') while (p && css(p).position === 'static') p = p.parentElement;
  return p;
};
// #1100
const passesToViewport = (e) => {
  if (e !== document.body) return e === document.documentElement;
  const root = css(document.documentElement);
  return root.overflowX === 'visible' && root.overflowY === 'visible'
    && [root, css(e)].every((cs) => cs.contain === 'none' && !/size/.test(cs.containerType) && cs.contentVisibility === 'visible');
};
const boxesFrom = (first) => {
  const out = [];
  for (let e = first; e && !passesToViewport(e); e = holderOf(e)) out.push(e);
  return out;
};
const visiblePart = (el, r, within = clipTo) => {
  for (const e of boxesFrom(el))
    if (clips(css(e))) r = within(r, e);
  return r;
};
const scrollsX = (e) => e.scrollWidth > e.clientWidth && /auto|scroll/.test(css(e).overflowX);
const scrollsY = (e) => e.scrollHeight > e.clientHeight && /auto|scroll/.test(css(e).overflowY);
const scrolls = (e) => scrollsX(e) || scrollsY(e);
const viewportScroller = () => document.scrollingElement || document.documentElement;
const scrollingBody = () => {
  const b = document.body;
  return b && !passesToViewport(b) && scrolls(b) ? b : null;
};
const bodyCarrying = (el) => {
  const b = scrollingBody();
  return b && scrollersOf(el).includes(b) ? b : null;
};
const pageExtent = (el) => {
  const doc = viewportScroller(), b = bodyCarrying(el);
  const own = [-scrollX, -scrollY, doc.scrollWidth - scrollX, doc.scrollHeight - scrollY];
  if (!b) return own;
  const held = alongBox([-Infinity, -Infinity, Infinity, Infinity], b, contentSpan);
  return own.map((edge, i) => (i < 2 ? Math.min : Math.max)(edge, held[i]));
};
const drawnOnPage = (el) => !empty(meet(box(el.getBoundingClientRect()), pageExtent(el)));
const maxScrollDown = (el) => {
  const b = bodyCarrying(el);
  return Math.max(0, viewportScroller().scrollHeight - innerHeight) + (b ? b.scrollHeight - b.clientHeight : 0);
};
const pageAt = () => {
  const b = scrollingBody();
  return [scrollX + (b ? b.scrollLeft : 0), scrollY + (b ? b.scrollTop : 0)];
};
const scrollPage = (left, top) => {
  scrollTo({ left, top, behavior: 'instant' });
  scrollingBody()?.scrollTo({ left: left - scrollX, top: top - scrollY, behavior: 'instant' });
};
const scrollersOf = (el) => boxesFrom(el instanceof Element ? holderOf(el) : el.parentElement).filter(scrolls);
// #1063
const runsLeft = (cs) => (cs.direction === 'rtl') !== (/flex/.test(cs.display) && cs.flexDirection === 'row-reverse');
const runsUp = (cs) => /flex/.test(cs.display) && cs.flexDirection === 'column-reverse';
const contentSpan = (a, b, edge, scrolled, whole, shows, back) => {
  const start = edge - scrolled - (back ? whole - shows : 0);
  return [Math.max(a, start), Math.min(b, start + whole)];
};
const slidIn = (from, to, edge, scrolled, whole, shows, back) => {
  const [a, b] = contentSpan(from, to, edge, scrolled, whole, shows, back);
  const size = Math.min(b - a, shows), at = Math.min(Math.max(a, edge), edge + shows - size);
  return b > a ? [at, at + size] : [a, a];
};
const alongBox = (r, e, along) => {
  const q = box(e.getBoundingClientRect()), cs = css(e);
  const [l, right] = scrollsX(e)
    ? along(r[0], r[2], q[0] + e.clientLeft, e.scrollLeft, e.scrollWidth, e.clientWidth, runsLeft(cs))
    : [Math.max(r[0], q[0]), Math.min(r[2], q[2])];
  const [t, bottom] = scrollsY(e)
    ? along(r[1], r[3], q[1] + e.clientTop, e.scrollTop, e.scrollHeight, e.clientHeight, runsUp(cs))
    : [Math.max(r[1], q[1]), Math.min(r[3], q[3])];
  return [l, t, right, bottom];
};
const ridden = (node, r) => (node ? boxfuls(node, r).map((part) => riding(node, part)) : []);
const wholeInBox = (el) => !cutByScroll(el.parentElement, box(el.getBoundingClientRect()));
const broughtIn = (r, e) => (scrolls(e) ? alongBox(r, e, slidIn) : clipTo(r, e));
const reachablePart = (el, r = box(el.getBoundingClientRect())) => visiblePart(el, r, broughtIn);
// guess, #1083
const ROUNDED_PX = 1; // ruling:R1083-1
const sizeOf = (r) => (empty(r) ? [0, 0] : [r[2] - r[0], r[3] - r[1]]);
const cutByScroll = (el, r) => {
  const seen = sizeOf(visiblePart(el, r));
  return sizeOf(reachablePart(el, r)).some((s, i) => s - seen[i] > ROUNDED_PX);
};
const nodeOf = (el) => (el instanceof Node ? el : el.parentElement);
const stickyBars = (s, el) => [...s.querySelectorAll('*')].filter((b) => {
  const cs = css(b);
  return cs.position === 'sticky' && !(parseInt(cs.zIndex, 10) < 0) && shown(b) && !b.contains(nodeOf(el));
});
const underBar = (el, r = box(el.getBoundingClientRect())) => scrollersOf(el).some((s) => stickyBars(s, el)
  .some((b) => !nodeOf(el).contains(b) && !empty(meet(r, visiblePart(b, box(b.getBoundingClientRect()))))));
const roomIn = (s, el) => {
  const b = s.getBoundingClientRect();
  const own = [b.left + s.clientLeft, b.top + s.clientTop, b.left + s.clientLeft + s.clientWidth, b.top + s.clientTop + s.clientHeight];
  let past = false;
  const room = visiblePart(s, own, (q, a) => {
    past ||= a !== s && scrolls(a);
    return past || a === s ? q : clipTo(q, a);
  });
  const clear = [...room];
  for (const bar of stickyBars(s, el)) {
    const cs = css(bar), r = bar.getBoundingClientRect();
    if (cs.top !== 'auto') clear[1] = Math.max(clear[1], own[1] + parseFloat(cs.top) + r.height);
    if (cs.bottom !== 'auto') clear[3] = Math.min(clear[3], own[3] - parseFloat(cs.bottom) - r.height);
    if (cs.left !== 'auto') clear[0] = Math.max(clear[0], own[0] + parseFloat(cs.left) + r.width);
    if (cs.right !== 'auto') clear[2] = Math.min(clear[2], own[2] - parseFloat(cs.right) - r.width);
  }
  return empty(clear) ? room : clear;
};
// #1090
const boxfuls = (el, r, drawn = [r]) => {
  const size = [Infinity, Infinity];
  let whole = null;
  visiblePart(el, r, (q, e) => {
    if (scrolls(e)) {
      const room = roomIn(e, el);
      if (scrollsX(e)) size[0] = Math.min(size[0], room[2] - room[0]);
      if (scrollsY(e)) size[1] = Math.min(size[1], room[3] - room[1]);
    }
    if (whole) return q;
    if (!scrolls(e)) return clipTo(q, e);
    return (whole = alongBox(q, e, contentSpan));
  });
  if (!whole || empty(whole) || size.some((side) => side < DRAWN_PX)) return [];
  const [across, down] = [0, 1].map((i) => {
    const lo = whole[i], hi = whole[i + 2], side = size[i];
    const n = hi - lo > side + ROUNDED_PX ? Math.ceil((hi - lo) / side) : 1;
    return Array.from({ length: n }, (_, k) => (n === 1 ? [lo, hi] : k < n - 1 ? [lo + k * side, lo + (k + 1) * side] : [hi - side, hi]));
  });
  if (across.length * down.length === 1) return [];
  return down.flatMap(([t, b]) => across.map(([l, right]) => [l, t, right, b]))
    .filter((part) => drawn.some((d) => !empty(meet(part, d))) && !empty(reachablePart(el, part)));
};
const outOfView = (el, r) => cutByScroll(el, r) || underBar(el, r);
const needsScroll = (el, r) => outOfView(el, r) || boxfuls(el, r).length > 0;
const standIn = (el, rect) => ({ parentElement: el, closest: (s) => el.closest(s), getBoundingClientRect: rect });
const spanOf = (rects) => {
  const [l, t, r, b] = [0, 1, 2, 3].map((i) => (i < 2 ? Math.min : Math.max)(...rects.map((q) => q[i])));
  return new DOMRect(l, t, r - l, b - t);
};
const riding = (el, r) => {
  const origin = () => { const b = el.getBoundingClientRect(); return [b.left - el.scrollLeft, b.top - el.scrollTop]; };
  const was = origin();
  return standIn(el, () => {
    const now = origin();
    return new DOMRect(r[0] + now[0] - was[0], r[1] + now[1] - was[1], r[2] - r[0], r[3] - r[1]);
  });
};
""".replace("NAMED_TARGET_JSON", json.dumps(NAMED_TARGET))
)


def text_css(fill):
    return f"""
*, *::before, *::after, *::placeholder, *::marker {{
  -webkit-text-fill-color: {fill} !important; text-shadow: none !important;
  text-decoration-color: transparent !important; -webkit-text-stroke-width: 0 !important;
  caret-color: transparent !important; resize: none !important;
}}
"""


def page_js(body):
    consts = (
        f"const MIN_TARGET = {MIN_TARGET}, PX_SLACK = {maths.PX_SLACK}, BOLD_CUE = {BOLD_CUE}, WRAP = {WRAP}, "
        f"LINK_RATIO = {LINK_RATIO}, WRAPPERS = {WRAPPERS}, FOCUS_REACH = {FOCUS_REACH}, LONG_MS = {LONG_MS}, "
        f"PAUSE_TRIES = {PAUSE_TRIES}, PAUSE_FRAMES = {PAUSE_FRAMES}, PAGE_LOOP_FRAMES = {PAGE_LOOP_FRAMES}, "
        f"OPAQUE = {OPAQUE}, DATE_PARTS = {DATE_PARTS}, ACT_EVENTS = {json.dumps(ACT_EVENTS)}, REACT_PROPS = {json.dumps(REACT_PROPS)};\n"
    )
    return consts + CUE_JS + body


def labelled_js(body):
    return page_js(page_reading.LABEL_JS + body)


PHASES = (0, 0.25, 0.5, 0.75)  # guess, #685
LOOPS_JS = (
    "() => {"
    + ROOTS_JS
    + r"""
  window.__phased = [...new Set(openRoots().flatMap((r) => r.getAnimations()))]
    .filter((a) => a.effect && a.playState === 'running' && a.effect.getComputedTiming().endTime === Infinity)
    .map((a) => [a, a.playbackRate, a.currentTime, a.effect.getTiming().easing]);
  const COLOUR = /colou?r|background|fill|stroke|opacity|filter|shadow|^--/i;
  const offsets = window.__phased.flatMap(([a]) => {
    const frames = a.effect.getKeyframes ? a.effect.getKeyframes() : [];
    return frames.some((f) => Object.keys(f).some((k) => COLOUR.test(k))) ? frames.map((f) => f.computedOffset) : [];
  });
  return { count: window.__phased.length, offsets };
}
"""
)
# animations="disabled" skips a playbackRate 0 animation:
# https://github.com/microsoft/playwright/blob/v1.66.1/packages/playwright-core/src/server/screenshotter.ts
PHASE_JS = r"""
(phase) => {
  if (phase === null) {
    for (const [a, rate, at, easing] of window.__phased ?? []) {
      if (easing !== 'linear') a.effect.updateTiming({ easing });
      a.currentTime = at;
      a.playbackRate = rate;
    }
    delete window.__phased;
    return;
  }
  for (const [a, , , easing] of window.__phased) {
    if (easing !== 'linear') a.effect.updateTiming({ easing: 'linear' });
    const { delay, iterationStart, direction } = a.effect.getTiming(), { duration } = a.effect.getComputedTiming();
    a.playbackRate = 0;
    if (!(duration > 0)) {
      a.currentTime = delay;
      continue;
    }
    const at = direction === 'reverse' ? (1 - phase) % 1 : phase;
    let n = Math.max(0, Math.ceil(iterationStart - at - delay / duration));
    if ((direction === 'alternate' && n % 2) || (direction === 'alternate-reverse' && !(n % 2))) n++;
    a.currentTime = delay + (n + at - iterationStart) * duration;
  }
}
"""


def held_phases(page):
    try:
        loops = page.evaluate(LOOPS_JS)
        if not loops["count"]:
            return
        for phase in sorted({*PHASES, *(o % 1 for o in loops["offsets"])}):
            page.evaluate(PHASE_JS, phase)
            yield phase
    finally:
        page.evaluate(PHASE_JS, None)


def phases_or_none(page):
    held = False
    for phase in held_phases(page):
        held = True
        yield phase
    if not held:
        yield None


def page_now(page):
    return page.evaluate("() => performance.now()")


class WallClock:
    origin_js = "0"
    page_scripts = ()

    def install(self, context):
        pass

    def now(self, page):
        return time.monotonic() * 1000

    def wait(self, page, ms):
        page.wait_for_timeout(max(0, ms))

    def origin(self, page):
        return 0


WALL = WallClock()
CLOCK = WALL  # #732


def clock(context):
    return getattr(context, "access_clock", WALL)
