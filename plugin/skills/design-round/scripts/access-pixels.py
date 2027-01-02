import collections
import functools
import hashlib
import io
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

page_shot = siblings.load(HERE, "page-shot.py")
colour_space = siblings.load(
    HERE, os.path.join("..", "..", "design-project", "scripts", "colour_space.py")
)

Floors = collections.namedtuple("Floors", "body large large_px large_bold_px bold")
# guess, #163
PX_SLACK = 0.05
# WCAG F83 leaves no pixel behind a letter short: https://www.w3.org/WAI/WCAG22/Techniques/failures/F83
WORST_SHARE = 0
# guess, #257
STROKE_PX = 3
STROKE_REACH = STROKE_PX + 1
# guess, #257
BLEND_PX = 1
# guess, #164; one pixel beside a glyph drew 7 apart in two shots of a still page under load, #756
PAINT_NOISE = 8
# guess, #1048
ROUNDING = 1  # guess, #1048 ruling:R1048-2
# guess, #257
OWN_COLOUR = 8
# guess, #163
EDGE_LINES = range(-2, 3)
SIDES = ("top", "right", "bottom", "left")
EDGE_REACH = -min(EDGE_LINES)
# guess, #197
EDGE_DRAWN_RATIO = 1.02
# guess, #163
FILL_INSET = 4
# WCAG 1.4.11 asks a focus indicator for 3:1: https://www.w3.org/TR/WCAG22/#non-text-contrast
FOCUS_RATIO = 3.0
# measured 50 of 600 tries passed at 1 px and none at 2 px, #222
STILL_MARGIN = 2


def large(size, weight, floors):
    return size >= floors.large_px - PX_SLACK or (
        size >= floors.large_bold_px - PX_SLACK and weight >= floors.bold
    )


def hexed(rgb):
    return "#" + "".join(f"{round(float(c)):02x}" for c in rgb)


def _bounds(image, rect):
    return _box(image.shape, rect)


def _box(shape, rect):
    h, w = shape[:2]
    left, top = max(int(round(rect[0])), 0), max(int(round(rect[1])), 0)
    right, bottom = min(int(round(rect[2])), w), min(int(round(rect[3])), h)
    return left, top, max(right, left), max(bottom, top)


def window(image, rect):
    if isinstance(image, Frame):
        return image.window(rect)
    left, top, right, bottom = _bounds(image, rect)
    return image[top:bottom, left:right]


# #1100
BODY_SCROLLS_JS = """() => {
  const d = document.documentElement, b = document.body;
  if (!b) return false;
  const root = getComputedStyle(d), own = getComputedStyle(b);
  const scrolls = (whole, shows, flow) => whole > shows && /auto|scroll/.test(flow);
  const stays = (past, flow) => !past || /hidden|clip/.test(flow);
  return (scrolls(b.scrollHeight, b.clientHeight, own.overflowY) || scrolls(b.scrollWidth, b.clientWidth, own.overflowX))
    && stays(d.scrollHeight > innerHeight, root.overflowY) && stays(d.scrollWidth > d.clientWidth, root.overflowX);
}"""


def full_page(page, regions):
    if page.evaluate(BODY_SCROLLS_JS):
        return Frame.tiled([page_shot.shot(page, animations="disabled")], regions)
    return Frame.tiled(list(page_shot.tiles(page, animations="disabled")), regions)


class Frame:  # #842
    def __init__(self, shape, boxes, crops, dtype=np.uint8):
        self.shape, self._crops, self.dtype = shape, crops, np.dtype(dtype)
        self._boxes = np.array(boxes, dtype=int).reshape(-1, 4)

    @classmethod
    def tiled(cls, pngs, regions):  # #845
        images = [Image.open(io.BytesIO(png)) for png in pngs]
        shape = (sum(i.height for i in images), images[0].width, 3)
        boxes = [
            b
            for b in dict.fromkeys(_box(shape, r) for r in regions)
            if b[2] > b[0] and b[3] > b[1]
        ]
        crops = [np.empty((b[3] - b[1], b[2] - b[0], 3), np.uint8) for b in boxes]
        top = 0
        for image in images:
            bottom = top + image.height
            hits = [
                (b, c)
                for b, c in zip(boxes, crops, strict=True)
                if b[1] < bottom and b[3] > top
            ]
            if hits:
                band = np.asarray(
                    image if image.mode == "RGB" else image.convert("RGB")
                )
                for (left, b_top, right, b_bottom), crop in hits:
                    y0, y1 = max(b_top, top), min(b_bottom, bottom)
                    crop[y0 - b_top : y1 - b_top] = band[
                        y0 - top : y1 - top, left:right
                    ]
            image.close()
            top = bottom
        return cls(shape, boxes, crops)

    def window(self, rect):
        left, top, right, bottom = _bounds(self, rect)
        if right == left or bottom == top:
            return np.zeros((bottom - top, right - left, *self.shape[2:]), self.dtype)
        b = self._boxes
        hit = np.flatnonzero(
            (b[:, 0] <= left)
            & (b[:, 1] <= top)
            & (b[:, 2] >= right)
            & (b[:, 3] >= bottom)
        )
        if not len(hit):
            raise LookupError(f"no region kept of this shot holds {rect}")
        crop, (x, y) = self._crops[hit[0]], b[hit[0], :2]
        return crop[top - y : bottom - y, left - x : right - x]

    def digest(self):
        h = hashlib.sha256(repr((self.shape, self._boxes.tolist())).encode())
        for crop in self._crops:
            h.update(crop.tobytes())
        return h.digest()

    def paired(self, other, f):
        if not np.array_equal(self._boxes, other._boxes):
            raise ValueError("paired shots must keep the same regions")
        crops = [f(a, b) for a, b in zip(self._crops, other._crops, strict=True)]
        empty = np.zeros((0, 0, *self.shape[2:]), self.dtype)
        made = f(empty, empty)
        return Frame((*self.shape[:2], *made.shape[2:]), self._boxes, crops, made.dtype)


def around(rect, k):
    left, top = (math.floor(v) - k for v in rect[:2])
    right, bottom = (math.ceil(v) + k for v in rect[2:])
    return [left, top, right, bottom]


def text_region(rect):
    return around(rect, STROKE_REACH)


def edge_region(rect):
    return around(rect, EDGE_REACH)


def _slide(padded, k, join):
    # #974
    h, w = padded.shape
    rows = functools.reduce(join, (padded[:, i : w - k + 1 + i] for i in range(k)))
    return functools.reduce(join, (rows[i : h - k + 1 + i] for i in range(k)))


def _strokes(shot, rect, rgb):
    k = STROKE_REACH
    left, top, right, bottom = _bounds(shot, rect)
    if right == left or bottom == top:
        return np.zeros((bottom - top, right - left), dtype=bool)
    outer = _bounds(shot, [left - k, top - k, right + k, bottom + k])
    outer_left, outer_top = outer[:2]
    own = (np.abs(window(shot, outer).astype(int) - rgb) <= OWN_COLOUR).all(axis=-1)
    fits = _slide(np.pad(own, ((0, k - 1), (0, k - 1))), k, np.logical_and)
    patch = _slide(np.pad(fits, ((k - 1, 0), (k - 1, 0))), k, np.logical_or)
    near = _slide(np.pad(own & ~patch, BLEND_PX), 2 * BLEND_PX + 1, np.logical_or)
    return near[
        top - outer_top : bottom - outer_top, left - outer_left : right - outer_left
    ]


def pixels(shot, rect):
    return window(shot, rect).reshape(-1, 3).astype(float)


def ink_layer(back, black, white):
    if not back.shape == black.shape == white.shape:
        return _paired(back, back, lambda a, _: _layer(a * 0, a * 0 + 255))
    return _paired(black, white, _layer)


def _layer(black, white):
    share = np.abs(white.astype(int) - black)
    return np.dstack([black, share.astype(np.uint8)])


def _inked(layer):
    return (layer[..., 3:] > PAINT_NOISE).any(axis=-1)


def _solid(layer, mask):
    share = np.where(mask, layer[..., 3:].min(axis=-1), 0).astype(int)
    return mask & (share >= _stroke_max(share).astype(int) - ROUNDING)


def _stroke_max(values):
    return _slide(np.pad(values, STROKE_REACH), 2 * STROKE_REACH + 1, np.maximum)


def _paired(a, b, f):
    return a.paired(b, f) if isinstance(a, Frame) else f(a, b)


def _meet(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def phased_texts(got, phased):  # #1083
    return [(t, phased) for t in got["texts"]] + [
        (t, view["phased"] or [(None, shots)])
        for view, shots in got["aside"]
        for t in view["texts"]
    ]


_Reading = collections.namedtuple("_Reading", "text fault why worst")


def element_readings(placed, floors):  # #1090
    groups = {}
    for n, (text, phased) in enumerate(placed):
        key = next(((k, text[k]) for k in ("generated", "group") if k in text), n)
        groups.setdefault(key, []).append(
            _Reading(text, *shots_reading(text, phased, floors))
        )
    return [_worst_boxful(g) for g in groups.values()]


def _worst_boxful(readings):
    faulted = [r for r in readings if r.fault]
    measured = [r for r in readings if r.worst is not None]
    worst = min(faulted or measured or readings, key=lambda r: r.worst or 0)
    return worst._replace(
        why=worst.why or next((r.why for r in readings if r.why), None)
    )


def text_reading(shot, ink, text, floors, *, held=()):
    if text["why"]:
        return None, f"{text['subject']} {text['why']}", None
    if any(_meet(r, h) for r in text["rects"] for h in held):
        return (
            None,
            f"{text['subject']} holds its own fill, which the check cannot take off",
            None,
        )
    *rgb, alpha = text["color"]
    layers = [window(ink, r) for r in text["rects"]]
    masks = [_inked(layer) for layer in layers]
    kept = [
        m & ~_strokes(shot, r, rgb) for r, m in zip(text["rects"], masks, strict=True)
    ]
    if any(k.any() for k in kept):
        masks = kept
    if not any(m.size for m in masks):
        return None, f"{text['subject']} lies off the screenshot", None
    behind = np.concatenate(
        [window(shot, r)[m] for r, m in zip(text["rects"], masks, strict=True)]
    ).astype(float)
    if not len(behind):
        # guess, #876: a glyph edge pixel half covered
        if 0 < alpha * 255 <= 2 * PAINT_NOISE:
            return (
                None,
                f"{text['subject']} is drawn too faint for its glyphs to be told from redraw noise",
                None,
            )
        return None, None, None
    seen = alpha * np.array(rgb, dtype=float) + (1 - alpha) * behind
    return _judged(seen, behind, text, floors)


def _judged(seen, behind, text, floors):
    ratios = colour_space.contrast(seen, behind)
    worst = float(np.percentile(ratios, WORST_SHARE))
    need = floors.large if large(text["size"], text["weight"], floors) else floors.body
    if worst >= need:
        return None, None, worst
    i = int(np.argmin(np.abs(ratios - worst)))
    size = f"{text['size']:g} px{' bold' if text['weight'] >= floors.bold else ''}"
    return (
        f"is {worst:.2f}:1 against {hexed(behind[i])} behind it; {need:g}:1 needed ({hexed(seen[i])} text, {size})",
        None,
        worst,
    )


def overlapped(text, texts):
    return any(
        _meet(a, b)
        for other in texts
        if other is not text
        for a in text["rects"]
        for b in other["rects"]
    )


def same_ink(text, first, second):
    return all(
        np.abs(window(first[1], r).astype(int) - window(second[1], r)).max(initial=0)
        <= PAINT_NOISE
        for r in text["rects"]
    )


def covered_reading(drawn, lifted, text, floors):
    *rgb, alpha = text["color"]
    washed_any = False
    seen, behind = [], []
    for rect in text["rects"]:
        now, clear = window(drawn[1], rect), window(lifted[1], rect)
        glyphs = _inked(clear) & ~_strokes(lifted[0], rect, rgb)
        share, full = now[..., 3:].astype(int), clear[..., 3:].astype(int)
        solid = _solid(clear, glyphs)
        ratio = share.sum(axis=-1) / np.maximum(full.sum(axis=-1), 1)
        near = _stroke_max(np.where(solid, ratio, 0))
        loss = full.max(axis=-1)
        washed = solid & ((1 - near) * loss > PAINT_NOISE)
        visible = glyphs & _inked(now)
        washed_any = washed_any or bool(washed.any())
        read = solid & visible & ((near - ratio) * loss <= PAINT_NOISE)
        under = window(drawn[0], rect)[read].astype(float)
        cover = np.maximum(full[read], 1)
        through = np.minimum(share[read] / cover, 1)
        ink = (now[..., :3][read] - under) * 255 / cover + through * rgb
        seen.append(np.clip(under + alpha * ink, 0, 255))
        behind.append(under)
    if not washed_any:
        return None
    seen = np.concatenate(seen)
    if not len(seen):
        return (
            None,
            f"{text['subject']} lies under {text['cover']}, drawn so that none of its glyphs show",
            None,
        )
    return _judged(seen, np.concatenate(behind), text, floors)


PhaseShot = collections.namedtuple("PhaseShot", "phase pixels held")
_PhaseReading = collections.namedtuple("_PhaseReading", "phase fault why worst")


def held_at(phase):
    if phase is None:
        return ""
    return f", with the page's endless animations held {phase:.0%} of the way through each loop"


def phase_reading(text, phased, floors):
    return _worst_phase(
        [
            _PhaseReading(p.phase, *text_reading(*p.pixels, text, floors, held=p.held))
            for p in phased
        ]
    )


def shots_reading(text, phased, floors):
    over = {phase: shots for phase, *shots in text.get("over", ())}
    readings = []
    for phase, s in phased:
        reading = over.get(phase) and covered_reading(*over[phase], text, floors)
        if not reading:
            pixels = s.clear if text["under"] else (s.shot, s.ink)
            reading = text_reading(*pixels, text, floors, held=s.held)
        readings.append(_PhaseReading(phase, *reading))
    worst = _worst_phase(readings)
    if text.get("resized") and not worst[0]:
        why = "on a page whose size changes between shots"
        return None, f"{text['subject']} lies under {text['cover']} {why}", None
    return worst


def _worst_phase(readings):
    phase, fault, why, worst = min(
        readings, key=lambda r: (r.worst is None, r.worst or 0)
    )
    if not fault and worst is None:
        why = next((r.why for r in readings if r.why), None)
    if fault:
        fault += held_at(phase)
    return fault, why, worst


def side_lines(rect, side, offset):
    left, top, right, bottom = (int(round(v)) for v in rect)
    qw, qh = (right - left) // 4, (bottom - top) // 4
    if side == "top":
        y = top + offset
        return [left + qw, y, right - qw, y + 1]
    if side == "bottom":
        y = bottom - 1 - offset
        return [left + qw, y, right - qw, y + 1]
    if side == "left":
        x = left + offset
        return [x, top + qh, x + 1, bottom - qh]
    x = right - 1 - offset
    return [x, top + qh, x + 1, bottom - qh]


Reading = collections.namedtuple("Reading", "ratio behind")


def edge_contrast(shot, behind, rect, sides=SIDES, *, fill=True):
    left, top, right, bottom = rect
    regions = [side_lines(rect, side, d) for side in sides for d in EDGE_LINES]
    if fill:
        regions.append(
            [
                left + FILL_INSET,
                top + FILL_INSET,
                right - FILL_INSET,
                bottom - FILL_INSET,
            ]
        )
    best = None
    for region in regions:
        drawn, under = pixels(shot, region), pixels(behind, region)
        if not len(drawn) or not len(under):
            continue
        ground = np.median(under, axis=0)
        ratio = float(colour_space.contrast(np.median(drawn, axis=0), ground))
        if best is None or ratio > best.ratio:
            best = Reading(ratio, ground)
    return best


def reach(rect):
    out = EDGE_REACH
    return [rect[0] - out, rect[1] - out, rect[2] + out, rect[3] + out]


def hide_groups(controls):
    groups = []
    for i, boxes in enumerate(controls):
        taken = {
            groups[j]
            for j in range(i)
            if _meet(reach(boxes[-1]["rect"]), reach(controls[j][-1]["rect"]))
        }
        groups.append(next(g for g in range(len(controls)) if g not in taken))
    return groups


def moved(shot, again, rect):
    a, b = window(shot, rect), window(again, rect)
    h, w = min(a.shape[0], b.shape[0]), min(a.shape[1], b.shape[1])
    return bool(changed(a[:h, :w], b[:h, :w]).any())


def changed(a, b):
    return (np.abs(a.astype(int) - b) > PAINT_NOISE).any(axis=-1)


Edge = collections.namedtuple("Edge", "box ratio behind")


def control_edge(shot, behind, boxes):
    for i, b in enumerate(boxes):
        best = edge_contrast(shot, behind[i], b["rect"], b.get("sides", SIDES))
        if best is None and i == 0:
            return None
        if best is not None and best.ratio >= EDGE_DRAWN_RATIO:
            return Edge(b, best.ratio, best.behind)
    return Edge(None, None, None)


def drawn_sides(shot, behind, boxes):
    out = set()
    for i, b in enumerate(boxes):
        for side in b["sides"]:
            best = edge_contrast(shot, behind[i], b["rect"], (side,), fill=False)
            if best is not None and best.ratio >= EDGE_DRAWN_RATIO:
                out.add(side)
    return out


def focus_changed(on, off, region, still):
    a, b = pixels(on, region), pixels(off, region)
    if not len(a):
        return 0
    keep = pixels(np.repeat(still[..., None], 3, axis=-1), region)[:, 0].astype(bool)
    return int(np.count_nonzero((colour_space.contrast(a, b) >= FOCUS_RATIO) & keep))


def still_pixels(on, off, on_again, off_again):
    mask = (on == on_again).all(axis=-1) & (off == off_again).all(axis=-1)
    for _ in range(STILL_MARGIN):
        mask = _shrunk(mask)
    return mask


def still_clip(region, width, height):
    left, top = max(region[0] - STILL_MARGIN, 0), max(region[1] - STILL_MARGIN, 0)
    right = min(region[2] + STILL_MARGIN, width)
    bottom = min(region[3] + STILL_MARGIN, height)
    clip = {"x": left, "y": top, "width": right - left, "height": bottom - top}
    return clip, [region[0] - left, region[1] - top, region[2] - left, region[3] - top]


def _shrunk(mask):
    edged = np.pad(mask, 1, constant_values=True)
    h, w = mask.shape
    return np.logical_and.reduce(
        [edged[y : y + h, x : x + w] for y in range(3) for x in range(3)]
    )
