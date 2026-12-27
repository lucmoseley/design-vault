import io
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

maths = siblings.load(HERE, "access-pixels.py")
sheets = siblings.load(HERE, "sheets.py")
colour_space = siblings.load(
    HERE, os.path.join("..", "..", "design-project", "scripts", "colour_space.py")
)

# guess, #937: a box placed off the pixel grid blends into the pixels either side of its edge
OUTSIDE, INSIDE = 2, 2
# guess, #937
RETRIES = 3
# guess, #937
IMAGE_WAIT_MS = 2000

HIDE_CSS = """
* { pointer-events: auto !important; transition: none !important; }
[data-box-edge] *, [data-box-edge] *::before, [data-box-edge] *::after,
[data-box-edge]:not([data-box-edge~="before"])::before, [data-box-edge]:not([data-box-edge~="after"])::after,
[data-box-edge="cover"] { visibility: hidden !important; }
"""

HOLD_JS = (
    "(css) => {"
    + sheets.HOLD_CSS_JS
    + r"""
  const root = document.documentElement, of = (el) => getComputedStyle(el);
  const scrollers = (el) => {
    const out = [];
    for (let e = el.parentElement; e && e !== root; e = e.parentElement)
      if (of(e).overflowY !== 'visible' && !(e === document.body && of(root).overflowY === 'visible')) out.push(e);
    return out;
  };
  const spanning = (el) => ['before', 'after'].filter((pseudo) => {
    const s = getComputedStyle(el, `::${pseudo}`), r = el.getBoundingClientRect();
    return !['none', 'normal'].includes(s.content) && parseFloat(s.width) >= r.width / 2 && parseFloat(s.height) >= r.height / 2; // ruling:R937-3
  });
  window.__boxEdge = {
    release: holdCss(css), scrollers, spanning, scrolled: new Map(), waited: new Set(),
    find: (index) => {
      const path = window.__textBoxes[index], at = path.findIndex(([e]) => e.isConnected);
      return path.slice(0, at).reduceRight((e, [, nth]) => e?.children[nth], path[at][0]);
    },
    paints: (el) => {
      const s = of(el);
      return !/^rgba\(.*, 0\)$/.test(s.backgroundColor) || s.backgroundImage !== 'none' || parseFloat(s.borderLeftWidth) > 0 || s.boxShadow !== 'none' || spanning(el).length > 0;
    },
    rowsOf: (el) => {
      const r = el.getBoundingClientRect(), clips = scrollers(el).map((e) => e.getBoundingClientRect());
      const from = r.top + r.height / 3, to = r.bottom - r.height / 3; // ruling:R937-3
      const top = Math.max(from, 0, ...clips.map((c) => c.top)), bottom = Math.min(to, innerHeight, ...clips.map((c) => c.bottom));
      return { left: Math.round(r.left), top, bottom, whole: top === from && bottom === to };
    },
  };
}
"""
)

PLACE_JS = r"""
async ([pending, wait]) => {
  const held = window.__boxEdge, root = document.documentElement;
  const drawn = pending.filter((i) => { const el = held.find(i); return el && held.paints(el); });
  const inView = (el) => { const r = el.getBoundingClientRect(); return el.getClientRects().length > 0 && r.bottom >= 0 && r.top <= innerHeight; };
  for (let late = [null]; drawn.length && late.length;) {
    const first = held.find(drawn[0]);
    if (first && !held.rowsOf(first).whole) {
      for (const e of [root, ...held.scrollers(first)]) if (!held.scrolled.has(e)) held.scrolled.set(e, [e.scrollTop, e.scrollLeft]);
      first.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'instant' });
      for (const [e, [, x]] of held.scrolled) e.scrollTo({ left: x, behavior: 'instant' });
      await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
    }
    late = [...document.images].filter((img) => !img.complete && !held.waited.has(img) && inView(img));
    for (const img of late) held.waited.add(img);
    if (late.length) await Promise.race([Promise.allSettled(late.map((img) => img.decode())), new Promise((r) => setTimeout(r, wait))]);
  }
  return drawn;
}
"""

PICK_JS = r"""
([drawn, outside, inside]) => {
  const held = window.__boxEdge, picked = [], rest = [], covers = new Set();
  const coversOf = (el, rows) => {
    const stack = document.elementsFromPoint(rows.left + 1, (rows.top + rows.bottom) / 2).filter((e) => e === el || !el.contains(e));
    const under = stack.findIndex((e) => e.contains(el));
    return under < 0 ? [] : stack.slice(0, under);
  };
  for (const index of drawn) {
    const el = held.find(index);
    if (!el) continue;
    const rows = held.rowsOf(el);
    const apart = !rows.whole || rows.left !== picked[0]?.left || picked.some((p) => p.el.contains(el) || el.contains(p.el));
    if (picked.length && apart) { rest.push(index); continue; }
    picked.push({ index, el, ...rows });
    for (const c of coversOf(el, rows)) covers.add(c);
  }
  const mark = (el, as) => {
    if (el.hasAttribute('style')) Object.assign(el.dataset, { boxEdgeStyle: el.getAttribute('style'), boxEdgeDeclared: el.style.cssText });
    el.dataset.boxEdge = as;
  };
  for (const c of covers) if (!picked.some((p) => c.contains(p.el))) mark(c, 'cover');
  for (const p of picked) mark(p.el, ['drawn', ...held.spanning(p.el)].join(' '));
  held.places = picked;
  const boxes = picked.map(({ index, left, top, bottom }) => ({ index, left, top: Math.ceil(top), bottom: Math.floor(bottom) }));
  const onScreen = (p) => p.left >= outside && p.left + inside <= innerWidth && p.bottom > p.top;
  return { rest, picked: boxes.filter(onScreen), unreached: boxes.filter((p) => !onScreen(p)).map((p) => p.index) };
}
"""

BARE_JS = r"""
() => {
  for (const el of document.querySelectorAll('[data-box-edge~="drawn"]')) {
    el.dataset.boxEdge = 'bare';
    for (const [name, value] of [['background', 'none'], ['border-color', 'transparent'], ['border-image', 'none'], ['box-shadow', 'none']])
      el.style.setProperty(name, value, 'important');
  }
}
"""

UNMARK_JS = r"""
() => {
  const held = window.__boxEdge;
  const moved = (held.places || []).some(({ el, left, top }) => { const at = held.rowsOf(el); return at.left !== left || at.top !== top; });
  for (const el of document.querySelectorAll('[data-box-edge]')) {
    const { boxEdgeStyle: written, boxEdgeDeclared: declared } = el.dataset;
    if (written === undefined) el.removeAttribute('style');
    else {
      el.style.cssText = declared; // #939
      if (el.getAttribute('style') !== written) el.setAttribute('style', written);
    }
    delete el.dataset.boxEdge;
    delete el.dataset.boxEdgeStyle;
    delete el.dataset.boxEdgeDeclared;
  }
  return moved;
}
"""

RELEASE_JS = r"""
() => {
  const { release, scrolled } = window.__boxEdge;
  for (const [el, [top, left]] of scrolled) el.scrollTo({ top, left, behavior: 'instant' });
  release();
  delete window.__boxEdge;
}
"""


def steps(shot, rows):
    tone = colour_space.channel_tones(shot[rows])
    return tone[:, 1:] - tone[:, :1]


def seen(step):
    floor = np.log(maths.EDGE_DRAWN_RATIO)
    return np.abs(np.median(step, axis=0)) >= floor  # ruling:R937-3


def pictured(page, boxes):
    top = min(b["top"] for b in boxes)
    clip = {
        "x": boxes[0]["left"] - OUTSIDE,
        "y": top,
        "width": OUTSIDE + INSIDE,
        "height": max(b["bottom"] for b in boxes) - top,
    }
    png = page.screenshot(clip=clip, scale="css", animations="disabled")
    shot = np.asarray(Image.open(io.BytesIO(png)).convert("RGB"))
    return {
        b["index"]: steps(shot, slice(b["top"] - top, b["bottom"] - top)) for b in boxes
    }


def edges_drawn(page, boxes):
    drawn = {i: s for i, s in pictured(page, boxes).items() if seen(s).any()}
    if not drawn:
        return set()
    page.evaluate(BARE_JS)
    bare = pictured(page, [b for b in boxes if b["index"] in drawn])
    own = {i: seen(s) & seen(s - bare[i]) for i, s in drawn.items()}  # ruling:R937-3
    return {i for i, channels in own.items() if channels.any()}


def visible(page, boxes):
    out, rest, retries = set(), list(boxes), RETRIES
    page.evaluate(HOLD_JS, HIDE_CSS)
    try:
        while rest := page.evaluate(PLACE_JS, [rest, IMAGE_WAIT_MS]):
            got = page.evaluate(PICK_JS, [rest, OUTSIDE, INSIDE])
            found = edges_drawn(page, got["picked"]) if got["picked"] else set()
            if page.evaluate(UNMARK_JS) and retries:
                retries -= 1
                continue
            out |= found.union(got["unreached"])  # ruling:R937-3
            rest, retries = got["rest"], RETRIES
    finally:
        page.evaluate(UNMARK_JS)
        page.evaluate(RELEASE_JS)
    return out
