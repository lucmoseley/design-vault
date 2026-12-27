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

# guess, #937: a box placed off the pixel grid blends into the pixels either side of its edge
OUTSIDE, INSIDE = 2, 2

BARE_CSS = """
[data-box-edge] *, [data-box-edge] *::before, [data-box-edge] *::after,
[data-box-edge="bare"]::before, [data-box-edge="bare"]::after { visibility: hidden !important; }
[data-box-edge="bare"] { background: none !important; border-color: transparent !important; border-image: none !important; box-shadow: none !important; }
"""

PLACE_JS = r"""
(at) => {
  const el = document.body.querySelectorAll('*')[at];
  el.scrollIntoView({ block: 'center', inline: 'nearest', behavior: 'instant' });
  const r = el.getBoundingClientRect();
  return { left: Math.round(r.left), top: Math.max(Math.ceil(r.top), 0),
    right: document.documentElement.clientWidth, bottom: Math.min(Math.floor(r.bottom), innerHeight) };
}
"""

MARK_JS = r"""
([at, as, css]) => {
  const el = document.body.querySelectorAll('*')[at];
  if (!as) { delete el.dataset.boxEdge; return; }
  if (!window.__boxEdge) {
    window.__boxEdge = new CSSStyleSheet();
    window.__boxEdge.replaceSync(css);
    document.adoptedStyleSheets.push(window.__boxEdge);
  }
  el.dataset.boxEdge = as;
}
"""


def steps(shot):
    tone = np.log(
        maths.colour_space.lin(shot.astype(float) / 255) + maths.colour_space.FLARE
    )
    return tone[:, 1:] - tone[:, :1]


def seen(step):
    floor = np.log(maths.EDGE_DRAWN_RATIO)
    return np.abs(np.median(step, axis=0)) >= floor  # ruling:R937-1


def shows(page, at):
    r = page.evaluate(PLACE_JS, at)
    if r["left"] >= r["right"] or r["top"] >= r["bottom"]:
        return False
    clip = {
        "x": r["left"] - OUTSIDE,
        "y": r["top"],
        "width": OUTSIDE + INSIDE,
        "height": r["bottom"] - r["top"],
    }

    def shot(marked):
        page.evaluate(MARK_JS, [at, marked, BARE_CSS])
        png = page.screenshot(clip=clip, scale="css", animations="disabled")
        return np.asarray(Image.open(io.BytesIO(png)).convert("RGB"))

    try:
        drawn = steps(shot("drawn"))
        if not seen(drawn).any():
            return False
        own = seen(drawn - steps(shot("bare")))
        return bool((seen(drawn) & own).any())  # ruling:R937-1
    finally:
        page.evaluate(MARK_JS, [at, None, None])
