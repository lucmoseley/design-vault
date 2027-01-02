import collections
import contextlib
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

page_reading = siblings.load(HERE, "page-reading.py")
answering = siblings.load(HERE, "access-answers.py")
conditions = siblings.load(HERE, "conditions.py")
contrasts = siblings.load(HERE, "access-contrast.py")
offview = siblings.load(HERE, "access-offview.py")
maths = siblings.load(HERE, "access-pixels.py")
prelude = siblings.load(HERE, "access-page.py")
sheets = siblings.load(HERE, "sheets.py")
reveal = siblings.load(HERE, "scroll-reveal.py")
pseudo_boxes = siblings.load(HERE, "access-boxes.py")
details = siblings.load(HERE, "drive-details.py")
colour_space = contrasts.colour_space

PALETTE, MORE, FORCED = QUESTION_IDS = (
    "vault.dark-palette",
    "vault.more-contrast",
    "vault.forced-marks",
)
QUESTIONS = tuple(
    zip(
        QUESTION_IDS,
        (
            "accents and filled containers in the dark theme",
            "an answer to prefers-contrast: more",
            "text, icons, states and chart marks under forced colours",
        ),
        strict=True,
    )
)
OPT_OUTS = ("chart", "swatch", "colour-picker")

INVERT_SHARE = 0.5  # guess, #938
BRAND_CHROMA = 0.13  # guess, #938
HUE_KEPT = 50  # guess, #938
MAX_GROUPS = 40  # guess, #938
NAMED_SHOWN = 6  # guess, #938
HELD_DP = 1  # guess, #938

PATH_JS = (
    page_reading.CHILD_PATH_JS
    + r"""const named = new Map();
const elementAt = ({ path, tag, name }) => {
  const there = path.reduce((e, i) => e && e.children[i], document.documentElement);
  if (there && inScope(there) && there.localName === tag && label(there) === name) return there;
  if (!named.has(tag)) named.set(tag, new Map([...document.querySelectorAll(tag)].filter(inScope).reverse().map((e) => [label(e), e])));
  return named.get(tag).get(name) || null;
};
const placeOf = (el) => ({ path: pathOf(el), tag: el.localName, name: label(el) });
"""
)

STATE_JS = (
    PATH_JS
    + r"""
const STATES = ['aria-checked', 'aria-selected', 'aria-pressed', 'aria-current'];
const GROUP = '[role=tablist], [role=listbox], [role=radiogroup], [role=toolbar], [role=menubar], [role=menu], nav, ul, ol';
const isOn = (el, name) => el.hasAttribute(name) && el.getAttribute(name) !== 'false';
const onStates = (el) => STATES.filter((n) => isOn(el, n));
const chain = (el, group) => { const out = []; for (let e = el; e && e !== group; e = e.parentElement) out.push(e); return out; };
const lookPairs = (el) => {
  const group = el.parentElement.closest(GROUP) || el.parentElement, mine = chain(el, group), names = onStates(el);
  const peer = [...group.querySelectorAll(el.localName)].find((p) => p !== el && !names.some((n) => isOn(p, n)) && chain(p, group).length === mine.length);
  return peer ? chain(peer, group).map((p, k) => [mine[k], p]) : null;
};
"""
)

INVERTED_JS = r"""
(share) => {
  const root = document.documentElement, area = root.scrollWidth * root.scrollHeight;
  return [root, document.body, ...document.body.querySelectorAll('*')].filter((el) => {
    const by = css(el).filter.match(/invert\(([\d.]+)\)/);
    if (!by || !parseFloat(by[1]) || el.matches('img, picture, video, canvas, svg, svg *, iframe')) return false;
    const r = el.getBoundingClientRect();
    return el === root || el === document.body || r.width * r.height > share * area;
  }).filter(inScope).map((el) => label(el));
}
"""

CONTAINERS_JS = (
    PATH_JS
    + r"""
([places, FIXED, BRAND]) => {
  const root = css(document.documentElement).colorScheme;
  const read = (el, place) => {
    if (!el || !shown(el) || !inScope(el) || empty(box(el.getBoundingClientRect()))) return null;
    const cs = css(el), fill = rgba(cs.backgroundColor), image = cs.backgroundImage;
    const gradient = /gradient\(/.test(image) && !/url\(/.test(image) ? image : null;
    const filled = image === 'none' && fill[3] >= OPAQUE;
    if (!places && !filled && !gradient) return null;
    return { place, subject: label(el), gradient, fill: filled ? fill.slice(0, 3) : null, ground: backdrop(el.parentElement).slice(0, 3),
      brand: BRAND.some((s) => el.matches(s)),
      own: cs.colorScheme !== root && !/dark/.test(cs.colorScheme) && /light/.test(cs.colorScheme) };
  };
  if (places) return places.map((place) => read(elementAt(place), place));
  const holds = (el) => el.matches('input, textarea, select') || /\S/.test(el.innerText || '') || !!el.querySelector('svg');
  return [...document.body.querySelectorAll('*')]
    .filter((el) => !el.closest('svg') && !disabled(el) && !FIXED.some((s) => el.closest(s)) && holds(el))
    .map((el) => read(el, placeOf(el))).filter(Boolean);
}
"""
)

MARKS_JS = (
    contrasts.PAINT_JS
    + STATE_JS
    + r"""
({ charts, unneeded, FIXED }) => {
  const FIELD = 'input:not([type=hidden], [type=checkbox], [type=radio], [type=range], [type=color], [type=file], [type=image]), textarea, select';
  const marks = [], opaque = 'defs, clipPath, mask, marker, pattern, symbol';
  const add = (el, kind, more = {}) => marks.push({ ...placeOf(el), pseudo: null, kind,
    subject: label(el, more.pseudo ? `::${more.pseudo}` : ''), where: null, exempt: false,
    fixed: FIXED.some((s) => el.closest(s)), ...more });
  const drawn = (el) => shown(el) && !disabled(el) && reachable(el);
  const masked = (cs) => cs.maskImage !== 'none';
  const inked = (cs) => cs.backgroundImage !== 'none' || painted(cs.backgroundColor);
  const drawsText = (el) => [...el.querySelectorAll('*'), el].some(drawsOwnText);
  const where = (el, cs) => {
    if (masked(cs) || el.matches('[role=img]')) return 'named';
    const control = el.closest(CONTROL);
    return control && !drawsText(control) ? 'control' : 'loose';
  };
  for (const el of document.body.querySelectorAll('*')) {
    if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE', 'OPTION'].includes(el.tagName) || !inScope(el) || !drawn(el)) continue;
    const chart = charts.map((s) => el.closest(s)).find(Boolean);
    const inSvg = !!el.closest('svg');
    if (el.matches(FIELD) || (!inSvg && drawsOwnText(el))) add(el, 'text');
    if (chart) {
      const exempt = unneeded.some((s) => { const m = el.closest(s); return m && chart.contains(m); });
      const cs = css(el);
      if (inSvg ? !el.closest(opaque) && el.matches(SHAPES + ', text') : !el.children.length && !/\S/.test(el.textContent) && inked(cs))
        add(el, el.localName === 'text' ? 'text' : 'chart mark', { exempt, chart: charts.findIndex((s) => el.closest(s)) });
      continue;
    }
    if (inSvg) {
      if (!el.parentElement.closest('svg')) add(el, 'icon', { where: 'named' });
      continue;
    }
    if (el.localName === 'img') {
      if (/\.svg([?#]|$)|^data:image\/svg/.test(el.currentSrc)) add(el, 'icon', { where: 'named' });
      continue;
    }
    if (el.matches('video, canvas, iframe, object, embed, input, textarea, select, progress, meter')) continue;
    const cs = css(el);
    if (!el.children.length && !/\S/.test(el.textContent) && inked(cs)) add(el, 'icon', { where: where(el, cs) });
    for (const pseudo of ['before', 'after']) {
      const ps = getComputedStyle(el, `::${pseudo}`);
      if (/^(none|normal)$/.test(ps.content) || ps.display === 'none' || !inked(ps)) continue;
      add(el, 'icon', { pseudo, where: where(el, ps) });
    }
  }
  for (const el of document.body.querySelectorAll(['input[type=checkbox]', 'input[type=radio]', ...STATES.map((n) => `[${n}]`)].join(', '))) {
    if (disabled(el) || !inScope(el)) continue;
    if (el.localName === 'input') {
      if (el.type === 'radio' && !el.checked) continue;
      const own = drawn(el);
      if (own ? css(el).appearance === 'none' : [...(el.labels || [])].some(drawn)) add(el, 'state');
    } else if (drawn(el) && onStates(el).length) add(el, 'state', { lone: !lookPairs(el) });
  }
  const drawnElsewhere = [...document.querySelectorAll(charts.join(', ') || 'not-an-element')].filter((c) => inScope(c) && shown(c))
    .filter((c) => c.matches('canvas, img') || c.querySelector('canvas, img')).map((c) => label(c));
  return { marks, drawnElsewhere };
}
"""
)

REGISTER_JS = (
    contrasts.PAINT_JS
    + PATH_JS
    + r"""
(marks) => {
  window.__schemeMarks = marks.map((mark) => {
    const el = elementAt(mark);
    if (!el || mark.kind !== 'state' || el.localName !== 'input' || (shown(el) && reachable(el))) return { el };
    return { el: [...(el.labels || [])].find((l) => shown(l) && reachable(l)) || el };
  });
  return window.__schemeMarks.flatMap(({ el }, k) => (el ? [k] : []));
}
"""
)

RECTS_JS = (
    contrasts.PAINT_JS
    + PATH_JS
    + offview.SHIFT_JS
    + r"""
([marks, indexes]) => {
  const placed = (k, rect) => {
    const { el } = window.__schemeMarks[k], boxes = scrollersOf(el);
    return rect && { rect, shift: shiftOf(boxes), scroller: boxes.length ? String(placeOf(boxes[0]).path) : '',
      whole: boxes.length && marks[k].kind !== 'text' && !marks[k].pseudo ? box(el.getBoundingClientRect()) : null };
  };
  const range = document.createRange();
  const union = (rs) => rs.filter((r) => !empty(r)).reduce((a, b) => (a ? [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[2], b[2]), Math.max(a[3], b[3])] : b), null);
  const words = (el) => [...el.childNodes].filter((n) => n.nodeType === 3 && /\S/.test(n.data) && shown(n)).flatMap((n) => {
    range.selectNodeContents(n);
    return [...range.getClientRects()].map((r) => visiblePart(el, box(r)));
  });
  const rectAt = (k) => {
    const mark = marks[k];
    const { pseudo, kind } = mark, el = elementAt(mark);
    if (!el) return null;
    if (kind === 'state' && el.localName === 'input' && !(shown(el) && !empty(rectOf(el)))) return union([...(el.labels || [])].filter(shown).map(rectOf));
    if (!shown(el)) return null;
    if (kind === 'text' && !el.closest('svg')) return union(el.matches('input, textarea, select') ? [visiblePart(el, contentBox(el))] : words(el));
    const r = rectOf(el);
    if (!pseudo) return empty(r) && !el.closest('svg') ? null : r;
    const { pseudoRect, refused } = window.__schemeMarks[k];
    if (refused) return null;
    const own = pseudoRect && box(pseudoRect());
    if (own && !empty(reachablePart(el, own))) return empty(visiblePart(el, own)) ? null : own;
    const ps = getComputedStyle(el, `::${pseudo}`), reach = Math.max(parseFloat(ps.width) || 0, parseFloat(ps.height) || 0);
    const b = box(el.getBoundingClientRect());
    return [b[0] - reach, b[1] - reach, b[2] + reach, b[3] + reach];
  };
  return indexes.map((k) => placed(k, rectAt(k)));
}
"""
)

BOXES_JS = r"""
(found) => {
  for (const [k, quads] of found) {
    const entry = window.__schemeMarks[k];
    entry.refused = !quads;
    if (!quads?.length) continue;
    const [l, t, r, b] = quads[0], at = entry.el.getBoundingClientRect();
    const dx = l - at.left, dy = t - at.top;
    entry.pseudoRect = () => {
      const now = entry.el.getBoundingClientRect();
      return new DOMRect(now.left + dx, now.top + dy, r - l, b - t);
    };
  }
}
"""

GROUP_JS = (
    PATH_JS
    + r"""
(grouped) => {
  const names = ['self', 'before', 'after'].map((n) => `data-scheme-${n}`);
  for (const el of document.querySelectorAll(names.map((n) => `[${n}]`).join(', '))) for (const n of names) el.removeAttribute(n);
  for (const { place, pseudo, group } of grouped) elementAt(place)?.setAttribute(`data-scheme-${pseudo || 'self'}`, group);
}
"""
)

FLIP_JS = (
    STATE_JS
    + r"""
(places) => {
  if (!places) {
    for (const undo of window.__schemeFlips.reverse()) undo();
    return;
  }
  const undos = (window.__schemeFlips = []);
  const put = (el, name, value) => {
    const had = el.getAttribute(name);
    undos.push(() => (had === null ? el.removeAttribute(name) : el.setAttribute(name, had)));
    value === null ? el.removeAttribute(name) : el.setAttribute(name, value);
  };
  const flips = [];
  for (const place of places) {
    const el = elementAt(place);
    if (!el) continue;
    if (el.localName === 'input') {
      const was = el.checked;
      undos.push(() => { el.checked = was; });
      flips.push(() => { el.checked = !was; });
      continue;
    }
    const names = onStates(el), looks = (lookPairs(el) || []).map(([mine, theirs]) => [mine, Object.fromEntries([...theirs.attributes, ...mine.attributes]
      .map((a) => a.name).filter((n) => n === 'class' || (/^data-/.test(n) && !/^data-scheme-/.test(n))).map((n) => [n, theirs.getAttribute(n)]))]);
    flips.push(() => {
      for (const n of names) put(el, n, n === 'aria-current' ? null : 'false');
      for (const [e, look] of looks) for (const [n, v] of Object.entries(look)) put(e, n, v);
    });
  }
  for (const flip of flips) flip();
}
"""
)

OPTED_OUT_JS = r"""
({ allowed }) => [...document.querySelectorAll('*')].filter((el) => {
  const off = (e) => css(e).forcedColorAdjust === 'none';
  return off(el) && !(el.parentElement && off(el.parentElement)) && inScope(el) && shown(el) && !el.matches('input[type=color]');
}).map((el) => ({ subject: label(el), by: allowed.find(([, s]) => el.closest(s))?.[0] || null }))
"""

PANELS_JS = r"""
const panelKey = (d) => {
  if (!d.__panel) {
    const titleOf = (e) => e.querySelector(':scope > summary')?.textContent.trim() ?? '';
    const title = titleOf(d), alike = [...document.querySelectorAll('details')].filter((e) => titleOf(e) === title);
    d.__panel = [`${title} ${alike.indexOf(d)}`, `<details> with ${label(d.querySelector(':scope > summary') || d)}`];
  }
  return d.__panel;
};
"""

NAME_PANELS_JS = (
    PANELS_JS + "() => document.querySelectorAll('details').forEach(panelKey)"
)

PANEL_KEY_JS = PANELS_JS + "(d) => panelKey(d)"

GROUNDS = (
    "Canvas",
    "ButtonFace",
    "Field",
    "Highlight",
    "SelectedItem",
    "Mark",
    "AccentColor",
    "CanvasText",
    "ButtonText",
    "FieldText",
    "HighlightText",
    "SelectedItemText",
    "MarkText",
    "AccentColorText",
    "LinkText",
    "GrayText",
)

TEXT_GROUNDS_JS = r"""
(GROUNDS) => {
  for (const el of document.querySelectorAll('[data-scheme-ground]')) el.removeAttribute('data-scheme-ground');
  if (!GROUNDS || !matchMedia('(forced-colors: active)').matches) return false;
  const probe = document.documentElement.appendChild(document.createElement('i')), keywords = new Map();
  for (const name of GROUNDS) {
    probe.style.backgroundColor = name;
    const drawn = css(probe).backgroundColor;
    if (!keywords.has(drawn)) keywords.set(drawn, name);
  }
  probe.remove();
  const grounds = new Map();
  const groundOf = (el) => {
    if (!el) return 'Canvas';
    if (!grounds.has(el)) grounds.set(el, keywords.get(css(el).backgroundColor) || groundOf(el.parentElement));
    return grounds.get(el);
  };
  for (const el of document.querySelectorAll('body, body *')) el.setAttribute('data-scheme-ground', css(el).forcedColorAdjust === 'none' ? 'transparent' : groundOf(el));
  return true;
}
"""

# Under forced colours the Chromium `playwright` ships repaints a text fill unless it is a system colour, and leaves a
# part set to forced-color-adjust: none as styled.
FORCED_TEXT_CSS = prelude.text_css("Canvas") + "".join(
    f'[data-scheme-ground="{g}"], [data-scheme-ground="{g}"]::before, [data-scheme-ground="{g}"]::after, '
    f'[data-scheme-ground="{g}"]::placeholder {{ -webkit-text-fill-color: {g} !important; }}\n'
    for g in (*GROUNDS, "transparent")
)

HIDDEN_CSS = """
[data-scheme-self="{g}"], [data-scheme-self="{g}"] *, [data-scheme-self="{g}"]::before, [data-scheme-self="{g}"]::after,
[data-scheme-before="{g}"]::before, [data-scheme-after="{g}"]::after {{ visibility: hidden !important; transition: none !important; }}
"""

NOUNS = {
    "text": "text",
    "icon": "an icon",
    "state": "a state",
    "chart mark": "a chart mark",
}
Seen = collections.namedtuple(
    "Seen", "ratio colour box scroller shifted", defaults=("", False)
)
UNSEEN = Seen(1.0, None, None)
Accent = collections.namedtuple(
    "Accent", "role ratio colour link unread", defaults=(False, False)
)


def seen(on, again, off, rect):
    a, b, still = (maths.window(s, rect) for s in (on, off, again))
    drawn = maths.changed(a, b) & ~maths.changed(a, still)
    if not drawn.any():
        return UNSEEN
    ys, xs = np.nonzero(drawn)
    ratios = colour_space.contrast(a[ys, xs].astype(float), b[ys, xs].astype(float))
    left, top = (max(int(round(v)), 0) for v in rect[:2])
    return Seen(
        float(np.max(ratios)),
        a[ys, xs][int(np.argmax(ratios))],
        [left + xs.min(), top + ys.min(), left + xs.max() + 1, top + ys.max() + 1],
    )


def _centre_in(rect, box):
    x, y = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2
    return box[0] <= x <= box[2] and box[1] <= y <= box[3]


def _place_pseudos(page, marks, indexes):
    wanted = [k for k in indexes if marks[k]["pseudo"]]
    if not wanted:
        return
    found = pseudo_boxes.page_boxes(
        page,
        [(f"window.__schemeMarks[{k}].el", marks[k]["pseudo"]) for k in wanted],
        border=True,
    )
    page.evaluate(BOXES_JS, [list(pair) for pair in zip(wanted, found, strict=True)])


@contextlib.contextmanager
def _stilled(page):
    release = page.evaluate_handle(
        prelude.labelled_js("() => ({ release: stillMotion() })")
    )
    try:
        yield
    finally:
        release.evaluate("(held) => held.release()")
        release.dispose()


def marks_seen(page, marks):
    held = page.evaluate(prelude.labelled_js(REGISTER_JS), marks)
    with _stilled(page):
        _place_pseudos(page, marks, held)
    read = {}
    for boxful in offview.boxfuls(page, "__schemeMarks", [held], read):
        (judge,) = boxful.judge
        with _stilled(page):
            if boxful.moved:
                _place_pseudos(page, marks, judge)
            found = page.evaluate(prelude.labelled_js(RECTS_JS), [marks, judge])
        placed = {k: at for k, at in zip(judge, found, strict=True) if at}
        rects = {k: at["rect"] for k, at in placed.items()}
        for k, got in _view_seen(page, marks, rects).items():
            if got.box is not None:
                at = placed[k]
                (x, y) = at["shift"]
                left, top, right, bottom = _run_on(got.box, at["rect"], at["whole"])
                got = got._replace(
                    box=[left + x, top + y, right + x, bottom + y],
                    scroller=at["scroller"],
                    shifted=bool(x or y),
                )
            read[k] = got
    return [read.get(k) for k in range(len(marks))]


def _run_on(drawn, rect, whole):
    if whole is None:
        return drawn
    return [
        w if (w - r) * way > 0 else d
        for d, r, w, way in zip(drawn, rect, whole, (-1, -1, 1, 1), strict=True)
    ]


def _view_seen(page, marks, rects):
    out = {}
    held = list(rects)

    def shoot(which):
        return contrasts.shoot(page, [rects[k] for k in which])

    if not held:
        return out
    on, again = shoot(held), shoot(held)

    def read(which, off):
        if not on.shape[1] == again.shape[1] == off.shape[1]:
            return
        tall = min(shot.shape[0] for shot in (on, again, off))
        for k in which:
            if rects[k][3] <= tall:
                out[k] = seen(on, again, off, rects[k])

    texts = [
        k for k in held if marks[k]["kind"] == "text" and marks[k]["tag"] != "text"
    ]
    states = [k for k in held if marks[k]["kind"] == "state"]
    if texts:
        forced = page.evaluate(prelude.labelled_js(TEXT_GROUNDS_JS), GROUNDS)
        try:
            with sheets.held_css(
                page,
                FORCED_TEXT_CSS if forced else prelude.text_css("transparent"),
            ):
                read(texts, shoot(texts))
        finally:
            page.evaluate(prelude.labelled_js(TEXT_GROUNDS_JS), None)
    if states:
        page.evaluate(prelude.labelled_js(FLIP_JS), [marks[k] for k in states])
        try:
            read(states, shoot(states))
        finally:
            page.evaluate(prelude.labelled_js(FLIP_JS), None)
    rest = [k for k in held if k not in {*texts, *states}]
    groups = maths.hide_groups([[{"rect": rects[k]}] for k in rest])
    page.evaluate(
        prelude.labelled_js(GROUP_JS),
        [
            {"place": marks[k], "pseudo": marks[k]["pseudo"], "group": str(g)}
            for k, g in zip(rest, groups, strict=True)
        ],
    )
    try:
        for g in range(min(max(groups, default=-1) + 1, MAX_GROUPS)):
            mine = [k for k, at in zip(rest, groups, strict=True) if at == g]
            with sheets.held_css(page, HIDDEN_CSS.format(g=g)):
                read(mine, shoot(mine))
    finally:
        page.evaluate(prelude.labelled_js(GROUP_JS), [])
    return out


def _size(box):
    return box[2] - box[0], box[3] - box[1]


def _comparable(a, b):
    return a.scroller == b.scroller or not (a.shifted or b.shifted)


def _is_ground(k, drawn):
    mark, mine = drawn[k]
    box = mine.box
    others = [
        (m, s.box) for j, (m, s) in drawn.items() if j != k and _comparable(mine, s)
    ]
    if mark["kind"] == "chart mark":
        beside = [
            b
            for m, b in others
            if m["kind"] == "chart mark" and m["chart"] == mark["chart"]
        ]
        return bool(beside) and all(
            box[0] <= b[0] and box[1] <= b[1] and box[2] >= b[2] and box[3] >= b[3]
            for b in beside
        )
    area = np.prod(_size(box))
    return any(
        _centre_in(b, box)
        for m, b in others
        if m["kind"] == "text" or (m["kind"] == "icon" and np.prod(_size(b)) < area)
    )


def shown_marks(marks, normal):
    drawn = {
        k: (m, s)
        for k, (m, s) in enumerate(zip(marks, normal, strict=True))
        if s is not None and s.box is not None
    }
    out = []
    for k, (mark, got) in drawn.items():
        if mark["kind"] in ("icon", "chart mark") and _is_ground(k, drawn):
            continue
        if mark["where"] == "loose":
            sides = _size(got.box)
            if min(sides) <= maths.STROKE_PX or max(sides) > contrasts.STRAY_CHART_PX:
                continue
        out.append(k)
    return out


def text_accents(got, phased, table):
    found = {}
    placed = [p for p in maths.phased_texts(got, phased) if not p[0]["logotype"]]
    for text, _, why, worst in maths.element_readings(placed, table.floors):
        *rgb, _ = text["color"]
        big = maths.large(text["size"], text["weight"], table.floors)
        found.setdefault(text["subject"], []).append(
            Accent(
                "large text" if big else "text",
                worst,
                rgb,
                link=text.get("link", False),
                unread=bool(why),
            )
        )
    return found


def text_pairs(light, dark):
    out = []
    for subject, was in light.items():
        now = dark.get(subject, ())
        matched = now if len(now) == len(was) else [None] * len(was)
        out.extend((subject, w, n) for w, n in zip(was, matched, strict=True))
    return out


def _hue_turn(a, b, table):
    (_, ca, ha), (_, cb, hb) = (
        colour_space.oklch(np.array(c, dtype=float)) for c in (a, b)
    )
    if min(ca, cb) < table.hued:
        return 0
    turn = abs(ha - hb) % 360
    return min(turn, 360 - turn)


def _hued(rgb, table):
    return colour_space.oklch(np.array(rgb, dtype=float))[1] >= table.hued


def _tone(rgb):
    return float(
        colour_space.l_star_of_luminance(
            colour_space.luminance(np.array(rgb, dtype=float))
        )
    )


def _once(faults):
    return [f for k, f in enumerate(faults) if f not in faults[:k]]


def accents_judged(pairs, table):
    out = answering.unjudged()
    for subject, was, now in pairs:
        if not (was.link or _hued(was.colour, table)):
            continue
        if was.ratio is None:
            if was.unread:
                out.unmeasured.append(
                    f"{subject} is an accent in light and its contrast there cannot be read"
                )
            continue
        held = contrasts.rung(was.ratio, was.role, table)
        if held is None:
            continue
        if now is None or (now.ratio is None and not now.unread):
            out.unmeasured.append(
                f"{subject} is an accent in light and is not found again in the dark theme"
            )
            continue
        if now.ratio is not None:
            rung = contrasts.rung(now.ratio, now.role, table)
            detail = None
            if rung is None or rung < held:
                drawn = (
                    f" ({maths.hexed(now.colour)})" if now.colour is not None else ""
                )
                detail = (
                    f"shows its {was.role} at {now.ratio:.2f}:1 in the dark theme{drawn}, down from {was.ratio:.2f}:1 "
                    f"in light ({maths.hexed(was.colour)}): off the {held:g}:1 rung it holds there; give it a dark "
                    "value of its own in the same hue"
                )
            elif (
                was.role != "icon"
                and _hue_turn(was.colour, now.colour, table) > HUE_KEPT
            ):
                detail = (
                    f"changes hue in the dark theme, from {maths.hexed(was.colour)} to {maths.hexed(now.colour)}; "
                    "keep its hue and move its lightness"
                )
            if detail:
                out.faults.append({"subject": subject, "detail": detail})
                continue
        if now.unread:
            out.unmeasured.append(
                f"{subject} is an accent in light and cannot be read in the dark theme"
            )
    out.faults[:] = _once(out.faults)
    return out


def containers_judged(light, dark, *, brand_declared, table):
    out = answering.unjudged()
    for was, now in zip(light, dark, strict=True):
        subject, before = was["subject"], was["fill"]
        if now is None:
            out.unmeasured.append(
                f"{subject} is filled in light and is not found in the dark theme, so what stands in for it was not read"
            )
            continue
        if was["gradient"]:
            if now["gradient"] == was["gradient"] and not now["brand"]:
                out.unmeasured.append(
                    f"{subject} is filled by the same gradient in both themes, and a gradient's tone is not read"
                )
            continue
        after = now["fill"]
        if after is None or after == now["ground"]:
            continue
        if _hue_turn(before, after, table) > HUE_KEPT:
            out.faults.append(
                {
                    "subject": subject,
                    "detail": f"changes its fill's hue in the dark theme, from {maths.hexed(before)} to "
                    f"{maths.hexed(after)}; keep its hue and move its lightness",
                }
            )
            continue
        if min(_tone(before), _tone(after)) <= table.pale:
            continue
        detail = (
            f"is still filled at a light tone in the dark theme, {maths.hexed(after)} at L* {_tone(after):.0f}, from "
            f"{maths.hexed(before)} at L* {_tone(before):.0f} in light"
        )
        saturated = colour_space.oklch(np.array(after, dtype=float))[1] >= BRAND_CHROMA
        if now["own"] or now["brand"]:
            why = (
                "sets a light color-scheme of its own"
                if now["own"]
                else "is the declared brand-fill"
            )
            out.exempt.append({"subject": subject, "detail": f"{why}, and {detail}"})
        elif saturated and not brand_declared:  # ruling:R938-2
            out.unmeasured.append(
                f"{subject} {detail}, and may be a brand fill; name it as brand-fill in --parts, or null where the "
                "page has none"
            )
        else:
            out.faults.append(
                {
                    "subject": subject,
                    "detail": f"{detail}; give it a dark one, or name it as brand-fill in --parts where it is one",
                }
            )
    out.faults[:] = _once(out.faults)
    return out


def _ratios(readings):
    out = {}
    for r in readings:
        out.setdefault((r.subject, r.role), []).append(r.ratio)
    return out


def _on_lower_rung(ratio, role, table):
    return contrasts.rung(ratio, role, table) == contrasts.role_rungs(role, table)[0]


def raised_faults(name, normal, more, table):
    now = _ratios(more)
    faults, unmeasured = [], []
    for (subject, role), ratios in _ratios(normal).items():
        later = now.get((subject, role))
        if later is None:
            if any(_on_lower_rung(x, role, table) for x in ratios):
                unmeasured.append(
                    f"{subject} was not read in the {name} theme under prefers-contrast: more, so whether its {role} "
                    "rises is unknown"
                )
            continue
        if len(later) != len(ratios):
            ratios, later = [min(ratios)], [min(later)]
        for was, then in zip(ratios, later, strict=True):
            if _on_lower_rung(was, role, table) and round(then, 2) <= round(was, 2):
                faults.append(
                    {
                        "subject": subject,
                        "detail": f"shows its {role} at {was:.2f}:1 in the {name} theme, the lower rung, and at "
                        f"{then:.2f}:1 under prefers-contrast: more; it must rise",
                    }
                )
                break
    return faults, unmeasured


def lower_rung(readings, table):
    return [r.subject for r in readings if _on_lower_rung(r.ratio, r.role, table)]


def _forced_fault(name, mark, was, now, *, floor):
    if now.ratio >= floor or round(now.ratio, HELD_DP) >= round(was.ratio, HELD_DP):
        return None
    at = (
        "matches its ground"
        if now.box is None
        else f"shows at {now.ratio:.2f}:1 against its ground"
    )
    return {
        "subject": mark["subject"],
        "detail": f"is {NOUNS[mark['kind']]} drawn at {was.ratio:.2f}:1 on the page, and "
        f"{at} under forced colours with a {name} contrast theme; {floor:g}:1 needed",
    }


def forced_judged(name, marks, normal, forced, *, table):
    out = answering.unjudged()
    for k in shown_marks(marks, normal):
        mark, now = marks[k], forced[k]
        if now is None:
            out.unmeasured.append(
                f"{mark['subject']} shows on the page and is not found, cannot be scrolled into view, or changes the page's size as it is hidden, under forced "
                f"colours with a {name} contrast theme, so it was not read there"
            )
            continue
        fault = _forced_fault(name, mark, normal[k], now, floor=table.icon)
        if fault:
            (out.exempt if mark["exempt"] else out.faults).append(fault)
    return out


def opt_out_judged(found, declared):
    out = answering.unjudged()
    for part in found:
        subject = part["subject"]
        if part["by"]:
            out.exempt.append(
                {
                    "subject": subject,
                    "detail": f"sets forced-color-adjust: none, as the declared {part['by']} may",
                }
            )
        elif declared:
            out.faults.append(
                {
                    "subject": subject,
                    "detail": "sets forced-color-adjust: none, and is no declared chart, swatch or colour-picker; "
                    "let the visitor's colours in",
                }
            )
        else:
            out.unmeasured.append(
                f"{subject} sets forced-color-adjust: none, and --parts does not say whether it is a "
                f"{', '.join(OPT_OUTS[:-1])} or {OPT_OUTS[-1]}; name each, or null where the page has none"
            )
    return out


def _listed(names):
    names = list(dict.fromkeys(names))
    more = len(names) - NAMED_SHOWN
    return ", ".join(names[:NAMED_SHOWN]) + (f" and {more} more" if more > 0 else "")


def icon_pairs(marks, light, dark):
    return [
        (
            marks[k]["subject"],
            Accent("icon", light[k].ratio, light[k].colour),
            dark[k] and Accent("icon", dark[k].ratio, dark[k].colour),
        )
        for k in shown_marks(marks, light)
        if marks[k]["kind"] == "icon"
        and not marks[k]["fixed"]
        and max(_size(light[k].box)) <= contrasts.STRAY_CHART_PX
    ]


Read = collections.namedtuple("Read", "got phased readings")
Light = collections.namedtuple("Light", "read inverted containers marks normal")
Side = collections.namedtuple("Side", "state reads names")
Dark = collections.namedtuple("Dark", "turned read marks containers")


class Schemes:
    def __init__(self, browser, at, width, *, read, scripts):
        self.browser, self.at, self.width = browser, at, width
        self.read, self.scripts = read, scripts
        self.charts = [at.parts["chart"]] if "chart" in at.parts else []
        self.fixed = [
            *at.logotype,
            *(s for p, s in at.parts.items() if p in ("swatch", "colour-picker")),
        ]
        self.brand = [at.parts["brand-fill"]] if "brand-fill" in at.parts else []
        self.out = {qid: answering.unjudged() for qid in QUESTION_IDS}
        self.looping = 0

    @contextlib.contextmanager
    def loaded(self, **options):
        with reveal.open_revealed(
            self.browser,
            self.at.url,
            width=self.width,
            timeout=self.at.timeout,
            init_scripts=self.scripts,
            **options,
        ) as (page, revealed):
            self.looping = max(self.looping, revealed.looping)
            for judged in self.out.values():
                judged.unmeasured.extend(revealed.reasons)
            yield page

    def read_page_and_panels(self, page, read):
        shut = details.has_shut(page)
        if shut:
            page.evaluate(prelude.labelled_js(NAME_PANELS_JS))
        found, names = {None: read(page, None)}, {}
        if not shut:
            return found, names

        def panels(page):
            opened = page.evaluate_handle("() => window.__scope")
            out = []
            for i in range(page.evaluate("(opened) => opened.length", opened)):
                panel = details.narrow_scope(page, opened, i)
                key, name = panel.evaluate(prelude.labelled_js(PANEL_KEY_JS))
                names[key] = name
                out.append((key, read(page, key)))
            return out

        passes, unread = reveal.read_each_scoped(page, panels)
        found.update(pair for one in passes for pair in one)
        for judged in self.out.values():
            judged.unmeasured.extend(unread)
        return found, names

    def _paired(self, base, other):
        names = base.names | other.names
        for key in [*base.reads, *other.reads]:
            if (key in base.reads) == (key in other.reads):
                continue
            here, there = (base, other) if key in base.reads else (other, base)
            for judged in self.out.values():
                judged.unmeasured.append(
                    f"{names[key]} was read in {here.state} and not in {there.state}, so what it holds was not "
                    "compared"
                )

    def answer(self):
        def read_light(page, _key):
            return Light(
                self.read(page),
                self.inverted(page),
                self.containers(page, None),
                *self.marks(page),
            )

        with self.loaded(scheme="light") as page:
            signature = contrasts.signature(page)
            was, names = self.read_page_and_panels(page, read_light)
        light = Side("the light theme", was, names)
        themes = [
            (
                "light",
                {"scheme": "light"},
                signature,
                light._replace(reads={k: v.read for k, v in was.items()}),
            )
        ]
        with self.loaded(scheme="dark") as page:
            dark_signature = contrasts.signature(page)
            changed = dark_signature != signature

            def read_dark(page, key):
                before = was.get(key)
                turned = [
                    s
                    for s in self.inverted(page)
                    if before and s not in before.inverted
                ]
                read = self.read(page) if changed else None
                if not (changed and before):
                    return Dark(turned, read, None, None)
                return Dark(
                    turned,
                    read,
                    marks_seen(page, before.marks),
                    self.containers(page, [c["place"] for c in before.containers]),
                )

            dark = Side("the dark theme", *self.read_page_and_panels(page, read_dark))
        self._paired(light, dark)
        turned = dict.fromkeys(s for d in dark.reads.values() for s in d.turned)
        if changed:
            themes.append(
                (
                    "dark",
                    {"scheme": "dark"},
                    dark_signature,
                    dark._replace(reads={k: v.read for k, v in dark.reads.items()}),
                )
            )
            for key, before in was.items():
                now = dark.reads.get(key)
                if now and not (dark.reads[None].turned or now.turned):
                    self._palette(before, now)
        elif not turned:
            self.out[PALETTE].notes.append(
                "the page draws the same colours in a dark scheme, so it ships no dark theme"
            )
        self.out[PALETTE].faults.extend(
            {
                "subject": s,
                "detail": "turns the page over in the dark theme with filter: invert(); give each colour a dark value",
            }
            for s in turned
        )
        for name, options, plain, normally in themes:
            self._more(name, options, plain, normally)
        for name in conditions.SCHEMES:
            self._forced(name, light)
        for judged in self.out.values():
            judged.unmeasured[:] = dict.fromkeys(judged.unmeasured)
        return self.out, self.looping

    def inverted(self, page):
        return page.evaluate(prelude.labelled_js(INVERTED_JS), INVERT_SHARE)

    def containers(self, page, places):
        return page.evaluate(
            prelude.labelled_js(CONTAINERS_JS), [places, self.fixed, self.brand]
        )

    def marks(self, page):
        found = page.evaluate(
            prelude.labelled_js(MARKS_JS),
            {
                "charts": self.charts,
                "unneeded": [
                    s for p, s in self.at.parts.items() if p == "unneeded-mark"
                ],
                "FIXED": self.fixed,
            },
        )
        forced = self.out[FORCED]
        forced.unmeasured.extend(
            f"{s} is drawn on a canvas or as an image, so its marks cannot be told apart"
            for s in found["drawnElsewhere"]
        )
        strays = contrasts.mark_parts(page, self.at.parts, self.at.absent)[
            "strayCharts"
        ]
        forced.unmeasured.extend(
            f"{s} may be a chart, but no chart was declared, so its marks were not told apart; name it as chart in "
            "--parts, or as null where the page has none"
            for s in strays
        )
        normal = marks_seen(page, found["marks"])
        forced.unmeasured.extend(
            f"{m['subject']} could not be read: over {MAX_GROUPS} marks overlap it, it could not be scrolled into view, "
            "the browser does not give its box, or the page changed size between shots"
            for m, s in zip(found["marks"], normal, strict=True)
            if s is None and m["kind"] != "text"
        )
        forced.unmeasured.extend(
            f"{m['subject']} looks the same with its state turned off, and no neighbour shows how it looks then"
            for m, s in zip(found["marks"], normal, strict=True)
            if m["kind"] == "state"
            and m.get("lone")
            and s is not None
            and s.box is None
        )
        return found["marks"], normal

    def _palette(self, was, now):
        table = self.at.table
        light, dark = (
            text_accents(r.got, r.phased, contrasts.reading_table(table))
            for r in (was.read, now.read)
        )
        pairs = [
            *text_pairs(light, dark),
            *icon_pairs(was.marks, was.normal, now.marks),
        ]
        self._add(PALETTE, accents_judged(pairs, table))
        self._add(
            PALETTE,
            containers_judged(
                was.containers,
                now.containers,
                brand_declared=self._declared("brand-fill"),
                table=table,
            ),
        )

    def _declared(self, part):
        return part in self.at.parts or part in self.at.absent

    def _add(self, qid, judged):
        for mine, theirs in zip(self.out[qid], judged, strict=True):
            mine.extend(theirs)

    def _more(self, name, options, plain, normally):
        out, table = self.out[MORE], self.at.table
        reads = normally.reads
        low = {
            key: found
            for key, r in reads.items()
            if (found := lower_rung(r.readings, table))
        }
        if not low:
            out.notes.append(
                f"no part sits on its role's lower rung in the {name} theme, so more contrast owes it nothing"
            )
            return
        with self.loaded(contrast="more", **options) as page:
            if contrasts.signature(page) == plain:
                out.faults.append(
                    {
                        "subject": f"the {name} theme",
                        "detail": "draws the same colours under prefers-contrast: more, with parts on the lower rung of "
                        f"their role: {_listed([s for found in low.values() for s in found])}; raise each there",
                    }
                )
                return
            more = Side(
                f"the {name} theme under prefers-contrast: more",
                *self.read_page_and_panels(
                    page,
                    lambda page, key: self.read(page).readings if key in low else None,
                ),
            )
        self._paired(normally, more)
        for key in low:
            if key not in more.reads:
                continue
            faults, unmeasured = raised_faults(
                name, reads[key].readings, more.reads[key], table
            )
            out.faults.extend(faults)
            out.unmeasured.extend(unmeasured)

    def _forced(self, name, light):
        allowed = [[p, s] for p, s in self.at.parts.items() if p in OPT_OUTS]
        declared = all(self._declared(p) for p in OPT_OUTS)

        def read(page, key):
            before = light.reads.get(key)
            if before:
                self._add(
                    FORCED,
                    forced_judged(
                        name,
                        before.marks,
                        before.normal,
                        marks_seen(page, before.marks),
                        table=self.at.table,
                    ),
                )
            if name == conditions.SCHEMES[0]:
                found = page.evaluate(
                    prelude.labelled_js(OPTED_OUT_JS), {"allowed": allowed}
                )
                self._add(FORCED, opt_out_judged(found, declared))

        with self.loaded(scheme=name, forced_colours=True) as page:
            forced = Side(
                f"forced colours with a {name} contrast theme",
                *self.read_page_and_panels(page, read),
            )
        self._paired(light, forced)
