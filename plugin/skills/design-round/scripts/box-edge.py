import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

page_shot = siblings.load(HERE, "page-shot.py")
maths = siblings.load(HERE, "access-pixels.py")
colour_space = siblings.load(
    HERE, os.path.join("..", "..", "design-project", "scripts", "colour_space.py")
)

# guess, #937: a box placed off the pixel grid blends into the pixels either side of its edge
OUTSIDE, INSIDE = 2, 2
# guess, #937
RETRIES = 3

HIDE_CSS = """
[data-box-edge] *, [data-box-edge] *::before, [data-box-edge] *::after,
[data-box-edge="bare"]::before, [data-box-edge="bare"]::after,
[data-box-edge="cover"] { visibility: hidden !important; }
"""

UNMARK_JS = r"""
() => {
  const held = window.__boxEdge;
  if (!held) return;
  for (const { el, style } of held.marked) {
    delete el.dataset.boxEdge;
    if (style === null) el.removeAttribute('style'); else el.style.cssText = style;
  }
  held.marked = [];
}
"""

PICK_JS = r"""
([pending, css]) => {
  const root = document.documentElement, els = window.__textBoxes, of = (el) => getComputedStyle(el);
  if (!window.__boxEdge) {
    const sheet = new CSSStyleSheet();
    sheet.replaceSync(css);
    document.adoptedStyleSheets.push(sheet);
    window.__boxEdge = { marked: [], scrolled: new Map() };
  }
  const held = window.__boxEdge;
  const spans = (el, pseudo) => {
    const s = getComputedStyle(el, pseudo), r = el.getBoundingClientRect();
    return !['none', 'normal'].includes(s.content) && parseFloat(s.width) >= r.width / 2 && parseFloat(s.height) >= r.height / 2; // ruling:R937-2
  };
  const paints = (el) => {
    const s = of(el);
    return !/^rgba\(.*, 0\)$/.test(s.backgroundColor) || s.backgroundImage !== 'none' || parseFloat(s.borderLeftWidth) > 0 || s.boxShadow !== 'none' ||
      spans(el, '::before') || spans(el, '::after');
  };
  const scrollers = (el) => {
    const out = [];
    for (let e = el.parentElement; e && e !== root; e = e.parentElement)
      if (of(e).overflowY !== 'visible' && !(e === document.body && of(root).overflowY === 'visible')) out.push(e);
    return out;
  };
  held.rowsOf = (el) => {
    const r = el.getBoundingClientRect(), third = r.height / 3, clips = scrollers(el).map((e) => e.getBoundingClientRect());
    const top = Math.max(r.top + third, ...clips.map((c) => c.top)), bottom = Math.min(r.bottom - third, ...clips.map((c) => c.bottom));
    return { left: Math.round(r.left), top, bottom, whole: bottom - top >= third - 1 };
  };
  const mark = (el, as) => {
    held.marked.push({ el, style: el.getAttribute('style') });
    el.dataset.boxEdge = as;
  };
  const uncover = (el, rows) => {
    for (const share of [1 / 4, 1 / 2, 3 / 4])
      for (const e of document.elementsFromPoint(rows.left + 1, rows.top + (rows.bottom - rows.top) * share)) {
        if (e.contains(el) || el.contains(e)) break;
        let fixed = e;
        while (fixed && of(fixed).position !== 'fixed') fixed = fixed.parentElement;
        if (fixed && !fixed.contains(el) && !fixed.dataset.boxEdge) mark(fixed, 'cover');
      }
  };
  const drawn = pending.filter((i) => paints(els[i]));
  if (!drawn.length) return { rest: [], picked: [] };
  const first = els[drawn[0]];
  if (!held.rowsOf(first).whole) {
    for (const e of [root, ...scrollers(first)]) if (!held.scrolled.has(e)) held.scrolled.set(e, [e.scrollTop, e.scrollLeft]);
    first.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'instant' });
    for (const [e, [, x]] of held.scrolled) e.scrollTo({ left: x, behavior: 'instant' });
  }
  const { left } = held.rowsOf(first), picked = [], rest = [];
  for (const i of drawn) {
    const el = els[i], rows = held.rowsOf(el);
    if (el !== first && (!rows.whole || rows.left !== left || picked.some((p) => els[p.index].contains(el) || el.contains(els[p.index])))) rest.push(i);
    else picked.push({ index: i, ...rows });
  }
  held.places = picked.map(({ index, left, top }) => [els[index], left, top]);
  for (const p of picked) uncover(els[p.index], p);
  for (const p of picked) mark(els[p.index], 'drawn');
  const wide = Math.max(root.scrollWidth, document.body.scrollWidth), tall = Math.max(root.scrollHeight, document.body.scrollHeight);
  return { rest, picked: picked.map((p) => ({ index: p.index, left: p.left + Math.round(scrollX), top: Math.ceil(p.top + scrollY), bottom: Math.floor(p.bottom + scrollY) }))
    .filter((p) => p.left < wide && p.top >= 0 && p.bottom <= tall && p.bottom > p.top) };
}
"""

BARE_JS = r"""
() => {
  for (const { el } of window.__boxEdge.marked) {
    if (el.dataset.boxEdge !== 'drawn') continue;
    el.dataset.boxEdge = 'bare';
    for (const [name, value] of [['background', 'none'], ['border-color', 'transparent'], ['border-image', 'none'], ['box-shadow', 'none']])
      el.style.setProperty(name, value, 'important');
  }
}
"""

MOVED_JS = r"""
() => window.__boxEdge.places.some(([el, left, top]) => { const at = window.__boxEdge.rowsOf(el); return at.left !== left || at.top !== top; })
"""

UNSCROLL_JS = r"""
() => {
  for (const [el, [top, left]] of window.__boxEdge?.scrolled || []) el.scrollTo({ top, left, behavior: 'instant' });
  window.__boxEdge?.scrolled.clear();
}
"""


def steps(shot, rows):
    tone = colour_space.channel_tones(shot[rows])
    return tone[:, 1:] - tone[:, :1]


def seen(step):
    floor = np.log(maths.EDGE_DRAWN_RATIO)
    return np.abs(np.median(step, axis=0)) >= floor  # ruling:R937-2


def shown(page, boxes):
    top = min(b["top"] for b in boxes)
    clip = {
        "x": boxes[0]["left"] - OUTSIDE,
        "y": top,
        "width": OUTSIDE + INSIDE,
        "height": max(b["bottom"] for b in boxes) - top,
    }
    rows = {b["index"]: slice(b["top"] - top, b["bottom"] - top) for b in boxes}

    def shot():
        return page_shot.rgb(page, clip, scale="css", animations="disabled")

    drawn = shot()
    stepped = {i: r for i, r in rows.items() if seen(steps(drawn, r)).any()}
    if not stepped:
        return set()
    page.evaluate(BARE_JS)
    bare = shot()
    return {
        i
        for i, r in stepped.items()
        if (
            seen(steps(drawn, r)) & seen(steps(drawn, r) - steps(bare, r))
        ).any()  # ruling:R937-2
    }


def visible(page, boxes):
    out, rest, retries = set(), list(boxes), RETRIES
    try:
        while rest:
            got = page.evaluate(PICK_JS, [rest, HIDE_CSS])
            found = shown(page, got["picked"]) if got["picked"] else set()
            moved = got["picked"] and page.evaluate(MOVED_JS)
            page.evaluate(UNMARK_JS)
            if moved and retries:
                retries -= 1
                continue
            out |= found
            rest = got["rest"]
    finally:
        page.evaluate(UNMARK_JS)
        page.evaluate(UNSCROLL_JS)
    return out
