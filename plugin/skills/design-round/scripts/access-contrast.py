import collections
import functools
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402


answering = siblings.load(HERE, "access-answers.py")
prelude = siblings.load(HERE, "access-page.py")
keys = siblings.load(HERE, "access-keys.py")
maths = siblings.load(HERE, "access-pixels.py")
colour_space = siblings.load(
    HERE, os.path.join("..", "..", "design-project", "scripts", "colour_space.py")
)
face = siblings.load(HERE, "face-profile.py")
rule_table = siblings.load(HERE, "rule-table.py")
sheets = siblings.load(HERE, "sheets.py")

TABLE = os.path.join(HERE, "check-access-contrast.table")
SEP = "|"
LINES = {
    ("vault.contrast", "text"): 2,
    ("vault.contrast", "large"): 3,
    ("vault.control-edges", "edge"): 1,
    ("vault.contrast-ladder", "icon"): 1,
    ("vault.contrast-ladder", "state"): 1,
    ("vault.contrast-ladder", "thin"): 2,
    ("vault.contrast-ladder", "aim"): 2,
    ("vault.contrast-ladder", "more"): 1,
    ("vault.controls-on-photo", "edge"): 1,
    ("vault.fill-text", "split"): 1,
    ("vault.fill-text", "gap"): 2,
    ("vault.chart-contrast", "mark"): 1,
    ("vault.text-tint", "hued"): 1,
    ("vault.dark-palette", "container"): 2,
}
NUMBER = re.compile(r"\d+(?:\.\d+)?")

Table = collections.namedtuple(
    "Table",
    "floors edge icon state thin_stem thin_weight aim more photo split gap gap_large mark hued pale",
)

QUESTIONS = (
    "vault.controls-on-photo",
    "vault.contrast-ladder",
    "vault.fill-text",
    "vault.chart-contrast",
    "vault.forced-colours-edge",
)
SCHEMES = (("dark", {"color_scheme": "dark"}), ("more contrast", {"contrast": "more"}))

RING_PX = 3  # guess, #501
MAX_SLIDES = 12  # guess, #427
HUE_SAME = 30  # guess, #501
ADJ_PX = 2  # guess, #501
RING_REACH = maths.BLEND_PX + RING_PX
CHART_EDGE = 1
BAND_PX = 8  # guess, #1108; ruling:R1108-1
ON_FILL_SHARE = 0.25  # guess, #1112; ruling:R1112-3
SCROLL_SLACK = 0.5  # guess, #1061
ID_BLUE = 167  # guess, #501
FILL_SIDE = 2048  # guess, #505
FILL_ALPHA = 127  # guess, #505


TableError = rule_table.TableError


def parse_table(text):
    got = {}
    for n, line in rule_table.lines(text):
        fields = [f.strip() for f in line.split(SEP)]
        key = tuple(fields[:2])
        if len(fields) != 3 or key not in LINES:
            known = ", ".join(f"{r} | {name}" for r, name in LINES)
            raise TableError(
                f"line {n}: want one of {known}, then | numbers, got {line!r}"
            )
        if key in got:
            raise TableError(f"line {n}: a second {key[0]} | {key[1]} line")
        values = [v.strip() for v in fields[2].split(",")]
        if len(values) != LINES[key] or not all(NUMBER.fullmatch(v) for v in values):
            raise TableError(
                f"line {n}: {key[0]} | {key[1]} wants {LINES[key]} number(s) over 0, got {fields[2]!r}"
            )
        numbers = [float(v) for v in values]
        if min(numbers) <= 0:
            raise TableError(
                f"line {n}: {key[0]} | {key[1]} wants numbers over 0, got {fields[2]!r}"
            )
        got[key] = numbers
    missing = [f"{r} | {name}" for r, name in LINES if (r, name) not in got]
    if missing:
        raise TableError(f"no {', '.join(missing)} line")
    body, large = got["vault.contrast", "text"]
    large_px, large_bold_px, bold = got["vault.contrast", "large"]
    gap, gap_large = got["vault.fill-text", "gap"]
    stem, weight = got["vault.contrast-ladder", "thin"]
    return Table(
        maths.Floors(body, large, large_px, large_bold_px, bold),
        got["vault.control-edges", "edge"][0],
        got["vault.contrast-ladder", "icon"][0],
        got["vault.contrast-ladder", "state"][0],
        stem,
        weight,
        maths.Floors(
            *got["vault.contrast-ladder", "aim"], large_px, large_bold_px, bold
        ),
        got["vault.contrast-ladder", "more"][0],
        got["vault.controls-on-photo", "edge"][0],
        got["vault.fill-text", "split"][0],
        gap,
        gap_large,
        got["vault.chart-contrast", "mark"][0],
        got["vault.text-tint", "hued"][0],
        sum(got["vault.dark-palette", "container"]) / 2,
    )


def scheme_table(name, table):
    if name == "more contrast":
        more = table.more
        return table._replace(
            floors=table.aim, edge=more, icon=more, state=more, photo=more, mark=more
        )
    return table


def reading_table(table):
    nothing = maths.Floors(1, 1, *table.floors[2:])
    return table._replace(floors=nothing, edge=1, icon=1, state=1, photo=1, mark=1)


PartReading = collections.namedtuple("PartReading", "subject role ratio")


def role_rungs(role, table):
    return {
        "text": (table.floors.body, table.aim.body),
        "large text": (table.floors.large, table.aim.large),
        "control edge": (table.edge, table.more),
        "icon": (table.icon, table.more),
        "state mark": (table.state, table.more),
        "contrast on its photo": (table.photo, table.more),
        "chart mark": (table.mark, table.more),
    }[role]


def rung(ratio, role, table):
    floor, top = role_rungs(role, table)
    if ratio >= top:
        return top
    return floor if ratio >= floor else None


def worst_by_part(readings):
    out = {}
    for r in readings:
        key = r.subject, r.role
        out[key] = min(out.get(key, r.ratio), r.ratio)
    return out


def rung_drops(light, dark, table):
    dark_worst = worst_by_part(dark)
    out = []
    for (subject, role), light_ratio in worst_by_part(light).items():
        if (subject, role) not in dark_worst:
            continue
        dark_ratio = dark_worst[subject, role]
        light_rung, dark_rung = (
            rung(light_ratio, role, table),
            rung(dark_ratio, role, table),
        )
        if dark_rung < light_rung:
            out.append(
                {
                    "subject": subject,
                    "detail": f"in the dark scheme, its {role} is {dark_ratio:.2f}:1, down from {light_ratio:.2f}:1 on the light "
                    f"page: off the {light_rung:g}:1 rung it holds there, onto {dark_rung:g}:1 (vault.contrast-ladder)",
                }
            )
    return out


STRIP_JS = """
() => document.querySelectorAll('[data-contrast-glyph], [data-contrast-box], [data-contrast-chart]').forEach(
  (el) => ['data-contrast-glyph', 'data-contrast-box', 'data-contrast-chart'].forEach((a) => el.removeAttribute(a)))
"""

STAY_ON_PAGE_JS = """
() => {
  addEventListener('click', (e) => {
    const a = e.target.closest && e.target.closest('a[href]');
    if (a && a.href.split('#')[0] !== location.href.split('#')[0]) e.preventDefault();
  }, true);
  addEventListener('submit', (e) => e.preventDefault(), true);
}
"""
KEEP_DECKS_JS = "() => { window.__contrastDecks = window.__contrastCarousels; }"
PRESS_JS = """
([n, k]) => {
  const c = window.__contrastDecks[n], el = k === null ? c.next : c.dots[k];
  if (!el.isConnected || !shown(el) || disabled(el)) return null;
  const at = [scrollX, scrollY];
  el.click();
  return at;
}
"""
BACK_JS = "([x, y]) => scrollTo({ left: x, top: y, behavior: 'instant' })"

STRAY_CHART_PX = 48  # guess, #501
STRAY_CHART_MARKS = 3  # guess, #501

PAINT_JS = r"""
const CONTROL = 'a[href], button, summary, input[type=button], input[type=submit], input[type=reset], [role=button], [role=link], [role=tab]';
const SHAPES = 'path, rect, circle, ellipse, line, polyline, polygon';
const solid = (p) => p !== 'none' && !/url\(/.test(p);
const rectOf = (el) => visiblePart(el, box(el.getBoundingClientRect()));
const reachable = (el) => !empty(reachablePart(el));
const register = (name, el, rect = () => rectOf(el), look = () => ({})) => window[name].push({ el, rect, look }) - 1;
"""

MARK_JS = (
    keys.CONTROL_NAMES_JS
    + PAINT_JS
    + r"""
({ charts, carousels, unneeded, undeclared, STRAY_CHART_PX, STRAY_CHART_MARKS }) => {
  const bad = [...charts, ...carousels, ...unneeded].filter((s) => { try { document.querySelector(s); return false; } catch (e) { return true; } });
  if (bad.length) return { bad };
  const SIDES = ['Top', 'Right', 'Bottom', 'Left'];
  const drawnSide = (cs, s) => parseFloat(cs[`border${s}Width`]) > 0 && !/none|hidden/.test(cs[`border${s}Style`]);
  const range = document.createRange();
  const drawsText = (el) => {
    if (el.localName === 'input') return /\S/.test(el.value || '');
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      if (!/\S/.test(n.data) || !shown(n)) continue;
      range.selectNodeContents(n);
      if ([...range.getClientRects()].some((r) => !empty(reachablePart(n.parentElement, box(r))))) return true;
    }
    return false;
  };
  const icons = (el) => [...el.querySelectorAll('svg, img')].filter((e) => !e.parentElement.closest('svg') && shown(e) && reachable(e));
  const under = (el) => {
    const r = el.getBoundingClientRect(), x = (r.left + r.right) / 2, y = (r.top + r.bottom) / 2;
    const holds = (e) => { const q = e.getBoundingClientRect(); return q.left <= x && x <= q.right && q.top <= y && y <= q.bottom; };
    for (let a = el.parentElement; a; a = a.parentElement) {
      const media = [...a.querySelectorAll('img, video, canvas')].find((m) => !el.contains(m) && !m.contains(el) && shown(m) && holds(m));
      if (media) return media.localName === 'img' ? 'image' : media.localName;
      const cs = css(a);
      if (/url\(/.test(cs.backgroundImage)) return 'image';
      if (rgba(cs.backgroundColor)[3] >= OPAQUE) return null;
    }
    return null;
  };

  const controls = [];
  window.__contrastControls = [];
  for (const el of document.querySelectorAll(CONTROL)) {
    if (!shown(el) || disabled(el) || !inScope(el) || !reachable(el)) continue;
    const bare = !drawsText(el) && icons(el).length > 0;
    const look = () => {
      if (bare) el.setAttribute('data-contrast-glyph', '');
      const ground = under(el);
      if (!ground) return {};
      if (ground !== 'image') return { photo: { why: `lies over a ${ground}, which a script draws` } };
      const cs = css(el);
      const kind = painted(cs.backgroundColor) || cs.backgroundImage !== 'none' ? 'fill'
        : SIDES.some((s) => drawnSide(cs, s) && painted(cs[`border${s}Color`])) ? 'border' : null;
      el.setAttribute('data-contrast-glyph', '');
      if (kind) el.setAttribute('data-contrast-box', kind);
      return { photo: { box: kind, why: null } };
    };
    controls.push({ subject: label(el), bare, index: register('__contrastControls', el, undefined, look) });
  }

  const dotRows = (root) => {
    const rows = new Map();
    for (const el of root.querySelectorAll(CONTROL)) {
      if (!shown(el) || !inScope(el) || empty(rectOf(el)) || drawsText(el) || icons(el).length) continue;
      const up = el.parentElement, row = up.children.length === 1 && up.parentElement ? up.parentElement : up;
      if (!rows.has(row)) rows.set(row, []);
      rows.get(row).push(el);
    }
    return [...rows].filter(([, row]) => row.length >= 2);
  };
  const dots = [];
  const KEYS = ['backgroundColor', 'backgroundImage', 'width', 'height', 'borderTopLeftRadius', 'borderTopColor', 'borderTopWidth', 'borderTopStyle', 'boxShadow', 'transform', 'outlineStyle'];
  for (const sel of carousels) for (const c of document.querySelectorAll(sel)) {
    if (!inScope(c)) continue;
    for (const [parent, row] of dotRows(c)) {
      const looks = row.map((el) => { const cs = css(el); return KEYS.map((k) => cs[k]).join('|'); });
      if (new Set(looks).size > 1) continue;
      const faded = new Set(row.map((el) => opacity(el))).size > 1;
      dots.push({ subject: label(parent), detail: faded
        ? `holds ${row.length} page dots that differ by opacity alone, so the current one is a faint change; mark it by fill, size or shape`
        : `holds ${row.length} page dots drawn alike, so none shows the current page; mark it by fill, size or shape` });
    }
  }
  const unnumbered = (el) => (el.getAttribute('aria-label') || el.title || '').replace(/\d+/g, '').trim().toLowerCase();
  const glyph = (el) => ['::before', '::after'].some((p) => !/^(none|normal|""|'')$/.test(getComputedStyle(el, p).content));
  const strayDots = !undeclared.carousel ? [] : dotRows(document)
    .filter(([, row]) => new Set(row.map(unnumbered)).size === 1 && !row.some(glyph))
    .map(([parent, row]) => ({ subject: label(parent), count: row.length }));
  window.__contrastCarousels = [];
  const slides = [];
  for (const sel of carousels) for (const c of document.querySelectorAll(sel)) {
    if (!inScope(c)) continue;
    const row = dotRows(c).map(([, r]) => r).find((r) => !r.some((e) => nameMatches(e, step))) || [];
    const next = row.length ? null : [...c.querySelectorAll(CONTROL)].find((e) => shown(e) && !disabled(e) && nameMatches(e, ahead)) || null;
    window.__contrastCarousels.push({ el: c, dots: row, next });
    const media = [c, ...c.querySelectorAll('*')].some((e) => ['img', 'video', 'canvas'].includes(e.localName)
      || /url\(/.test(getComputedStyle(e).backgroundImage));
    slides.push({ subject: label(c), dots: row.length, next: !!next, media });
  }

  const states = [];
  window.__contrastStates = [];
  for (const el of document.querySelectorAll('input[type=checkbox], input[type=radio], [role=checkbox], [role=radio], [role=switch]')) {
    if (disabled(el) || !inScope(el)) continue;
    const native = el.localName === 'input';
    if (native && el.type === 'radio' && !el.checked) continue;
    const drawn = shown(el) && reachable(el);
    let parts = [];
    if (drawn && (!native || css(el).appearance === 'none')) parts = [el];
    else if (native && !drawn) parts = [...(el.labels || [])].filter(shown).filter(reachable);
    if (!parts.length) continue;
    const union = () => parts.map(rectOf).filter((r) => !empty(r))
      .reduce((a, b) => [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[2], b[2]), Math.max(a[3], b[3])], [Infinity, Infinity, -Infinity, -Infinity]);
    states.push({ subject: label(el), index: register('__contrastControls', parts[0], union) });
    window.__contrastStates.push({ el, checked: native ? el.checked : el.getAttribute('aria-checked') });
  }

  const chartsOut = [];
  window.__contrastMarks = [];
  const named = (m) => m.closest('[data-contrast-use]')?.contrastName ?? window.__contrastNames?.get(m) ?? label(m);
  const paintsBox = (cs) => cs.backgroundImage !== 'none' || painted(cs.backgroundColor)
    || SIDES.some((s) => drawnSide(cs, s) && painted(cs[`border${s}Color`]));
  const container = (m) => [...m.querySelectorAll('*')].some((e) => shown(e) && opacity(e) > 0 && (e.matches('svg') || paintsBox(css(e))));
  const withAlpha = (c, a) => [...c.slice(0, 3), c[3] * a];
  const boxShows = (cs) => paintsBox(cs) || ringed(cs);
  const pseudoPaints = (m) => (m instanceof SVGElement ? [] : ['::before', '::after']).filter((p) => {
    const cs = getComputedStyle(m, p);
    return !/^(none|normal)$/.test(cs.content) && cs.display !== 'none' && cs.visibility === 'visible'
      && parseFloat(cs.opacity) > 0 && (/url\(/.test(cs.content) || boxShows(cs));
  });
  const drawsMarkers = (m, cs) => m.matches('path, line, polyline, polygon') && [cs.markerStart, cs.markerMid, cs.markerEnd]
    .some((v) => document.getElementById((/#([^"')]+)/.exec(v) || [])[1])?.matches('marker:not(:empty)'));
  const otherPaint = (m, cs) => {
    if (m.matches('image')) return 'draws an image';
    if (m.matches('progress, meter, video, iframe, object, embed')) return 'is drawn by the browser';
    if (m.closest('foreignObject') && !m.closest('foreignObject svg')) return boxShows(cs) ? 'paints a box in a foreignObject' : null;
    if (drawsMarkers(m, cs)) return 'draws markers';
    if (!m.closest('svg') && !container(m) && !paintsBox(cs) && ringed(cs)) return 'is painted by a shadow or outline';
    return null;
  };
  const seen = (paint) => (paint && paint[3] === 0 ? null : paint);
  const enclosesArea = (m, cs) => {
    if (m.localName === 'line') return false;
    if (!m.matches('path, polyline, polygon')) return true;
    const b = m.getBBox(), t = m.getScreenCTM();
    if (!t || !b.width || !b.height) return false;
    const sx = Math.min(Math.hypot(t.a, t.b), FILL_SIDE / b.width), sy = Math.min(Math.hypot(t.c, t.d), FILL_SIDE / b.height);
    const w = Math.ceil(b.width * sx), h = Math.ceil(b.height * sy);
    if (!w || !h) return false;
    const pen = new OffscreenCanvas(w, h).getContext('2d');
    pen.setTransform(sx, 0, 0, sy, -b.x * sx, -b.y * sy);
    pen.fill(new Path2D(m.localName === 'path' ? cs.d.slice(6, -2) : `M${m.getAttribute('points')}`), cs.fillRule);
    return pen.getImageData(0, 0, w, h).data.some((v, i) => i % 4 === 3 && v > FILL_ALPHA);
  };
  for (const sel of charts) for (const c of document.querySelectorAll(sel)) {
    if (!shown(c) || !inScope(c)) continue;
    if (c.matches('canvas, img') || c.querySelector('canvas, img')) {
      chartsOut.push({ subject: label(c), why: 'is drawn on a canvas or as an image, so its marks have no paint to read', marks: [], used: -1, unneededFound: unneeded.some((s) => c.querySelector(s)) });
      continue;
    }
    const used = window.__contrastUsedCharts?.indexOf(c) ?? -1, marks = [], patterned = [];
    const unread = [...c.querySelectorAll('use')].filter((u) => !u.closest('defs, clipPath, mask, marker, pattern, symbol') && shown(u))
      .map((u) => ({ subject: named(u), why: 'draws a symbol, a whole svg or another file' }));
    let unneededFound = false;
    const isUnneeded = (m) => { for (let e = m; e && e !== c; e = e.parentElement) if (e.contrastUnneeded || unneeded.some((s) => e.matches(s))) return true; return false; };
    const leaveUnread = (m, subject, why) => {
      if (isUnneeded(m) || (m === c && unneeded.some((s) => c.matches(s)))) unneededFound = true;
      else unread.push({ subject, why });
    };
    for (const m of [c, ...c.querySelectorAll('*')]) {
      if (!shown(m) || m.closest('defs, clipPath, mask, marker, pattern, symbol')) continue;
      for (const p of pseudoPaints(m)) leaveUnread(m, `${named(m)}${p}`, 'is a painted pseudo-element');
      if (m === c) continue;
      const cs = css(m), o = opacity(m);
      const other = otherPaint(m, cs);
      if (other) leaveUnread(m, named(m), other);
      let fill = null, stroke = null;
      if (m.closest('svg')) {
        if (!m.matches(SHAPES)) continue;
        if (cs.fill !== 'none' && enclosesArea(m, cs)) fill = solid(cs.fill) ? withAlpha(rgba(cs.fill), parseFloat(cs.fillOpacity) * o) : 'pattern';
        if (cs.stroke !== 'none' && parseFloat(cs.strokeWidth) > 0) stroke = solid(cs.stroke) ? withAlpha(rgba(cs.stroke), parseFloat(cs.strokeOpacity) * o) : 'pattern';
      } else {
        if (container(m)) continue;
        if (cs.backgroundImage !== 'none') fill = 'pattern';
        else if (painted(cs.backgroundColor)) fill = withAlpha(rgba(cs.backgroundColor), o);
        const side = SIDES.find((s) => drawnSide(cs, s) && painted(cs[`border${s}Color`]));
        if (side) stroke = withAlpha(rgba(cs[`border${side}Color`]), o);
      }
      const bounded = !!fill;
      fill = seen(fill);
      stroke = seen(stroke);
      if (!fill && !stroke) continue;
      const off = isUnneeded(m);
      unneededFound ||= off;
      const doubt = !m.closest('svg') && /\S/.test(m.textContent);
      if (fill === 'pattern' || stroke === 'pattern') { if (!(off && doubt)) patterned.push({ subject: named(m), rect: box(m.getBoundingClientRect()) }); continue; }
      marks.push({ el: m, subject: named(m), copied: !!m.closest('[data-contrast-use]'), fill, stroke, bounded, unneeded: off, doubt, rect: box(m.getBoundingClientRect()) });
    }
    const held = marks.length > 1 ? marks : patterned;
    const holdsAll = (k) => held.length > 0 && held.every((o) => o === marks[k] ||
      (marks[k].rect[0] <= o.rect[0] && marks[k].rect[1] <= o.rect[1] && marks[k].rect[2] >= o.rect[2] && marks[k].rect[3] >= o.rect[3]));
    const isLine = (m) => !m.bounded && m.el.matches('line, polyline, path') && !/z\s*$/i.test(m.el.getAttribute('d') ?? '');
    const kept = marks.filter((m, k) => isLine(m) || !holdsAll(k));
    c.setAttribute('data-contrast-chart', '');
    const first = window.__contrastMarks.length;
    window.__contrastMarks.push(...kept.map((m) => ({ el: m.el, fill: !!m.fill, stroke: !!m.stroke, unneeded: m.unneeded })));
    chartsOut.push({ subject: label(c), why: null, rect: box(c.getBoundingClientRect()), patterned: patterned.map((m) => m.subject), unneededFound,
      marks: kept.map((m, k) => ({ index: first + k, subject: m.subject, fill: m.fill, stroke: m.stroke, bounded: m.bounded, unneeded: m.unneeded, doubt: m.doubt, copied: m.copied })), unread, used });
  }
  const strayCharts = [];
  if (undeclared.chart) for (const el of document.querySelectorAll('canvas, svg')) {
    if (el.parentElement.closest('svg') || !shown(el) || !inScope(el) || el.closest('[aria-hidden=true], [role=presentation], [role=none]')) continue;
    const r = rectOf(el);
    if (Math.max(r[2] - r[0], r[3] - r[1]) <= STRAY_CHART_PX) continue;
    const drawn = (q) => [...el.querySelectorAll(q)].filter((m) => !m.closest('defs, clipPath, mask, marker, pattern, symbol'));
    if (el.localName === 'canvas' || drawn('polyline').length || drawn('path, rect, line, circle, ellipse, polygon').length >= STRAY_CHART_MARKS) strayCharts.push(label(el));
  }

  const resting = restingStops();
  const forced = [];
  window.__contrastForced = [];
  for (const el of document.querySelectorAll(CONTROL + ', [role=switch], [role=option]')) {
    if (!shown(el) || !inScope(el) || disabled(el) || !reachable(el) || resting.some((r) => r.contains(el))) continue;
    const cs = css(el);
    if (SIDES.every((s) => drawnSide(cs, s) && painted(cs[`border${s}Color`]))) continue;
    const ground = backdrop(el.parentElement).slice(0, 3).join();
    const by = shadowed(cs.boxShadow) ? 'a shadow' : /gradient\(/.test(cs.backgroundImage) ? 'a gradient'
      : painted(cs.backgroundColor) && rgba(cs.backgroundColor).slice(0, 3).join() !== ground ? 'its fill' : null;
    if (!by) continue;
    forced.push({ subject: label(el), by });
    window.__contrastForced.push(el);
  }
  return { controls, dots, strayDots, slides, states, charts: chartsOut, strayCharts, forced, scoped: !!window.__scope };
}
""".replace("FILL_SIDE", str(FILL_SIDE)).replace("FILL_ALPHA", str(FILL_ALPHA))
)

FILLS_JS = (
    PAINT_JS
    + r"""
(charts) => {
  const fillOf = (el) => {
    for (let e = el; e; e = e.parentElement) {
      const cs = css(e);
      if (cs.backgroundImage !== 'none') return null;
      const c = rgba(cs.backgroundColor);
      if (c[3] > 0) return c[3] >= OPAQUE ? { el: e, c } : null;
    }
    return null;
  };
  const fills = [], all = document.body.querySelectorAll('*');
  window.__contrastFills = [];
  for (let k = 0; k < all.length; k++) {
    const el = all[k];
    if (['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE', 'TITLE', 'OPTION'].includes(el.tagName)) continue;
    const icon = el.localName === 'svg' && !el.parentElement.closest('svg');
    if (charts.some((sel) => el.closest(sel))) continue;
    if (!icon && (el.closest('svg') || !drawsOwnText(el))) continue;
    if (!shown(el) || !inScope(el) || disabled(el) || !reachable(el)) continue;
    const f = fillOf(el);
    if (!f) continue;
    const cs = css(el);
    let paint;
    if (icon) {
      const ground = f.c.slice(0, 3).join();
      paint = [...el.querySelectorAll(SHAPES)].map(css).flatMap((s) => [s.fill, s.stroke]).filter(solid).map(rgba)
        .find((c) => c[3] > 0 && c.slice(0, 3).join() !== ground);
      if (!paint) continue;
    } else paint = rgba(rgba(cs.webkitTextFillColor)[3] > 0 ? cs.webkitTextFillColor : cs.color);
    fills.push({ index: register('__contrastFills', el), order: k, subject: label(el), text: [...paint.slice(0, 3), paint[3] * opacity(el) / opacity(f.el)], fill: f.c.slice(0, 3),
      size: parseFloat(cs.fontSize), weight: parseInt(cs.fontWeight, 10), icon });
  }
  return fills;
}
"""
)

GLYPH_CSS = """
[data-contrast-glyph], [data-contrast-glyph] *, [data-contrast-glyph] *::before, [data-contrast-glyph] *::after,
[data-contrast-glyph]::before, [data-contrast-glyph]::after {{
  -webkit-text-fill-color: {fill} !important; text-shadow: none !important;
}}
[data-contrast-glyph] svg, [data-contrast-glyph] img {{ filter: brightness(0){invert} !important; }}
"""
BOX_CSS = """
[data-contrast-box=fill] {{ background-color: {fill} !important; background-image: none !important; border-color: {fill} !important; }}
[data-contrast-box=border] {{ border-color: {fill} !important; }}
"""

STATE_JS = r"""
(back) => {
  for (const { el, checked } of window.__contrastStates) {
    if (el.localName === 'input') el.checked = back ? checked : !checked;
    else if (back) checked === null ? el.removeAttribute('aria-checked') : el.setAttribute('aria-checked', checked);
    else el.setAttribute('aria-checked', checked === 'true' ? 'false' : 'true');
  }
}
"""

RESTORE_JS = r"""
  const restore = (el, style, declared) => {
    if (style === null) return el.removeAttribute('style');
    el.style.cssText = declared; // #939
    if (el.getAttribute('style') !== style) el.setAttribute('style', style);
  };
"""
MARKS_JS = (
    r"""
(mode) => {
RESTORE_JS
  const id = (n) => `rgb(${(n + 1) & 255}, ${((n + 1) >> 8) & 255}, ID_BLUE)`;
  window.__contrastMarks.forEach((m, k) => {
    if (mode === null) return restore(m.el, m.style ?? null, m.declared);
    m.style = m.el.getAttribute('style');
    m.declared = m.el.style.cssText;
    const s = m.el.style, set = (p, v) => s.setProperty(p, v, 'important');
    const r = m.el.getBoundingClientRect();
    if (mode === 'bands' && m.unneeded && m.fill && Math.min(r.width, r.height) >= BAND_PX) return;
    if (mode === 'hide' || mode === 'bands' || (mode === 'needed' && m.unneeded)) return set('visibility', 'hidden');
    const svg = !!m.el.closest('svg');
    if (m.fill) set(svg ? 'fill' : 'background-color', id(2 * k));
    if (m.stroke) set(svg ? 'stroke' : 'border-color', id(2 * k + 1));
    for (const p of svg ? ['fill-opacity', 'stroke-opacity', 'opacity'] : ['opacity']) set(p, '1');
    set('filter', 'none');
    if (svg) set('shape-rendering', 'crispEdges');
    else { set('background-image', 'none'); set('box-shadow', 'none'); }
  });
}
""".replace("ID_BLUE", str(ID_BLUE))
    .replace("RESTORE_JS", RESTORE_JS)
    .replace("BAND_PX", str(BAND_PX))
)
# #848
PIN_JS = r"""
() => {
  const boxes = new Set();
  for (const c of document.querySelectorAll('[data-contrast-chart]')) {
    boxes.add(c.parentElement).add(c);
    for (const svg of c.querySelectorAll('svg')) if (!svg.parentElement.closest('svg')) boxes.add(svg);
  }
  const sized = [...boxes].map((el) => [el, el.getBoundingClientRect()]);
  window.__contrastPinned = sized.map(([el, r]) => {
    const was = { el, style: el.getAttribute('style'), declared: el.style.cssText };
    const px = { width: r.width, height: r.height };
    for (const [side, v] of Object.entries(px))
      for (const p of [side, `min-${side}`, `max-${side}`]) el.style.setProperty(p, `${v}px`, 'important');
    el.style.setProperty('box-sizing', 'border-box', 'important');
    el.style.setProperty('flex', 'none', 'important');
    return was;
  });
}
"""
UNPIN_JS = r"""
() => {
RESTORE_JS
  for (const { el, style, declared } of window.__contrastPinned) restore(el, style, declared);
}
""".replace("RESTORE_JS", RESTORE_JS)
USE_CHARTS_JS = r"""
(charts) => {
  window.__contrastUsedCharts = charts.flatMap((s) => { try { return [...document.querySelectorAll(s)]; } catch (e) { return []; } })
    .filter((c) => shown(c) && inScope(c) && !c.matches('canvas, img') && !c.querySelector('canvas, img') && c.querySelector('use'));
  return window.__contrastUsedCharts.map((c) => box(c.getBoundingClientRect()));
}
"""
INLINE_JS = r"""
(unneeded) => {
  const PAINT = ['fill', 'stroke', 'stroke-width', 'fill-opacity', 'stroke-opacity', 'opacity', 'color', 'visibility', 'display'];
  window.__contrastUses = [];
  window.__contrastNames = new Map(window.__contrastUsedCharts.flatMap((c) => [c, ...c.querySelectorAll('*')]).map((e) => [e, label(e)]));
  const exempt = (u) => unneeded.some((s) => { try { return u.matches(s); } catch (e) { return false; } });
  const inline = (u, within, from) => {
    if (!u.isConnected || u.closest('defs, clipPath, mask, marker, pattern, symbol')) return;
    const href = u.href.baseVal, t = href.startsWith('#') ? document.getElementById(href.slice(1)) : null;
    if (!t || t.matches('symbol, svg') || within.includes(t)) return;
    const g = document.createElementNS('http://www.w3.org/2000/svg', 'g'), cs = css(u);
    for (const a of u.attributes) if (!/^(x|y|href|xlink:href)$/.test(a.name)) g.setAttribute(a.name, a.value);
    for (const p of PAINT) g.style.setProperty(p, cs.getPropertyValue(p));
    g.setAttribute('transform', `${u.getAttribute('transform') || ''} translate(${u.x.baseVal.value} ${u.y.baseVal.value})`);
    g.setAttribute('data-contrast-use', '');
    g.contrastName = from ?? window.__contrastNames.get(u);
    g.contrastUnneeded = exempt(u);
    g.append(t.cloneNode(true));
    u.replaceWith(g);
    window.__contrastUses.push([g, u]);
    for (const inner of g.querySelectorAll('use')) inline(inner, [...within, t], g.contrastName);
  };
  for (const c of window.__contrastUsedCharts) for (const u of c.querySelectorAll('use')) inline(u, []);
}
"""
UNINLINE_JS = r"""
() => {
  for (const [g, u] of window.__contrastUses ?? []) g.replaceWith(u);
  delete window.__contrastUses;
  delete window.__contrastNames;
  delete window.__contrastUsedCharts;
}
"""
ATTACHED_JS = "() => window.__contrastMarks.map((m) => m.el.isConnected)"
CHART_CSS = "[data-contrast-chart], [data-contrast-chart] * { opacity: 1 !important; }"
LABEL_CSS = (
    prelude.text_css("transparent")
    + "svg text, svg text * { visibility: hidden !important; }"
)

FORCED_JS = r"""
() => window.__contrastForced.map((el) => {
  const cs = css(el);
  const sides = ['Top', 'Right', 'Bottom', 'Left'].every((s) => parseFloat(cs[`border${s}Width`]) > 0 && !/none|hidden/.test(cs[`border${s}Style`]));
  return sides || (cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) > 0);
})
"""

SETTINGS_JS = r"""
() => window.__texts.map(({ el }) => {
  const cs = css(el);
  return [cs.fontFamily, parseFloat(cs.fontSize), parseFloat(cs.fontWeight), cs.fontStyle, cs.fontStretch];
})
"""

SIGNATURE_JS = r"""
() => {
  const release = stillMotion();
  const out = [document.documentElement, ...document.querySelectorAll('body, body *')].map((el) => {
    const s = css(el);
    return [s.color, s.backgroundColor, s.backgroundImage, s.borderTopColor, s.borderRightColor, s.borderBottomColor,
      s.borderLeftColor, s.outlineColor, s.fill, s.stroke, s.boxShadow].join(' ');
  }).join('|');
  release();
  return out;
}
"""


# #1061
VIEW_JS = r"""
([name, groups, read, slack]) => {
  const atRest = !window.__contrastView;
  const view = window.__contrastView ??= { tried: new Set(), was: new Map(), seenAt: new Map() };
  read.forEach((k) => view.tried.add(k));
  const within = (from, to, edge, size) => from >= edge - slack
    && (to <= edge + size + slack || (to - from > size && from < edge + size));
  const entries = window[name];
  const place = (k) => entries[k].pseudoRect?.() ?? entries[k].el.getBoundingClientRect();
  const inView = (k) => {
    const el = entries[k].el, r = place(k);
    return !underBar(el, box(r)) && scrollersOf(el).every((s) => {
      const [left, top, right, bottom] = roomIn(s, el);
      return (!scrollsX(s) || within(r.left, r.right, left, right - left))
        && (!scrollsY(s) || within(r.top, r.bottom, top, bottom - top));
    });
  };
  const toCentre = (from, length, edge, size) => from + Math.min(length, size) / 2 - edge - size / 2;
  const at = (k) => scrollersOf(entries[k].el).map((s) => [s.scrollLeft, s.scrollTop]).join();
  const untried = groups.flat().filter((k) => !view.tried.has(k));
  if (!untried.length) return null;
  const moved = new Set(), brought = new Set();
  for (const k of atRest ? [] : untried.sort((a, b) => place(a).left - place(b).left || place(a).top - place(b).top)) {
    const el = entries[k].el, boxes = scrollersOf(el);
    if (boxes.some((s) => moved.has(s))) continue;
    for (const s of boxes) {
      if (!view.was.has(s)) view.was.set(s, [s.scrollLeft, s.scrollTop]);
      const r = place(k), [left, top, right, bottom] = roomIn(s, el);
      s.scrollBy({
        left: scrollsX(s) ? toCentre(r.left, r.width, left, right - left) : 0,
        top: scrollsY(s) ? toCentre(r.top, r.height, top, bottom - top) : 0,
        behavior: 'instant',
      });
    }
    view.tried.add(k);
    if (view.seenAt.get(k)?.has(at(k))) continue;
    boxes.forEach((s) => moved.add(s));
    brought.add(k);
  }
  return groups.map((indexes) => {
    const judge = indexes.filter((k) => brought.has(k) || (!view.tried.has(k) && inView(k)));
    for (const k of judge) {
      view.seenAt.set(k, (view.seenAt.get(k) ?? new Set()).add(at(k)));
      if (!scrollersOf(entries[k].el).length) view.tried.add(k);
    }
    const c = judge.length && indexes.some((k) => scrollersOf(entries[k].el).length) && entries[judge[0]].el.closest('[data-contrast-chart]');
    const area = c && box(spanOf([c, ...judge.map((k) => entries[k].el)].map((e) => box(e.getBoundingClientRect()))));
    return { judge, rect: c ? visiblePart(c, area) : null };
  });
}
"""
# #1106
MARK_VIEWS_JS = r"""
(groups) => {
  const views = (window.__contrastMarkViews = []);
  return groups.map((marks) => marks.flatMap((mark) => {
    const { el } = window.__contrastMarks[mark], node = holderOf(el);
    // #1106
    const [l, t, r, b] = box(el.getBoundingClientRect()), stroke = parseFloat(css(el).strokeWidth) || DRAWN_PX;
    const [across, down] = [[l, r], [t, b]].map(([lo, hi]) => (hi - lo < DRAWN_PX ? [lo - stroke, hi + stroke] : [lo, hi]));
    const parts = ridden(node, [across[0], down[0], across[1], down[1]]);
    return (parts.length ? parts : [el]).map((view) => views.push({ el: view, mark }) - 1);
  }));
}
"""
IN_FULL_JS = r"""
(views) => views.filter((k) => {
  const { el } = window.__contrastMarkViews[k];
  return el instanceof Element || wholeInBox(el);
})
"""
SHIFT_JS = r"""
const shiftOf = (boxes) => boxes.reduce((by, s) => {
  const from = window.__contrastView?.was.get(s);
  return from ? [by[0] + s.scrollLeft - from[0], by[1] + s.scrollTop - from[1]] : by;
}, [0, 0]);
"""
UNVIEW_JS = """
() => {
  for (const [s, [left, top]] of window.__contrastView?.was ?? []) s.scrollTo({ left, top, behavior: 'instant' });
  delete window.__contrastView;
}
"""


RECTS_JS = r"""
([name, indexes]) => indexes.map((k) => {
  const entry = window[name][k], rect = entry.rect();
  return empty(rect) ? null : { rect, ...entry.look() };
})
"""


def scrolled_views(page, name, groups, shown):
    while view := page.evaluate(
        prelude.labelled_js(VIEW_JS), [name, groups, list(shown), SCROLL_SLACK]
    ):
        yield view
    page.evaluate(UNVIEW_JS)


def _rect_views(page, name, entries, read):  # #1063
    indexes = sorted({e["index"] for e in entries})
    for (view,) in scrolled_views(page, name, [indexes], read):
        seen = page.evaluate(prelude.labelled_js(RECTS_JS), [name, view["judge"]])
        seen = dict(zip(view["judge"], seen, strict=True))
        yield [{**e, **seen[e["index"]]} for e in entries if seen.get(e["index"])]


def shoot(page, rects, pad=0):
    return maths.full_page(page, [maths.around(r, pad) for r in rects])


def _recoloured(page, css, rects):
    out = []
    for fill, invert in (("rgb(0, 0, 0)", ""), ("rgb(255, 255, 255)", " invert(1)")):
        with sheets.held_css(page, css.format(fill=fill, invert=invert)):
            out.append(shoot(page, rects, RING_REACH))
    black, white = out
    if black.shape != white.shape:
        return None
    return black.paired(white, maths.changed)


def _clip(shape, rect, pad=0):
    h, w = shape[:2]
    left, top = max(int(round(rect[0])) - pad, 0), max(int(round(rect[1])) - pad, 0)
    right, bottom = min(int(round(rect[2])) + pad, w), min(int(round(rect[3])) + pad, h)
    return left, top, max(right, left), max(bottom, top)


def _dilate(mask, r):
    if r <= 0:
        return mask
    view = np.lib.stride_tricks.sliding_window_view(
        np.pad(mask, r), (2 * r + 1, 2 * r + 1)
    )
    return view.any(axis=(-2, -1))


Figure = collections.namedtuple("Figure", "ratio colour next")


def glyph_figure(drawn, glyph, rect):
    box = left, top, right, bottom = _clip(drawn.shape, rect, RING_REACH)
    inner = np.zeros((bottom - top, right - left), dtype=bool)
    il, it, ir, ib = _clip(drawn.shape, rect)
    inner[it - top : ib - top, il - left : ir - left] = True
    g = maths.window(glyph, box) & inner
    if not g.any():
        return None
    ring = (
        _dilate(g, RING_REACH) & ~_dilate(g, maths.BLEND_PX) & ~maths.window(glyph, box)
    )
    if not ring.any():
        return None
    window = maths.window(drawn, box).astype(float)
    near, own = window[ring], window[g]
    colour = own[int(np.argmax(colour_space.contrast(own, np.median(near, axis=0))))]
    ratios = colour_space.contrast(colour, near)
    i = int(np.argmin(ratios))
    return Figure(float(ratios[i]), colour, near[i])


def box_figure(drawn, painted, taken, rect):
    box = left, top, right, bottom = _clip(drawn.shape, rect, RING_REACH)
    il, it, ir, ib = _clip(drawn.shape, rect)
    near_box = np.zeros((bottom - top, right - left), dtype=bool)
    nl, nt, nr, nb = _clip(drawn.shape, rect, maths.BLEND_PX)
    near_box[nt - top : nb - top, nl - left : nr - left] = True
    inner = np.zeros_like(near_box)
    inner[it - top : ib - top, il - left : ir - left] = True
    own = maths.window(painted, box) & inner
    ring = ~near_box & ~maths.window(taken, box)
    if not own.any() or not ring.any():
        return None
    window = maths.window(drawn, box).astype(float)
    colour = np.median(window[own], axis=0)
    near = window[ring]
    ratios = colour_space.contrast(colour, near)
    i = int(np.argmin(ratios))
    return Figure(float(ratios[i]), colour, near[i])


def state_figure(on, off, rect):
    box = _clip(on.shape, rect)
    a = maths.window(on, box).astype(int)
    b = maths.window(off, box).astype(int)
    changed = maths.changed(a, b)
    if not changed.any():
        return None
    return float(np.median(colour_space.contrast(a[changed], b[changed])))


def fill_drawn(shot, entry):
    box = left, top, right, bottom = _clip(shot.shape, entry["rect"])
    if right <= left or bottom <= top:
        return False
    median = np.median(maths.window(shot, box).reshape(-1, 3).astype(float), axis=0)
    return bool(
        np.abs(median - np.array(entry["fill"], dtype=float)).max() <= maths.PAINT_NOISE
    )


def fill_fault(entry, table):
    *rgb, alpha = entry["text"]
    fill = np.array(entry["fill"], dtype=float)
    seen = alpha * np.array(rgb, dtype=float) + (1 - alpha) * fill
    y_fill, y_text = (
        float(colour_space.luminance(fill)),
        float(colour_space.luminance(seen)),
    )
    what = "icon" if entry["icon"] else "text"
    if y_fill < table.split and y_text <= y_fill:
        return (
            f"is dark {what} ({maths.hexed(seen)}) on a fill of luminance {y_fill:.3f} ({maths.hexed(fill)}); "
            f"a fill under {table.split:g} takes light {what}"
        )
    if y_fill >= table.split and y_text >= y_fill:
        return (
            f"is light {what} ({maths.hexed(seen)}) on a fill of luminance {y_fill:.3f} ({maths.hexed(fill)}); "
            f"a fill at {table.split:g} or over takes dark {what}"
        )
    (lt, ct, ht), (lf, cf, hf) = colour_space.oklch(seen), colour_space.oklch(fill)
    turn = abs(ht - hf) % 360
    if ct >= table.hued and cf >= table.hued and min(turn, 360 - turn) <= HUE_SAME:
        big = entry["icon"] or maths.large(entry["size"], entry["weight"], table.floors)
        need = table.gap_large if big else table.gap
        if abs(lt - lf) < need:
            return (
                f"is {what} in its fill's own hue ({maths.hexed(seen)} on {maths.hexed(fill)}) only "
                f"{abs(lt - lf):.2f} apart in OKLCH lightness; {need:g} needed"
            )
    return None


def _ids(shot):
    s = shot.astype(int)
    n = s[..., 0] + 256 * s[..., 1] - 1
    return np.where((s[..., 2] == ID_BLUE) & (n >= 0), n, -1)


_ChartShots = collections.namedtuple("_ChartShots", "every needed ground bands")


def _mark_pixels(ids_px, ground_px, marks):
    ids = _ids(ids_px)
    ids[(ids_px == ground_px).all(axis=-1)] = -1
    unpainted = [
        2 * k + p
        for k, m in marks.items()
        for p, paint in enumerate((m["fill"], m["stroke"]))
        if paint is None
    ]
    ids[np.isin(ids, unpainted)] = -1  # #906
    owner, part = ids // 2, ids % 2
    owner[ids < 0] = -1
    return owner, part


_Beside = collections.namedtuple("_Beside", "touch paint what")
_Verdict = collections.namedtuple("_Verdict", "ratio kind item")


def _lain_on(region, fills, bare):
    ys, xs = np.nonzero(region)
    height, width = region.shape
    directions = ((0, 1), (1, 0), (1, 1), (1, -1))
    lengths = np.full((len(directions), len(ys)), np.inf)
    ends = np.zeros((len(directions), 2, 2, len(ys)), int)
    shortest = np.full(len(ys), np.inf)
    for d, (dy, dx) in enumerate(directions):
        step = np.hypot(dy, dx)
        run = np.ones(len(ys))
        for side, sign in enumerate((1, -1)):
            y, x = ys.copy(), xs.copy()
            going = np.ones(len(ys), bool)
            while going.any():
                y[going] += sign * dy
                x[going] += sign * dx
                going &= (y >= 0) & (y < height) & (x >= 0) & (x < width)
                going[going] = region[y[going], x[going]]
                run += going
                going &= run * step <= 2 * shortest
            ends[d, side] = y.clip(0, height - 1), x.clip(0, width - 1)
        lengths[d] = run * step
        shortest = np.minimum(shortest, lengths[d])
    one, other = (
        tuple(
            ends[lengths.argmin(axis=0), side, axis, np.arange(len(ys))]
            for axis in (0, 1)
        )
        for side in (0, 1)
    )
    open_across = (
        (lengths <= 2 * shortest)
        & bare[ends[:, 0, 0], ends[:, 0, 1]]
        & bare[ends[:, 1, 0], ends[:, 1, 1]]
    ).any(axis=0)
    lying = fills[one] & fills[other] & ~open_across
    under = np.zeros_like(region)
    if lying.mean() >= ON_FILL_SHARE:
        for y, x in (one, other):
            under[y[lying], x[lying]] = True
    return under


def _chart_verdicts(chart, shots, table, judge):
    box = _clip(shots.ground.shape, chart["rect"], CHART_EDGE)
    ground_px = maths.window(shots.ground, box)
    marks = {m["index"]: m for m in chart["marks"]}
    every, needed = (
        _mark_pixels(maths.window(shot, box), ground_px, marks)
        for shot in (shots.every, shots.needed)
    )
    if marks and not any((owner >= 0).any() for owner, _ in (every, needed)):
        return None
    plain = ground_px.astype(float)
    banded_ground = maths.window(shots.bands, box).astype(float)
    banded = (plain != banded_ground).any(axis=-1)
    soft = _dilate(banded, maths.BLEND_PX) & _dilate(~banded, maths.BLEND_PX)
    left, top, right, bottom = _clip(shots.ground.shape, chart["rect"])
    inside = np.zeros(plain.shape[:2], bool)
    inside[top - box[1] : bottom - box[1], left - box[0] : right - box[0]] = True
    found = {}
    for k, mark in marks.items():
        if k not in judge or mark.get("redrawn"):
            continue
        owner, part = every if mark.get("unneeded") else needed
        filled = mark["fill"] is not None
        region = owner == k
        if mark["fill"] != mark["stroke"]:
            region &= part == (0 if filled else 1)
        if not region.any():
            continue
        paint = np.array(mark["fill"] if filled else mark["stroke"], dtype=float)
        ground_px = plain
        if not mark.get("unneeded"):
            on = banded & _dilate(region & banded & (every[0] == k), CHART_EDGE)
            ground_px = np.where(on[..., None], banded_ground, plain)
        behind = np.median(ground_px[region], axis=0)
        colour = paint[3] * paint[:3] + (1 - paint[3]) * behind
        edge = _dilate(region, CHART_EDGE) & ~region
        nexts = []
        bare = edge & (owner < 0)
        # #848
        if (bare & inside).sum() >= ADJ_PX:
            bare &= inside
        if not mark.get("unneeded") and (bare & ~soft).sum() >= ADJ_PX:
            bare &= ~soft
        if bare.sum() >= ADJ_PX:
            ratios = colour_space.contrast(colour, ground_px[bare])
            i = int(np.argmin(ratios))
            nexts.append(
                (float(ratios[i]), "the chart's ground", ground_px[bare][i], colour)
            )
        beside = []
        for j in np.unique(owner[edge & (owner >= 0)]):
            other = marks.get(int(j))
            for p in (0, 1):
                touch = edge & (owner == j) & (part == p)
                if touch.sum() < ADJ_PX or other is None:
                    continue
                if p == 0 and j != k:
                    paint_j, what = other["fill"], other["subject"]
                elif p == 1 and (j == k or other["bounded"]):
                    paint_j = other["stroke"]
                    what = (
                        "its own border"
                        if j == k
                        else f"the border of {other['subject']}"
                    )
                else:
                    continue
                beside.append(_Beside(touch, paint_j, what))
        if not filled and nexts:  # ruling:R1112-3
            beside = [b for b in beside if b.paint[:3] != mark["stroke"][:3]]
            if beside:
                fills = np.logical_or.reduce([b.touch for b in beside])
                under = _lain_on(region, fills, owner < 0)
                beside = [b for b in beside if (b.touch & under).sum() >= ADJ_PX]
        for _, paint_j, what in beside:  # ruling:R1110-1
            pj = np.array(paint_j, dtype=float)
            seen = pj[3] * pj[:3] + (1 - pj[3]) * behind
            on = colour
            if not filled:
                on = paint[3] * paint[:3] + (1 - paint[3]) * seen
            nexts.append((float(colour_space.contrast(on, seen)), what, seen, on))
        if not nexts:
            why = None
            if not mark.get("unneeded"):
                why = (
                    f"{mark['subject']} has neither the chart's ground nor another mark's fill next to it, "
                    "so its contrast was not read"
                )
            found[k] = _Verdict(math.inf, "doubt", why)
            continue
        ratio, what, seen, colour = min(nexts, key=lambda t: t[0])
        detail = (
            f"is {ratio:.2f}:1 ({maths.hexed(colour)}) against {what} ({maths.hexed(seen)}) next "
            f"to it; {table.mark:g}:1 needed"
        )
        entry = {"subject": mark["subject"], "detail": detail}
        if ratio >= table.mark:
            reading = PartReading(mark["subject"], "chart mark", ratio)
            kind, item = (None, None) if mark.get("unneeded") else ("reading", reading)
        elif mark.get("unneeded"):
            kind, item = "exempt", entry
        elif mark.get("doubt"):
            kind, item = (
                "doubt",
                f"{mark['subject']} holds text on a fill that {detail}; it may be a mark or a label chip",
            )
        else:
            kind, item = "fault", entry
        found[k] = _Verdict(ratio, kind, item)
    return found


def thin_notes(page, table, texts):
    got, shots = texts
    placed = maths.phased_texts(got, got["phased"] or [(None, shots)])
    readable = [(t, p) for t, p in placed if not t["logotype"] and not t["why"]]
    if not readable:
        return []
    stems = {}
    if any(t["weight"] >= table.thin_weight for t, _ in readable):
        for s in face.profile(page):
            stems[s["family"], s["size"], s["weight"], s["style"], s["stretch"]] = s[
                "stem"
            ]

    def is_thin(text):
        stem = stems.get(text["setting"])
        return text["weight"] < table.thin_weight or (
            stem is not None and stem < table.thin_stem
        )

    judged = [(t, p) for t, p in readable if is_thin(t)]
    notes = []
    for read, aimed in zip(
        maths.element_readings(judged, table.floors),
        maths.element_readings(judged, table.aim),
        strict=True,
    ):
        text = read.text
        if read.fault or not aimed.fault:
            continue
        why = (
            f"weight {text['weight']}"
            if text["weight"] < table.thin_weight
            else f"stem {stems[text['setting']]:.3f} em"
        )
        notes.append(
            f"{text['subject']}, a thin face ({why}), aims higher: it {aimed.fault.replace('needed', 'aimed at')}"
        )
    return notes


def _fill_faults(page, parts, table):
    charts = [parts["chart"]] if "chart" in parts else []
    placed, missed = set(), {}

    def held():
        for phase in prelude.phases_or_none(page):
            entries = page.evaluate(prelude.labelled_js(FILLS_JS), charts)
            read, viewed = set(), set()
            for shown in _rect_views(page, "__contrastFills", entries, read):
                if not shown:
                    continue
                ground = shoot(page, [e["rect"] for e in shown])
                viewed.update(e["order"] for e in shown)
                read.update(e["index"] for e in shown if fill_drawn(ground, e))
                yield phase, shown, ground
            placed.update(viewed)
            missed.update(
                {e["order"]: e["subject"] for e in entries if e["order"] not in viewed}
            )

    faults = fill_faults(held(), table)
    return faults, [
        f"{subject} {UNREACHED}"
        for order, subject in missed.items()
        if order not in placed
    ]


def fill_faults(phased, table):
    faults = {}
    for phase, entries, ground in phased:
        for entry in entries:
            if entry["order"] in faults or not fill_drawn(ground, entry):
                continue
            detail = fill_fault(entry, table)
            if detail:
                faults[entry["order"]] = {
                    "subject": entry["subject"],
                    "detail": detail + maths.held_at(phase),
                }
    return list(faults.values())


def mark_parts(page, parts, absent):
    page.evaluate(STRIP_JS)
    return page.evaluate(
        prelude.labelled_js(MARK_JS),
        {
            "charts": [parts["chart"]] if "chart" in parts else [],
            "carousels": [parts["carousel"]] if "carousel" in parts else [],
            "unneeded": [parts["unneeded-mark"]] if "unneeded-mark" in parts else [],
            "undeclared": {
                p: p not in parts and p not in absent for p in ("chart", "carousel")
            },
            "STRAY_CHART_PX": STRAY_CHART_PX,
            "STRAY_CHART_MARKS": STRAY_CHART_MARKS,
        },
    )


def _mark_inlined(page, parts, absent):
    charts = [parts["chart"]] if "chart" in parts else []
    used = page.evaluate(prelude.labelled_js(USE_CHARTS_JS), charts)
    before = shoot(page, used) if used else None
    page.evaluate(
        prelude.labelled_js(INLINE_JS),
        [parts["unneeded-mark"]] if "unneeded-mark" in parts else [],
    )
    got = mark_parts(page, parts, absent)
    if before is None or "bad" in got:
        return got
    after = shoot(page, used)
    for c in got["charts"]:
        if c["used"] < 0:
            continue
        rect = maths.around(used[c["used"]], 0)
        if not np.array_equal(before.window(rect), after.window(rect)):
            c["redrawn"] = True
            for m in c["marks"]:
                m["redrawn"] = m["copied"]
    return got


Shots = collections.namedtuple("Shots", "drawn glyph boxed taken")


def _shots(page, photo, icons=(), *, cache):
    measurable = [c for c in [*photo, *icons] if not c.get("why")]
    rects = [c["rect"] for c in measurable]
    drawn = shoot(page, rects, RING_REACH)
    # #841
    key = (
        drawn.digest(),
        tuple((c["subject"], c.get("box")) for c in measurable),
    )
    if key in cache:
        return Shots(drawn, *cache[key])
    glyph = _recoloured(page, GLYPH_CSS, rects)
    boxed = (
        _recoloured(page, BOX_CSS, rects) if any(c.get("box") for c in photo) else None
    )
    if (
        glyph is None
        or glyph.shape != drawn.shape[:2]
        or (boxed is not None and boxed.shape != drawn.shape[:2])
    ):
        return None
    taken = glyph if boxed is None else glyph.paired(boxed, np.logical_or)
    cache[key] = glyph, boxed, taken
    return Shots(drawn, glyph, boxed, taken)


Measured = collections.namedtuple("Measured", "subject where figure")
Unmeasured = collections.namedtuple("Unmeasured", "subject where why")


def _sighting(c, shots, where):
    if c["why"]:
        return Unmeasured(c["subject"], where, c["why"])
    figures = [
        f
        for f in (
            glyph_figure(shots.drawn, shots.glyph, c["rect"]),
            box_figure(shots.drawn, shots.boxed, shots.taken, c["rect"])
            if c["box"]
            else None,
        )
        if f
    ]
    if not figures:
        return Unmeasured(
            c["subject"], where, "shows no glyph or edge the check can find"
        )
    return Measured(c["subject"], where, max(figures, key=lambda f: f.ratio))


UNREACHED = "could not be scrolled into view, so it was not read"
PARTLY_REACHED = "could not all be scrolled into view, so the rest was not read"
RESIZED = "changed the page's size between its shots, so it was not read"
REDRAWN = "draws a <use> that its shapes alone do not redraw alike, so the marks it draws by <use> were not read"
NOTHING_READ = "holds no paint the check can read as a mark, so nothing was judged"


def _keep(kept, index, seen):
    if not isinstance(kept.get(index), Measured):
        kept[index] = seen


def _read_glyphs(page, controls, where, *, cache):
    on_photo, icons, read, viewed = {}, {}, set(), set()
    for shown in _rect_views(page, "__contrastControls", controls, read):
        photo = [{**c, **c["photo"]} for c in shown if "photo" in c]
        measurable = [c for c in photo if not c["why"]]
        bare = [{**c, "why": None} for c in shown if c["bare"]]
        shots = (
            _shots(page, measurable, bare, cache=cache) if measurable or bare else None
        )
        unread = set()
        for c in photo:
            if shots is None and not c["why"]:
                seen = Unmeasured(c["subject"], where, RESIZED)
            else:
                seen = _sighting(c, shots, where)
            if isinstance(seen, Unmeasured) and not c["why"]:
                unread.add(c["index"])
            _keep(on_photo, c["index"], seen)
        for c in bare:
            figure = shots and glyph_figure(shots.drawn, shots.glyph, c["rect"])
            if figure:
                seen = Measured(c["subject"], where, figure)
            else:
                why = "shows no icon the check can find" if shots else RESIZED
                seen = Unmeasured(c["subject"], where, why)
                unread.add(c["index"])
            _keep(icons, c["index"], seen)
        viewed.update(c["index"] for c in shown)
        read.update({c["index"] for c in shown} - unread)
    for c in controls:
        if c["index"] not in viewed:
            kept = icons if c["bare"] else on_photo
            kept[c["index"]] = Unmeasured(c["subject"], where, UNREACHED)
    return [
        [kept[c["index"]] for c in controls if c["index"] in kept]
        for kept in (on_photo, icons)
    ]


def _read_states(page, states):
    kept, read = {}, set()
    for shown in _rect_views(page, "__contrastControls", states, read):
        if not shown:
            continue
        marks = [s["rect"] for s in shown]
        on = shoot(page, marks)
        page.evaluate(prelude.labelled_js(STATE_JS), False)
        off = shoot(page, marks)
        page.evaluate(prelude.labelled_js(STATE_JS), True)
        for s in shown:
            ratio = state_figure(on, off, s["rect"]) if on.shape == off.shape else None
            if ratio is None:
                why = "drew no change when its state was flipped, so its state mark was not found"
                _keep(kept, s["index"], Unmeasured(s["subject"], None, why))
            else:
                kept[s["index"]] = Measured(s["subject"], None, ratio)
                read.add(s["index"])
    return [
        kept.get(s["index"]) or Unmeasured(s["subject"], None, UNREACHED)
        for s in states
    ]


def _press(page, handle, *, deck, dot):
    at = page.evaluate(prelude.labelled_js(PRESS_JS), [deck, dot])
    if at is None:
        return None
    settled = keys.still(handle)
    page.evaluate(BACK_JS, at)
    return settled


def _slide_pass(fresh, parts, absent, cache):
    from playwright.sync_api import Error as PlaywrightError

    sightings, unread = [], []
    deck_page = None
    try:
        deck_page = fresh()
        _slide_sightings(
            deck_page,
            functools.partial(mark_parts, deck_page, parts, absent),
            sightings=sightings,
            unread=unread,
            cache=cache,
        )
    except PlaywrightError as err:
        first = (str(err).strip().splitlines() or [""])[0]
        unread.append(
            "the declared carousel's slides could not be stepped through, so its slides past those already read "
            f"were not read ({type(err).__name__}: {first})"
        )
    finally:
        if deck_page is not None:
            deck_page.close()
    return sightings, unread


def _slide_sightings(page, mark, *, sightings, unread, cache):
    page.evaluate(STAY_ON_PAGE_JS)

    def read(subject, where, held):
        if not held:
            unread.append(
                f"{subject} never held still {where}, so that slide was not read"
            )
            return
        controls = [{**c, "bare": False} for c in mark()["controls"]]
        sightings.extend(_read_glyphs(page, controls, where, cache=cache)[0])

    decks = mark()["slides"]
    page.evaluate(KEEP_DECKS_JS)
    for n, deck in enumerate(decks):
        if not deck["media"]:
            continue
        subject = deck["subject"]
        handle = page.evaluate_handle(
            "(n) => window.__contrastDecks[n].el", n
        ).as_element()
        if deck["dots"]:
            count = min(deck["dots"], MAX_SLIDES)
            for k in range(count):
                held = _press(page, handle, deck=n, dot=k)
                if held is None:
                    unread.append(
                        f"{subject}'s page dot {k + 1} was gone, hidden or disabled when pressed, so its slide was "
                        "not read"
                    )
                    continue
                read(subject, f"on {subject}'s slide {k + 1} of {deck['dots']}", held)
            if deck["dots"] > count:
                unread.append(
                    f"{subject} holds {deck['dots']} page dots, so its slides past {count} were not read"
                )
        elif deck["next"]:
            seen = {handle.evaluate(keys.SHOWN_JS, keys.WATCH_LIMIT)}
            for pressed in range(1, MAX_SLIDES + 1):
                where = (
                    f"on {subject}'s slide {pressed + 1}, reached by its next button"
                )
                held = _press(page, handle, deck=n, dot=None)
                if held is None:
                    break
                if not held:
                    read(subject, where, False)
                    break
                shows = handle.evaluate(keys.SHOWN_JS, keys.WATCH_LIMIT)
                if shows in seen:
                    if pressed == 1:
                        unread.append(
                            f"{subject} showed no new slide when its next button was pressed, so only the slide it "
                            "shows at load was read"
                        )
                    break
                seen.add(shows)
                read(subject, where, True)
            else:
                unread.append(
                    f"{subject} still showed a new slide after {MAX_SLIDES} presses of its next button, so its later "
                    "slides were not read"
                )
        else:
            unread.append(
                f"{subject} shows no page dots or next button the check can press, so only the slide it shows at load "
                "was read"
            )


def _photo_verdict(photo, sightings, table):
    passed = []
    by = {}
    for s in sightings:
        by.setdefault(s.subject, []).append(s)
    for subject, seen in by.items():
        reasons = {}
        for s in seen:
            if isinstance(s, Unmeasured):
                reasons.setdefault(s.why, s.where)
        photo.unmeasured.extend(
            f"{subject} {why}" + (f", {where}" if where else "")
            for why, where in reasons.items()
        )
        measured = [s for s in seen if isinstance(s, Measured)]
        if not measured:
            continue
        least = min(measured, key=lambda s: (s.figure.ratio, s.where is None))
        where, worst = least.where, least.figure
        if worst.ratio < table.photo:
            photo.faults.append(
                {
                    "subject": subject,
                    "detail": f"sits on a photo and shows {worst.ratio:.2f}:1 at best"
                    + (f" {where}" if where else "")
                    + f" ({maths.hexed(worst.colour)} against {maths.hexed(worst.next)} next to it); "
                    f"{table.photo:g}:1 needed, by a backdrop, halo or shadow of its own",
                }
            )
        else:
            passed.append(PartReading(subject, "contrast on its photo", worst.ratio))
    return passed


def _chart_shots(page, charts):
    areas = [c["rect"] for c in charts]

    def shot(mode):
        page.evaluate(prelude.labelled_js(MARKS_JS), mode)
        taken = shoot(page, areas, CHART_EDGE)
        page.evaluate(prelude.labelled_js(MARKS_JS), None)
        return taken

    with sheets.held_css(page, LABEL_CSS):
        with sheets.held_css(page, CHART_CSS):
            every = shot("id")
            needed = every
            if any(m["unneeded"] for c in charts for m in c["marks"]):
                needed = shot("needed")
        ground = shot("hide")
        bands = shot("bands") if needed is not every else ground
        return _ChartShots(every, needed, ground, bands)


def _read_charts(page, charts, table, *, unneeded, chart_q, readings):
    drawn = [c for c in charts if c["marks"]]
    seen, lost, painted, judged = set(), {}, set(), set()
    # #1106
    groups = page.evaluate(
        prelude.labelled_js(MARK_VIEWS_JS),
        [[m["index"] for m in c["marks"]] for c in drawn],
    )
    mark_of = page.evaluate("() => window.__contrastMarkViews.map((v) => v.mark)")
    faintest = {}
    for view in scrolled_views(page, "__contrastMarkViews", groups, painted):
        shown = [
            (n, c if v["rect"] is None else {**c, "rect": v["rect"]}, v["judge"])
            for n, (c, v) in enumerate(zip(drawn, view, strict=True))
            if v["judge"] and n not in lost
        ]
        if not shown:
            continue
        judged.update(
            page.evaluate(
                prelude.labelled_js(IN_FULL_JS), [k for _, _, j in shown for k in j]
            )
        )
        shots = _chart_shots(page, [c for _, c, _ in shown])
        attached = page.evaluate(ATTACHED_JS)
        for n, c, judge in shown:
            if len({shot.shape for shot in shots}) > 1:
                lost[n] = "changed size between its shots"
                continue
            if not all(attached[m["index"]] for m in c["marks"]):
                lost[n] = (
                    "had marks replaced by the page between its shots, so they were not read"
                )
                continue
            found = _chart_verdicts(c, shots, table, {mark_of[k] for k in judge})
            if found is None:
                continue
            seen.add(n)
            painted.update(view for view in judge if mark_of[view] in found)
            for mark, verdict in found.items():
                if mark not in faintest or verdict.ratio < faintest[mark].ratio:
                    faintest[mark] = verdict
    subjects = {m["index"]: m["subject"] for c in drawn for m in c["marks"]}
    unreached = {mark_of[k] for g in groups for k in g if k not in judged}
    for _, (_, kind, item) in sorted(faintest.items()):
        if kind == "fault":
            chart_q.faults.append(item)
        elif kind == "exempt":
            chart_q.exempt.append(
                {
                    "subject": item["subject"],
                    "detail": f"is exempt as an unneeded mark by --parts unneeded-mark {unneeded!r}, and {item['detail']}",
                }
            )
        elif kind == "reading":
            readings.append(item)
        elif item:
            chart_q.unmeasured.append(item)
    chart_q.unmeasured.extend(
        f"{subjects[k]} {PARTLY_REACHED}" for k in sorted(unreached & set(faintest))
    )
    for n, c in enumerate(drawn):
        why = lost.get(n) or (
            None
            if n in seen
            else "shows none of its marks in its shots, so they were not read"
        )
        if why:
            chart_q.unmeasured.append(f"{c['subject']} {why}")


def measure(page, table, *, parts, absent, texts, fresh):
    readings, on_photo = [], []
    out = {qid: answering.unjudged() for qid in (*QUESTIONS, "vault.carousel-focus")}
    got = _mark_inlined(page, parts, absent)
    if "bad" in got:
        return got, readings
    photo, ladder, fills, chart_q, forced = (
        out[q]
        for q in (
            "vault.controls-on-photo",
            "vault.contrast-ladder",
            "vault.fill-text",
            "vault.chart-contrast",
            "vault.forced-colours-edge",
        )
    )
    page.evaluate(prelude.labelled_js(PIN_JS))
    photo.faults.extend(got["dots"])
    for d in got["strayDots"]:
        for q, left in (
            (photo, "its current dot was"),
            (
                out["vault.carousel-focus"],
                "its rotation, Tab order, slides out of view and previous and next buttons were",
            ),
        ):
            q.unmeasured.append(
                f"{d['subject']} holds {d['count']} controls that draw no text or icon, which may be a carousel's "
                f"page dots, but no carousel was declared, so {left} not judged; name it as carousel in --parts, "
                "or as null where the page has none"
            )
    chart_q.unmeasured.extend(
        f"{s} may be a chart, but no chart was declared, so its marks were not read; name it as chart in --parts, or "
        "as null where the page has none"
        for s in got["strayCharts"]
    )

    cache = {}
    sighted, icons = _read_glyphs(page, got["controls"], None, cache=cache)
    on_photo += sighted
    for s in icons:
        if isinstance(s, Unmeasured):
            ladder.unmeasured.append(f"{s.subject} {s.why}")
        elif s.figure.ratio < table.icon:
            f = s.figure
            ladder.faults.append(
                {
                    "subject": s.subject,
                    "detail": f"is named by its icon alone, at {f.ratio:.2f}:1 ({maths.hexed(f.colour)} against "
                    f"{maths.hexed(f.next)} next to it); {table.icon:g}:1 needed",
                }
            )
        else:
            readings.append(PartReading(s.subject, "icon", s.figure.ratio))

    for s in _read_states(page, got["states"]):
        if isinstance(s, Unmeasured):
            ladder.unmeasured.append(f"{s.subject} {s.why}")
        elif s.figure < table.state:
            ladder.faults.append(
                {
                    "subject": s.subject,
                    "detail": f"marks its state by a change of {s.figure:.2f}:1 between checked and unchecked; "
                    f"{table.state:g}:1 needed",
                }
            )
        else:
            readings.append(PartReading(s.subject, "state mark", s.figure))

    if texts is not None:
        ladder.notes.extend(thin_notes(page, table, texts))

    faults, unreached = _fill_faults(page, parts, table)
    fills.faults.extend(faults)
    fills.unmeasured.extend(unreached)

    measured_charts = [c for c in got["charts"] if not c["why"]]
    unneeded = parts.get("unneeded-mark")
    if unneeded and "chart" not in parts:
        chart_q.notes.append(
            f"--parts unneeded-mark {unneeded!r} is declared, but no chart is, so it exempts no mark"
        )
    elif (
        unneeded
        and not got["scoped"]
        and not any(c["unneededFound"] for c in got["charts"])
    ):
        chart_q.notes.append(
            f"--parts unneeded-mark {unneeded!r} matches no mark of the declared chart "
            f"{parts['chart']!r}, so it exempts no mark"
        )
    for c in got["charts"]:
        if c["why"]:
            chart_q.unmeasured.append(f"{c['subject']} {c['why']}")
        if c.get("redrawn"):
            chart_q.unmeasured.append(f"{c['subject']} {REDRAWN}")
        if not (c["why"] or c["marks"] or c["patterned"] or c["unread"]):
            chart_q.unmeasured.append(f"{c['subject']} {NOTHING_READ}")
        chart_q.unmeasured.extend(
            f"{u['subject']} in {c['subject']} {u['why']}, so its paint was not read"
            for u in c.get("unread", [])
        )
        for m in c.get("patterned", []):
            chart_q.unmeasured.append(
                f"{m} in {c['subject']} is painted with a gradient or pattern, so its colour is not one"
            )
    _read_charts(
        page,
        measured_charts,
        table,
        unneeded=unneeded,
        chart_q=chart_q,
        readings=readings,
    )

    page.evaluate(prelude.labelled_js(UNPIN_JS))
    page.evaluate(UNINLINE_JS)

    if got["forced"]:
        page.emulate_media(forced_colors="active")
        try:
            edged = page.evaluate(prelude.labelled_js(FORCED_JS))
        finally:
            page.emulate_media(forced_colors="none")
        for c, ok in zip(got["forced"], edged, strict=True):
            if not ok:
                forced.faults.append(
                    {
                        "subject": c["subject"],
                        "detail": f"shows its edge by {c['by']} alone, which forced colours take off, and draws no "
                        "border all round or outline for them to paint; give it a transparent one",
                    }
                )
    page.evaluate(STRIP_JS)

    if any(d["media"] for d in got["slides"]):
        more, unread = _slide_pass(fresh, parts, absent, cache)
        on_photo += more
        photo.unmeasured.extend(unread)
    readings += _photo_verdict(photo, on_photo, table)
    return out, readings


def signature(page):
    return page.evaluate(prelude.labelled_js(SIGNATURE_JS))


def scheme(name, judged, measured, light):
    out = answering.unjudged()
    for qid in ("vault.contrast", "vault.control-edges", *QUESTIONS):
        found = measured[qid] if qid in QUESTIONS else judged[qid]
        for kept, theirs, on_light in (
            (out.faults, found.faults, light[qid].faults),
            (out.exempt, found.exempt, light[qid].exempt),
        ):
            known = {f["subject"] for f in on_light}
            kept.extend(
                {
                    "subject": f["subject"],
                    "detail": f"in the {name} scheme, {f['detail']} ({qid})",
                }
                for f in theirs
                if f["subject"] not in known
            )
        out.unmeasured.extend(
            f"in the {name} scheme, {u}"
            for u in found.unmeasured
            if u not in light[qid].unmeasured
        )
    return out
