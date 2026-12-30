#!/usr/bin/env python3
"""USAGE
  python3 check-layout.py <url or file> --out DIR [--cta SELECTOR] [--step PX]
        [--devices LOW-HIGH] [--widths LOW-HIGH] [--heights PHONE,TABLET,DESKTOP] [--jobs N]
        [--date YYYY-MM-DD] [--timeout MS] [--text spacing|zoom|size]… [--table FILE]
        [--records [--parts FILE] [--brief kind=app|site] [--brief page=reading|default|canvas]
        [--brief density=dense|open]]
        [--focal SELECTOR=X,Y,W,H]…

It loads the page afresh at each width, every --step px (5) from 320 to 1920
and once at 2560, lets its fonts load and its animations finish, and reports each fault as the
range of widths it holds over:

- sideways scroll: the page is wider than the screen, naming the outermost
  element past its right edge, how far, and the innermost one inside it;
- text cut off: text past the screen's edge that no one can scroll to, because
  the page hides its sideways overflow or the text sits off the left edge;
- text a box hides: part of a text block hidden past the edge of a box that
  hides its overflow (hidden or clip), the text's own box included, where
  nothing between them scrolls. A cut marked by the text's own box's
  text-overflow: ellipsis, or by a line-clamp in effect, is not reported, nor
  is text in a scroll-snap track or a carousel's track (aria-roledescription
  "carousel"; a box inside one of its slides is judged), nor a block the box
  hides whole, as a closed panel or an off-screen slide is, nor text in a link
  or a box holding a control;
- overlap: a text block's lines crossing another text block's, crossing an
  image's edge, or lying under an image. Text wholly inside an image's box and
  drawn on top of it is a caption or a hero overlay, and is not reported. An
  image is an img, svg, video, canvas, object or embed, or a box with a
  background image; text is never checked against its own box's background.
  Lines are trimmed to their line-height, and a crossing under 2 px either way
  is not counted;
- the viewport, at phone widths: the page's last viewport meta must have a
  phone lay the page out at the phone's own width and show it at scale 1, as
  Chromium reads it on a page loaded as a phone (Playwright's is_mobile),
  which with no meta lays it out 980 px wide and shrinks it to fit. Nor may
  any viewport meta keep a visitor from zooming to 200%: user-scalable=no, or
  a maximum-scale under 2, fails, as W3C ACT rule b4f0c3 reads WCAG 1.4.4. A
  page that fails the first is shown on a phone at a width the other phone
  findings were not measured at;
- the first screen, with --cta: no element the selector matches lies wholly
  within the first screen at that width;
- the art's focal box, with --focal SELECTOR=X,Y,W,H, the box the art's brief
  declares in the art file's own pixels: the part of it the page shows
  is less than all of it. That part is worked out from an <img>'s object-fit
  and object-position within its content box, or from a box's one background
  image's background-size, -position, -origin and -clip, then cut to the
  element's clipping ancestors and the screen's sides. The page scrolls down
  to any of it, never above its top, and a fixed box's art never leaves the
  first screen. Each shown element the selector matches is judged, and one it
  matches but the page does not show is listed and fails nothing. Art drawn
  over the focal box is not seen. An art it cannot model (a transform, more
  than one background image, a fixed or canvas background, a position it
  cannot read, an art file whose size changes between widths, a focal box
  past the file's edge, or an art shown at no swept width) is listed as not
  measured.

Every section under content-visibility: auto is measured as
content-visibility: visible, and stays so for the records read from the
same load.

The first five answer vault.reflow, the cta check vault.layout and the
focal check vault.focal-crop: the report gives each question pass or fail,
with its faults under it, vault.layout not checked with no --cta,
vault.focal-crop not checked with no --focal or "cannot measure" where an art
was not measured and none failed, and layout.json's "answers" the same, null
for not checked.

Each --text also loads the page at every width enlarged or spaced, and
reports what it shows there that the page at 100% at that width does not:
text cut off at the screen's edge, overlap, and text a box hides past its
edge (overflow hidden or clip), the text's own box included, more than at
100%. Text a scroller between it and that box can scroll to is not
hidden, nor is an SVG's text, an image of text. Hidden text in a link or in
a box holding a control (a button, summary, aria-expanded or aria-controls)
fails nothing: it is listed for vault.text-spacing-reveal's look critics,
since the link's page or the control may show it.

- --text spacing sets WCAG 1.4.12's line height, spacing after paragraphs
  (on <p>), letter spacing and word spacing, as inline !important on every
  element, which outranks the page's own !important, and answers
  vault.text-spacing, failing on any loss but text listed for the look;
- --text zoom emulates browser zoom: a screen W px wide is laid out W/zoom
  CSS px wide at a device scale of the zoom, on screens no narrower than
  the zoom times 320 px, reflow's floor;
- --text size raises the browser's default text sizes, proportional and
  monospace, by the factor, so rem, em and
  keyword sizes grow and px sizes do not.

Zoom and size also list each text that grows less than the factor, beside
its size at 100%, for the records that judge text size; it fails nothing.
The values come from THE TABLE, check-layout.table beside this script or
--table FILE: lines of record id | mode | value, read with --text and
--records.
layout.json's "text" holds each mode's record, value and findings, and
for size the default text sizes set, proportional and monospace, in px.

vault.line-length also counts the lines each closed <details> holds, opened as
check-measure.py opens it; nothing else here reads them.

--records runs each table line whose mode is a check of layout-records.py
(its CHECKS), at every width and on loads of its own: zoomed and with a larger
default text size, script off, emulated safe-area insets, windows under 480 px
tall, right to left beside left to right (layout-loads.py), each popover
or menu opened, at phone width beside desktop width, and in each language the
page links with hreflang (layout-spacing.py). --parts is the round's parts
declaration, which names the card, the logo, the empty state, the category
tile, the badge, the tag and the dialog, a part it gives null being one the
page has none of; --brief gives the brief's facts a check reads: density=dense says the view is a dense working one. A record
answers fail where any of its checks found a fault at any width, not judged
where a check lacks a part or fact, pass where a check found something it
applies to, else no match; layout.json's "records" holds the answers, what
each not-judged record lacks and the fault ranges.

The screen is --heights px tall: 664 at phone widths (320–767 px), 921 at
tablet (768–1023) and 633 at desktop (1024–2560), each a common screen less
the browser's own bars. Pass the project's own where it
has them. At phone widths the browser has a touch screen, so a page's
`(pointer: coarse)` and `(hover: none)` rules apply there.

--devices is the device range the project states, which gate.js's finish
list prints: the sweep runs over it alone, and counts as whole. --widths
sweeps part of that span, to re-check a range after a fix. A partial sweep,
or one with a step over 5 px, prints NOT A GATING SWEEP and writes
"gating": false; a critic is given only a gating sweep's folder. A looping
animation cannot finish, so the page is measured mid-loop and the report says
how many loop.

It writes full-page screenshots at 320, 390, 768, 1024, 1536, 1920 and 2560 px
and at each end of the device range, those in the swept span, to DIR/layout-<width>-<run time>.png, and DIR/layout.json,
every width's findings, deleting any an earlier run left there. The run time in
each name, UTC, is what a critic compares with the candidate's last change.

A fault the brief chose, such as a heading set across an image's edge, is
still reported: say so beside it in the round folder.

EXITS 0 no fault at any width / 1 a fault (each printed) / 2 the arguments are
wrong, the selectors and the table included / 3 Playwright, its browser, numpy
or Pillow is missing / 4 the page did not render in time / 5 the browser refused the page / 6
no fault, but a --focal art was not measured (each printed), or a web face the
page asks for never loaded, named, with no layout.json written / 7 a call hung
that would never return. Exits 0, 1 and 6 print on stdout; the rest print on
stderr.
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
import collections  # noqa: E402
import copy  # noqa: E402
import functools  # noqa: E402
import re  # noqa: E402

import siblings  # noqa: E402
from fail_open import expected  # noqa: E402

flow = siblings.load(HERE, "check-flow.py")
runner = siblings.load(HERE, "runner.py")
progress = siblings.load(HERE, "progress.py")
answers_file = siblings.load(HERE, "answers-file.py")
conditions = siblings.load(HERE, "conditions.py")
page_shot = siblings.load(HERE, "page-shot.py")


records = siblings.load(HERE, "layout-records.py")
details = siblings.load(HERE, "drive-details.py")
loads = siblings.load(HERE, "layout-loads.py")
spacing = siblings.load(HERE, "layout-spacing.py")  # ruling:R957-1
page_icons = siblings.load(HERE, "page-icons.py")
rule_table = siblings.load(HERE, "rule-table.py")
sheets = siblings.load(HERE, "sheets.py")


STEPPED = 1920  # guess, #197
GATE_STEP = 5  # guess, #78
SHOT_WIDTHS = (
    conditions.LOW,
    conditions.PHONE_WIDTH,
    conditions.BANDS[1][1],
    conditions.BANDS[2][1],
    1536,
    conditions.DESKTOP_WIDTH,
    conditions.HIGH,
)  # guess, #501
# Zoom must reach 200%: https://www.w3.org/WAI/standards-guidelines/act/rules/b4f0c3/
ZOOM = 2
DESK_FROM = conditions.BANDS[2][1]
NO_PAGE = 400
SCALE_SLACK = 0.01  # guess, #501
SCALABLE_WORDS = ("yes", "device-width", "device-height")
MAX_SCALE_WORDS = ("device-width", "device-height")
Kind = collections.namedtuple("Kind", "key title question fails", defaults=(True,))
KINDS = (
    Kind("scroll", "sideways scroll", "vault.reflow"),
    Kind("cut", "text cut off at the screen's edge", "vault.reflow"),
    Kind("clip", "text a box hides past its edge", "vault.reflow"),
    Kind("overlap", "overlap", "vault.reflow"),
    Kind("viewport", "not laid out at the phone's width", "vault.reflow"),
    Kind("zoom", "zoom blocked on a phone", "vault.reflow"),
    Kind("cta", "call to action off the first screen", "vault.layout"),
    Kind("crop", "focal box not wholly in view", "vault.focal-crop"),
    Kind("unshown", "art not shown, so not judged", "vault.focal-crop", False),
    Kind("unmeasured", "art not measured", "vault.focal-crop", False),
)
QUESTIONS = tuple(dict.fromkeys(k.question for k in KINDS))
CTA_QUESTION = next(k.question for k in KINDS if k.key == "cta")
FOCAL_QUESTION = next(k.question for k in KINDS if k.key == "crop")
OPTIONAL = {CTA_QUESTION: "--cta", FOCAL_QUESTION: "--focal"}
TEXT_KINDS = (
    Kind("cut", "text cut off at the screen's edge", None),
    Kind("overlap", "overlap", None),
    Kind("clip", "text a box hides past its edge", None),
    Kind("reveal", "text hidden in a link or beside a control", None, False),
    Kind("grow", "text that grows less than the rest", None, False),
)
SPACING_QUESTION = "vault.text-spacing"
REVEAL_QUESTION = "vault.text-spacing-reveal"
HIDDEN_MORE = 0.05  # guess, #501
GROW_SLACK = 0.01  # guess, #501
TABLE = os.path.join(HERE, "check-layout.table")
SEP = " | "
NUMBER = r"(\d+(?:\.\d+)?)"
FOCAL_ARG = re.compile(rf"(.+)={NUMBER},{NUMBER},{NUMBER},{NUMBER}")
MODES = {
    "spacing": re.compile(
        rf"line-height {NUMBER}, after-paragraph {NUMBER}, letter-spacing {NUMBER}, word-spacing {NUMBER}"
    ),
    "zoom": re.compile(NUMBER),
    "size": re.compile(NUMBER),
}
Mode = collections.namedtuple("Mode", "id name value")
RECORD_KINDS = tuple(Kind(name, name, None) for name in records.CHECKS)
APART = (
    "fluid-zoom",
    "tabs-narrow",
    "popover-sheet",
    "line-length",
    "phone-width",
    "fluid-width",
    "text-resize",
    "icon-grow",
    "short-viewport",
    "safe-area",
    "rtl-layout",
    "large-spaces",
    "translated-column",
)
READS_LINE = (
    ("content-width", "line-length"),
    ("column-span", "content-width"),
    ("box-padding", "content-width"),
)
RESIZED = {k.key: k.title for k in TEXT_KINDS if k.fails}
UNREAD = "a style sheet from another origin cannot be read"


class BadSelectorError(Exception):
    pass


TableError = rule_table.TableError


def parse_table(text):
    out = {}
    for n, line in rule_table.lines(text):
        fields = [f.strip() for f in line.split(SEP)]
        if len(fields) != 3 or fields[1] not in (*MODES, *records.CHECKS):
            raise TableError(
                f"line {n}: want ID | {' or '.join(MODES)} or a record check | VALUE, got {line!r}"
            )
        if fields[1] in out:
            raise TableError(f"line {n}: a second {fields[1]} line")
        if fields[1] in records.CHECKS:
            try:
                value = records.parse_value(fields[1], fields[2])
            except ValueError as exc:
                raise TableError(f"line {n}: {exc}") from None
            out[fields[1]] = Mode(fields[0], fields[1], value)
            continue
        m = MODES[fields[1]].fullmatch(fields[2])
        if not m:
            raise TableError(
                f"line {n}: {fields[1]} wants a value like {MODES[fields[1]].pattern!r}, got {fields[2]!r}"
            )
        numbers = [float(g) for g in m.groups()]
        if fields[1] != "spacing" and numbers[0] <= 0:
            raise TableError(
                f"line {n}: {fields[1]} wants a factor over 0, got {fields[2]!r}"
            )
        value = (
            dict(
                zip(
                    (
                        "line-height",
                        "after-paragraph",
                        "letter-spacing",
                        "word-spacing",
                    ),
                    numbers,
                    strict=True,
                )
            )
            if fields[1] == "spacing"
            else numbers[0]
        )
        out[fields[1]] = Mode(fields[0], fields[1], value)
    return out


MEASURE_JS = (
    flow.LABEL_JS
    + flow.CLIP_JS
    + sheets.HOLD_CSS_JS
    + r"""
async ({ cta, focal }) => {
  const EDGE = 1, CROSS = 2, HIDDEN = 2, EMPTY = 0.5, MIN_IMAGE = 4; // guess, #501
  const css = (el) => getComputedStyle(el);
  for (const el of document.querySelectorAll('*'))
    if (css(el).contentVisibility === 'auto') el.style.setProperty('content-visibility', 'visible', 'important');
  const vw = document.documentElement.clientWidth, vh = innerHeight;
  const faults = [];
  const add = (kind, subject, detail) => faults.push({ kind, subject, detail });
  const clips = (cs) => cs.overflowX !== 'visible' || cs.overflowY !== 'visible';
  const html = css(document.documentElement), body = css(document.body);
  const hides = (v) => v === 'hidden' || v === 'clip';
  const visible = (v) => v === 'visible';
  const rootClips = hides(html.overflowX) || hides(body.overflowX);
  const rootHidesY = hides(html.overflowY) || hides(body.overflowY);

  const clippedAway = (el, cs) => {
    const box = el.getBoundingClientRect();
    return (box.width <= READER_ONLY_PX && box.height <= READER_ONLY_PX && clips(cs)) || clipRectGone(cs, box) || insetGone(el, cs);
  };
  const shownCache = new Map();
  const shown = (el) => {
    if (!el || el.nodeType !== 1) return true;
    if (shownCache.has(el)) return shownCache.get(el);
    const cs = css(el);
    const seen = cs.display === 'contents' || el.checkVisibility({ opacityProperty: true, visibilityProperty: true });
    const v = seen && !clippedAway(el, cs) && shown(el.parentElement);
    shownCache.set(el, v);
    return v;
  };
  const rect = (r) => ({ left: r.left, top: r.top, right: r.right, bottom: r.bottom });
  const matching = (selector) => { try { return [...document.querySelectorAll(selector)]; } catch (e) { return String(e.message || e); } };
  const intersect = (a, b) => ({ left: Math.max(a.left, b.left), top: Math.max(a.top, b.top),
    right: Math.min(a.right, b.right), bottom: Math.min(a.bottom, b.bottom) });
  const isRoot = (e) => !e || e === document.body || e === document.documentElement;
  const clipCache = new Map();
  const clipOf = (el) => {
    const pos = css(el).position;
    if (pos === 'fixed') return null;
    let p = el.parentElement;
    if (pos === 'absolute') while (!isRoot(p) && css(p).position === 'static') p = p.parentElement;
    return isRoot(p) ? null : clipFrom(p);
  };
  const clipFrom = (p) => {
    if (clipCache.has(p)) return clipCache.get(p);
    let box = clipOf(p);
    if (clips(css(p))) box = box ? intersect(box, p.getBoundingClientRect()) : rect(p.getBoundingClientRect());
    clipCache.set(p, box);
    return box;
  };
  const hiderCache = new Map();
  const hidersOf = (el) => {
    const pos = css(el).position;
    if (pos === 'fixed') return [];
    let p = el.parentElement;
    if (pos === 'absolute') while (!isRoot(p) && css(p).position === 'static') p = p.parentElement;
    return isRoot(p) ? [] : hidersFrom(p);
  };
  const hidersFrom = (p) => {
    if (hiderCache.has(p)) return hiderCache.get(p);
    const cs = css(p), x = hides(cs.overflowX), y = hides(cs.overflowY);
    const own = [];
    if (x || y) {
      const r = p.getBoundingClientRect(), left = r.left + p.clientLeft, top = r.top + p.clientTop;
      own.push({ el: p, left: x ? left : -Infinity, right: x ? left + p.clientWidth : Infinity,
        top: y ? top : -Infinity, bottom: y ? top + p.clientHeight : Infinity });
    }
    const sx = !visible(cs.overflowX) && !x, sy = !visible(cs.overflowY) && !y;
    const up = hidersOf(p).map((o) => ({ ...o, left: sx ? -Infinity : o.left, right: sx ? Infinity : o.right,
      top: sy ? -Infinity : o.top, bottom: sy ? Infinity : o.bottom }));
    const v = own.concat(up.filter((o) => o.left > -Infinity || o.right < Infinity || o.top > -Infinity || o.bottom < Infinity));
    hiderCache.set(p, v);
    return v;
  };
  const w = (r) => r.right - r.left, h = (r) => r.bottom - r.top;
  const fixedCache = new Map();
  const fixed = (el) => {
    if (!el || el === document.documentElement) return false;
    if (fixedCache.has(el)) return fixedCache.get(el);
    const v = css(el).position === 'fixed' || fixed(el.parentElement);
    fixedCache.set(el, v);
    return v;
  };

  const all = [...document.body.querySelectorAll('*')];
  const place = new Map(all.map((e, i) => [e, i]));
  if (!rootClips && document.documentElement.scrollWidth > vw + EDGE) {
    const past = new Set();
    for (const el of all) {
      if (clipOf(el) || fixed(el) || !shown(el)) continue;
      const r = el.getBoundingClientRect();
      if (r.width > 0 && r.height > 0 && r.right > vw + EDGE) past.add(el);
    }
    const outer = [...past].filter((el) => { for (let p = el.parentElement; p; p = p.parentElement) if (past.has(p)) return false; return true; });
    const innermost = (el) => [...past].find((e) => el.contains(e) && ![...e.children].some((c) => past.has(c)));
    const by = document.documentElement.scrollWidth - vw;
    if (!outer.length) add('scroll', 'the page', `scrolls ${by} px sideways`);
    for (const el of outer) {
      const inner = innermost(el);
      add('scroll', label(el), `reaches ${Math.round(el.getBoundingClientRect().right - vw)} px past the screen's right edge` +
        (inner && inner !== el ? `, with ${label(inner)} inside it` : '') + `; the page scrolls ${by} px sideways`);
    }
  }

  const blockOf = (el) => {
    for (let e = el; e; e = e.parentElement) { const d = css(e).display; if (d !== 'inline' && d !== 'contents') return e; }
    return document.body;
  };
  const texts = [];
  const sizes = new Map();
  const hidden = new Map(), area_ = new Map();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  const range = document.createRange();
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    const el = n.parentElement;
    if (!/\S/.test(n.data) || !el || !shown(el) || ['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE'].includes(el.tagName)) continue;
    const image = el.closest('svg');
    if (!image && !sizes.has(el)) sizes.set(el, [place.get(el), label(el), parseFloat(css(el).fontSize)]);
    const hiders = image ? [] : hidersFrom(el);
    const shows = hiders.length ? hiders.reduce(intersect) : null;
    const lh = parseFloat(css(el).lineHeight);
    const box = clipOf(el);
    range.selectNodeContents(n);
    for (const raw of range.getClientRects()) {
      const r = rect(raw);
      if (lh && h(r) > lh) { const mid = (r.top + r.bottom) / 2; r.top = mid - lh / 2; r.bottom = mid + lh / 2; }
      if (w(r) < EMPTY || h(r) < EMPTY) continue;
      const block = blockOf(el);
      const area = area_.get(block) || { all: 0, shown: 0 };
      const part = shows ? intersect(r, shows) : r;
      area.all += w(r) * h(r);
      area.shown += Math.max(0, w(part)) * Math.max(0, h(part));
      area_.set(block, area);
      for (const hider of hiders) {
        const by = Math.max(hider.left - r.left, r.right - hider.right, hider.top - r.top, r.bottom - hider.bottom);
        if (by <= HIDDEN) continue;
        const was = hidden.get(block);
        if (!was || by > was.by) hidden.set(block, { by, hider: hider.el });
        break;
      }
      const seen = box ? intersect(r, box) : r;
      if (w(seen) <= 0 || h(seen) <= 0) continue;
      texts.push({ el, block: blockOf(el), r: seen, fixed: fixed(el) });
    }
  }

  const cutOff = new Map();
  for (const t of texts) {
    const right = t.r.right - vw, left = -t.r.left;
    const unreachable = left > EDGE || (right > EDGE && (rootClips || t.fixed));
    if (unreachable) cutOff.set(t.block, Math.max(cutOff.get(t.block) || 0, Math.round(Math.max(left, right))));
  }
  for (const [block, by] of cutOff) add('cut', label(block), `runs ${by} px past the screen's edge`);
  const CONTROL = 'button, summary, [role="button"], [aria-expanded], [aria-controls]';
  const CAROUSEL = '[aria-roledescription="carousel" i]', SLIDE = '[aria-roledescription="slide" i]';
  const clamped = (cs) => (cs.webkitLineClamp || 'none') !== 'none' && cs.webkitBoxOrient === 'vertical'
    && /box|flow-root/.test(cs.display);
  const excused = (block, hider) => {
    if (hider.closest(CAROUSEL) && !hider.closest(SLIDE)) return true;
    if (hider === block && css(block).textOverflow === 'ellipsis') return true;
    for (let e = block; e; e = e.parentElement) {
      const cs = css(e);
      if (clamped(cs) || cs.scrollSnapType !== 'none') return true;
      if (e === hider) return false;
    }
    return false;
  };
  for (const [block, { by, hider }] of hidden) {
    const where = hider === block ? 'its own edge, as it hides its overflow' : `the edge of ${label(hider)}, which hides its overflow`;
    const kind = block.closest('a[href]') || hider.querySelector(CONTROL) ? 'reveal' : 'clip';
    const { all, shown: seen } = area_.get(block);
    faults.push({ kind, subject: label(block), detail: `has ${Math.round(by)} px of its text hidden past ${where}`,
      place: place.get(block), share: all ? 1 - seen / all : 0, reflow: kind === 'clip' && seen > 0 && !excused(block, hider) });
  }

  const images = [];
  for (const el of all) {
    const tag = el.localName;
    const replaced = ['img', 'video', 'canvas', 'object', 'embed'].includes(tag) || (tag === 'svg' && !el.parentElement.closest('svg'));
    if (!replaced && !/url\(/.test(css(el).backgroundImage)) continue;
    if (!shown(el)) continue;
    const raw = el.getBoundingClientRect();
    const box = clipOf(el);
    const r = box ? intersect(raw, box) : rect(raw);
    if (w(r) >= MIN_IMAGE && h(r) >= MIN_IMAGE) images.push({ el, r });
  }

  const crosses = (a, b) => { const c = intersect(a, b); return w(c) > CROSS && h(c) > CROSS; };
  const within = (a, b) => a.left >= b.left - EDGE && a.right <= b.right + EDGE && a.top >= b.top - EDGE && a.bottom <= b.bottom + EDGE;
  const pairs = new Map();
  const note = (subject, detail, clears = false) => {
    const had = pairs.get(subject);
    if (!had || (had.clears && !clears) || detail.startsWith('hidden')) pairs.set(subject, { detail, clears });
  };
  const pinOf = (el) => {
    for (let e = el; e; e = e.parentElement) if (['fixed', 'sticky'].includes(css(e).position)) return e;
    return null;
  };
  const scrollLeft = (el) => {
    let left = document.documentElement.scrollHeight - innerHeight;
    for (let e = el.parentElement; e && e !== document.body && e !== document.documentElement; e = e.parentElement) {
      if (/auto|scroll/.test(css(e).overflowY)) left += e.scrollHeight - e.clientHeight;
    }
    return left;
  };
  const scrollsClear = (a, b) => {
    const pins = [pinOf(a.el), pinOf(b.el)];
    if (!pins[0] === !pins[1]) return false;
    const [pin, flowing] = pins[0] ? [pins[0], b] : [pins[1], a];
    const over = pin.getBoundingClientRect().top;
    const end = flowing.block ? Math.max(flowing.r.bottom, flowing.block.getBoundingClientRect().bottom) : flowing.r.bottom;
    return over >= Math.min(h(a.r), h(b.r)) && end - scrollLeft(flowing.el) <= over + EDGE;
  };

  const sorted = texts.slice().sort((a, b) => a.r.top - b.r.top);
  for (let i = 0; i < sorted.length; i++) {
    const a = sorted[i];
    for (let j = i + 1; j < sorted.length && sorted[j].r.top < a.r.bottom - CROSS; j++) {
      const b = sorted[j];
      if (a.block === b.block || !crosses(a.r, b.r)) continue;
      const names = [label(a.block), label(b.block)].sort();
      note(`${names[0]} and ${names[1]}`, 'text lines cross', scrollsClear(a, b));
    }
  }

  const stackCheck = [];
  for (const t of texts) {
    for (const im of images) {
      if (im.el.contains(t.el) || t.el.contains(im.el) || !crosses(t.r, im.r)) continue;
      const subject = `${label(t.block)} text and ${label(im.el)}`;
      if (!within(t.r, im.r)) note(subject, 'the text crosses the image\'s edge', scrollsClear(t, im));
      else stackCheck.push({ t, im, subject });
    }
  }
  const release = holdCss('* { pointer-events: auto !important }');
  for (const { t, im, subject } of stackCheck) {
    const c = intersect(t.r, im.r);
    const x = (c.left + c.right) / 2, y = (c.top + c.bottom) / 2;
    if (x < 0 || x >= vw || y < 0) continue;
    const top = t.fixed || y < vh ? 0 : y - vh / 2;
    scrollTo({ top, left: 0, behavior: 'instant' });
    const stack = document.elementsFromPoint(x, y - scrollY).filter((e) => !fixed(e) || t.fixed);
    const i = stack.findIndex((e) => e === im.el || im.el.contains(e));
    const j = stack.indexOf(t.el);
    if (i >= 0 && j >= 0 && i < j) note(subject, 'the text is hidden under the image');
  }
  release();
  scrollTo({ top: 0, left: 0, behavior: 'instant' });
  for (const [subject, { detail, clears }] of pairs) faults.push({ kind: 'overlap', subject, detail, clears });

  if (cta !== null) {
    const matched = matching(cta);
    if (typeof matched === 'string') return { badSelector: ['--cta', cta, matched] };
    const boxes = matched.filter(shown).map((el) => el.getBoundingClientRect()).filter((r) => r.width > 0 && r.height > 0);
    const fits = boxes.some((r) => r.top >= -EDGE && r.bottom <= vh + EDGE && r.left >= -EDGE && r.right <= vw + EDGE);
    if (!matched.length) add('cta', cta, 'matches nothing');
    else if (!boxes.length) add('cta', cta, 'is not shown');
    else if (!fits) {
      const r = boxes.reduce((a, b) => (a.top <= b.top ? a : b));
      add('cta', cta, r.bottom > vh + EDGE ? `ends ${Math.round(r.bottom)} px down; the first screen is ${vh} px tall` : 'sits past the screen\'s side');
    }
  }

  const layers = (v) => v.split(/,(?![^(]*\))/).map((s) => s.trim());
  const along = (v, free) => {
    let m;
    if ((m = /^(-?[\d.]+)%$/.exec(v))) return (m[1] / 100) * free;
    if ((m = /^(-?[\d.]+)px$/.exec(v))) return +m[1];
    if ((m = /^calc\((-?[\d.]+)% ([+-]) ([\d.]+)px\)$/.exec(v))) return (m[1] / 100) * free + (m[2] === '-' ? -m[3] : +m[3]);
    return null;
  };
  const axes = (v) => {
    const t = v.match(/(?:[^\s(]+|\([^)]*\))+/g) || [];
    return t.length === 2 ? t : [null, null];
  };
  const boxesOf = (cs, r) => {
    const sides = (k) => ['Top', 'Right', 'Bottom', 'Left'].map((s) => parseFloat(cs[k(s)]) || 0);
    const inset = (o, [t, rt, b, l]) => ({ left: o.left + l, top: o.top + t, right: o.right - rt, bottom: o.bottom - b });
    const border = rect(r), padding = inset(border, sides((s) => `border${s}Width`));
    return { 'border-box': border, 'padding-box': padding, 'content-box': inset(padding, sides((s) => `padding${s}`)) };
  };
  const everywhere = { left: -Infinity, top: -Infinity, right: Infinity, bottom: Infinity };
  const fileSize = async (src) => {
    const file = new Image();
    file.src = src;
    try { await file.decode(); } catch (e) { return null; }
    return file.naturalWidth && file.naturalHeight ? [file.naturalWidth, file.naturalHeight] : null;
  };
  const artOf = async (el) => {
    const cs = css(el);
    if (cs.transform !== 'none') return { unmeasured: `is transformed (${cs.transform}), which this check does not model` };
    const b = boxesOf(cs, el.getBoundingClientRect());
    if (el.localName === 'img') {
      const size = el.complete && el.naturalWidth && el.naturalHeight && (await fileSize(el.currentSrc));
      if (!size) return { unmeasured: 'has not loaded its art' };
      const iw = el.naturalWidth, ih = el.naturalHeight, c = b['content-box'];
      const cw = w(c), ch = h(c), contain = Math.min(cw / iw, ch / ih);
      const s = { fill: null, contain, cover: Math.max(cw / iw, ch / ih), none: 1, 'scale-down': Math.min(1, contain) }[cs.objectFit];
      if (s === undefined) return { unmeasured: `has an object-fit, ${cs.objectFit}, this check cannot read` };
      const pw = s === null ? cw : iw * s, ph = s === null ? ch : ih * s;
      const [ax, ay] = axes(cs.objectPosition);
      const ox = ax === null ? null : along(ax, cw - pw), oy = ay === null ? null : along(ay, ch - ph);
      if (ox === null || oy === null) return { unmeasured: `has an object-position, ${cs.objectPosition}, this check cannot read` };
      const paint = visible(cs.overflowX) && visible(cs.overflowY) ? everywhere : rect(c);
      return { natural: size, placed: { left: c.left + ox, top: c.top + oy, width: pw, height: ph }, paint };
    }
    if (el === document.documentElement || el === document.body) return { unmeasured: 'paints its background on the whole canvas, which this check does not model' };
    const images = layers(cs.backgroundImage);
    const urls = images.flatMap((v, i) => (/^url\(/.test(v) ? [i] : []));
    if (urls.length !== 1) return { unmeasured: urls.length ? `has ${urls.length} background images, so which is the art is not known` : 'is neither an img nor a box with a background image' };
    const i = urls[0], pick = (v) => { const l = layers(v); return l[i % l.length]; };
    if (pick(cs.backgroundAttachment) === 'fixed') return { unmeasured: 'has a fixed background, which moves against its box as the page scrolls' };
    if (/round|space/.test(pick(cs.backgroundRepeat))) return { unmeasured: `repeats its background as ${pick(cs.backgroundRepeat)}, which rescales or moves the tile` };
    const area = b[pick(cs.backgroundOrigin)], paint = b[pick(cs.backgroundClip)];
    if (!paint) return { unmeasured: `clips its background to ${pick(cs.backgroundClip)}, which this check does not model` };
    const size = await fileSize(/^url\("?(.*?)"?\)$/.exec(images[i])[1]);
    if (!size) return { unmeasured: 'has a background image that did not load or has no size of its own' };
    const [iw, ih] = size;
    const aw = w(area), ah = h(area), scale = pick(cs.backgroundSize);
    let pw, ph;
    if (scale === 'cover' || scale === 'contain') {
      const s = (scale === 'cover' ? Math.max : Math.min)(aw / iw, ah / ih);
      [pw, ph] = [iw * s, ih * s];
    } else {
      const [sw, sh = 'auto'] = scale.split(' ');
      [pw, ph] = [sw === 'auto' ? null : along(sw, aw), sh === 'auto' ? null : along(sh, ah)];
      if ((sw !== 'auto' && pw === null) || (sh !== 'auto' && ph === null)) return { unmeasured: `has a background-size, ${scale}, this check cannot read` };
      if (pw === null && ph === null) [pw, ph] = [iw, ih];
      else if (pw === null) pw = (ph * iw) / ih;
      else if (ph === null) ph = (pw * ih) / iw;
    }
    const ox = along(pick(cs.backgroundPositionX), aw - pw), oy = along(pick(cs.backgroundPositionY), ah - ph);
    if (ox === null || oy === null) return { unmeasured: `has a background-position, ${pick(cs.backgroundPositionX)} ${pick(cs.backgroundPositionY)}, this check cannot read` };
    return { natural: [iw, ih], placed: { left: area.left + ox, top: area.top + oy, width: pw, height: ph }, paint: rect(paint) };
  };
  const arts = [];
  for (const { selector, box } of focal) {
    const matched = matching(selector);
    if (typeof matched === 'string') return { badSelector: ['--focal', selector, matched] };
    if (!matched.length) { add('crop', selector, 'matches nothing'); continue; }
    const seen = matched.filter(shown);
    if (!seen.length) add('unshown', selector, 'is not shown at this width');
    for (const el of seen) {
      const subject = matched.length > 1 ? `${selector} (${label(el)})` : selector;
      const art = await artOf(el);
      if (art.unmeasured) { add('unmeasured', subject, art.unmeasured); continue; }
      arts.push({ subject, natural: art.natural });
      const [x, y, fw, fh] = box, [iw, ih] = art.natural, p = art.placed;
      if (x + fw > iw || y + fh > ih) { add('unmeasured', subject, `has a focal box reaching past the ${iw}x${ih} px art file the page loads`); continue; }
      const sx = p.width / iw, sy = p.height / ih;
      const f = { left: p.left + x * sx, top: p.top + y * sy, right: p.left + (x + fw) * sx, bottom: p.top + (y + fh) * sy };
      if (w(f) <= 0 || h(f) <= 0) { add('crop', subject, 'draws its art at no size'); continue; }
      const screen = { left: 0, top: 0, right: vw, bottom: fixed(el) || rootHidesY ? vh : Infinity };
      const v = [art.paint, screen, ...hidersOf(el)].reduce(intersect, f);
      const cut = [['left', v.left - f.left, sx], ['right', f.right - v.right, sx], ['top', v.top - f.top, sy], ['bottom', f.bottom - v.bottom, sy]]
        .filter(([, by]) => by > EDGE);
      if (!cut.length) continue;
      const share = (Math.max(0, w(v)) * Math.max(0, h(v))) / (w(f) * h(f));
      add('crop', subject, share <= 0 ? 'shows none of the focal box'
        : `cuts the focal box ${cut.map(([side, by, s]) => `${Math.round(by / s)} px on its ${side}`).join(' and ')}, in the art's pixels, showing ${Math.floor(share * 100)}% of it`);
    }
  }
  return { faults, arts, sizes: [...sizes.values()], scrollWidth: document.documentElement.scrollWidth, height: vh };
}
"""
)


VIEWPORT_JS = r"""
() => ({
  metas: [...document.querySelectorAll('meta[name="viewport" i]')].map((m) => m.getAttribute('content') || ''),
  laidWidth: document.documentElement.clientWidth, scale: visualViewport.scale,
})
"""

SPACING_JS = r"""
(v) => {
  for (const el of [document.documentElement, ...document.querySelectorAll('body, body *')]) {
    el.style.setProperty('line-height', String(v['line-height']), 'important');
    el.style.setProperty('letter-spacing', `${v['letter-spacing']}em`, 'important');
    el.style.setProperty('word-spacing', `${v['word-spacing']}em`, 'important');
  }
  for (const p of document.querySelectorAll('p')) p.style.setProperty('margin-block-end', `${v['after-paragraph']}em`, 'important');
}
"""

DEFAULT_SIZES_JS = r"""
() => {
  const code = document.createElement('code');
  document.documentElement.append(code);
  const sizes = [document.documentElement, code].map((e) => parseFloat(getComputedStyle(e).fontSize));
  code.remove();
  return sizes;
}
"""


def leading_number(value):
    m = re.match(r"[-+]?(\d+\.?\d*|\.\d+)", value)
    return float(m[0]) if m else None


def zoom_blocks(content):
    pairs = re.sub(r"\s*=\s*", "=", (content or "").lower())
    blocks = []
    for item in re.split(r"[,;\s]+", pairs):
        key, _, value = item.partition("=")
        n = leading_number(value)
        if key == "user-scalable":
            ok = value in SCALABLE_WORDS if n is None else abs(n) >= 1
        elif key == "maximum-scale":
            ok = value in MAX_SCALE_WORDS if n is None else n < 0 or n >= ZOOM
        else:
            continue
        if value and not ok:
            blocks.append(item)
    return blocks


def viewport_faults(width, got):
    faults, subject = [], "the viewport meta"
    laid, scale = got["laidWidth"], got["scale"]
    if laid != width or abs(scale - 1) > SCALE_SLACK:
        shown = f"{round(scale * 100)}%"
        if not got["metas"]:
            detail = f"is missing, so a phone {width} px wide lays the page out {laid} px wide and shows it at {shown}"
        else:
            detail = f'"{got["metas"][-1]}" makes a phone {width} px wide lay the page out {laid} px wide and show it at {shown}'
        faults.append({"kind": "viewport", "subject": subject, "detail": detail})
    blocks = [b for content in got["metas"] for b in zoom_blocks(content)]
    if blocks:
        verb = "keeps" if len(blocks) == 1 else "keep"
        detail = f"{' and '.join(blocks)} {verb} a phone from zooming to {ZOOM * 100}%, as WCAG 1.4.4 asks"
        faults.append({"kind": "zoom", "subject": subject, "detail": detail})
    return faults


def sweep_widths(step, low=conditions.LOW, high=conditions.HIGH):
    widths = list(range(low, min(high, STEPPED) + 1, step)) or [low]
    for end in (min(high, STEPPED), high):
        if widths[-1] < end:
            widths.append(end)
    return widths


def ranges(found, kinds=KINDS):
    out, open_ = [], {}
    for i, (width, faults) in enumerate(found):
        here = set()
        for f in faults:
            key = (f["kind"], f["subject"])
            if key in here:
                continue
            here.add(key)
            held = open_.get(key)
            if held and held["_last"] == i - 1:
                held["to"], held["_last"] = width, i
            else:
                held = {
                    "kind": f["kind"],
                    "subject": f["subject"],
                    "detail": f["detail"],
                    "from": width,
                    "to": width,
                    "_last": i,
                }
                open_[key] = held
                out.append(held)
    for held in out:
        del held["_last"]
    order = [k.key for k in kinds]
    return sorted(out, key=lambda r: (order.index(r["kind"]), r["from"], r["subject"]))


def span(held):
    return (
        f"{held['from']} px"
        if held["from"] == held["to"]
        else f"{held['from']}–{held['to']} px"
    )


def go(page, url, width, heights, *, view=None, until="load"):
    w, h = view or (width, conditions.height_at(width, heights))
    page.set_viewport_size({"width": w, "height": h})
    page.goto(url, wait_until=until)


def load(page, url, width, heights, *, view=None):
    go(page, url, width, heights, view=view)
    return conditions.settle(page)


def load_drawn(page, url, width, heights, *, view=None):
    looping = load(page, url, width, heights, view=view)
    conditions.refuse_failed_faces(page)
    return looping


def unplaced(fault):
    return {
        k: v
        for k, v in fault.items()
        if k not in ("place", "share", "reflow", "clears")
    }


def text_faults(base, got, *, grow=None):
    kinds = {k.key for k in TEXT_KINDS}
    seen = {(f["kind"], f["subject"]) for f in base["faults"]}
    hid = {f["place"]: f["share"] for f in base["faults"] if "place" in f}
    out = []
    for f in got["faults"]:
        if f["kind"] not in kinds:
            continue
        if "place" in f:
            if f["share"] - hid.get(f["place"], 0) <= HIDDEN_MORE:
                continue
        elif (f["kind"], f["subject"]) in seen:
            continue
        out.append(unplaced(f))
    if grow is not None:
        before = {place: px for place, _, px in base["sizes"]}
        for place, subject, px in got["sizes"]:
            was = before.get(place)
            if was and px / was < grow * (1 - GROW_SLACK):
                out.append(
                    {
                        "kind": "grow",
                        "subject": subject,
                        "detail": f"grows to {round(px / was * 100)}% ({was:g} to {px:g} px), short of {grow * 100:g}%",
                    }
                )
    return out


def zoomed(width, height, factor):
    w, h = round(width / factor), round(height / factor)
    return (w, h) if w >= conditions.LOW else None


def measure(page, cta, focal=()):
    got = page.evaluate(MEASURE_JS, {"cta": cta, "focal": list(focal)})
    if "badSelector" in got:
        raise BadSelectorError(*got["badSelector"])
    return got


def spaced_at(viewer, page, at, width, base):
    viewer.load(page, width)
    page.evaluate(SPACING_JS, at.modes["spacing"].value)
    conditions.settle(page)
    return text_faults(base, measure(page, None))


def zoomed_at(page_as, at, width, base):
    factor = at.modes["zoom"].value
    view = zoomed(width, conditions.height_at(width, at.heights), factor)
    if not view:
        return None
    page = page_as({**conditions.device(width), "device_scale_factor": factor})
    load_drawn(page, at.url, width, at.heights, view=view)
    got = measure(page, None)
    got["sizes"] = [[i, s, px * factor] for i, s, px in got["sizes"]]
    return text_faults(base, got, grow=factor)


def resize_faults(base, sized, size):
    kept, still = (
        {**got, "faults": [f for f in got["faults"] if not f.get("clears")]}
        for got in (base, sized)
    )
    return [
        {
            "kind": "text-resize",
            "subject": f["subject"],
            "detail": f"{RESIZED[f['kind']]}, with text at {size * 100:g}%: {f['detail']}",
        }
        for f in text_faults(kept, still)
        if f["kind"] in RESIZED
    ]


RECORD_SIZES = {
    "fluid-zoom": "grow",
    "label-value": "size",
    "text-resize": "size",
    "icon-grow": "size",
}


class Records:
    def __init__(self, at):
        self.checks = at.checks
        self.read = (
            flow.CLIP_JS
            + page_icons.ICONS_JS
            + records.with_label(records.READ_JS, flow.LABEL_JS)
        )
        self.fluid = records.with_label(records.FLUID_JS, flow.LABEL_JS)
        self.growth = (
            flow.CLIP_JS
            + page_icons.ICONS_JS
            + records.with_label(page_icons.GROWTH_JS, flow.LABEL_JS)
        )
        self.inset = records.with_label(records.INSET_JS, flow.LABEL_JS)
        self.sheet = records.with_label(records.SHEET_JS, flow.LABEL_JS)
        self.scripts = {
            name: flow.CLIP_JS + records.with_label(js, flow.LABEL_JS)
            for name, js in (
                ("containers", loads.CONTAINERS_JS),
                ("pinned", loads.PINNED_JS),
                ("covered", loads.COVERED_JS),
                ("edges", loads.EDGES_JS),
                ("mirror", loads.MIRROR_JS),
                ("words", spacing.WORDS_JS),
            )
        }
        self.measure = (
            siblings.load(HERE, "check-measure.py")
            if "line-length" in self.checks
            else None
        )
        self.box_edge = (
            siblings.load(HERE, "box-edge.py") if "text-edge" in self.checks else None
        )
        self.found = collections.defaultdict(list)
        self.in_views = []
        self.seen = set()
        self.notes = []
        self.unmet = {}
        self.navs = []
        self.bars = set()
        self.phone_under = at.checks["phone-width"].value["under"]

    def phone(self, width):
        return width < self.phone_under

    def fresh(self):
        part = copy.copy(self)
        part.found = collections.defaultdict(list)
        part.seen, part.notes, part.unmet = set(), [], {}
        part.navs, part.bars = [], set()
        return part

    def take(self, part):
        for width, faults in part.found.items():
            self.found[width].extend(faults)
        self.seen |= part.seen
        self.notes += part.notes
        self.unmet.update(part.unmet)
        self.navs += part.navs
        self.bars |= part.bars

    def add(self, width, faults, seen=()):
        self.found[width].extend(faults)
        self.seen.update(seen)

    def main_nav(self, navs):
        able = [
            n
            for n in navs
            if not n["leftOut"]
            or (n["shown"] and n["name"] in self.bars)  # ruling:R890-3
        ]
        hidden = [n for n in navs if n["name"] in self.bars]
        return next(iter(able or hidden), None)

    def settle_navs(self):
        for width, navs in self.navs:
            nav = self.main_nav(navs)
            if nav:
                self.add(width, nav["faults"], nav["seen"])

    def lines(self, only=None):
        return {
            name: m.value
            for name, m in self.checks.items()
            if name not in APART and (only is None or name in only)
        }


def record_args(at, width, rec):
    return {
        "parts": at.parts,
        "brief": at.brief,
        "phone": rec.phone(width),
        "edge": records.EDGE,
        "snap": records.SNAP,
        "phrase": records.PHRASE,
        "barShare": records.BAR_SHARE,
        "split": spacing.SPLIT,
        "icons": page_icons.MEASURES,
        **(
            {"shortLines": rec.checks["line-length"].value["short_lines"]}
            if "line-length" in rec.checks
            else {}
        ),
    }


def read_lines(page, rec):  # ruling:R927-1

    def read(page, opened=None):
        blocks = page.evaluate(rec.measure.LINES_JS, opened)
        facts = page.evaluate(
            records.LINE_FACTS_JS,
            [[b["at"] for b in blocks], records.FILL_PROBE, records.EDGE],
        )
        return blocks, facts

    blocks, facts = read(page)
    readings, unread = details.read_each_opened(page, read)
    for more, more_facts in readings:
        blocks += more
        facts += more_facts
    return blocks, facts, unread


def read_records(viewer, page, width, rec):
    at, raised = viewer.at, viewer.record_sizes
    args = record_args(at, width, rec)
    got = page.evaluate(rec.read, {**args, "lines": rec.lines()})
    uneven = records.uneven_columns(got["textColumns"])
    rec.add(width, got["faults"], got["seen"])
    if "fluid-width" in rec.checks:
        got["notes"]["containers"] = page.evaluate(
            rec.scripts["containers"], records.EDGE
        )
    rec.notes.append((width, got["notes"]))
    rec.navs.append((width, got["navs"]))
    rec.bars.update(got["bars"])
    for mode in got["unread"]:
        rec.unmet[mode] = UNREAD
    checks = rec.checks
    if "line-length" in checks:
        blocks, facts, unread = read_lines(page, rec)
        if unread:
            rec.unmet["line-length"] = "; ".join(unread)
        rec.add(
            width,
            records.line_faults(blocks, facts, checks["line-length"].value),
            ["line-length"] if blocks else [],
        )
    if "fluid-zoom" in checks:
        fluid = page.evaluate(rec.fluid)
        if fluid["unread"]:
            rec.unmet["fluid-zoom"] = UNREAD
        base = {int(k): v for k, v in fluid["sizes"].items()}
        if base:
            v = checks["fluid-zoom"].value
            tall = conditions.height_at(width, at.heights)
            zoom = viewer.page_as(
                {**conditions.device(width), "device_scale_factor": v["zoom"]}
            )
            load_drawn(
                zoom,
                at.url,
                width,
                at.heights,
                view=(round(width / v["zoom"]), round(tall / v["zoom"])),
            )
            zoomed_px = {
                int(k): [None, px * v["zoom"]]
                for k, (_, px) in zoom.evaluate(records.SIZES_JS, list(base)).items()
            }
            sized = viewer.page_raised(width, raised["fluid-zoom"])
            sized_px = {
                int(k): val
                for k, val in sized.evaluate(records.SIZES_JS, list(base)).items()
            }
            rec.add(
                width,
                records.fluid_faults(base, zoomed_px, sized_px, v, slack=GROW_SLACK),
                ["fluid-zoom"],
            )
    if "label-value" in checks and "label-value" in got["seen"]:
        sized = viewer.page_raised(width, raised["label-value"])
        more = sized.evaluate(rec.read, {**args, "lines": rec.lines(("label-value",))})
        if more["pageGrown"]:
            viewer.reload_next(sized)
        size = checks["label-value"].value["size"]
        rec.add(
            width,
            [
                {**f, "detail": f"{f['detail']}, with text at {size * 100:g}%"}
                for f in more["faults"]
            ],
        )
    if "safe-bottom" in checks and rec.phone(width):
        viewer.load(viewer.safe, width)
        got = viewer.safe.evaluate(
            rec.inset, [checks["safe-bottom"].value["inset"], records.EDGE]
        )
        rec.add(width, got["faults"], ["safe-bottom"] if got["seen"] else [])
    if uneven:
        boxes = [i for c in uneven for s in c["sections"] for i, _ in s["boxes"]]
        rec.add(
            width, records.text_edge_faults(uneven, rec.box_edge.visible(page, boxes))
        )


def records_after(browser, at, rec, page_as, *, tick):
    checks = rec.checks
    widths = [w for w, _ in rec.notes]

    def narrow(under, mode):
        held = [w for w in widths if w < under]
        if not held:
            rec.unmet[mode] = f"the sweep holds no width under {under:g} px"
        return [w for w in SHOT_WIDTHS if w in held] or held[:1]

    if "card-media" in checks:
        cards = [(w, n.get("cards", [])) for w, n in rec.notes]
        if any(c for _, c in cards):
            rec.seen.add("card-media")
        for w, faults in records.card_media_faults(
            cards, checks["card-media"].value["threshold"]
        ):
            rec.add(w, faults)
    if "logo-version" in checks:
        logos = [(w, n.get("logo")) for w, n in rec.notes]
        if any(n for _, n in logos):
            rec.seen.add("logo-version")
        for w, faults in records.logo_faults(logos):
            rec.add(w, faults)
    if "fluid-width" in checks:
        chains = sorted((w, n["containers"]) for w, n in rec.notes)
        if any(chain for _, chain in chains):
            rec.seen.add("fluid-width")
        for w, faults in loads.container_faults(chains, records.EDGE).items():
            rec.add(w, faults)
    _in_views(browser, at, rec, page_as, tick=tick)
    if "tabs-narrow" in checks:
        off = runner.new_context(browser, java_script_enabled=False, **conditions.PHONE)
        off.set_default_timeout(at.timeout)
        bare = off.new_page()
        tabbed = narrow(rec.phone_under, "tabs-narrow")
        for n, w in enumerate(tabbed, 1):
            page = page_as(conditions.device(w))
            load_drawn(page, at.url, w, at.heights)
            panels = page.evaluate(records.TABS_JS, None)
            if panels:
                rec.seen.add("tabs-narrow")
                faults = records.tab_faults(panels, True)
                ids = [p["id"] for p in panels if p["id"]]
                if ids:
                    bare.set_viewport_size(
                        {"width": w, "height": conditions.height_at(w, at.heights)}
                    )
                    bare.goto(at.url, wait_until="load")
                    faults += records.tab_faults(
                        bare.evaluate(records.TABS_JS, ids), False
                    )
                rec.add(w, faults)
            tick(tab=(n, len(tabbed)))
        off.close()
    if "popover-sheet" in checks:
        overlay = siblings.load(HERE, "drive-overlay.py")
        under = checks["popover-sheet"].value["under"]
        popped = narrow(under, "popover-sheet")
        for n, w in enumerate(popped, 1):
            page = page_as(conditions.device(w))
            load_drawn(page, at.url, w, at.heights)
            faults = []
            for ov in overlay.find(page):
                if ov.kind not in ("popover", "menu") or ov.trigger is None:
                    continue
                try:
                    state = overlay.open(page, ov)
                except overlay.OverlayError as exc:
                    expected(exc, "said as not judged")
                    rec.unmet["popover-sheet"] = str(exc)
                    continue
                if state["open"] and ov.target:
                    rec.seen.add("popover-sheet")
                    got = page.evaluate(rec.sheet, [ov.target, records.EDGE])
                    if not got["sheet"]:
                        faults.append(
                            {
                                "kind": "popover-sheet",
                                "subject": got["label"],
                                "detail": f"opens a floating box {round(got['width'])} by {round(got['height'])} px, not a bottom or full-screen sheet, under {under:g} px",
                            }
                        )
                overlay.close(page, ov)
            rec.add(w, faults)
            tick(popover=(n, len(popped)))


def _in_views(browser, at, rec, page_as, *, tick):
    checks = rec.checks

    def load_view(page, view):
        load_drawn(page, at.url, view[0], at.heights, view=view)

    def short():
        page = page_as(conditions.PHONE)
        under = checks["short-viewport"].value["under"]
        return loads.pinned_faults(
            page, load_view, rec.scripts, under=under, edge=records.EDGE
        )

    def safe():
        context = runner.new_context(browser, **conditions.PHONE)
        context.set_default_timeout(at.timeout)
        try:
            page = context.new_page()
            return loads.edge_faults(page, load_view, rec.scripts, edge=records.EDGE)
        finally:
            context.close()

    def mirror():
        low, high = at.devices
        found, seen = {}, False
        for width in {min(max(w, low), high) for w in loads.MIRRORED_AT}:
            read = []
            for direction in ("ltr", "rtl"):
                with conditions.open_page(
                    browser,
                    at.url,
                    direction=direction,
                    width=width,
                    viewport={
                        "width": width,
                        "height": conditions.height_at(width, at.heights),
                    },
                    timeout=at.timeout,
                ) as page:
                    conditions.settle_drawn(page)
                    read.append(
                        page.evaluate(
                            rec.scripts["mirror"], [at.parts.get("logo"), records.EDGE]
                        )
                    )
            why = loads.unmirrored(*read)
            if why:
                rec.unmet["rtl-layout"] = why
                return {}, False
            found[width] = loads.mirror_faults(*read)
            seen = seen or loads.mirrored(read[0])
        return found, seen

    def spaces():
        low, high = at.devices
        v = checks["large-spaces"].value
        phone, desk = (
            max(conditions.PHONE_WIDTH, low),
            min(conditions.DESKTOP_WIDTH, high),
        )
        if not (rec.phone(phone) and desk >= DESK_FROM):
            rec.unmet["large-spaces"] = (
                "the device range holds no phone width beside a desktop one"
            )
            return {}, False
        read = []
        for width in (desk, phone):
            page = page_as(conditions.device(width))
            load_drawn(page, at.url, width, at.heights)
            args = {**record_args(at, width, rec), "lines": {"large-spaces": v}}
            read.append(page.evaluate(rec.read, args)["notes"]["spaces"])
        faults, seen = spacing.space_faults(*read, v, edge=records.EDGE)
        return {phone: faults}, seen

    def languages():
        return translations(at, rec, page_as)

    asked = [
        (name, judge)
        for name, judge in (
            ("short-viewport", short),
            ("safe-area", safe),
            ("rtl-layout", mirror),
            ("large-spaces", spaces),
            ("translated-column", languages),
        )
        if name in checks
    ]
    for n, (name, judge) in enumerate(asked, 1):
        found, seen = judge()
        rec.in_views += sorted(found.items())
        if seen:
            rec.seen.add(name)
        tick(view=(n, len(asked)))


def translations(at, rec, page_as):
    from playwright.sync_api import Error as PlaywrightError

    low, high = at.span
    widths = [w for w in SHOT_WIDTHS if low <= w <= high] or [low]
    first = page_as(conditions.device(widths[0]))
    load_drawn(first, at.url, widths[0], at.heights)
    served = first.evaluate(spacing.LANGUAGES_JS)
    if not served["others"]:
        return {}, False
    found, seen = collections.defaultdict(list), False
    own = {"lang": served["own"] or "its own language", "url": at.url, "far": False}
    for page_in in (own, *served["others"]):
        if page_in["far"]:
            rec.unmet["translated-column"] = (
                f"its {page_in['lang']} page is on another site, {page_in['url']}"
            )
            continue
        for width in widths:
            page = page_as(conditions.device(width))
            try:
                load_drawn(page, page_in["url"], width, at.heights)
            except PlaywrightError as exc:
                if "net::ERR_" not in str(exc):
                    raise
                expected(exc, "said as not judged")
                status = "nothing"
            else:
                status = page.evaluate(spacing.STATUS_JS)
            if status == "nothing" or status >= NO_PAGE:
                rec.unmet["translated-column"] = (
                    f"its {page_in['lang']} page, {page_in['url']}, answers {status}"
                )
                break
            words = page.evaluate(rec.scripts["words"], records.EDGE)
            seen = seen or words["held"]
            found[width] += spacing.word_faults(words, page_in["lang"])
    return found, seen


class Viewer:
    def __init__(self, browser, at, rec):
        self.browser, self.at, self.pages, self.loaded_width = browser, at, {}, {}
        self.rec, self.loading = rec, set()
        defaults = (
            self.page_at(conditions.LOW).evaluate(DEFAULT_SIZES_JS)
            if "size" in at.text or (rec and RECORD_SIZES.keys() & set(at.checks))
            else None
        )
        self.raised = None
        if "size" in at.text:
            factor = at.modes["size"].value
            self.raised = tuple(round(px * factor) for px in defaults)
        self.safe, self.record_sizes = None, {}
        if rec:
            for name, key in RECORD_SIZES.items():
                if name in at.checks:
                    factor = at.checks[name].value[key]
                    self.record_sizes[name] = tuple(
                        round(px * factor) for px in defaults
                    )
            if "safe-bottom" in at.checks:
                context = runner.new_context(browser, **conditions.PHONE)
                context.set_default_timeout(at.timeout)
                self.safe = context.new_page()
                context.new_cdp_session(self.safe).send(
                    "Emulation.setSafeAreaInsetsOverride",
                    {"insets": {"bottom": at.checks["safe-bottom"].value["inset"]}},
                )

    def page_as(self, options, sizes=None):
        key = (tuple(sorted(options.items())), sizes)
        if key not in self.pages:
            context = runner.new_context(self.browser, **options)
            context.set_default_timeout(self.at.timeout)
            page = context.new_page()
            if sizes:
                standard, fixed = sizes
                context.new_cdp_session(page).send(
                    "Page.setFontSizes",
                    {"fontSizes": {"standard": standard, "fixed": fixed}},
                )
            self.pages[key] = page
        return self.pages[key]

    def start_load(self, page, width):  # #975
        go(page, self.at.url, width, self.at.heights, until="commit")
        self.loading.add(page)

    def load(self, page, width):
        if page not in self.loading:
            return load_drawn(page, self.at.url, width, self.at.heights)
        self.loading.remove(page)
        page.wait_for_load_state("load")
        return conditions.settle_drawn(page)

    def start_others(self, width):
        sizes = self.record_sizes.get("text-resize")
        if sizes:
            self.start_load(self.page_as(conditions.device(width), sizes), width)
        if conditions.is_phone(width):
            self.start_load(self.page_as(conditions.MOBILE), width)
        if self.safe and self.rec.phone(width):
            self.start_load(self.safe, width)

    def page_raised(self, width, sizes):
        page = self.page_as(conditions.device(width), sizes)
        if self.loaded_width.get(page) != width:
            self.load(page, width)
            self.loaded_width[page] = width
        return page

    def reload_next(self, page):
        del self.loaded_width[page]

    def page_at(self, width):
        return self.page_as(conditions.device(width))


def at_width(viewer, at, width, rec):
    page = viewer.page_at(width)
    looping = load_drawn(page, at.url, width, at.heights)
    viewer.start_others(width)
    base = measure(page, at.cta, at.focal)
    faults = [unplaced(f) for f in base["faults"] if "place" not in f or f["reflow"]]
    if conditions.is_phone(width):
        mobile = viewer.page_as(conditions.MOBILE)
        viewer.load(mobile, width)
        faults = faults + viewport_faults(width, mobile.evaluate(VIEWPORT_JS))
    part = rec.fresh() if rec else None
    icons = (
        page.evaluate(rec.growth, {"asked": None, **page_icons.measures(at.parts)})
        if part and "icon-grow" in rec.checks
        else []
    )
    if part:
        read_records(viewer, page, width, part)
    if "spacing" in at.text:
        viewer.start_load(page, width)
    sized = functools.cache(
        lambda raised: measure(viewer.page_raised(width, raised), None)
    )
    if part and "text-resize" in rec.checks:
        size = rec.checks["text-resize"].value["size"]
        part.add(
            width,
            resize_faults(base, sized(viewer.record_sizes["text-resize"]), size),
            ["text-resize"] if base["sizes"] else [],
        )
    if icons:
        raised = viewer.record_sizes["icon-grow"]
        sized(raised)
        grown = viewer.page_raised(width, raised).evaluate(
            rec.growth,
            {"asked": [i["at"] for i in icons], **page_icons.measures(at.parts)},
        )
        size = rec.checks["icon-grow"].value["size"]
        part.add(
            width,
            page_icons.growth_faults(icons, grown, size=size, slack=GROW_SLACK),
            ["icon-grow"],
        )
    text = {}
    if "spacing" in at.text:
        text["spacing"] = spaced_at(viewer, page, at, width, base)
    if "zoom" in at.text:
        got = zoomed_at(viewer.page_as, at, width, base)
        if got is not None:
            text["zoom"] = got
    if "size" in at.text:
        text["size"] = text_faults(
            base, sized(viewer.raised), grow=at.modes["size"].value
        )
    return width, looping, base["arts"], faults, part, text


def run(at, when):
    widths = sweep_widths(at.step, *at.span)
    found, arts, shots, looping = [], [], [], 0
    text = {name: [] for name in at.text}
    rec = Records(at) if at.records else None
    tick = progress.Progress("layout").tick
    with conditions.chromium(at) as browser:
        viewer = Viewer(browser, at, rec)

        def share(own, some, step):
            viewer_here = viewer if own is browser else Viewer(own, at, rec)
            got = []
            for width in some:
                got.append(at_width(viewer_here, at, width, rec))
                step()
            return got

        swept = runner.spread(browser, widths, share, jobs=at.jobs, tick=tick)
        for width, loops, art, faults, part, more in swept:
            looping = max(looping, loops)
            arts.append((width, art))
            found.append((width, faults))
            if part:
                rec.take(part)
            for name, got in more.items():
                text[name].append((width, got))
        if rec:
            rec.settle_navs()
            records_after(browser, at, rec, viewer.page_as, tick=tick)
        shooting = sorted(
            {w for w in (*SHOT_WIDTHS, *at.devices) if at.span[0] <= w <= at.span[1]}
        )
        for n, width in enumerate(shooting, 1):
            page = viewer.page_at(width)
            load_drawn(page, at.url, width, at.heights)
            path = os.path.join(at.out, f"layout-{width}-{conditions.stamp(when)}.png")
            page_shot.save(page, path)
            shots.append(path)
            tick(screenshot=(n, len(shooting)))
    return settle_focal(found, arts, at.focal), shots, looping, text, viewer.raised, rec


def settle_focal(found, arts, focal):
    sizes = collections.defaultdict(dict)
    for width, got in arts:
        for art in got:
            sizes[art["subject"]].setdefault(tuple(art["natural"]), width)
    unmeasured = {
        subject: "loads art files of different sizes ("
        + ", ".join(f"{fw}x{fh} px at {at} px" for (fw, fh), at in seen.items())
        + "), so the focal box's pixels name no one file"
        for subject, seen in sizes.items()
        if len(seen) > 1
    }
    for selector in dict.fromkeys(f["selector"] for f in focal):
        if found and all(
            any(f["kind"] == "unshown" and f["subject"] == selector for f in faults)
            for _, faults in found
        ):
            unmeasured[selector] = "is shown at no swept width"
    added = [
        {"kind": "unmeasured", "subject": subject, "detail": detail}
        for subject, detail in unmeasured.items()
    ]
    return [
        (
            width,
            [
                f
                for f in faults
                if f["kind"] not in ("crop", "unshown")
                or f["subject"] not in unmeasured
            ]
            + added,
        )
        for width, faults in found
    ]


def gating(at):
    return at.step <= GATE_STEP and at.span == at.devices


def not_gating(at):
    if gating(at):
        return None
    low, high = at.devices
    return f"NOT A GATING SWEEP: the craft gate needs {low}–{high} px every {GATE_STEP} px or finer{f' to {STEPPED}' if high > STEPPED else ''}"


def span_options(p, at):
    devices = _span(p, "--devices", at.devices, (conditions.LOW, conditions.HIGH))
    return devices, _span(p, "--widths", at.widths, devices)


def _span(p, flag, value, within):
    if value is None:
        return within
    m = re.fullmatch(r"(\d+)-(\d+)", value)
    span = (int(m[1]), int(m[2])) if m else ()
    if not span or not within[0] <= span[0] <= span[1] <= within[1]:
        p.error(
            f"{flag} wants LOW-HIGH within {within[0]}-{within[1]}, e.g. 1100-1340 — got {value!r}"
        )
    return span


def span_arguments(p, read="sweep"):
    p.add_argument(
        "--devices",
        metavar="LOW-HIGH",
        help=f"the device range the project states, within {conditions.LOW}–{conditions.HIGH} px; a whole sweep covers it",
    )
    p.add_argument(
        "--widths",
        metavar="LOW-HIGH",
        help=f"part of the device range to {read}",
    )
    runner.jobs_argument(p, read)


def answers(at, runs, text_runs):
    failed = {
        k.question for k in KINDS if any(r["kind"] == k.key for r in failing(runs))
    }
    verdicts = {q: "fail" if q in failed else "pass" for q in QUESTIONS}
    if verdicts[FOCAL_QUESTION] == "pass" and any(
        r["kind"] == "unmeasured" for r in runs
    ):
        verdicts[FOCAL_QUESTION] = "cannot measure"
    if at.cta is None:
        verdicts[CTA_QUESTION] = None
    if not at.focal:
        verdicts[FOCAL_QUESTION] = None
    spaced = text_runs.get("spacing")
    verdicts[SPACING_QUESTION] = (
        None if spaced is None else "fail" if failing(spaced, TEXT_KINDS) else "pass"
    )
    return verdicts


def failing(runs, kinds=KINDS):
    passing = {k.key for k in kinds if not k.fails}
    return [r for r in runs if r["kind"] not in passing]


def condition(mode):
    if mode.name == "spacing":
        v = mode.value
        return (
            f"with line height {v['line-height']:g}, spacing after paragraphs {v['after-paragraph']:g}, "
            f"letter spacing {v['letter-spacing']:g} and word spacing {v['word-spacing']:g} times the font size"
        )
    if mode.name == "zoom":
        return f"at {mode.value * 100:g}% browser zoom, on screens {conditions.LOW * mode.value:g} px wide and wider"
    return f"with the browser's default text size raised to {mode.value * 100:g}%"


def report(at, widths, runs, shots, *, text_runs, verdicts, looping, when, json_path):
    bands = ", ".join(
        f"{tall} px tall at {low}–{high} px ({name})"
        for (name, low, high), tall in zip(conditions.BANDS, at.heights, strict=True)
    )
    lines = [
        f"check-layout: {at.url}",
        f"swept {len(widths)} widths, {at.span[0]}–{at.span[1]} px every {at.step} px{f' to {STEPPED}' if at.span[0] < STEPPED < at.span[1] else ''}; the first screen is {bands}",
    ]
    note = not_gating(at)
    if note:
        lines.append(note)
    if looping:
        lines.append(
            f"{looping} looping animation(s) never finish, so the layout was measured mid-loop"
        )
    for question in QUESTIONS:
        if verdicts[question] is None:
            lines.append(f"{question}: not checked, no {OPTIONAL[question]} given")
            continue
        lines.append(f"{question}: {verdicts[question]}")
        lines.extend(listed([k for k in KINDS if k.question == question], runs))
        if verdicts[question] == "cannot measure":
            lines.append(
                "  judge each art not measured by eye, in the screenshots below"
            )
    if verdicts[SPACING_QUESTION] is None:
        lines.append(f"{SPACING_QUESTION}: not checked, no --text spacing given")
    for name in at.text:
        mode = at.modes[name]
        if name == "spacing":
            lines.append(f"{SPACING_QUESTION}: {verdicts[SPACING_QUESTION]}")
        else:
            lines.append(f"text at {mode.value * 100:g}%, by {mode.id}'s value:")
        lines.append(f"  {condition(mode)}, beside the page at 100%:")
        kinds = [k for k in TEXT_KINDS if name != "spacing" or k.key != "grow"]
        lines.extend("  " + line for line in listed(kinds, text_runs[name]))
        if any(r["kind"] == "reveal" for r in text_runs[name]):
            lines.append(
                f"  text hidden in a link or beside a control fails nothing here: {REVEAL_QUESTION}'s look critics judge whether it can be shown"
            )
    lines.append(f"screenshots, run at {when.isoformat(timespec='seconds')} UTC:")
    lines.extend(f"  {s}" for s in shots)
    lines.append(f"every width's findings: {json_path}")
    return "\n".join(lines)


def record_report(at, runs, verdicts):
    lines = [f"records, by {at.table}'s lines:"]
    modes = {**at.checks, **{n: at.modes[n] for n in at.unmet}}
    for record, verdict in verdicts.items():
        mine = [name for name, m in modes.items() if m.id == record]
        why = [at.unmet[n] for n in mine if n in at.unmet]
        lines.append(
            f"{record}: {verdict}{f' ({why[0]})' if verdict == 'not judged' else ''}"
        )
        for r in runs:
            if r["kind"] in mine:
                lines.append(
                    f"    {span(r)}: {r['subject']} {r['detail']} (at {r['from']} px)"
                )
    return "\n".join(lines)


def listed(kinds, runs):
    lines = []
    for kind in kinds:
        mine = [r for r in runs if r["kind"] == kind.key]
        lines.append(f"  {kind.title}: {len(mine) or 'none'}")
        for r in mine:
            lines.append(
                f"    {span(r)}: {r['subject']} {r['detail']} (at {r['from']} px)"
            )
    return lines


def parse(argv):
    p = argparse.ArgumentParser(
        prog="check-layout.py",
        description="Sweep a page from 320 to 1920 px, and at 2560, for sideways scroll, cut-off text, overlap, a phone viewport not at the phone's width or blocking zoom, a call to action off the first screen, and an art's focal box out of view.",
    )
    p.add_argument("url", help="an http(s) URL, or a local HTML file")
    p.add_argument(
        "--out",
        required=True,
        metavar="DIR",
        help="where the screenshots and layout.json go",
    )
    p.add_argument(
        "--cta",
        metavar="SELECTOR",
        help="the call to action that must sit wholly in the first screen",
    )
    p.add_argument("--step", type=int, default=GATE_STEP, metavar="PX")
    span_arguments(p)
    p.add_argument(
        "--heights",
        default=",".join(map(str, conditions.HEIGHTS)),
        metavar="PHONE,TABLET,DESKTOP",
        help="the first screen's height in each band",
    )
    p.add_argument(
        "--timeout",
        type=int,
        default=runner.LOAD_TIMEOUT_MS,
        metavar="MS",
        help="for each load",
    )
    p.add_argument(
        "--text",
        action="append",
        default=[],
        choices=tuple(MODES),
        help="also sweep with WCAG 1.4.12's spacing, at browser zoom, or with a raised default text size",
    )
    p.add_argument(
        "--records",
        action="store_true",
        help="also answer every record the table gives a check line",
    )
    p.add_argument(
        "--parts",
        dest="parts_file",
        metavar="FILE",
        help="the building session's parts declaration, for the records that read a part",
    )
    p.add_argument(
        "--brief",
        dest="facts",
        action="append",
        default=[],
        metavar="KEY=VALUE",
        help=f"a fact from the brief: {'; '.join(f'{k}={chr(124).join(v)}' for k, v in records.BRIEF.items())}",
    )
    p.add_argument(
        "--table", default=TABLE, metavar="FILE", help="the --text and --records values"
    )
    p.add_argument(
        "--focal",
        action="append",
        default=[],
        metavar="SELECTOR=X,Y,W,H",
        help="an art's element and the focal box its brief declares, in the art file's pixels, that must stay wholly in view",
    )
    conditions.add_date(p)
    at = p.parse_args(argv)
    focal = []
    for value in at.focal:
        m = FOCAL_ARG.fullmatch(value)
        if not m or not m[1].strip() or float(m[4]) <= 0 or float(m[5]) <= 0:
            p.error(
                f"--focal wants SELECTOR=X,Y,W,H, the focal box in the art's pixels with a width and height over 0, e.g. .hero=1100,350,200,200 — got {value!r}"
            )
        focal.append(
            {"selector": m[1].strip(), "box": [float(n) for n in m.groups()[1:]]}
        )
    at.focal = focal
    at.text = list(dict.fromkeys(at.text))
    at.modes = {}
    try:
        if at.text or at.records:
            with open(at.table, encoding="utf8") as fh:
                at.modes = parse_table(fh.read())
    except OSError as exc:
        p.error(f"cannot read --table {at.table}: {exc.strerror}")
    except TableError as exc:
        p.error(f"--table {at.table}: {exc}")
    missing = [name for name in at.text if name not in at.modes]
    if missing:
        p.error(f"--table {at.table} has no {' or '.join(missing)} line")
    at.brief = {}
    for fact in at.facts:
        key, _, value = fact.partition("=")
        if value not in records.BRIEF.get(key, ()):
            p.error(
                f"--brief wants {' or '.join(f'{k}={chr(124).join(v)}' for k, v in records.BRIEF.items())}, got {fact!r}"
            )
        at.brief[key] = value
    at.parts = {}
    if at.parts_file:
        probe = siblings.load(HERE, "probe.py")
        try:
            with open(at.parts_file, encoding="utf8") as fh:
                selected, nulls = probe.declared_parts(fh.read())
            at.parts = {**nulls, **selected}
        except OSError as exc:
            p.error(f"cannot read --parts {at.parts_file}: {exc.strerror}")
        except probe.DeclarationError as exc:
            p.error(f"--parts {at.parts_file} {exc}")
    at.checks, at.unmet = {}, {}
    if at.records:
        for name, mode in at.modes.items():
            if name in records.CHECKS:
                why = records.missing(name, at.parts, at.brief)
                if why:
                    at.unmet[name] = why
                else:
                    at.checks[name] = mode
        if "phone-width" not in at.checks:
            p.error(f"{at.table} has no phone-width line, which --records needs")
        for name, needed in READS_LINE:
            if name in at.checks and needed not in at.checks:
                p.error(f"{at.table} has no {needed} line, which {name} needs")
    if at.step < 1:
        p.error("--step wants 1 or more")
    wants = f"--heights wants three heights in px, e.g. {','.join(map(str, conditions.HEIGHTS))}"
    try:
        at.heights = tuple(int(n) for n in at.heights.split(","))
    except ValueError:
        p.error(wants)
    if len(at.heights) != 3 or min(at.heights) < 1:
        p.error(wants)
    at.devices, at.span = span_options(p, at)
    at.url = runner.page_url(p, at.url)
    return p, at


def main(argv):
    p, at = parse(argv)
    when, json_path = answers_file.start(at.out, "layout.json", "layout-*-*.png")
    try:
        got, code = runner.run_browser(
            lambda: run(at, when),
            at.timeout,
            at.url,
            (
                f"cannot measure {at.url}, because this page:",
                "No question is answered.",
            ),
        )
    except BadSelectorError as exc:
        flag, selector, message = exc.args
        p.print_usage(sys.stderr)
        print(
            f"check-layout.py: error: {flag} {selector!r} is not a selector the browser accepts: {message}",
            file=sys.stderr,
        )
        return 2
    if code:
        return code
    found, shots, looping, text, raised, rec = got
    runs = ranges(found)
    text_runs = {name: ranges(text[name], TEXT_KINDS) for name in at.text}
    verdicts = answers(at, runs, text_runs)
    record_runs, record_answers = [], {}
    if at.records:
        at.unmet.update(rec.unmet)
        swept = [(w, rec.found.get(w, [])) for w in sorted(rec.found)]
        record_runs = ranges(swept, RECORD_KINDS)
        for view in rec.in_views:
            record_runs += ranges([view], RECORD_KINDS)
        by_mode = collections.defaultdict(list)
        for r in record_runs:
            by_mode[r["kind"]].append(r)
        named = {**at.checks, **{n: at.modes[n] for n in at.unmet}}
        record_answers = records.answers(named, by_mode, rec.seen, at.unmet)
    widths = [w for w, _ in found]
    answers_file.write(
        json_path,
        at.url,
        when,
        gating=gating(at),
        step=at.step,
        devices=at.devices,
        span=at.span,
        looping_animations=looping,
        heights=dict(zip([b[0] for b in conditions.BANDS], at.heights, strict=True)),
        cta=at.cta,
        focal=at.focal,
        answers=verdicts,
        ranges=runs,
        screenshots=shots,
        widths=[{"width": w, "faults": f} for w, f in found],
        records={
            "answers": record_answers,
            "not_judged": {at.modes[n].id: why for n, why in at.unmet.items()},
            "ranges": record_runs,
        }
        if at.records
        else None,
        text={
            name: {
                "record": at.modes[name].id,
                "value": at.modes[name].value,
                "ranges": text_runs[name],
                **({"default_sizes": raised} if name == "size" else {}),
                "widths": [{"width": w, "faults": f} for w, f in text[name]],
            }
            for name in at.text
        },
    )
    print(
        report(
            at,
            widths,
            runs,
            shots,
            text_runs=text_runs,
            verdicts=verdicts,
            looping=looping,
            when=when,
            json_path=json_path,
        )
    )
    print(conditions.shown_line(at))
    if at.records:
        print(record_report(at, record_runs, record_answers))
    lost = [r for rs in text_runs.values() for r in failing(rs, TEXT_KINDS)]
    if failing(runs) or lost or record_runs:
        return 1
    return 6 if verdicts[FOCAL_QUESTION] == "cannot measure" else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
