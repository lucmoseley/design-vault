import collections
import os
import sys
import re

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

rule_table = siblings.load(HERE, "rule-table.py")
spacing = siblings.load(HERE, "layout-spacing.py")

NUMBER = r"(\d+(?:\.\d+)?)"
Check = collections.namedtuple("Check", "pattern parse needs")


def _none(_m):
    return None


def _numbers(*keys):
    return lambda m: dict(zip(keys, (float(g) for g in m.groups()), strict=True))


CHECKS = {
    "fold": Check(r"none", _none, ()),
    "nav-place": Check(rf"under {NUMBER}", _numbers("under"), ("brief:kind",)),
    "nav-wide": Check(rf"from {NUMBER}", _numbers("from"), ()),
    "visible-nav": Check(rf"at most {NUMBER} links", _numbers("most"), ()),
    "rtl-order": Check(r"none", _none, ()),
    "fluid-zoom": Check(rf"zoom {NUMBER}, grow {NUMBER}", _numbers("zoom", "grow"), ()),
    "seams": Check(
        rf"scales {NUMBER}(?:, {NUMBER})*",
        lambda m: [float(n) for n in re.findall(NUMBER, m[0])],
        (),
    ),
    "safe-centre": Check(r"none", _none, ()),
    "card-rows": Check(r"none", _none, ("part:card",)),
    "safe-bottom": Check(rf"inset {NUMBER}", _numbers("inset"), ()),
    "text-edge": Check(r"none", _none, ()),
    "grid-lines": Check(r"none", _none, ()),
    "content-width": Check(
        rf"reading {NUMBER} or text in {NUMBER}/{NUMBER}, default {NUMBER}-{NUMBER}",
        _numbers("reading", "share", "whole", "floor", "default"),
        (),
    ),
    "empty-width": Check(
        rf"{NUMBER}, or {NUMBER} under {NUMBER}",
        _numbers("cap", "narrow", "under"),
        ("part:empty-state",),
    ),
    "footer-bands": Check(r"none", _none, ()),
    "capped-centre": Check(r"none", _none, ()),
    "line-length": Check(
        rf"body {NUMBER}-{NUMBER}, columns {NUMBER}-{NUMBER}, large {NUMBER}, short {NUMBER} to {NUMBER} lines",
        _numbers(
            "body_lo",
            "body_hi",
            "columns_lo",
            "columns_hi",
            "large",
            "short",
            "short_lines",
        ),
        (),
    ),
    "optical": Check(r"none", _none, ()),
    "pane-top": Check(r"none", _none, ()),
    "table-width": Check(r"none", _none, ()),
    "table-narrow": Check(r"none", _none, ()),
    "button-stack": Check(r"none", _none, ()),
    "card-columns": Check(
        rf"one under {NUMBER}, minimum {NUMBER}em",
        _numbers("under", "minimum"),
        ("part:card",),
    ),
    "tile-columns": Check(
        rf"{NUMBER} under {NUMBER}",
        _numbers("columns", "under"),
        ("part:category-tile",),
    ),
    "panes": Check(
        rf"{NUMBER} under {NUMBER} or under {NUMBER} tall, else {NUMBER}",
        _numbers("few", "wide", "tall", "most"),
        (),
    ),
    "side-pane": Check(
        rf"one under {NUMBER} or under {NUMBER} tall", _numbers("wide", "tall"), ()
    ),
    "popover-sheet": Check(rf"under {NUMBER}", _numbers("under"), ()),
    "bar-fit": Check(r"none", _none, ()),
    "breadcrumb": Check(r"label (\S.*)", lambda m: m[1], ()),
    "nav-strip": Check(r"none", _none, ()),
    "tabs-narrow": Check(r"none", _none, ()),
    "footer-narrow": Check(
        rf"toggles under {NUMBER}, {NUMBER} columns from {NUMBER}, {NUMBER} columns from {NUMBER}",
        _numbers("toggles", "mid_columns", "mid", "wide_columns", "wide"),
        (),
    ),
    "card-media": Check(rf"{NUMBER}em", _numbers("threshold"), ("part:card",)),
    "label-value": Check(rf"size {NUMBER}", _numbers("size"), ()),
    "row-wrap": Check(r"none", _none, ()),
    "phone-width": Check(rf"under {NUMBER}", _numbers("under"), ()),
    "logo-version": Check(r"none", _none, ("part:logo",)),
    "fluid-width": Check(r"none", _none, ()),
    "text-resize": Check(rf"size {NUMBER}", _numbers("size"), ()),
    "icon-grow": Check(rf"size {NUMBER}", _numbers("size"), ()),
    "short-viewport": Check(rf"under {NUMBER}", _numbers("under"), ()),
    "safe-area": Check(r"none", _none, ()),
    "rtl-layout": Check(r"none", _none, ()),
    "large-spaces": Check(
        rf"from {NUMBER}, {NUMBER}-{NUMBER}", _numbers("from", "least", "most"), ()
    ),
    "block-space": Check(
        rf"{NUMBER} from {NUMBER}, {NUMBER} from {NUMBER}, else {NUMBER}, dense {NUMBER}",
        _numbers("desk", "wide", "tablet", "mid", "phone", "dense"),
        (),
    ),
    "column-lines": Check(r"none", _none, ()),
    "sibling-gap": Check(
        rf"small {NUMBER}-{NUMBER}, larger {NUMBER}-{NUMBER}, links {NUMBER}-{NUMBER}",
        _numbers(
            "small_lo", "small_hi", "larger_lo", "larger_hi", "link_lo", "link_hi"
        ),
        (),
    ),
    "control-padding": Check(
        rf"badge {NUMBER}-{NUMBER} by {NUMBER}-{NUMBER}, icon button {NUMBER}-{NUMBER}, field {NUMBER}-{NUMBER}, cell {NUMBER}-{NUMBER} by {NUMBER}-{NUMBER}, inner {NUMBER}-{NUMBER}",
        _numbers(
            "badge_lo",
            "badge_hi",
            "badge_top_lo",
            "badge_top_hi",
            "icon_lo",
            "icon_hi",
            "field_lo",
            "field_hi",
            "cell_lo",
            "cell_hi",
            "cell_top_lo",
            "cell_top_hi",
            "inner_lo",
            "inner_hi",
        ),
        (),
    ),
    "box-padding": Check(
        rf"least {NUMBER}, dense {NUMBER}-{NUMBER}, compact {NUMBER}-{NUMBER}, card {NUMBER}-{NUMBER}, dialog {NUMBER}-{NUMBER}",
        _numbers(
            "least",
            "dense_lo",
            "dense_hi",
            "compact_lo",
            "compact_hi",
            "card_lo",
            "card_hi",
            "dialog_lo",
            "dialog_hi",
        ),
        (),
    ),
    "gutter-width": Check(
        rf"like {NUMBER}-{NUMBER} under {NUMBER}, else {NUMBER}-{NUMBER}, pictures from {NUMBER}, unlike {NUMBER}-{NUMBER}",
        _numbers(
            "phone_lo",
            "phone_hi",
            "under",
            "like_lo",
            "like_hi",
            "pictures",
            "unlike_lo",
            "unlike_hi",
        ),
        (),
    ),
    "text-tracks": Check(r"none", _none, ()),
    "side-margin": Check(
        rf"{NUMBER}-{NUMBER} under {NUMBER}, {NUMBER}-{NUMBER} under {NUMBER}, else from {NUMBER}",
        _numbers(
            "phone_lo", "phone_hi", "small", "tablet_lo", "tablet_hi", "wide", "desk"
        ),
        (),
    ),
    "column-span": Check(
        rf"text {NUMBER}/{NUMBER}, side {NUMBER}-{NUMBER} of {NUMBER}, from {NUMBER}",
        _numbers("text", "whole", "side_lo", "side_hi", "side_of", "from"),
        (),
    ),
    "translated-column": Check(r"none", _none, ()),
}
BRIEF = {
    "kind": ("app", "site"),
    "page": ("reading", "default", "canvas"),
    "density": ("dense", "open"),  # ruling:R957-2
}
# guess, #311
EDGE = 1
# Blink lays boxes out in 64ths of a px (LayoutUnit):
# https://chromium.googlesource.com/chromium/src/+/main/third_party/blink/renderer/platform/geometry/layout_unit.h
SNAP = 1 / 64
# guess, #311
FILL_PROBE = 16
# guess, #867
PHRASE = 3  # ruling:R867-2
# guess, #867
BAR_SHARE = 1 / 3  # ruling:R867-3


def parse_value(mode, value):
    m = re.fullmatch(CHECKS[mode].pattern, value)
    if m is None:
        raise ValueError(
            f"{mode} wants a value like {CHECKS[mode].pattern!r}, got {value!r}"
        )
    return CHECKS[mode].parse(m)


def missing(mode, parts, brief):
    for need in CHECKS[mode].needs:
        kind, _, name = need.partition(":")
        if kind == "part" and not parts.get(name):
            return f"no {name} part declared with a selector (--parts)"
        if kind == "brief" and name not in brief:
            return f"no --brief {name}= given"
    return None


READ_JS = (
    r"""
(args) => {
"""
    + "  const label = "
    + "%LABEL%"
    + r""";
  const { lines, parts, brief, phone, edge: EDGE, snap: SNAP, phrase: PHRASE, barShare: BAR_SHARE, shortLines, split: SPLIT } = args;
  const vw = document.documentElement.clientWidth, vh = innerHeight;
  const css = (el) => getComputedStyle(el);
  const box = (el) => el.getBoundingClientRect();
  const laidOut = (el) => {
    if (!el || !el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return false;
    const r = box(el);
    return r.width > 0 && r.height > 0;
  };
  const freshLayout = () => ({ clips: clipTests({ flatHides: false }), drawn: new Map(), pinned: new Map() });
  let layout = freshLayout();
  const drawn = (el) => {
    if (!layout.drawn.has(el)) layout.drawn.set(el, laidOut(el) && !layout.clips.clippedAway(el)); // ruling:R896-1
    return layout.drawn.get(el);
  };
  const readerOnly = (el) => laidOut(el) && layout.clips.readerOnly(el);
  const inView = (el) => { const r = box(el); return drawn(el) && r.right > EDGE && r.left < vw - EDGE; };
  const all = [...document.body.querySelectorAll('*')];
  const place = new Map(all.map((e, i) => [e, i]));
  const faults = [], seen = new Set(), notes = {}, unread = new Set(), textColumns = [];
  const fault = (kind, subject, detail) => faults.push({ kind, subject, detail });
  const on = (mode) => mode in lines;
  const px = (n) => `${Math.round(n)} px`;
  const pinned = (el) => {
    if (!el || el === document.documentElement) return null;
    if (!layout.pinned.has(el)) layout.pinned.set(el, /^(fixed|sticky)$/.test(css(el).position) ? el : pinned(el.parentElement));
    return layout.pinned.get(el);
  };
  const range = document.createRange();
  const textNodes = (el) => {
    const out = [];
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    for (let n = walker.nextNode(); n; n = walker.nextNode()) if (/\S/.test(n.data) && n.parentElement && drawn(n.parentElement) && !n.parentElement.closest('svg')) out.push(n);
    return out;
  };
  const rectsOf = (n) => { range.selectNodeContents(n); return [...range.getClientRects()].filter((r) => r.width > 0 && r.height > 0); };
  const textBoxes = (el, free) => textNodes(el).filter((n) => !free || !pinned(n.parentElement)).flatMap(rectsOf);
  const textLeft = (el) => { const b = textBoxes(el); return b.length ? Math.min(...b.map((r) => r.left)) : null; };
  const union = (rects) => rects.length ? { left: Math.min(...rects.map((r) => r.left)), right: Math.max(...rects.map((r) => r.right)),
    top: Math.min(...rects.map((r) => r.top)), bottom: Math.max(...rects.map((r) => r.bottom)) } : null;
  const alphaOf = (c) => { const m = /^rgba\(.*,\s*([\d.]+)\)$|\/\s*([\d.]+)\)$/.exec(c); return m ? parseFloat(m[1] ?? m[2]) : 1; };
  const opaque = (c) => alphaOf(c) === 1;
  const probe = document.documentElement.appendChild(document.createElement('div'));
  probe.style.cssText = 'background-color: Canvas; position: absolute';
  const canvas = css(probe).backgroundColor;
  probe.remove();
  const vOverlap = (a, b) => Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > EDGE;
  const beside = (a, b) => vOverlap(a, b) && (a.right <= b.left + EDGE || b.right <= a.left + EDGE);
  const rowsOf = (els) => {
    const rows = [];
    for (const el of els.slice().sort((a, b) => box(a).top - box(b).top)) {
      const row = rows.find((r) => Math.abs(box(r[0]).top - box(el).top) <= EDGE);
      if (row) row.push(el); else rows.push([el]);
    }
    return rows;
  };
  const named = (el) => (el.getAttribute('aria-label') || el.textContent || '').trim().replace(/\s+/g, ' ');
  const IMAGE = 'img, picture, video, canvas, svg';
  const BUTTON = 'button, input[type="button"], input[type="submit"], input[type="reset"], [role="button"]';
  const TOGGLE = 'summary, button[aria-expanded], [role="button"][aria-expanded]';
  const banner = document.querySelector('[role="banner"]') ||
    [...document.querySelectorAll('header')].find((h) => !h.parentElement.closest('article, aside, main, nav, section'));
  const footer = document.querySelector('[role="contentinfo"]') ||
    [...document.querySelectorAll('footer')].reverse().find((f) => !f.parentElement.closest('article, aside, main, nav, section')) || null;
  const mainEl = document.querySelector('main, [role="main"]');
  const main = mainEl || document.body;
  const asides = [...document.querySelectorAll('aside, [role="complementary"]')]
    .filter((a) => !a.parentElement.closest('article, aside, [role="complementary"]') && (!mainEl || !mainEl.contains(a) || a.parentElement === mainEl));
  const mainBox = () => {
    if (!mainEl || !drawn(mainEl)) return null;
    const own = [...mainEl.children].filter((c) => drawn(c) && !asides.includes(c));
    return asides.some((a) => a.parentElement === mainEl) ? union(own.map(box)) : box(mainEl);
  };
  const byParentOf = (els) => { const m = new Map(); for (const e of els) { if (!m.has(e.parentElement)) m.set(e.parentElement, []); m.get(e.parentElement).push(e); } return m; };
  const contentWidth = (el) => { const s = css(el); return el.clientWidth - parseFloat(s.paddingLeft) - parseFloat(s.paddingRight); };
  const crumbs = (el) => /breadcrumb/i.test(`${el.getAttribute('aria-label') || ''} ${el.className || ''}`);
  const ownLabel = (el) => {
    const by = (el.getAttribute('aria-labelledby') || '').split(/\s+/).map((id) => id && document.getElementById(id)).filter(Boolean);
    return by.map(named).join(' ').trim() || (el.getAttribute('aria-label') || '').trim();
  };
  const namesMain = (name) => /^(main|primary|site)$|\b(main|primary|site)[\s-]+(navigation|nav|menu)\b/i.test(name); // ruling:R890-1
  const inFooterOrMain = (el) => {
    const near = el.parentElement.closest('header, footer, main, [role="banner"], [role="contentinfo"], [role="main"]'); // ruling:R890-1
    return !!near && near.matches('footer, main, [role="contentinfo"], [role="main"]'); // ruling:R890-1
  };
  const navs = [...document.querySelectorAll('nav, [role="navigation"]')].filter((n) => !crumbs(n) && !readerOnly(n));
  let pageGrown = false;
  const staysAsItGrows = (el, scroller) => {
    pageGrown = true;
    const was = box(el).bottom, grown = document.createElement('div');
    grown.style.cssText = 'flex:none;height:100vh';
    scroller.prepend(grown);
    const stays = scroller.scrollHeight >= vh && Math.abs(box(el).bottom - was) <= EDGE;
    grown.remove();
    return stays;
  };
  const meetsAScroller = (el, bar) => all.some((o) => /auto|scroll/.test(css(o).overflowY) && inView(o) && !pinned(o) && !el.contains(o)
    && box(o).bottom >= bar.top - EDGE && staysAsItGrows(el, o));
  const isBottomBar = (el) => {
    const bar = barOf(el);
    return !!bar && (!!pinned(el) || meetsAScroller(el, bar)); // ruling:R890-3
  };
  const isFooterOrContentsList = (el) => {
    const name = ownLabel(el);
    return !!name && !namesMain(name) && inFooterOrMain(el) && !isBottomBar(el); // ruling:R890-1
  };
  const inBanner = (el) => !!banner && banner.contains(el);
  const candidates = parts.nav ? [document.querySelector(parts.nav)].filter(Boolean)
    : [...navs.filter(inBanner), ...navs.filter((n) => !inBanner(n))];
  const isLeftOut = (el) => !parts.nav && isFooterOrContentsList(el); // ruling:R890-1
  const topLinks = (nav) => {
    const list = nav.querySelector('ul, ol');
    const links = list ? [...list.children].map((li) => li.querySelector(':scope > a[href], :scope > * > a[href]')).filter(Boolean)
      : [...nav.querySelectorAll('a[href]')];
    return links;
  };
  const menuLinks = (nav) => topLinks(nav).filter((l) => !readerOnly(l));
  const isBar = (r) => Math.abs(r.bottom - vh) <= EDGE && r.width >= vw - EDGE && r.height <= vh * BAR_SHARE;
  const isRail = (r) => (r.left <= EDGE || r.right >= vw - EDGE) && r.height > r.width;
  const railBesideContent = (e) => {
    const r = box(e);
    return isRail(r) && all.some((o) => {
      const c = box(o);
      return drawn(o) && !e.contains(o) && Math.min(c.right, vw) - Math.max(c.left, 0) > r.width && (beside(c, r) || (o === mainEl && !o.contains(e) && vOverlap(c, r)));
    });
  };
  const holders = (nav) => {
    const out = [];
    for (let e = nav.parentElement; e && !(mainEl && e.contains(mainEl)); e = e.parentElement) out.push(e);
    return out;
  };
  const barOf = (nav) => {
    const n = box(nav);
    return [n, ...holders(nav).map(box)].findLast((r) => isBar(r) && r.top <= n.top + EDGE && r.bottom >= n.bottom - EDGE);
  };
  const stacked = (links) => {
    const by = links.map(box).sort((a, b) => a.top - b.top);
    return by.every((r, i) => !i || (r.top + r.bottom) / 2 > by[i - 1].bottom);
  };
  const hidesText = (el) => {
    const s = css(el), r = box(el);
    return (s.overflow !== 'visible' && (r.width <= EDGE || r.height <= EDGE)) || clipRectGone(s, r) || insetGone(el, s);
  };
  const heldInRail = (nav) => {
    const n = box(nav);
    return stacked(topLinks(nav).filter(drawn)) && !holders(nav).some(hidesText) && holders(nav).some((e) => {
      const r = box(e);
      return r.left <= n.left + EDGE && (r.right >= n.right - EDGE || css(e).overflowX !== 'visible') && railBesideContent(e);
    });
  };
  const words = new Intl.Segmenter(undefined, { granularity: 'word' });
  const inSentence = (link, nav) => {
    const item = link.closest('li');
    if (!item || !nav.contains(item)) return false;
    const read = (el) => el === item || (!el.matches(`a[href], ${BUTTON}`) && !hidesText(el) && read(el.parentElement));
    const at = box(item), meets = (r) => vOverlap(r, at) && r.right > at.left && r.left < at.right;
    const beyond = textNodes(item).filter((n) => read(n.parentElement) && rectsOf(n).some(meets));
    return beyond.flatMap((n) => [...words.segment(n.data)]).filter((w) => w.isWordLike && /\p{L}/u.test(w.segment)).length >= PHRASE;
  };
  const toggleFor = (el) => {
    const ids = [el, ...el.querySelectorAll('[id]')].map((e) => e.id).filter(Boolean);
    return [...document.querySelectorAll('[aria-controls]')].find((t) => t.getAttribute('aria-controls').split(/\s+/).some((id) => ids.includes(id)))
      || (banner && el !== banner && banner.contains(el) ? banner.querySelector('button[aria-expanded]') : null);
  };
  const capped = (within) => {
    const out = [];
    const walk = (el) => {
      for (const c of el.children) {
        const cs = css(c), cap = parseFloat(cs.maxWidth);
        const text = c.matches('p, h1, h2, h3, h4, h5, h6, li, blockquote, figcaption, a, button, img, svg');
        if (cs.maxWidth.endsWith('px') && !text) { if (drawn(c) && box(c).width >= cap - EDGE && c.querySelector('*')) out.push(c); }
        else walk(c);
      }
    };
    walk(within);
    return out;
  };

  if (on('fold') && document.documentElement.scrollHeight > vh + EDGE) {
    seen.add('fold');
    const content = [];
    for (const el of all) {
      if (pinned(el) || !drawn(el)) continue;
      if (el.matches(IMAGE) && !el.parentElement.closest('svg')) content.push(box(el));
      else if (/url\(/.test(css(el).backgroundImage)) content.push(box(el));
    }
    content.push(...textBoxes(document.body, true));
    const crosses = content.some((r) => r.top < vh - EDGE && r.bottom > vh + EDGE);
    const paints = (el) => { const s = css(el); return s.backgroundColor !== 'rgba(0, 0, 0, 0)' || s.backgroundImage !== 'none'; };
    const band = all.find((el) => !pinned(el) && drawn(el) && paints(el) && box(el).width >= vw - EDGE && Math.abs(box(el).bottom - vh) <= EDGE);
    if (!crosses && band) fault('fold', label(band), `ends at the first screen's foot, ${vh} px down, and no text or image runs past it`);
  }

  if (on('safe-centre')) {
    for (const el of all) {
      const cs = css(el);
      if (!/flex|grid/.test(cs.display) || !drawn(el)) continue;
      const ways = [cs.justifyContent, cs.alignItems, cs.alignContent, cs.justifyItems].filter((v) => /(^|\s)center/.test(v));
      if (!ways.length) continue;
      seen.add('safe-centre');
      if (cs.overflowX === 'visible' && cs.overflowY === 'visible') continue;
      const r = box(el), left = r.left + el.clientLeft, top = r.top + el.clientTop;
      for (const c of el.children) {
        if (!drawn(c)) continue;
        const by = Math.max(left - box(c).left, top - box(c).top);
        if (by > EDGE) { fault('safe-centre', label(el), `centres ${label(c)} without safe, so its first ${px(by)} sit before the box's start, out of scroll reach`); break; }
      }
    }
  }

  if (on('seams')) {
    const under = (el) => { for (let e = el; e; e = e.parentElement) { const c = css(e).backgroundColor; if (opaque(c)) return c; } return canvas; };
    for (const p of all) {
      const kids = [...p.children].filter(drawn);
      for (let i = 0; i + 1 < kids.length; i++) {
        const a = kids[i], b = kids[i + 1], fill = css(a).backgroundColor;
        if (!opaque(fill) || css(b).backgroundColor !== fill || [a, b].some((e) => e.matches(`${BUTTON}, a[href], input, select, textarea`))) continue;
        const ra = box(a), rb = box(b);
        const side = Math.abs(ra.right - rb.left) <= SNAP && vOverlap(ra, rb);
        const stack = Math.abs(ra.bottom - rb.top) <= SNAP && Math.min(ra.right, rb.right) - Math.max(ra.left, rb.left) > EDGE;
        if (!side && !stack) continue;
        const edges = side ? [css(a).borderRightWidth, css(b).borderLeftWidth] : [css(a).borderBottomWidth, css(b).borderTopWidth];
        if (edges.some((w) => parseFloat(w) > 0)) continue;
        seen.add('seams');
        if (under(p) === fill) continue;
        const at = side ? ra.right + scrollX : ra.bottom + scrollY;
        const off = lines.seams.filter((s) => Math.abs(at * s - Math.round(at * s)) > SNAP);
        if (off.length) fault('seams', `${label(a)} and ${label(b)}`, `meet at ${+at.toFixed(2)} px, off a whole device pixel at ${off.map((s) => `${s * 100}%`).join(', ')} display scale, with their shared fill not on their container`);
      }
    }
  }

  if (on('capped-centre')) {
    for (const c of capped(document.body)) {
      const p = c.parentElement, pr = box(p), ps = css(p);
      const left = pr.left + p.clientLeft + parseFloat(ps.paddingLeft), right = pr.left + p.clientLeft + p.clientWidth - parseFloat(ps.paddingRight);
      const r = box(c);
      if (right - left <= r.width + EDGE) continue;
      seen.add('capped-centre');
      const gl = r.left - left, gr = right - r.right;
      if (Math.abs(gl - gr) > EDGE) fault('capped-centre', label(c), `sits ${px(gl)} from its space's left and ${px(gr)} from its right, not centred`);
    }
  }

  const LISTED = 'li, dt, dd, details, [role="listitem"]';
  const BOXED = `${IMAGE}, ${BUTTON}, input, select, textarea, table`;
  const hasText = (el) => [...el.childNodes].some((n) => n.nodeType === 3 && /\S/.test(n.data));
  const isParagraph = (el) => el.matches('p') || (el.matches('div, section') &&
    (hasText(el) || (el.childElementCount === 1 && isParagraph(el.firstElementChild))));
  const letters = (nodes) => nodes.reduce((sum, n) => sum + n.data.trim().length, 0);
  const mostOf = (part, whole) => 2 * letters(part) > letters(whole);
  const contentText = (el) => textNodes(el).filter((n) => !n.parentElement.closest('nav, [role="navigation"]') && !(banner && banner.contains(n)) && !(footer && footer.contains(n)));
  const lineCount = (rects) => new Set(rects.map((r) => Math.round(r.bottom))).size;
  const isProse = (el) => {
    const isLong = (p) => lineCount(textBoxes(p)) > shortLines;
    const hasTwin = (p) => [...p.parentElement.children].some((o) => o !== p && o.tagName === p.tagName && o.className === p.className && isParagraph(o) && drawn(o));
    const running = [...el.querySelectorAll('p, div, section')].filter((p) => isParagraph(p) && !p.closest(LISTED) && (isLong(p) || hasTwin(p)));
    return mostOf(textNodes(el).filter((n) => running.some((p) => p.contains(n))), textNodes(el));
  };
  const isCard = (el, win) => {
    const s = css(el);
    return box(el).width < win - EDGE && (alphaOf(s.backgroundColor) > 0 || parseFloat(s.borderLeftWidth) > 0 || s.boxShadow !== 'none');
  };
  const alike = (a, b) => a.tagName === b.tagName && (a.matches(LISTED) || (!!a.className && a.className === b.className) ||
    (!!a.firstElementChild && a.firstElementChild.tagName === b.firstElementChild?.tagName));
  const likeItems = (within) => {
    const out = [];
    const walk = (el) => {
      const kids = [...el.children].filter((c) => (drawn(c) || css(c).display === 'contents') && c !== banner && c !== footer &&
        !c.matches(`p, h1, h2, h3, h4, h5, h6, nav, [role="navigation"], form, ${BOXED}`));
      for (const c of kids) {
        const block = !/^(inline|contents)$/.test(css(c).display) && !(isParagraph(c) && !c.matches(LISTED));
        const item = block && kids.some((o) => o !== c && alike(o, c)) && (c.matches(LISTED) || isCard(c, vw) || !isProse(c));
        if (item) out.push(c); else walk(c);
      }
    };
    walk(within);
    return out;
  };
  const withPadding = (el, r, win) => {
    let { left, right } = r;
    for (let e = el; e && e !== document.body && box(e).width < win - EDGE; e = e.parentElement) {
      const s = css(e), b = box(e);
      if (s.display === 'inline') continue;
      if (Math.abs(left - b.left - parseFloat(s.borderLeftWidth) - parseFloat(s.paddingLeft)) <= EDGE) left = b.left;
      if (Math.abs(b.right - parseFloat(s.borderRightWidth) - parseFloat(s.paddingRight) - right) <= EDGE) right = b.right;
    }
    return { ...r, left, right };
  };
  const insetByPadding = (el) => {
    const s = css(el), b = box(el);
    return { top: b.top, bottom: b.bottom, left: b.left + parseFloat(s.borderLeftWidth) + parseFloat(s.paddingLeft), right: b.right - parseFloat(s.borderRightWidth) - parseFloat(s.paddingRight) };
  };
  const filledExtent = (el) => {
    if (el.matches(BOXED)) return box(el);
    const lines = [...el.childNodes].filter((n) => n.nodeType === 3 && /\S/.test(n.data)).flatMap(rectsOf);
    const wraps = css(el).display !== 'inline' && lines.some((r) => r.top >= lines[0].bottom - EDGE);
    return wraps ? insetByPadding(el) : union(lines);
  };
  const isOverlay = (el) => {
    const p = pinned(el);
    return !!p && (css(p).position === 'fixed' ? !isRail(box(p)) : isBar(box(p)));
  };
  const filledWidth = (items, win) => {
    const rows = items.map(box);
    const boxes = items.filter((t, i) => isCard(t, win) || items.some((o, j) => o.parentElement === t.parentElement && o.tagName === t.tagName && beside(rows[i], rows[j])));
    const leaves = all.filter((e) => (e.matches(BOXED) || hasText(e)) && drawn(e) && !e.parentElement.closest('svg') && !isOverlay(e))
      .map((e) => [e, filledExtent(e)]).filter(([, r]) => r && rows.some((t) => vOverlap(t, r)));
    const m = mainBox();
    const panes = m ? [...asides, ...navs].filter((p) => drawn(p) && !isOverlay(p) && beside(box(p), m)) : [];
    const u = union([...leaves.map(([e, r]) => withPadding(e, r, win)), ...boxes.map((t) => withPadding(t.parentElement, box(t), win)), ...panes.map((p) => withPadding(p.parentElement, box(p), win))]);
    return u ? Math.min(u.right, win) - Math.max(u.left, 0) : 0;
  };
  const scrollBox = (el) => {
    for (let e = el.parentElement; e && e !== document.body; e = e.parentElement) if (/auto|scroll/.test(css(e).overflowY) && e.scrollHeight > e.clientHeight + EDGE) return e;
    return null;
  };
  const runsPastScreen = (items) => document.documentElement.scrollHeight > vh + EDGE ||
    mostOf(items.filter(scrollBox).flatMap(contentText), contentText(main));
  const inWindow = (win, read) => {
    const root = document.documentElement, was = root.getAttribute('style');
    const kept = layout;
    root.style.setProperty('width', `${win}px`, 'important');
    layout = freshLayout();
    try { return read(); } finally { layout = kept; if (was === null) root.removeAttribute('style'); else root.setAttribute('style', was); }
  };

  if (on('content-width') && brief.page !== 'canvas') {
    const v = lines['content-width'];
    const items = vw > Math.min(v.reading, v.floor) + EDGE ? likeItems(main) : [];
    const listed = mostOf(items.flatMap(contentText), contentText(main)), reading = brief.page === 'reading' && !listed;
    const cap = reading ? v.reading : v.default;
    if (vw > cap + EDGE) {
      const inked = [...main.querySelectorAll('*')].filter((e) => drawn(e) && !e.parentElement.closest('svg') &&
        (e.matches(IMAGE) || hasText(e)))
        .map((e) => [e, e.matches(IMAGE) ? box(e) : union(textBoxes(e))]).filter(([, r]) => r && r.right - r.left < vw - EDGE);
      const u = union(inked.map(([, r]) => r));
      if (u) {
        seen.add('content-width');
        const wide = u.right - u.left;
        const text = reading ? union(inked.filter(([e]) => e.matches('p, li, blockquote')).map(([, r]) => r)) : null;
        const column = text && text.right - text.left <= wide * v.share / v.whole + EDGE;
        const widest = inked.reduce((a, b) => (b[1].right - b[1].left > a[1].right - a[1].left ? b : a))[0];
        if (wide > cap + EDGE && !column) fault('content-width', label(widest), `spreads the main content ${px(wide)} wide, past the ${cap} px a ${reading ? 'reading' : 'default'} page is capped at${reading ? ', its main text in no two-thirds column of it' : ''}`);
      }
    }
    let narrow = false;
    if (brief.page !== 'reading' && vw > v.floor + EDGE) {
      const holds = capped(document.body).filter((c) => drawn(c) && (c.contains(main) || main.contains(c)));
      const widest = holds.sort((a, b) => parseFloat(css(b).maxWidth) - parseFloat(css(a).maxWidth))[0];
      if (widest) {
        seen.add('content-width');
        const at = parseFloat(css(widest).maxWidth);
        narrow = at < v.floor - EDGE;
        if (narrow) fault('content-width', label(widest), `caps the main content at ${px(at)}, under the ${v.floor} px a default page takes`);
      }
    }
    if (listed && !narrow && vw > v.floor + EDGE && runsPastScreen(items)) {
      seen.add('content-width');
      const fills = filledWidth(items, vw);
      const short = (wide) => wide < v.floor - EDGE;
      if (short(fills) && (vw >= v.default || short(inWindow(v.default, () => filledWidth(items, v.default))))) {
        fault('content-width', label(items[0].parentElement), `fills ${px(fills)} with its list or repeated blocks, under the ${v.floor} px a default page takes, and scrolls past one screen`);
      }
    }
  }

  if (on('empty-width') && parts['empty-state']) {
    const v = lines['empty-width'];
    for (const el of [...document.querySelectorAll(parts['empty-state'])].filter(drawn)) {
      const t = union(textBoxes(el));
      if (!t) continue;
      seen.add('empty-width');
      const cap = box(el).width < v.under ? v.narrow : v.cap;
      if (t.right - t.left > cap + EDGE) fault('empty-width', label(el), `sets its text ${px(t.right - t.left)} wide, past the ${cap} px an empty state's text takes${cap === v.narrow ? ` in a container under ${v.under} px` : ''}`);
    }
  }

  if (on('footer-bands')) {
    const bands = footer ? [...footer.children].filter((b) => drawn(b) && box(b).width >= box(footer).width - EDGE) : [];
    if (bands.length >= 2) {
      seen.add('footer-bands');
      const containerIn = (b) => {
        const k = [...b.children].filter(drawn);
        if (k.length !== 1 || /^inline/.test(css(k[0]).display)) return null;
        const headed = [...b.children].some(readerOnly);
        return !headed || css(k[0]).maxWidth !== 'none' ? k[0] : null;
      };
      const inner = (b) => {
        let c = b;
        for (let k = containerIn(c); k; k = containerIn(k)) c = k;
        return insetByPadding(c);
      };
      const first = inner(bands[0]);
      for (const b of bands.slice(1)) {
        const r = inner(b);
        if (Math.abs(r.left - first.left) > EDGE || Math.abs(r.right - first.right) > EDGE)
          fault('footer-bands', label(b), `holds its content ${px(r.left)}–${px(r.right)} across, not the ${px(first.left)}–${px(first.right)} of ${label(bands[0])}`);
      }
    }
  }

  if (on('text-edge')) {
    window.__textBoxes = [];
    const pathOf = (e) => (e ? [[e, [...(e.parentElement?.children || [])].indexOf(e)], ...pathOf(e.parentElement)] : []);
    const startsOf = (t) => {
      const [first] = textNodes(t).map((n) => ({ holder: n.parentElement, left: Math.min(...rectsOf(n).map((r) => r.left)) })).sort((a, b) => a.left - b.left);
      const text = Math.round(first.left), boxes = [];
      for (let e = first.holder; e !== main; e = e.parentElement) {
        const left = Math.round(box(e).left);
        if (box(e).left > EDGE && left !== text) boxes.push([window.__textBoxes.push(pathOf(e)) - 1, left]); // ruling:R905-2
      }
      return { text, boxes };
    };
    const edges = [];
    for (const s of main.children) {
      if (!drawn(s) || s.matches('header, footer, nav, aside, [role="banner"], [role="contentinfo"]') || (parts.hero && s.matches(parts.hero))) continue;
      const t = s.querySelector('h1, h2, h3, h4, h5, h6, p, li');
      if (!t || !drawn(t) || css(t).textAlign === 'center') continue;
      if (textLeft(t) === null) continue;
      const sr = box(s), tr = box(t);
      if (Math.abs((tr.left - sr.left) - (sr.right - tr.right)) <= EDGE && tr.width < sr.width - EDGE && css(t).textAlign !== 'start' && css(t).textAlign !== 'left') continue;
      edges.push([s, startsOf(t)]);
    }
    const kids = [...main.children].filter(drawn);
    const boxes = new Map(kids.map((k) => [k, box(k)]));
    const PAGE = 'page';
    const columnOf = (s) => {
      const row = kids.filter((k) => vOverlap(boxes.get(k), boxes.get(s))).sort((a, b) => boxes.get(a).left - boxes.get(b).left);
      const at = row.indexOf(s);
      return { left: boxes.get(s).left, key: at === 0 ? PAGE : `${row.length}:${at}` };
    };
    const placed = edges.map(([s, e]) => [s, e, columnOf(s)]);
    const columns = new Map();
    for (const [s, e, { left, key }] of placed) {
      const beside = key === PAGE && placed.find(([, , o]) => o.key !== PAGE && Math.abs(o.left - left) <= EDGE);
      const column = beside ? beside[2].key : key;
      columns.set(column, [...(columns.get(column) || []), [s, e]]);
    }
    for (const [key, column] of columns) {
      if (column.length < 2) continue;
      seen.add('text-edge');
      textColumns.push({ whose: key === PAGE ? "the page's other sections" : 'the other sections in its column',
        sections: column.map(([s, e]) => ({ subject: label(s), ...e })) });
    }
  }

  if (on('grid-lines')) {
    const SMALL = `${BUTTON}, a, span, label, input, select, textarea, svg, small`;
    for (const g of [main, ...main.querySelectorAll('*')]) {
      const cs = css(g);
      if (!/grid/.test(cs.display) || !drawn(g)) continue;
      let nested = false;
      for (let e = g.parentElement; e && main.contains(e); e = e.parentElement) if (/grid/.test(css(e).display)) nested = true;
      const tracks = cs.gridTemplateColumns.split(/\s+/).map(parseFloat);
      if (nested || tracks.length < 2 || tracks.some(Number.isNaN)) continue;
      const r = box(g), gap = parseFloat(cs.columnGap) || 0, rtl = cs.direction === 'rtl';
      let x = rtl ? r.right - parseFloat(cs.borderRightWidth) - parseFloat(cs.paddingRight) : r.left + g.clientLeft + parseFloat(cs.paddingLeft);
      const edges = [];
      for (const t of tracks) { const end = rtl ? x - t : x + t; edges.push(x, end); x = rtl ? end - gap : end + gap; }
      const onLine = (at) => edges.some((e) => Math.abs(e - at) <= EDGE);
      for (const c of g.children) {
        if (!drawn(c) || c.matches(SMALL) || /absolute|fixed/.test(css(c).position)) continue;
        seen.add('grid-lines');
        const cr = box(c);
        if (!onLine(cr.left) || !onLine(cr.right)) fault('grid-lines', label(c), `runs ${px(cr.left)}–${px(cr.right)} across, off the column lines of ${label(g)}'s grid`);
      }
    }
  }

  if (on('pane-top')) {
    const SECTION = 'section, article, aside, [role="complementary"], [role="region"]';
    const NOT_CONTENT = 'nav, [role="navigation"], button, [role="button"]';
    const pane = (el) => {
      if (!drawn(el) || el.matches('header, footer') || /absolute|fixed/.test(css(el).position) || (parts.hero && el.matches(parts.hero))) return false;
      const text = textNodes(el);
      return text.length > 0 && !el.matches(NOT_CONTENT) && !text.every((n) => n.parentElement.closest(NOT_CONTENT));
    };
    const centred = (el) => {
      const own = css(el).alignSelf;
      return /center|end/.test(/^(auto|normal)$/.test(own) ? css(el.parentElement).alignItems : own);
    };
    const titles = [...document.querySelectorAll('h1')].filter(drawn);
    for (const h of titles) {
      const header = h.closest('header');
      for (let col = h; col !== document.body; col = col.parentElement) {
        const title = header && col.contains(header) ? header : h;
        if (title === h && header && header.contains(col)) continue;
        const end = box(title).bottom;
        if (!textBoxes(col).some((r) => r.top >= end - EDGE)) continue;
        for (const n of col.parentElement.children) {
          if (n === col || !pane(n) || !beside(box(n), box(col)) || centred(n) || centred(col)) continue;
          seen.add('pane-top');
          if (box(n).top < end - EDGE && box(n).bottom > end + EDGE) fault('pane-top', label(n), `starts level with the title in ${label(col)}, ${px(end - box(n).top)} above the content under it`);
        }
      }
    }
    for (const g of all) {
      if (!/grid|flex/.test(css(g).display)) continue;
      const kids = [...g.children].filter(drawn);
      const sections = kids.filter((k) => k.matches(SECTION) && pane(k) && !(parts.card && k.matches(parts.card)));
      for (const a of sections) {
        for (const b of sections) {
          if (!beside(box(a), box(b))) continue;
          seen.add('pane-top');
          const by = box(b).top - box(a).top;
          if (by <= EDGE || centred(a) || centred(b) || titles.some((h) => a.contains(h))) continue;
          const laterRow = kids.some((c) => c !== b && box(c).bottom <= box(b).top + EDGE && box(c).left < box(b).right - EDGE && box(c).right > box(b).left + EDGE && vOverlap(box(c), box(a)));
          if (!laterRow) fault('pane-top', label(b), `starts ${px(by)} below ${label(a)} beside it`);
        }
      }
    }
  }

  if (on('optical')) {
    const paints = (el) => { const s = css(el); return s.backgroundColor !== 'rgba(0, 0, 0, 0)' || s.backgroundImage !== 'none' || s.boxShadow !== 'none' ||
      ['Top', 'Right', 'Bottom', 'Left'].some((k) => parseFloat(s[`border${k}Width`]) > 0); };
    for (const p of all) {
      const kids = [...p.children].filter((c) => drawn(c) && textLeft(c) !== null);
      for (let i = 0; i + 1 < kids.length; i++) {
        for (const [a, b] of [[kids[i], kids[i + 1]], [kids[i + 1], kids[i]]]) {
          if (!a.matches('div, section, article, aside, header, footer') || paints(a) || parseFloat(css(a).paddingLeft) <= EDGE) continue;
          if (Math.abs(box(a).left - box(b).left) > EDGE) continue;
          if (![a, b].every((e) => /^(start|left|justify)$/.test(css(e).textAlign) && css(e).direction === 'ltr')) continue;
          seen.add('optical');
          const by = textLeft(a) - textLeft(b);
          if (Math.abs(by) > EDGE) fault('optical', label(a), `lines its box up with ${label(b)}'s, so its text sits ${px(Math.abs(by))} off ${label(b)}'s, its padding showing nothing`);
        }
      }
    }
  }

  const atNaturalWidth = (t, read) => {
    const was = [t.style.width, t.style.maxWidth];
    t.style.setProperty('width', 'max-content', 'important');
    t.style.setProperty('max-width', 'none', 'important');
    const got = read(box(t).width);
    t.style.width = was[0]; t.style.maxWidth = was[1];
    return got;
  };
  const needs = (t) => atNaturalWidth(t, (w) => w);
  const scroller = (el) => { for (let e = el.parentElement; e && e !== document.body; e = e.parentElement) if (/auto|scroll/.test(css(e).overflowX)) return e; return null; };

  const linesIn = (el) => lineCount(textBoxes(el));
  const LANDMARK = 'nav, aside, [role="navigation"], [role="complementary"]';
  const landmarkOnly = (el) => el.matches(LANDMARK) || (Boolean(el.querySelector(LANDMARK)) && !el.querySelector('table') && // ruling:R884-4
    !textNodes(el).some((n) => !n.parentElement.closest(LANDMARK) && /[.!?]\s*$/.test(n.data)));
  const takerOf = (t, need) => {
    for (let e = t; e !== document.body; e = e.parentElement) {
      const p = e.parentElement;
      const at = [...p.children].filter((c) => c !== e && drawn(c) && !/^(absolute|fixed)$/.test(css(c).position) && beside(box(c), box(e)));
      const takers = at.filter((c) => !landmarkOnly(c));
      if (!takers.length) continue;
      const room = contentWidth(p) - at.filter(landmarkOnly).reduce((w, c) => w + box(c).width, 0) - (box(e).width - box(t).width);
      if (need <= room + EDGE) return { by: takers[0], room };
    }
    return null;
  };
  const oneLine = (t, read) => {
    const sheet = document.head.appendChild(document.createElement('style'));
    sheet.textContent = '[data-one-line] :is(col, th, td) { width: auto !important; min-width: 0 !important; max-width: none !important; }' +
      '[data-one-line] :is(th, td), [data-one-line] :is(th, td) * { white-space: nowrap !important; }';
    t.setAttribute('data-one-line', '');
    const got = atNaturalWidth(t, read);
    t.removeAttribute('data-one-line');
    sheet.remove();
    return got;
  };
  const squeezeOf = (t) => {
    const spans = [...t.rows].filter((r) => [...r.cells].some((c) => c.colSpan > 1));
    const rows = [...t.tBodies].flatMap((b) => [...b.rows]).filter((r) => !spans.includes(r) && drawn(r) && css(r).display === 'table-row');
    const cells = rows.flatMap((r) => [...r.cells]).filter(drawn);
    const now = cells.map(linesIn);
    const heights = rows.map((r) => box(r).height);
    const was = spans.map((r) => r.style.display);
    for (const r of spans) r.style.setProperty('display', 'none', 'important');
    const { need, natural } = oneLine(t, (w) => ({ need: w, natural: cells.map(linesIn) }));
    spans.forEach((r, i) => { r.style.display = was[i]; });
    const wrapped = now.filter((n, i) => n > natural[i]).length;
    const taken = wrapped && takerOf(t, need);
    return taken && { ...taken, need, wrapped, low: Math.min(...heights), high: Math.max(...heights) };
  };

  if (on('table-width')) {
    for (const t of document.querySelectorAll('table')) {
      if (!drawn(t)) continue;
      seen.add('table-width');
      const r = box(t), p = t.parentElement, room = contentWidth(p);
      const need = needs(t);
      if (!scroller(t) && r.right > vw + EDGE) fault('table-width', label(t), `runs ${px(r.right - vw)} past the screen's edge, widening the page, with no scrolling box of its own`);
      else if (r.width < need - EDGE && room > r.width + EDGE) fault('table-width', label(t), `is held to ${px(r.width)}, under the ${px(need)} its columns need, with ${px(room)} free`);
      else if (!(scroller(t) && scroller(t).scrollWidth > scroller(t).clientWidth + EDGE)) { // ruling:R884-3
        const s = squeezeOf(t);
        if (s) fault('table-width', label(t), `wraps ${s.wrapped} cells, its rows ${Math.round(s.low)}–${px(s.high)} tall, beside ${label(s.by)}, though they need ${px(s.need)} on one line and the page has ${px(s.room)}`);
      }
    }
  }

  if (on('table-narrow') && phone) {
    for (const t of document.querySelectorAll('table')) {
      if (!drawn(t)) continue;
      const row = t.querySelector('tr');
      const stacked = row && css(row).display !== 'table-row';
      if (!stacked && needs(t) <= vw + EDGE) continue;
      seen.add('table-narrow');
      if (stacked) continue;
      const s = scroller(t);
      if (!s) fault('table-narrow', label(t), `is too wide for the screen and neither scrolls in a box of its own nor stacks its rows`);
      else if (!s.hasAttribute('tabindex') || s.tabIndex < 0) fault('table-narrow', label(t), `scrolls in ${label(s)}, which a keyboard cannot focus to scroll`);
    }
  }

  const buttonLike = (c) => c.matches(BUTTON) || (c.querySelectorAll(BUTTON).length === 1 && !c.querySelector('p, h1, h2, h3, h4, h5, h6'));
  const groups = () => all.filter((g) => { const k = [...g.children].filter(drawn); return k.length >= 2 && k.every(buttonLike); });
  if (on('button-stack') && phone) {
    for (const g of groups()) {
      seen.add('button-stack');
      const k = [...g.children].filter(drawn), rows = rowsOf(k), gr = box(g);
      const inner = gr.width - parseFloat(css(g).paddingLeft) - parseFloat(css(g).paddingRight);
      if (k.some((c) => box(c).right > Math.min(gr.right, vw) + EDGE)) fault('button-stack', label(g), `runs its buttons past its edge`);
      else if (rows.length > 1 && rows.some((r) => r.length > 1)) fault('button-stack', label(g), `wraps its ${k.length} buttons into a ragged ${rows.length}-row block`);
      else if (rows.length > 1 && rows.every((r) => r.length === 1) && k.some((c) => box(c).width < inner - EDGE)) fault('button-stack', label(g), `stacks its buttons, but not each the group's full width`);
    }
  }

  if (on('row-wrap')) {
    for (const r of all) {
      const cs = css(r);
      if (!/flex/.test(cs.display) || !/^row/.test(cs.flexDirection) || cs.flexWrap !== 'nowrap' || /auto|scroll/.test(cs.overflowX) || !drawn(r)) continue;
      const k = [...r.children].filter(drawn);
      if (k.length < 2 || new Set(k.map((c) => c.localName)).size > 1 || r.closest('nav, [role="navigation"], [role="toolbar"]') || k.every(buttonLike)) continue;
      if (k.some((c) => c.matches('div, section, article, aside, main, header, footer, form, ul, ol, table') || c.querySelector('p, h1, h2, h3, h4, h5, h6, ul, ol, div'))) continue;
      seen.add('row-wrap');
      const rr = box(r), end = rr.right - parseFloat(cs.paddingRight) - r.clientLeft;
      const natural = (c) => { const was = c.style.cssText; c.style.setProperty('flex', 'none', 'important'); c.style.setProperty('width', 'max-content', 'important');
        const w = box(c).width; c.style.cssText = was; return w; };
      const squeezed = k.find((c) => box(c).width < natural(c) - EDGE);
      if (box(k[k.length - 1]).right > end + EDGE) fault('row-wrap', label(r), `runs its items ${px(box(k[k.length - 1]).right - end)} past its edge on one line`);
      else if (squeezed) fault('row-wrap', label(r), `squeezes ${label(squeezed)} below its content's width on one line`);
    }
  }

  if (on('nav-strip') && phone) {
    for (const nav of document.querySelectorAll('nav, [role="navigation"]')) {
      if (crumbs(nav)) continue;
      const links = [...nav.querySelectorAll('a[href]')].filter((a) => drawn(a) && !inSentence(a, nav));
      if (links.length < 2) continue;
      seen.add('nav-strip');
      const rows = rowsOf(links), s = scroller(links[0]);
      if (rows.every((r) => r.length === 1)) continue;
      if (rows.length > 1) { fault('nav-strip', label(nav), `spills its ${links.length} links onto ${rows.length} rows`); continue; }
      if (!s || !nav.contains(s)) { if (links.some((l) => box(l).right > vw + EDGE)) fault('nav-strip', label(nav), `runs its links past the screen's edge with no sideways scroll`); continue; }
      if (s.scrollWidth <= s.clientWidth + EDGE) continue;
      const edge = box(s).left + s.clientLeft + s.clientWidth;
      if (!links.some((l) => box(l).left < edge - EDGE && box(l).right > edge + EDGE)) fault('nav-strip', label(nav), `scrolls sideways, but its edge cuts no link, so nothing shows more follows`);
    }
  }

  if (on('breadcrumb') && phone) {
    for (const nav of [...document.querySelectorAll('nav, [role="navigation"], ol, ul')].filter((e) => crumbs(e) && !e.parentElement.closest('nav, [role="navigation"], ol, ul'))) {
      seen.add('breadcrumb');
      const items = [...nav.querySelectorAll('li')].filter((i) => !readerOnly(i));
      const shown = items.filter(drawn);
      if (!drawn(nav) || !shown.length) { fault('breadcrumb', label(nav), `is not shown`); continue; }
      const rows = rowsOf(shown), nr = box(nav);
      if (rows.length > 1) fault('breadcrumb', label(nav), `wraps onto ${rows.length} lines`);
      else if (shown.some((i) => box(i).right > Math.min(nr.right, vw) + EDGE)) fault('breadcrumb', label(nav), `runs past its edge`);
      else if (shown.length < items.length) {
        const more = [...nav.querySelectorAll(BUTTON)].find((b) => drawn(b) && named(b) === lines.breadcrumb);
        const ends = drawn(items[0]) && drawn(items[items.length - 1]);
        if (!ends || !more) fault('breadcrumb', label(nav), `hides ${items.length - shown.length} of its ${items.length} items ${!ends ? 'other than the middle ones' : `with no "${lines.breadcrumb}" button to show them`}`);
      }
    }
  }

  if (on('footer-narrow')) {
    const v = lines['footer-narrow'];
    const allHeads = footer ? [...footer.querySelectorAll('h2, h3, h4, h5, h6, [role="heading"], summary')] : [];
    const heads = allHeads.filter((h) => !allHeads.some((o) => o !== h && o.contains(h)));
    const groupsOf = heads.map((h) => { let g = h.parentElement; while (g !== footer && g.querySelectorAll('a[href]').length < 2) g = g.parentElement; return [h, g]; })
      .filter(([, g]) => g !== footer && heads.filter((h) => g.contains(h)).length === 1);
    if (groupsOf.length >= 2) {
      seen.add('footer-narrow');
      if (vw < v.toggles) {
        for (const [h, g] of groupsOf) {
          const open = [...g.querySelectorAll('a[href]')].filter(drawn).length;
          if (open || !(h.matches(TOGGLE) || h.querySelector(TOGGLE) || h.closest(TOGGLE))) fault('footer-narrow', label(g), `shows its ${open} links${h.matches(TOGGLE) || h.querySelector(TOGGLE) ? '' : ' under a heading that is no toggle'}, not its heading alone`);
        }
      } else {
        const want = vw >= v.wide ? v.wide_columns : vw >= v.mid ? v.mid_columns : 1;
        const rows = rowsOf(groupsOf.map(([, g]) => g).filter(drawn));
        const across = rows.length ? rows[0].length : 0;
        if (across !== Math.min(want, groupsOf.length)) fault('footer-narrow', label(footer), `sets its link groups ${across} across, not ${Math.min(want, groupsOf.length)}`);
      }
    }
  }

  const judgeNav = (nav, fault, seen) => {
    if (on('nav-wide') && vw >= lines['nav-wide'].from) {
      const links = menuLinks(nav);
      if (links.length) {
        seen.add('nav-wide');
        const hid = links.filter((l) => !inView(l));
        if (hid.length) fault('nav-wide', label(nav), `hides ${hid.length} of its ${links.length} top-level links behind a menu`);
      }
    }

    if (on('visible-nav') && phone) {
      const links = menuLinks(nav);
      if (links.length) {
        seen.add('visible-nav');
        const hid = links.filter((l) => !inView(l));
        if (links.length <= lines['visible-nav'].most && hid.length) fault('visible-nav', label(nav), `hides ${hid.length} of its ${links.length} links behind a menu, though ${lines['visible-nav'].most} or fewer stay in view`);
      }
    }

    if (on('nav-place') && brief.kind) {
      const shown = drawn(nav) && topLinks(nav).some(inView) ? nav : toggleFor(nav);
      if (shown && drawn(shown)) {
        seen.add('nav-place');
        const r = box(shown), narrow = vw < lines['nav-place'].under;
        const inHeader = banner && banner.contains(shown) && box(banner).top + scrollY < vh;
        let want = null;
        if (brief.kind === 'site' && !inHeader) want = 'in the top header';
        if (brief.kind === 'app' && narrow && !isBar(r) && !(shown === nav && barOf(nav))) want = 'in a bar along the bottom';
        if (brief.kind === 'app' && !narrow && !isRail(r) && !(shown === nav && heldInRail(nav))) want = 'in a rail beside the content';
        if (want) fault('nav-place', label(shown), `sits at ${px(r.left)}, ${px(r.top)}, not ${want} ${brief.kind === 'app' ? 'an app' : 'a site'}'s nav takes ${narrow ? 'under' : 'from'} ${lines['nav-place'].under} px`);
      }
    }
  };
  const nav = candidates.find((n) => !isLeftOut(n));
  const judged = candidates.map((n) => {
    const found = [], met = new Set();
    judgeNav(n, (kind, subject, detail) => found.push({ kind, subject, detail }), met);
    return { name: ownLabel(n), leftOut: isLeftOut(n), shown: drawn(n), faults: found, seen: [...met] };
  });

  const oneUnder = (v) => vw < v.wide || vh < v.tall;
  if (on('panes') && mainEl) {
    const m = mainBox();
    if (m) {
      seen.add('panes');
      const side = asides.filter((a) => drawn(a) && beside(box(a), m));
      const most = oneUnder(lines.panes) ? lines.panes.few : lines.panes.most;
      if (side.length + 1 > most) fault('panes', label(mainEl), `sets ${side.length + 1} panes side by side, where a ${vw} by ${vh} px window allows ${most}`);
      const head = banner && drawn(banner) && !/absolute|fixed/.test(css(banner).position) ? box(banner) : null;
      const appNav = head && brief.kind === 'app' && nav && banner.contains(nav) && (isBar(head) || railBesideContent(banner)); // ruling:R867-1
      if (head && !appNav && head.bottom > m.top + EDGE) fault('panes', label(banner), `does not span the top above the panes`);
      if (footer && drawn(footer) && box(footer).top < m.bottom - EDGE) fault('panes', label(footer), `does not span the bottom below the panes`);
    }
  }

  if (on('side-pane') && mainEl && oneUnder(lines['side-pane'])) {
    const m = mainBox();
    for (const a of asides.filter((a) => !readerOnly(a))) {
      if (!m) break;
      seen.add('side-pane');
      if (!drawn(a)) {
        const opener = a.id && [...document.querySelectorAll(`[aria-controls~="${a.id}"], a[href="#${a.id}"], [popovertarget="${a.id}"], [commandfor="${a.id}"]`)].find((o) => drawn(o) && named(o));
        if (!opener) fault('side-pane', label(a), `is hidden with no labelled control to open it`);
        continue;
      }
      const r = box(a);
      if (beside(r, m)) fault('side-pane', label(a), `is squeezed beside the main content, ${px(r.width)} wide`);
      else if (!pinned(a) && r.top < m.top - EDGE) fault('side-pane', label(a), `sits above the main content, not below it`);
    }
  }

  if (on('bar-fit')) {
    const BARS = '[role="toolbar"], [role="menubar"]';
    for (const bar of [...document.querySelectorAll(BARS), ...(banner ? [banner] : [])]) {
      if (!drawn(bar)) continue;
      seen.add('bar-fit');
      const br = box(bar), s = css(bar), clips = s.overflowX !== 'visible';
      const right = clips ? Math.min(vw, br.left + bar.clientLeft + bar.clientWidth) : vw;
      const own = (a) => bar !== banner || (!a.closest(BARS) && !(scroller(a) && bar.contains(scroller(a))));
      const out = [...bar.querySelectorAll(`${BUTTON}, a[href], [role="menuitem"]`)].filter((a) => drawn(a) && own(a) && (box(a).right > right + EDGE || box(a).left < -EDGE));
      if (out.length) fault('bar-fit', label(bar), `has ${out.length} of its actions past ${clips ? 'its own edge' : "the screen's edge"}, ${out.map((a) => label(a)).join(', ')}`);
    }
  }

  // CSS Values 4 says the default vh should size as the large viewport, as lvh does:
  // https://www.w3.org/TR/css-values-4/#viewport-variants
  if (on('safe-bottom') && phone) {
    const LARGE = /\d(lv[hb]|v[hb])\b/;
    const PLACING = ['top', 'bottom', 'height', 'min-height', 'max-height', 'inset', 'inset-block', 'inset-block-start', 'inset-block-end', 'translate', 'transform', 'block-size', 'min-block-size', 'max-block-size'];
    const rules = [];
    const collect = (list) => { for (const r of list) { if (r.cssRules && !(r instanceof CSSStyleRule)) { if (!r.media || matchMedia(r.media.mediaText).matches) collect(r.cssRules); } else if (r.selectorText) rules.push(r); } };
    for (const sh of document.styleSheets) { try { collect(sh.cssRules); } catch (e) { unread.add('safe-bottom'); } }
    for (const el of all) {
      const p = pinned(el);
      if (p !== el || !drawn(el) || Math.abs(box(el).bottom - vh) > EDGE) continue;
      seen.add('safe-bottom');
      const decl = rules.filter((r) => { try { return el.matches(r.selectorText); } catch (e) { return false; } }).map((r) => r.style).concat([el.style]);
      const unit = (d, k) => (LARGE.exec(d.getPropertyValue(k)) || [])[1];
      const by = PLACING.find((k) => decl.some((d) => unit(d, k)));
      if (by) fault('safe-bottom', label(el), `is placed by ${by} in ${unit(decl.find((d) => unit(d, by)), by)}, the large viewport, which a browser's toolbar can cover`);
    }
  }

  if (on('rtl-order')) {
    for (const p of all) {
      if (css(p).direction !== 'rtl') continue;
      const k = [...p.children].filter((c) => drawn(c) && (c.matches(IMAGE) || c.querySelector(IMAGE)));
      if (k.length < 2 || rowsOf(k).length !== 1) continue;
      seen.add('rtl-order');
      if (k.some((c, i) => i && box(c).right > box(k[i - 1]).left + EDGE)) fault('rtl-order', label(p), `runs its ${k.length} images left to right in right-to-left text, its first at the left`);
    }
  }

  if (on('label-value')) {
    const pairs = [];
    for (const dt of document.querySelectorAll('dt')) { const dd = dt.nextElementSibling; if (dd && dd.localName === 'dd') pairs.push([dt, dd]); }
    for (const r of all) {
      const k = [...r.children];
      if (k.length === 2 && /flex/.test(css(r).display) && /^row/.test(css(r).flexDirection) && k.every((c) => c.textContent.trim() && !c.querySelector('div, p, ul, ol'))) pairs.push(k);
    }
    for (const [a, b] of pairs) {
      if (!drawn(a) || !drawn(b)) continue;
      seen.add('label-value');
      const cut = [a, b].find((c) => css(c).overflowX !== 'visible' && c.scrollWidth > c.clientWidth + EDGE);
      const ra = box(a), rb = box(b);
      const cross = Math.min(ra.right, rb.right) - Math.max(ra.left, rb.left) > EDGE && vOverlap(ra, rb);
      if (cut) fault('label-value', label(cut), `cuts off ${px(cut.scrollWidth - cut.clientWidth)} of its text beside ${label(cut === a ? b : a)}`);
      else if (cross) fault('label-value', `${label(a)} and ${label(b)}`, `overlap`);
    }
  }

  if (on('card-rows') && parts.card) {
    const start = (el) => { const s = css(el); return box(el).top + parseFloat(s.borderTopWidth) + parseFloat(s.paddingTop); };
    const cards = [...document.querySelectorAll(parts.card)].filter(drawn);
    const byParent = byParentOf(cards);
    const key = (card, el) => { const path = []; for (let e = el; e !== card; e = e.parentElement) path.unshift(`${e.localName}:${[...e.parentElement.children].filter((s) => s.localName === e.localName).indexOf(e)}`); return path.join('/'); };
    for (const sibs of byParent.values()) {
      for (const row of rowsOf(sibs).filter((r) => r.length >= 2)) {
        seen.add('card-rows');
        const maps = row.map((c) => new Map([...c.querySelectorAll('*')].filter((e) => drawn(e) && !/^inline|contents/.test(css(e).display)).map((e) => [key(c, e), e])));
        const bad = [];
        for (const k of maps[0].keys()) {
          if (!maps.every((m) => m.has(k)) || bad.some((b) => k.startsWith(`${b}/`))) continue;
          const tops = maps.map((m) => start(m.get(k)));
          if (Math.max(...tops) - Math.min(...tops) > EDGE) bad.push(k);
        }
        for (const k of bad) {
          const tops = maps.map((m) => start(m.get(k)));
          fault('card-rows', label(maps[0].get(k)), `starts ${px(Math.max(...tops) - Math.min(...tops))} apart across the ${row.length} cards of its row`);
        }
      }
    }
  }

  if (on('card-columns') && parts.card) {
    const v = lines['card-columns'];
    for (const [p, sibs] of byParentOf([...document.querySelectorAll(parts.card)].filter(drawn))) {
      if (sibs.length < 2) continue;
      seen.add('card-columns');
      const across = rowsOf(sibs)[0].length, c = sibs[0], min = v.minimum * parseFloat(css(c).fontSize);
      const gap = parseFloat(css(p).columnGap) || 0;
      const fit = Math.min(sibs.length, Math.max(1, Math.floor((contentWidth(p) + gap + EDGE) / (min + gap))));
      if (vw < v.under && across > 1) fault('card-columns', label(p), `sets its cards ${across} across under ${v.under} px, not in one column`);
      else if (across > 1 && box(c).width < min - EDGE) fault('card-columns', label(p), `squeezes its ${across} columns of cards to ${px(box(c).width)}, under their ${v.minimum}em minimum of ${px(min)}`);
      else if (vw >= v.under && across < fit) fault('card-columns', label(p), `sets its cards ${across} across where ${fit} fit at their ${v.minimum}em minimum of ${px(min)}`);
    }
  }

  if (on('tile-columns') && parts['category-tile']) {
    const v = lines['tile-columns'];
    for (const [p, sibs] of byParentOf([...document.querySelectorAll(parts['category-tile'])].filter(drawn))) {
      if (sibs.length < 2 || vw >= v.under) continue;
      seen.add('tile-columns');
      const across = rowsOf(sibs)[0].length;
      const share = (contentWidth(p) - (v.columns - 1) * (parseFloat(css(p).columnGap) || 0)) / v.columns;
      const natural = (t) => { const was = t.style.cssText; t.style.setProperty('width', 'max-content', 'important'); const w = box(t).width; t.style.cssText = was; return w; };
      const cut = sibs.some((t) => natural(t) > share + EDGE);
      if (across !== v.columns && !(across === 1 && cut)) fault('tile-columns', label(p), `sets its category tiles ${across} across under ${v.under} px, not ${v.columns}`);
    }
  }

  if (on('card-media') && parts.card) {
    notes.cards = [];
    for (const c of [...document.querySelectorAll(parts.card)].filter(drawn)) {
      const media = [...c.querySelectorAll(IMAGE)].find(drawn), text = textBoxes(c);
      if (!media || !text.length) continue;
      const m = box(media), t = union(text);
      notes.cards.push({ at: place.get(c), label: label(c), em: box(c).width / parseFloat(css(c).fontSize), beside: beside(m, t) });
    }
  }
  if (on('logo-version') && parts.logo) {
    const logo = [...document.querySelectorAll(parts.logo)].find(drawn);
    if (logo) {
      const images = [logo, ...logo.querySelectorAll(IMAGE)].filter((e) => e.matches(IMAGE) && drawn(e) && !e.parentElement.closest('svg'));
      const text = textBoxes(logo);
      const r = union([...images.map(box), ...text]);
      if (r) notes.logo = { variant: `${images.map((e) => `${place.get(e)} ${e.currentSrc || e.getAttribute('href') || ''}`).join(', ')}${text.length ? ' + text' : ''}`, label: label(logo), aspect: (r.right - r.left) / (r.bottom - r.top) };
    }
  }
"""
    + spacing.READ_JS
    + r"""
  return { faults, seen: [...seen], textColumns, notes, unread: [...unread], navs: judged, bars: navs.filter(isBottomBar).map(ownLabel), pageGrown };
}
"""
)

LINE_FACTS_JS = r"""
([at, grow, EDGE]) => {
  const all = [...document.body.querySelectorAll('*')];
  const els = at.map((i) => (i == null ? document.body : all[i]));
  const multi = (el) => { for (let e = el; e && e !== document.body; e = e.parentElement) { const s = getComputedStyle(e); if ((s.columnCount !== 'auto' && +s.columnCount > 1) || s.columnWidth !== 'auto') return true; } return false; };
  const before = els.map((e) => e.getBoundingClientRect().width);
  const root = document.documentElement, was = root.style.width;
  root.style.setProperty('width', `${root.clientWidth + grow}px`, 'important');
  const after = els.map((e) => e.getBoundingClientRect().width);
  root.style.width = was;
  return els.map((e, i) => ({ columns: multi(e), fills: after[i] - before[i] >= grow - EDGE }));
}
"""


def with_label(js, label_js):
    body = label_js.strip().removeprefix("const label = ").rstrip(";")
    return js.replace("%LABEL%", body)


def line_faults(blocks, facts, v):
    if not blocks:
        return []
    weight = collections.Counter()
    for b in blocks:
        weight[b["size"]] += sum(len(line["text"]) for line in b["lines"])
    body = weight.most_common(1)[0][0]
    out = []
    for b, f in zip(blocks, facts, strict=True):
        if len(b["lines"]) <= v["short_lines"]:
            role, lo, hi = "a short passage", 0, v["short"]
        elif b["size"] > body + EDGE:
            role, lo, hi = "large text", 0, v["large"]
        elif f["columns"]:
            role, lo, hi = "body text in columns", v["columns_lo"], v["columns_hi"]
        else:
            role, lo, hi = "body text", v["body_lo"], v["body_hi"]
        if f["fills"]:
            lo = 0
        bad = [
            line["text"]
            for line in b["lines"]
            if len(line["text"]) > hi or (line["full"] and len(line["text"]) < lo)
        ]
        if bad:
            lengths = sorted({len(t) for t in bad})
            want = f"{lo:g}–{hi:g}" if lo else f"{hi:g} or fewer"
            out.append(
                {
                    "kind": "line-length",
                    "subject": b["block"],
                    "detail": f"sets lines of {', '.join(map(str, lengths))} characters as {role}, which wants {want}",
                }
            )
    return out


def uneven_columns(columns):
    def spread(column):
        texts = [s["text"] for s in column["sections"]]
        return max(texts) - min(texts)

    return [c for c in columns if spread(c) > EDGE]


def shared_line(starts):
    def rank(line):
        sharing = [s for s in starts if line in s]
        return -len(sharing), -sum(len(s) == 1 for s in sharing), line

    return min((line for s in starts for line in s), key=rank)


def text_edge_faults(columns, visible):
    out = []
    for column in uneven_columns(columns):
        boxes = [
            list(dict.fromkeys(left for index, left in s["boxes"] if index in visible))
            for s in column["sections"]
        ]
        starts = [
            [s["text"], *lefts]
            for s, lefts in zip(column["sections"], boxes, strict=True)
        ]
        line = shared_line(starts)
        for section, lefts, own in zip(column["sections"], boxes, starts, strict=True):
            if any(abs(at - line) <= EDGE for at in own):  # ruling:R905-2
                continue
            around = f" and the box around it at {lefts[0]} px" if lefts else ""
            out.append(
                {
                    "kind": "text-edge",
                    "subject": section["subject"],
                    "detail": f"starts its text at {section['text']} px{around}, off the {line} px edge {column['whose']} share",
                }
            )
    return out


def card_media_faults(found, threshold):
    objects = {c["at"] for _, cards in found for c in cards if c["beside"]}
    out = []
    for width, cards in found:
        faults = []
        for c in cards:
            if c["at"] not in objects:
                continue
            if c["beside"] and c["em"] < threshold:
                faults.append(
                    (
                        c,
                        f"sets its media beside its text at {c['em']:.1f}em wide, under {threshold:g}em",
                    )
                )
            elif not c["beside"] and c["em"] >= threshold:
                faults.append(
                    (
                        c,
                        f"stacks its media above its text at {c['em']:.1f}em wide, from {threshold:g}em it sits beside",
                    )
                )
        out.append(
            (
                width,
                [
                    {"kind": "card-media", "subject": c["label"], "detail": d}
                    for c, d in faults
                ],
            )
        )
    return out


def logo_faults(found):
    shown = [(w, n) for w, n in found if n]
    if not shown:
        return [(w, []) for w, _ in found]
    full = max(shown, key=lambda wn: wn[1]["aspect"])[1]["variant"]
    narrowest = min((w for w, n in shown if n["variant"] == full), default=None)
    out = []
    for width, n in found:
        bad = n and n["variant"] != full and narrowest is not None and width > narrowest
        out.append(
            (
                width,
                [
                    {
                        "kind": "logo-version",
                        "subject": n["label"],
                        "detail": f"shows the mark alone, though the full logo shows at {narrowest} px",
                    }
                ]
                if bad
                else [],
            )
        )
    return out


def fluid_faults(base, zoomed, sized, v, *, slack):
    out = []
    for at, (subject, px) in base.items():
        z, s = zoomed.get(at), sized.get(at)
        if z is not None and z[1] / px < v["grow"] * (1 - slack):
            out.append(
                {
                    "kind": "fluid-zoom",
                    "subject": subject,
                    "detail": f"reaches {round(z[1] / px * 100)}% of its {px:g} px at {v['zoom'] * 100:g}% zoom, short of {v['grow'] * 100:g}%",
                }
            )
        elif s is not None and s[1] <= px * (1 + slack):
            out.append(
                {
                    "kind": "fluid-zoom",
                    "subject": subject,
                    "detail": f"stays {px:g} px with the default text size at {v['grow'] * 100:g}%: its bounds are not in rem or em",
                }
            )
    return out


FLUID_JS = (
    r"""
() => {
"""
    + "  const label = "
    + "%LABEL%"
    + r""";
  const VIEW = /\d(?:[sld]?v[whib]|vmin|vmax)\b/;
  const rules = [];
  const collect = (list) => { for (const r of list) { if (r.cssRules && !(r instanceof CSSStyleRule)) { if (!r.media || matchMedia(r.media.mediaText).matches) collect(r.cssRules); } else if (r.selectorText && (VIEW.test(r.style.fontSize) || VIEW.test(r.style.font))) rules.push(r.selectorText); } };
  let unread = 0;
  for (const sh of document.styleSheets) { try { collect(sh.cssRules); } catch (e) { unread += 1; } }
  const all = [...document.body.querySelectorAll('*')];
  const scaled = new Set(rules.flatMap((s) => { try { return [...document.querySelectorAll(s)]; } catch (e) { return []; } }));
  for (const el of all) if (VIEW.test(el.style.fontSize)) scaled.add(el);
  const out = {};
  all.forEach((el, i) => {
    if (![...el.childNodes].some((n) => n.nodeType === 3 && /\S/.test(n.data))) return;
    for (let e = el; e && e !== document.documentElement; e = e.parentElement) if (scaled.has(e)) { out[i] = [label(el), parseFloat(getComputedStyle(el).fontSize)]; return; }
  });
  return { sizes: out, unread };
}
"""
)


SIZES_JS = r"""
(at) => { const all = [...document.body.querySelectorAll('*')];
  return Object.fromEntries(at.map((i) => [i, [null, all[i] ? parseFloat(getComputedStyle(all[i]).fontSize) : null]]).filter(([, v]) => v[1] !== null)); }
"""

INSET_JS = (
    r"""
([inset, EDGE]) => {
"""
    + "  const label = "
    + "%LABEL%"
    + r""";
  const vh = innerHeight, out = [];
  const meta = [...document.querySelectorAll('meta[name="viewport" i]')].pop();
  if (!meta || !/viewport-fit\s*=\s*cover/i.test(meta.content)) return { seen: false, faults: out };
  let seen = false;
  for (const el of document.body.querySelectorAll('*')) {
    const s = getComputedStyle(el);
    if (s.position !== 'fixed' && s.position !== 'sticky') continue;
    const r = el.getBoundingClientRect();
    if (Math.abs(r.bottom - vh) > EDGE) continue;
    for (const c of el.querySelectorAll('a[href], button, input, select, textarea, [role="button"]')) {
      seen = true;
      const b = c.getBoundingClientRect();
      if (b.height && b.bottom > vh - inset + EDGE) out.push({ kind: 'safe-bottom', subject: label(c), detail: `ends ${Math.round(b.bottom - (vh - inset))} px into the ${inset} px a phone's bottom edge takes, as nothing pads it by env(safe-area-inset-bottom)` });
    }
  }
  return { seen, faults: out };
}
"""
)


TABS_JS = r"""
(ids) => {
  const drawn = (el) => el && el.checkVisibility({ opacityProperty: true, visibilityProperty: true }) && el.getBoundingClientRect().height > 0;
  const panels = ids ? ids.map((id) => document.getElementById(id)).filter(Boolean) : [...document.querySelectorAll('[role="tabpanel"]')];
  return panels.map((p) => ({ id: p.id, shown: drawn(p),
    linked: Boolean(p.id) && [...document.querySelectorAll('a[href]')].some((a) => a.getAttribute('href') === `#${p.id}` && drawn(a)) }));
}
"""


def tab_faults(panels, script):
    out = []
    for p in panels:
        name = f"tab panel #{p['id']}" if p["id"] else "a tab panel"
        why = None if script else ", with script off"
        if not p["shown"]:
            out.append(
                {
                    "kind": "tabs-narrow",
                    "subject": name,
                    "detail": f"is hidden at phone width{why or ''}, not shown as a section",
                }
            )
        elif not p["linked"]:
            out.append(
                {
                    "kind": "tabs-narrow",
                    "subject": name,
                    "detail": f"has no contents link to it{why or ''}",
                }
            )
    return out


SHEET_JS = (
    r"""
([el, EDGE]) => {
"""
    + "  const label = "
    + "%LABEL%"
    + r""";
  const r = el.getBoundingClientRect(), vw = document.documentElement.clientWidth, vh = innerHeight;
  return { label: label(el), width: r.width, height: r.height, sheet: r.width >= vw - EDGE && (Math.abs(r.bottom - vh) <= EDGE || r.height >= vh - EDGE) };
}
"""
)


def answers(lines, faults_by_mode, seen, unmet):
    by_record = collections.defaultdict(list)
    for mode in lines.values():
        by_record[mode.id].append(mode.name)
    out = {}
    for record, modes in by_record.items():
        out[record] = rule_table.answer(
            misses=any(faults_by_mode.get(m) for m in modes),
            unjudged=any(m in unmet for m in modes),
            judged=any(m in seen for m in modes),
        )
    return out
