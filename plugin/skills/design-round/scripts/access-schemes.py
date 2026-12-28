import collections
import contextlib
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

answering = siblings.load(HERE, "access-answers.py")
conditions = siblings.load(HERE, "conditions.py")
contrasts = siblings.load(HERE, "access-contrast.py")
maths = siblings.load(HERE, "access-pixels.py")
prelude = siblings.load(HERE, "access-page.py")
sheets = siblings.load(HERE, "sheets.py")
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

PATH_JS = r"""
const pathOf = (el) => {
  const out = [];
  for (let e = el; e.parentElement; e = e.parentElement) out.unshift([...e.parentElement.children].indexOf(e));
  return out;
};
const named = new Map();
const elementAt = ({ path, tag, name }) => {
  const there = path.reduce((e, i) => e && e.children[i], document.documentElement);
  if (there && there.localName === tag && label(there) === name) return there;
  if (!named.has(tag)) named.set(tag, new Map([...document.querySelectorAll(tag)].reverse().map((e) => [label(e), e])));
  return named.get(tag).get(name) || null;
};
const placeOf = (el) => ({ path: pathOf(el), tag: el.localName, name: label(el) });
"""

INVERTED_JS = r"""
(share) => {
  const root = document.documentElement, area = root.scrollWidth * root.scrollHeight;
  return [root, document.body, ...document.body.querySelectorAll('*')].filter((el) => {
    const by = css(el).filter.match(/invert\(([\d.]+)\)/);
    if (!by || !parseFloat(by[1]) || el.matches('img, picture, video, canvas, svg, svg *, iframe')) return false;
    const r = el.getBoundingClientRect();
    return el === root || el === document.body || r.width * r.height > share * area;
  }).map((el) => label(el));
}
"""

CONTAINERS_JS = (
    PATH_JS
    + r"""
([places, FIXED]) => {
  const root = css(document.documentElement).colorScheme;
  const read = (el, place) => {
    if (!el || !shown(el) || empty(box(el.getBoundingClientRect()))) return null;
    const cs = css(el), fill = rgba(cs.backgroundColor);
    if (cs.backgroundImage !== 'none' || fill[3] < OPAQUE) return null;
    return { place, subject: label(el), fill: fill.slice(0, 3), ground: backdrop(el.parentElement).slice(0, 3),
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
    + PATH_JS
    + r"""
({ charts, unneeded, FIXED }) => {
  const FIELD = 'input:not([type=hidden], [type=checkbox], [type=radio], [type=range], [type=color], [type=file], [type=image]), textarea, select';
  const marks = [], opaque = 'defs, clipPath, mask, marker, pattern, symbol';
  const add = (el, kind, more = {}) => marks.push({ ...placeOf(el), pseudo: null, kind,
    subject: label(el, more.pseudo ? `::${more.pseudo}` : ''), where: null, exempt: false,
    fixed: FIXED.some((s) => el.closest(s)), ...more });
  const drawn = (el) => shown(el) && !disabled(el) && !empty(rectOf(el));
  const masked = (cs) => cs.maskImage !== 'none';
  const inked = (cs) => cs.backgroundImage !== 'none' || painted(cs.backgroundColor);
  const drawsText = (el) => [...el.querySelectorAll('*'), el].some(drawsOwnText);
  const where = (el, cs) => {
    if (masked(cs) || el.matches('[role=img]')) return 'named';
    const control = el.closest(CONTROL);
    return control && !drawsText(control) ? 'control' : 'loose';
  };
  for (const el of document.body.querySelectorAll('*')) {
    if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE', 'OPTION'].includes(el.tagName) || !drawn(el)) continue;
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
  const isOn = (el, name) => el.hasAttribute(name) && el.getAttribute(name) !== 'false';
  for (const el of document.body.querySelectorAll('input[type=checkbox], input[type=radio], [aria-checked], [aria-selected], [aria-pressed], [aria-current]')) {
    if (disabled(el)) continue;
    if (el.localName === 'input') {
      if (el.type === 'radio' && !el.checked) continue;
      const own = drawn(el);
      if (own ? css(el).appearance === 'none' : [...(el.labels || [])].some(drawn)) add(el, 'state');
    } else if (drawn(el) && ['aria-checked', 'aria-selected', 'aria-pressed', 'aria-current'].some((n) => isOn(el, n))) add(el, 'state');
  }
  const drawnElsewhere = [...document.querySelectorAll(charts.join(', ') || 'not-an-element')].filter(shown)
    .filter((c) => c.matches('canvas, img') || c.querySelector('canvas, img')).map((c) => label(c));
  return { marks, drawnElsewhere };
}
"""
)

RECTS_JS = (
    contrasts.PAINT_JS
    + PATH_JS
    + r"""
(marks) => {
  const range = document.createRange();
  const union = (rs) => rs.filter((r) => !empty(r)).reduce((a, b) => (a ? [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[2], b[2]), Math.max(a[3], b[3])] : b), null);
  const words = (el) => [...el.childNodes].filter((n) => n.nodeType === 3 && /\S/.test(n.data) && shown(n)).flatMap((n) => {
    range.selectNodeContents(n);
    return [...range.getClientRects()].map((r) => visiblePart(el, box(r)));
  });
  return marks.map((mark) => {
    const { pseudo, kind } = mark, el = elementAt(mark);
    if (!el) return null;
    if (kind === 'state' && el.localName === 'input' && !(shown(el) && !empty(rectOf(el)))) return union([...(el.labels || [])].filter(shown).map(rectOf));
    if (!shown(el)) return null;
    if (kind === 'text' && !el.closest('svg')) return union(el.matches('input, textarea, select') ? [visiblePart(el, contentBox(el))] : words(el));
    const r = rectOf(el);
    if (!pseudo) return empty(r) && !el.closest('svg') ? null : r;
    const ps = getComputedStyle(el, `::${pseudo}`), reach = Math.max(parseFloat(ps.width) || 0, parseFloat(ps.height) || 0);
    const b = box(el.getBoundingClientRect());
    return [b[0] - reach, b[1] - reach, b[2] + reach, b[3] + reach];
  });
}
"""
)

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
    PATH_JS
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
  const STATES = ['aria-checked', 'aria-selected', 'aria-pressed', 'aria-current'];
  const isOn = (el, name) => el.hasAttribute(name) && el.getAttribute(name) !== 'false';
  const GROUP = '[role=tablist], [role=listbox], [role=radiogroup], [role=toolbar], [role=menubar], [role=menu], nav, ul, ol';
  const chain = (el, group) => { const out = []; for (let e = el; e && e !== group; e = e.parentElement) out.push(e); return out; };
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
    const names = STATES.filter((n) => isOn(el, n));
    const group = el.parentElement.closest(GROUP) || el.parentElement, mine = chain(el, group);
    const peer = [...group.querySelectorAll(el.localName)].find((p) => p !== el && !names.some((n) => isOn(p, n)) && chain(p, group).length === mine.length);
    const looks = !peer ? [] : chain(peer, group).map((p, k) => [mine[k], Object.fromEntries([...p.attributes, ...mine[k].attributes]
      .map((a) => a.name).filter((n) => n === 'class' || (/^data-/.test(n) && !/^data-scheme-/.test(n))).map((n) => [n, p.getAttribute(n)]))]);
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
({ allowed }) => [...document.querySelectorAll('body, body *')].filter((el) => {
  const off = (e) => css(e).forcedColorAdjust === 'none';
  return off(el) && !(el.parentElement && off(el.parentElement)) && shown(el) && !el.matches('input[type=color]');
}).map((el) => ({ subject: label(el), by: allowed.find(([, s]) => el.closest(s) || el.querySelector(s))?.[0] || null }))
"""

OWN_COLOURS_JS = r"""
(on) => {
  const forced = on && matchMedia('(forced-colors: active)').matches;
  for (const el of document.querySelectorAll('[data-scheme-own]')) el.removeAttribute('data-scheme-own');
  if (forced) for (const el of document.querySelectorAll('body, body *')) if (css(el).forcedColorAdjust === 'none') el.setAttribute('data-scheme-own', '');
  return forced;
}
"""

# Under forced colours the Chromium `playwright` ships repaints a text fill unless it is a system colour, and leaves a
# part set to forced-color-adjust: none as styled.
FORCED_TEXT_CSS = (
    prelude.text_css("Canvas")
    + "[data-scheme-own], [data-scheme-own]::before, [data-scheme-own]::after, [data-scheme-own]::placeholder "
    "{ -webkit-text-fill-color: transparent !important; }"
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
Seen = collections.namedtuple("Seen", "ratio colour box")
UNSEEN = Seen(1.0, None, None)
Accent = collections.namedtuple("Accent", "ratio colour link")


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


def marks_seen(page, marks):
    rects = page.evaluate(prelude.labelled_js(RECTS_JS), marks)
    out = [None] * len(marks)
    held = [k for k, r in enumerate(rects) if r is not None]

    def shoot(which):
        return contrasts.shoot(page, [rects[k] for k in which])

    if not held:
        return out
    on, again = shoot(held), shoot(held)

    def read(which, off):
        for k in which:
            if on.shape == again.shape == off.shape:
                out[k] = seen(on, again, off, rects[k])

    texts = [
        k for k in held if marks[k]["kind"] == "text" and marks[k]["tag"] != "text"
    ]
    states = [k for k in held if marks[k]["kind"] == "state"]
    if texts:
        forced = page.evaluate(prelude.labelled_js(OWN_COLOURS_JS), True)
        try:
            with sheets.held_css(
                page,
                FORCED_TEXT_CSS if forced else prelude.text_css("transparent"),
            ):
                read(texts, shoot(texts))
        finally:
            page.evaluate(prelude.labelled_js(OWN_COLOURS_JS), False)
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


def _is_ground(k, drawn):
    mark, box = drawn[k]
    others = [(m, b) for j, (m, b) in drawn.items() if j != k]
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
        k: (m, s.box)
        for k, (m, s) in enumerate(zip(marks, normal, strict=True))
        if s is not None and s.box is not None
    }
    out = []
    for k, (mark, box) in drawn.items():
        if mark["kind"] in ("icon", "chart mark") and _is_ground(k, drawn):
            continue
        if mark["where"] == "loose":
            sides = _size(box)
            if min(sides) <= maths.STROKE_PX or max(sides) > contrasts.STRAY_CHART_PX:
                continue
        out.append(k)
    return out


def text_accents(got, phased, table):
    found, unread = {}, []
    for text in got["texts"]:
        if text["logotype"]:
            continue
        *rgb, _ = text["color"]
        _, why, worst = maths.shots_reading(text, phased, table.floors)
        if why:
            unread.append(text["subject"])
        if worst is None:
            continue
        big = maths.large(text["size"], text["weight"], table.floors)
        key = text["subject"], "large text" if big else "text"
        if key not in found or worst < found[key].ratio:
            found[key] = Accent(worst, rgb, text.get("link", False))
    return found, unread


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


def accent_faults(light, dark, table):
    out = []
    for (subject, role), was in light.items():
        now = dark.get((subject, role))
        held = contrasts.rung(was.ratio, role, table)
        if now is None or held is None or not (was.link or _hued(was.colour, table)):
            continue
        rung = contrasts.rung(now.ratio, role, table)
        if rung is None or rung < held:
            out.append(
                {
                    "subject": subject,
                    "detail": f"shows its {role} at {now.ratio:.2f}:1 in the dark theme ({maths.hexed(now.colour)}), down "
                    f"from {was.ratio:.2f}:1 in light ({maths.hexed(was.colour)}): off the {held:g}:1 rung it holds "
                    "there; give it a dark value of its own in the same hue",
                }
            )
        elif role != "icon" and _hue_turn(was.colour, now.colour, table) > HUE_KEPT:
            out.append(
                {
                    "subject": subject,
                    "detail": f"changes hue in the dark theme, from {maths.hexed(was.colour)} to "
                    f"{maths.hexed(now.colour)}; keep its hue and move its lightness",
                }
            )
    return out


def container_judged(light, dark, table):
    faults, exempt = [], []
    for was, now in zip(light, dark, strict=True):
        if now is None or now["fill"] == now["ground"]:
            continue
        subject, before, after = was["subject"], was["fill"], now["fill"]
        if _hue_turn(before, after, table) > HUE_KEPT:
            faults.append(
                {
                    "subject": subject,
                    "detail": f"changes its fill's hue in the dark theme, from {maths.hexed(before)} to "
                    f"{maths.hexed(after)}; keep its hue and move its lightness",
                }
            )
            continue
        if min(_tone(before), _tone(after)) <= table.pale:
            continue
        if colour_space.oklch(np.array(after, dtype=float))[1] >= BRAND_CHROMA:
            continue
        detail = (
            f"is still filled at a light tone in the dark theme, {maths.hexed(after)} at L* {_tone(after):.0f}, from "
            f"{maths.hexed(before)} at L* {_tone(before):.0f} in light"
        )
        if now["own"]:
            exempt.append(
                {
                    "subject": subject,
                    "detail": f"sets a light color-scheme of its own, and {detail}",
                }
            )
        else:
            faults.append(
                {"subject": subject, "detail": f"{detail}; give it a dark one"}
            )
    return faults, exempt


def raised_faults(name, normal, more, table):
    now = contrasts.worst_by_part(more)
    faults, unmeasured = [], []
    for (subject, role), ratio in lower_rung(normal, table).items():
        if (subject, role) not in now:
            unmeasured.append(
                f"{subject} was not read in the {name} theme under prefers-contrast: more, so whether its {role} rises "
                "is unknown"
            )
        elif round(now[subject, role], 2) <= round(ratio, 2):
            faults.append(
                {
                    "subject": subject,
                    "detail": f"shows its {role} at {ratio:.2f}:1 in the {name} theme, the lower rung, and at "
                    f"{now[subject, role]:.2f}:1 under prefers-contrast: more; it must rise",
                }
            )
    return faults, unmeasured


def lower_rung(readings, table):
    return {
        (subject, role): ratio
        for (subject, role), ratio in contrasts.worst_by_part(readings).items()
        if contrasts.rung(ratio, role, table) == contrasts.role_rungs(role, table)[0]
    }


def _forced_fault(name, mark, was, now, *, floor):
    if now.ratio >= floor or round(now.ratio, 1) >= round(was.ratio, 1):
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
                f"{mark['subject']} shows on the page and is not found under forced colours with a {name} contrast "
                "theme, so what stands in for it was not read"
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


def _icon_accents(marks, seen):
    return {
        (marks[k]["subject"], "icon"): Accent(seen[k].ratio, seen[k].colour, False)
        for k in shown_marks(marks, seen)
        if marks[k]["kind"] == "icon"
        and not marks[k]["fixed"]
        and max(_size(seen[k].box)) <= contrasts.STRAY_CHART_PX
    }


Read = collections.namedtuple("Read", "got phased readings")


class Schemes:
    def __init__(self, browser, at, width, *, read, scripts):
        self.browser, self.at, self.width = browser, at, width
        self.read, self.scripts = read, scripts
        self.charts = [at.parts["chart"]] if "chart" in at.parts else []
        self.fixed = [
            *at.logotype,
            *(s for p, s in at.parts.items() if p in ("swatch", "colour-picker")),
        ]
        self.out = {qid: answering.unjudged() for qid in QUESTION_IDS}
        self.looping = 0

    @contextlib.contextmanager
    def loaded(self, **options):
        with conditions.open_page(
            self.browser,
            self.at.url,
            width=self.width,
            timeout=self.at.timeout,
            init_scripts=self.scripts,
            **options,
        ) as page:
            self.looping = max(self.looping, conditions.settle(page))
            yield page

    def answer(self):
        with self.loaded(scheme="light") as page:
            signature = contrasts.signature(page)
            light = self.read(page)
            inverted = page.evaluate(prelude.labelled_js(INVERTED_JS), INVERT_SHARE)
            containers = self._containers(page, None)
            marks, normal = self._marks(page)
        themes = [("light", {"scheme": "light"}, signature, light)]
        with self.loaded(scheme="dark") as page:
            dark_signature = contrasts.signature(page)
            turned = [
                s
                for s in page.evaluate(prelude.labelled_js(INVERTED_JS), INVERT_SHARE)
                if s not in inverted
            ]
            if dark_signature != signature:
                dark = self.read(page)
                themes.append(("dark", {"scheme": "dark"}, dark_signature, dark))
                if not turned:
                    self._palette(page, (light, dark), (marks, normal), containers)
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
            self._forced(name, marks, normal)
        for judged in self.out.values():
            judged.unmeasured[:] = dict.fromkeys(judged.unmeasured)
        return self.out, self.looping

    def _containers(self, page, paths):
        return page.evaluate(prelude.labelled_js(CONTAINERS_JS), [paths, self.fixed])

    def _marks(self, page):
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
            f"{m['subject']} could not be read: over {MAX_GROUPS} marks overlap it, or the page changed size between shots"
            for m, s in zip(found["marks"], normal, strict=True)
            if s is None and m["kind"] != "text"
        )
        return found["marks"], normal

    def _palette(self, page, reads, drawn, containers):
        out, (marks, normal) = self.out[PALETTE], drawn
        table = self.at.table
        (light, _), (dark, unread) = (
            text_accents(r.got, r.phased, contrasts.every_reading(table)) for r in reads
        )
        icons = _icon_accents(marks, normal)
        now = marks_seen(page, marks)
        now_icons = {
            (m["subject"], "icon"): Accent(s.ratio, s.colour, False)
            for m, s in zip(marks, now, strict=True)
            if s is not None and s.colour is not None and m["kind"] == "icon"
        }
        out.faults.extend(
            accent_faults({**light, **icons}, {**dark, **now_icons}, table)
        )
        out.unmeasured.extend(
            f"{subject} is an accent in light and cannot be read in the dark theme"
            for (subject, _), was in light.items()
            if subject in unread and (was.link or _hued(was.colour, table))
        )
        faults, exempt = container_judged(
            containers,
            self._containers(page, [c["place"] for c in containers]),
            table,
        )
        out.faults.extend(faults)
        out.exempt.extend(exempt)

    def _more(self, name, options, plain, normally):
        out, table = self.out[MORE], self.at.table
        low = lower_rung(normally.readings, table)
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
                        f"their role: {_listed(s for s, _ in low)}; raise each there",
                    }
                )
                return
            faults, unmeasured = raised_faults(
                name, normally.readings, self.read(page).readings, table
            )
        out.faults.extend(faults)
        out.unmeasured.extend(unmeasured)

    def _forced(self, name, marks, normal):
        allowed = [[p, s] for p, s in self.at.parts.items() if p in OPT_OUTS]
        declared = all(p in self.at.parts or p in self.at.absent for p in OPT_OUTS)
        with self.loaded(scheme=name, forced_colours=True) as page:
            judged = [
                forced_judged(
                    name, marks, normal, marks_seen(page, marks), table=self.at.table
                )
            ]
            if name == conditions.SCHEMES[0]:
                found = page.evaluate(
                    prelude.labelled_js(OPTED_OUT_JS), {"allowed": allowed}
                )
                judged.append(opt_out_judged(found, declared))
        for more in judged:
            for mine, theirs in zip(self.out[FORCED], more, strict=True):
                mine.extend(theirs)
