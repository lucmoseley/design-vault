import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

loads = siblings.load(HERE, "layout-loads.py")  # ruling:R957-1

# guess, #957: a gap this many times the set's smallest splits it into groups
SPLIT = 2

START_MARKERS_JS = "() => { window.__vaultMarkers = new Map(); }"

# Called on a list item with its ::marker's border box, in viewport pixels. The
# box is kept as offsets from the item, so a scroll before the read moves both.
NOTE_MARKER_JS = r"""
function (left, right, top, bottom) {
  const s = getComputedStyle(this, '::marker'), own = getComputedStyle(this);
  const pictured = s.content === 'normal' && own.listStyleImage !== 'none';
  const said = s.content === 'normal' ? own.listStyleType : s.content;
  const clear = /^(transparent|(rgba|color)\(.*[,\/] *0\))$/.test(s.color);
  if (!pictured && (clear || /^"\s*"$/.test(said))) return;
  const b = this.getBoundingClientRect();
  window.__vaultMarkers.set(this, { left: left - b.left, right: right - b.left, top: top - b.top, bottom: bottom - b.top });
}
"""


def note_markers(page):
    """Leave each visible native list marker's box on the page for READ_JS: no
    script in the page can measure a ::marker, so DevTools reads it."""
    from playwright.sync_api import Error as PlaywrightError

    page.evaluate(START_MARKERS_JS)
    devtools = page.context.new_cdp_session(page)
    try:
        queue = [devtools.send("DOM.getDocument", {"depth": -1})["root"]]
        while queue:
            node = queue.pop()
            queue += node.get("children", [])
            for pseudo in node.get("pseudoElements", []):
                if pseudo["pseudoType"] != "marker":
                    continue
                key = {"backendNodeId": pseudo["backendNodeId"]}
                # A marker in a subtree that is not rendered has no box to ask for.
                try:
                    quad = devtools.send("DOM.getBoxModel", key)["model"]["border"]
                except PlaywrightError:
                    continue
                holder = devtools.send(
                    "DOM.resolveNode", {"backendNodeId": node["backendNodeId"]}
                )["object"]["objectId"]
                xs, ys = quad[0::2], quad[1::2]
                devtools.send(
                    "Runtime.callFunctionOn",
                    {
                        "objectId": holder,
                        "functionDeclaration": NOTE_MARKER_JS,
                        "arguments": [
                            {"value": v} for v in (min(xs), max(xs), min(ys), max(ys))
                        ],
                    },
                )
    finally:
        devtools.detach()

READ_JS = r"""
  const num = (value) => parseFloat(value) || 0;
  const RULE = 'hr, [role="separator"]';
  const FIELD = 'input:not([type="hidden"], [type="checkbox"], [type="radio"], [type="range"], [type="color"], [type="file"], [type="image"], [type="button"], [type="submit"], [type="reset"]), textarea, select';
  const isPart = (el, ...names) => names.some((name) => parts[name] && el.matches(parts[name]));
  const dense = brief.density === 'dense';
  const once = (read) => { const held = new Map(); return (el) => { if (!held.has(el)) held.set(el, read(el)); return held.get(el); }; };
  const groundOf = (el) => { for (let e = el; e; e = e.parentElement) { const c = css(e).backgroundColor; if (opaque(c)) return c; } return canvas; };
  const edged = once((el) => {
    const s = css(el), fill = s.backgroundColor;
    if (s.backgroundClip === 'text') return false;
    return (alphaOf(fill) > 0 && fill !== groundOf(el.parentElement)) || s.backgroundImage !== 'none' || s.boxShadow !== 'none' ||
      ['Left', 'Right', 'Top', 'Bottom'].every((side) => num(s[`border${side}Width`]) > 0 && alphaOf(s[`border${side}Color`]) > 0);
  });
  const edgedBelow = (from, stop) => { for (let e = from; e !== stop; e = e.parentElement) if (edged(e)) return true; return false; };
  const blockOf = (e, stop) => { while (/^(inline|contents)$/.test(css(e).display) && e !== stop) e = e.parentElement; return e; };
  const isWide = (el) => box(el).width >= vw - EDGE;
  const lineRects = (n) => {
    const tall = num(css(n.parentElement).lineHeight);
    return rectsOf(n).map((r) => {
      const mid = (r.top + r.bottom) / 2, half = (tall || r.height) / 2;
      return { left: r.left, right: r.right, top: mid - half, bottom: mid + half };
    });
  };
  const placedOut = (el, within) => {
    for (let e = el; e && e !== within; e = e.parentElement) if (/absolute|fixed/.test(css(e).position)) return true;
    return false;
  };
  const isPicture = (el) => el.matches(`${IMAGE}, iframe, embed, object`) && !el.parentElement.closest('svg, picture');
  const inkOf = once((el) => {
    const rects = textNodes(el).filter((n) => !placedOut(n.parentElement, el)).flatMap(lineRects);
    const bleeds = [];
    for (const e of [el, ...el.querySelectorAll('*')]) {
      if (e.matches(RULE) || !drawn(e) || e.closest('svg')?.contains(e.parentElement) || placedOut(e, el)) continue;
      const picture = isPicture(e);
      if (picture && isWide(e)) bleeds.push(box(e));
      if (picture || (!isWide(e) && (e.matches(FIELD) || edged(e)))) rects.push(box(e));
    }
    const u = union(rects);
    return u && { ...u, bleedsTop: bleeds.some((r) => r.top <= u.top + EDGE), bleedsBottom: bleeds.some((r) => r.bottom >= u.bottom - EDGE) };
  });
  const isShown = (color) => alphaOf(color) > 0;
  const lineOn = (el, side) => num(css(el)[`border${side}Width`]) > 0 && isShown(css(el)[`border${side}Color`]);
  const isRuled = (el) => !edged(el) && (lineOn(el, 'Top') || lineOn(el, 'Bottom'));
  const isStanding = (c) => drawn(c) && !isOverlay(c) && !/absolute|fixed/.test(css(c).position);
  const isInline = (c) => /^inline/.test(css(c).display);
  const flowKids = (el) => [...el.children].filter((c) => isStanding(c) && !isInline(c) && !c.matches(RULE));
  const contentKids = (el) => flowKids(el).filter((c) => c !== banner && c !== footer);
  const isElement = (n) => n.nodeType === Node.ELEMENT_NODE;
  const flattened = (nodes) => nodes.flatMap((n) => (isElement(n) && css(n).display === 'contents' ? childrenOf(n) : [n]));
  const childrenOf = (el) => flattened([...el.childNodes]);
  const isLine = (n) => (isElement(n) ? isStanding(n) && isInline(n) : n.nodeType === Node.TEXT_NODE && /\S/.test(n.data));
  const NATIVE = 'input:not([type="hidden"]), progress, meter, audio';
  const rectsOfLine = (n, ink) => (isElement(n) ? [ink(n) || (n.matches(NATIVE) ? box(n) : null)].filter(Boolean) : lineRects(n));
  const inkOfLines = (lines, ink) => union(lines.flatMap((n) => rectsOfLine(n, ink)));
  const holderOf = (el) => {
    let e = el;
    for (let k = contentKids(e); k.length === 1 && k[0].matches('div, main'); k = contentKids(e)) e = k[0];
    return e;
  };
  const stackGap = (a, b) => (b.top >= a.bottom - EDGE && Math.min(a.right, b.right) - Math.max(a.left, b.left) > EDGE ? b.top - a.bottom : null);
  const median = (ns) => { const s = ns.slice().sort((a, b) => a - b); return s.length ? s[Math.floor((s.length - 1) / 2)] : null; };
  const rightOf = (a, others) => others.filter((b) => b !== a && vOverlap(box(a), box(b)) && box(b).left >= box(a).right - EDGE).sort((x, y) => box(x).left - box(y).left)[0];
  const linesOf = (el) => lineCount(textBoxes(el));
  const inner = (el) => { const s = css(el), b = box(el); return { left: b.left + num(s.borderLeftWidth), right: b.right - num(s.borderRightWidth), top: b.top + num(s.borderTopWidth), bottom: b.bottom - num(s.borderBottomWidth) }; };
  const spacesIn = (el, r) => { const b = inner(el); return { left: r.left - b.left, right: b.right - r.right, top: r.top - b.top, bottom: b.bottom - r.bottom }; };
  const ungrouped = (gaps) => { const least = Math.min(...gaps); return gaps.filter((g) => g < Math.max(least, EDGE) * SPLIT || g <= least + EDGE); };
  const PHRASE_OR_CONTROL = `${BUTTON}, ${FIELD}, span, label, small, b, strong, em, i`;
  const isColumn = (el) => !el.matches(PHRASE_OR_CONTROL) && (linesOf(el) >= 2 ||
    [el, ...el.querySelectorAll(IMAGE)].some((e) => isPicture(e) && drawn(e) && box(e).width > args.icons.iconMost));
  const panesBeside = (el) => [...navs, ...asides].filter((e) => drawn(e) && !isOverlay(e) && !el.contains(e) && !e.contains(el) && beside(box(e), box(el)));
  const sameKind = (a, b) => alike(a, b) || (a.localName === b.localName && !!a.className && a.className === b.className) || (isPart(a, 'card') && isPart(b, 'card'));
  const autoMargin = (el, side) => el.computedStyleMap().get(`margin-${side}`)?.toString() === 'auto';
  const outside = (n, lo, hi) => n < lo - EDGE || n > hi + EDGE;
  const sideways = (el) => {
    for (let e = el; e && e !== document.body; e = e.parentElement) if (css(e).overflowX !== 'visible' && e.scrollWidth > e.clientWidth + EDGE) return true;
    return false;
  };

  if (on('large-spaces')) {
    const isHeld = (el) => { const least = num(css(el).minHeight); return (least > 0 && box(el).height <= least + EDGE) || Math.abs(box(el).height - innerHeight) <= EDGE; };
    const paintOf = once((el) => {
      const rects = textNodes(el).filter((n) => !placedOut(n.parentElement, el)).flatMap(lineRects);
      for (const e of [el, ...el.querySelectorAll('*')]) {
        if (!drawn(e) || e.parentElement.closest('svg') || placedOut(e, el)) continue;
        const b = box(e);
        if (isPicture(e) || e.matches(`${FIELD}, ${RULE}`) || edged(e)) { rects.push(b); continue; }
        if (lineOn(e, 'Top')) rects.push({ left: b.left, right: b.right, top: b.top, bottom: b.top + num(css(e).borderTopWidth) });
        if (lineOn(e, 'Bottom')) rects.push({ left: b.left, right: b.right, top: b.bottom - num(css(e).borderBottomWidth), bottom: b.bottom });
      }
      return union(rects);
    });
    const hasSlack = once((el) => [el, ...el.querySelectorAll('*')].some((e) => drawn(e) && !e.closest('svg') && !edged(e) && isHeld(e)));
    const inFlow = (nodes) => nodes.filter((n) => isElement(n) && isStanding(n) && !isInline(n));
    const linesBetween = (nodes, after, before) => nodes.slice(after ? nodes.indexOf(after) + 1 : 0, before ? nodes.indexOf(before) : nodes.length).filter(isLine);
    const spaces = [];
    [document.body, ...document.body.querySelectorAll('*')].forEach((el, i) => {
      if (el.closest('svg, table') || !drawn(el)) return;
      const s = css(el), nodes = childrenOf(el), kids = inFlow(nodes), at = (k) => `${i} ${kids.indexOf(k)} ${k.localName} ${k.getAttribute('class') || ''}`;
      const put = (key, subject, said, n) => spaces.push({ key: `${i} ${el.localName} ${key}`, subject, said, n: Math.round(n) });
      const inks = kids.map(paintOf);
      if (s.columnCount === 'auto' && s.columnWidth === 'auto' && !/space/.test(s.justifyContent)) {
        for (let k = 1; k < kids.length; k++) {
          const a = kids[k - 1], b = kids[k], lines = linesBetween(nodes, a, b);
          if (autoMargin(a, 'bottom') || autoMargin(b, 'top') || [a, b, ...lines.filter(isElement)].some(hasSlack)) continue;
          const over = inks[k - 1], under = inks[k], gap = over && under ? stackGap(over, under) : null;
          if (gap === null) continue;
          const mid = inkOfLines(lines, paintOf);
          const measure = (n, key, subject) => { if (n >= -EDGE) put(key, subject, 'sit {} px apart', n); };
          if (!mid) measure(gap, `${at(a)} ${at(b)}`, `${label(a)} and ${label(b)}`);
          else {
            measure(mid.top - over.bottom, `${at(a)} below`, `${label(a)} and the content below it`);
            measure(under.top - mid.bottom, `${at(b)} over`, `${label(b)} and the content above it`);
          }
        }
      }
      const outer = kids.length ? [...linesBetween(nodes, null, kids[0]), ...linesBetween(nodes, kids[kids.length - 1], null)] : [];
      const held = union([...inks, inkOfLines(outer, paintOf)].filter(Boolean));
      if (!held || !edged(el) || hasText(el) || el.matches(`${BUTTON}, ${FIELD}`) || isHeld(el) || [...kids, ...outer.filter(isElement)].some(hasSlack)) return;
      const inset = spacesIn(el, held), isCentred = /center|end|space/.test(`${s.justifyContent} ${s.alignItems} ${s.alignContent}`);
      if (isCentred && inset.top > num(s.paddingTop) + EDGE) return;
      put('above', label(el), 'keeps {} px above its content', inset.top);
      const isStretched = el.parentElement && /flex|grid/.test(css(el.parentElement).display) && [...el.parentElement.children].some((o) => o !== el && drawn(o) && beside(box(o), box(el)));
      if (!isStretched) put('below', label(el), 'keeps {} px below its content', inset.bottom);
    });
    notes.spaces = spaces;
  }

  if (on('block-space')) {
    const v = lines['block-space'];
    const floor = vw < v.mid ? v.phone : dense ? v.dense : vw < v.wide ? v.tablet : v.desk;
    const isBlock = (k) => (k.matches('nav') && linesOf(k) > 1) || k.matches('section, article, aside, header, footer, [role="region"]') || (k.matches('div, form') && !!k.querySelector('h1, h2, h3'));
    const isRepeated = (k) => (k.matches('article') || isCard(k, vw)) && [...k.parentElement.children].some((o) => o !== k && drawn(o) && sameKind(k, o));
    const blocksIn = (ks) => ks.filter((k) => isBlock(k) && !isRepeated(k));
    const spread = (k) => {
      const inside = k.matches('div, article') ? contentKids(holderOf(k)) : [];
      return blocksIn(inside).length > 1 ? inside.flatMap(spread) : [k];
    };
    const kids = contentKids(holderOf(main)).flatMap(spread), blocks = blocksIn(kids);
    const groupsOf = (el) => {
      const flow = new Set(flowKids(el)), groups = [];
      let run = null;
      for (const n of childrenOf(el)) {
        if (flow.has(n)) { groups.push({ el: n }); run = null; }
        else if (isLine(n)) { if (!run) groups.push(run = { lines: [] }); run.lines.push(n); }
      }
      return groups;
    };
    const between = [];
    const readGaps = (el) => {
      const groups = groupsOf(el).map((g) => ({ el: g.el, ink: g.el ? inkOf(g.el) : inkOfLines(g.lines, inkOf) }));
      const inks = groups.map((g) => g.ink).filter(Boolean);
      for (let i = 1; i < inks.length; i++) { const gap = stackGap(inks[i - 1], inks[i]); if (gap !== null) between.push(gap); }
      const held = groups.filter((g) => g.el);
      if (held.length === 1) readGaps(held[0].el);
    };
    blocks.forEach(readGaps);
    const usual = median(between);
    const linesApart = (a, b) => {
      if (a.contains(b) || b.contains(a)) return [];
      const found = [];
      const take = (n) => found.push(...flattened([n]).filter(isLine));
      let from = a, to = b;
      for (; !from.parentNode.contains(b); from = from.parentNode) for (let n = from.nextSibling; n; n = n.nextSibling) take(n);
      for (; to.parentNode !== from.parentNode; to = to.parentNode) for (let n = to.previousSibling; n; n = n.previousSibling) take(n);
      for (let n = from.nextSibling; n && n !== to; n = n.nextSibling) take(n);
      return found;
    };
    const clearest = (inkA, inkB, rects) => { // ruling:R993-1
      let reached = inkA.bottom, most = 0;
      for (const r of rects.slice().sort((x, y) => x.top - y.top)) {
        most = Math.max(most, Math.min(r.top, inkB.top) - reached);
        reached = Math.max(reached, r.bottom);
      }
      return Math.max(most, inkB.top - reached);
    };
    const judge = (a, b, inkA, inkB, from = a, to = b) => {
      if (!inkA || !inkB || inkA.bleedsBottom || inkB.bleedsTop || stackGap(inkA, inkB) === null) return;
      const rects = linesApart(from, to).flatMap((n) => rectsOfLine(n, inkOf));
      if (rects.some((r) => r.bleedsTop || r.bleedsBottom)) return;
      const gap = clearest(inkA, inkB, rects);
      seen.add('block-space');
      const names = `${label(a)} and ${label(b)}`;
      if (gap < floor - EDGE) fault('block-space', names, `sit ${px(gap)} apart, under the ${floor} px floor at this width`);
      else if (usual !== null && Math.round(gap) <= Math.round(usual)) fault('block-space', names, `sit ${px(gap)} apart, no more than the ${px(usual)} usual between groups inside the page's blocks`);
    };
    const inked = kids.filter(inkOf), inks = inked.map(inkOf);
    const whole = inks.length ? { ...union(inks), bleedsTop: inks[0].bleedsTop, bleedsBottom: inks[inks.length - 1].bleedsBottom } : null;
    if (banner && drawn(banner) && (main === document.body || !main.contains(banner)) && !isRail(box(banner))) judge(banner, main, inkOf(banner), whole, banner, inked[0]);
    for (let i = 1; i < kids.length; i++) if (blocks.includes(kids[i - 1]) && blocks.includes(kids[i])) judge(kids[i - 1], kids[i], inkOf(kids[i - 1]), inkOf(kids[i]));
    if (footer && drawn(footer)) judge(main, footer, whole, inkOf(footer), inked[inked.length - 1], footer);
  }

  if (on('column-lines')) {
    const inBox = (n, within) => edgedBelow(n.parentElement, within);
    for (const el of all) {
      const s = css(el);
      if ((s.columnCount === 'auto' && s.columnWidth === 'auto') || !drawn(el) || mostOf(textNodes(el).filter((n) => n.parentElement.closest(LISTED) || inBox(n, el)), textNodes(el))) continue;
      const room = contentWidth(el), gap = s.columnGap === 'normal' ? num(s.fontSize) : num(s.columnGap);
      const fit = s.columnWidth === 'auto' ? Infinity : Math.max(1, Math.floor((room + gap) / (num(s.columnWidth) + gap)));
      const count = Math.min(fit, s.columnCount === 'auto' ? Infinity : +s.columnCount);
      const pitch = (room + gap) / count, start = insetByPadding(el).left;
      const spans = [...el.querySelectorAll('*')].filter((e) => css(e).columnSpan === 'all').map((e) => box(e).top);
      const set = textNodes(el).flatMap((n) => {
        const f = css(n.parentElement);
        return rectsOf(n).map((r) => ({ text: n.data.trim().slice(0, 30), top: r.top, width: r.width, tall: f.lineHeight, key: [f.fontSize, f.lineHeight, f.fontFamily].join('/'),
          column: Math.floor(((r.left + r.right) / 2 - start) / pitch), part: spans.filter((t) => t <= r.top).length }));
      });
      const weight = {};
      for (const l of set) weight[l.key] = (weight[l.key] || 0) + l.width;
      const [body] = Object.keys(weight).sort((a, b) => weight[b] - weight[a]);
      const off = [];
      for (const part of new Set(set.map((l) => l.part))) {
        const own = set.filter((l) => l.part === part && l.key === body).sort((a, b) => a.column - b.column || a.top - b.top);
        if (new Set(own.map((l) => l.column)).size < 2) continue;
        seen.add('column-lines');
        const steps = own.slice(1).map((l, i) => (l.column === own[i].column ? l.top - own[i].top : 0)).filter((d) => d > EDGE);
        const tall = num(own[0].tall) || median(steps);
        if (!tall) continue;
        for (const l of own) {
          const past = (((l.top - own[0].top) % tall) + tall) % tall, by = Math.min(past, tall - past);
          if (by > EDGE) off.push({ ...l, by });
        }
      }
      if (off.length) fault('column-lines', label(el), `sets ${off.length} of its lines off level across its ${count} columns, the first, "${off[0].text}", by ${off[0].by.toFixed(1)} px: a space above it is no whole number of lines`);
    }
  }

  const textInk = (el) => union([...textNodes(el).flatMap(lineRects), ...[el, ...el.querySelectorAll(IMAGE)].filter((e) => isPicture(e) && drawn(e)).map(box)]);
  if (on('sibling-gap')) {
    const v = lines['sibling-gap'];
    const itemOf = (el) => (el.matches('li, div, span') && el.childElementCount === 1 && !hasText(el) && !edged(el) && !isPart(el, 'badge', 'tag') ? itemOf(el.firstElementChild) : el);
    const kindOf = (el) => {
      if (isPart(el, 'card')) return null;
      if (isPart(el, 'badge', 'tag')) return 'small';
      if (el.matches(`${BUTTON}, a[href]`)) return linesOf(el) > 1 ? null : edged(el) ? 'small' : el.querySelector(IMAGE) ? 'plain' : 'link';
      const media = [...el.querySelectorAll(IMAGE)].find((e) => isPicture(e) && drawn(e)), text = union(textBoxes(el));
      if (!text || isCard(el, vw)) return null;
      if (media) return beside(box(media), text) ? 'larger' : null;
      return !el.matches('section') && !el.querySelector(`h1, h2, ${FIELD}`) && linesOf(el) === 2 && flowKids(el).filter((k) => linesOf(k) === 1).length === 2 ? 'larger' : null;
    };
    const RANGES = { small: [v.small_lo, v.small_hi], larger: [v.larger_lo, v.larger_hi], link: [v.link_lo, v.link_hi] };
    for (const p of all) {
      if (p.childElementCount < 3 || !drawn(p)) continue;
      const kids = [...p.children].filter((c) => drawn(c) && !/absolute|fixed/.test(css(c).position));
      if (kids.length < 3 || kids.some((c) => c.localName !== kids[0].localName) || hasText(p)) continue;
      const items = kids.map(itemOf), kind = kindOf(items[0]);
      if (!kind || items.some((i) => kindOf(i) !== kind)) continue;
      const boxed = items.some(edged), widths = kids.map((c) => box(c).width);
      if (!boxed && Math.max(...widths) - Math.min(...widths) <= EDGE && widths.reduce((a, b) => a + b) >= contentWidth(p) - EDGE * kids.length && beside(box(kids[0]), box(kids[1]))) continue;
      const inks = items.map((i) => (edged(i) ? box(i) : textInk(i)));
      if (inks.some((r) => !r)) continue;
      const across = [], rows = [[inks[0]]];
      for (let i = 1; i < inks.length; i++) {
        const a = inks[i - 1], b = inks[i];
        if (!beside(a, b)) { rows.push([b]); continue; }
        rows[rows.length - 1].push(b);
        if (!['left', 'right'].some((side) => autoMargin(kids[i], side) || autoMargin(kids[i - 1], side))) across.push(Math.max(b.left - a.right, a.left - b.right));
      }
      const down = rows.slice(1).map((r, i) => union(r).top - union(rows[i]).bottom);
      for (const gaps of [across, kind === 'link' || kids.some(isRuled) ? [] : down]) {
        if (!gaps.length || gaps.every((g) => g <= EDGE)) continue;
        const least = Math.min(...gaps), most = Math.max(...ungrouped(gaps));
        seen.add('sibling-gap');
        const range = RANGES[kind];
        if (most - least > EDGE) fault('sibling-gap', label(p), `spaces its ${kids.length} like items ${px(least)} to ${px(most)} apart, not one gap`);
        else if (range && outside(least, ...range)) fault('sibling-gap', label(p), `spaces its ${kids.length} ${{ small: 'small items', larger: 'larger items', link: 'text links' }[kind]} ${px(least)} apart, outside ${range.join('–')} px`);
      }
    }
  }

  const icons = on('control-padding') || on('text-tracks') ? iconHelpers({ logo: parts.logo, clips: layout.clips, ...args.icons }) : null;
  const drawnIcons = icons ? icons.smallDrawings().filter(drawn) : [];
  if (on('control-padding')) {
    const v = lines['control-padding'];
    const judge = (el, what, spaces, ranges) => {
      seen.add('control-padding');
      const bad = Object.entries(spaces).filter(([side, n]) => outside(n, ...ranges[side]));
      if (bad.length) fault('control-padding', label(el), `pads its content ${bad.map(([side, n]) => `${px(n)} on the ${side}, outside ${ranges[side].join('–')} px`).join('; ')}, as ${what}`);
    };
    const around = (sides, ends) => ({ left: sides, right: sides, top: ends, bottom: ends });
    const labelled = [];
    for (const el of all) {
      if (!drawn(el)) continue;
      if (isPart(el, 'badge', 'tag')) {
        const held = drawnIcons.filter((i) => el.contains(i)).map(box), r = union([...textNodes(el).flatMap(lineRects), ...held]);
        if (!r || !edged(el)) continue;
        judge(el, 'a badge or tag', spacesIn(el, r), around([v.badge_lo, v.badge_hi], [v.badge_top_lo, v.badge_top_hi]));
        labelled.push(el);
      } else if (el.matches(`${BUTTON}, a[href]`) && edged(el) && !textNodes(el).some((n) => !drawnIcons.some((i) => i.contains(n)))) {
        const held = drawnIcons.filter((i) => el.contains(i));
        if (held.length === 1) judge(el, 'an icon button', spacesIn(el, box(held[0])), around([v.icon_lo, v.icon_hi], [v.icon_lo, v.icon_hi]));
      } else if (el.matches(FIELD) && edged(el) && css(el).backgroundImage === 'none') {
        const s = css(el), b = box(el), mid = (b.left + b.right) / 2;
        const over = [...drawnIcons, ...document.querySelectorAll(BUTTON)].filter((o) => drawn(o) && !el.contains(o)).map(box).filter((o) => vOverlap(o, b) && o.right > b.left + EDGE && o.left < b.right - EDGE);
        const spaces = {};
        if (!over.some((o) => o.left < mid)) spaces.left = num(s.paddingLeft);
        if (!over.some((o) => o.right > mid)) spaces.right = num(s.paddingRight);
        if (el.localName === 'select') delete spaces[s.direction === 'rtl' ? 'left' : 'right'];
        if (Object.keys(spaces).length) judge(el, 'a field', spaces, around([v.field_lo, v.field_hi]));
      }
    }
    const lined = (e) => edged(e) || ['Top', 'Bottom', 'Left', 'Right'].some((k) => num(css(e)[`border${k}Width`]) > 0);
    for (const t of document.querySelectorAll('table:not([role="presentation"], [role="none"])')) {
      const cells = [...t.querySelectorAll('td, th')].filter((c) => c.closest('table') === t && css(c).display === 'table-cell' && drawn(c));
      if (!drawn(t) || !cells.length || ![t, ...t.rows, ...cells].some(lined)) continue;
      seen.add('control-padding');
      const at = box(t), sides = [v.cell_lo, v.cell_hi], ends = [v.cell_top_lo, v.cell_top_hi];
      const bad = cells.flatMap((c) => {
        const s = css(c), r = box(c);
        const flush = { left: r.left <= at.left + EDGE, right: r.right >= at.right - EDGE };
        return ['left', 'right', 'top', 'bottom'].map((side) => {
          const name = side[0].toUpperCase() + side.slice(1), n = num(s[`padding${name}`]);
          const bare = flush[side] && n === 0 && !edged(t) && !edged(c) && [t, c].every((e) => num(css(e)[`border${name}Width`]) === 0);
          const range = flush[side] === undefined ? ends : sides;
          return !bare && outside(n, ...range) ? `${px(n)} on the ${side}, outside ${range.join('–')} px` : null;
        }).filter(Boolean).slice(0, 1).map((why) => [c, why]);
      });
      if (bad.length) fault('control-padding', label(bad[0][0]), `pads its content ${bad[0][1]}, as a table cell${bad.length > 1 ? `, with ${bad.length - 1} more in ${label(t)}` : ''}`);
      labelled.push(...cells);
    }
    for (const icon of drawnIcons) {
      const holder = labelled.find((el) => el.contains(icon)), control = icon.closest(`${BUTTON}, a[href]`);
      if (!holder || (control && !control.contains(holder) && (control.matches(BUTTON) || edged(control)))) continue;
      const named = icons.labelOf(icon);
      if (!named || !holder.contains(named.near.el)) continue;
      if (outside(named.gap, v.inner_lo, v.inner_hi)) fault('control-padding', label(holder), `sets its icon ${px(named.gap)} from its label, outside ${v.inner_lo}–${v.inner_hi} px`);
    }
  }

  if (on('box-padding')) {
    const v = lines['box-padding'];
    const SMALL_BOX = `${BUTTON}, ${FIELD}, label, summary, option, mark, kbd, code, table, thead, tbody, tfoot, tr, td, th, [role="tab"], [role="option"], [role="menuitem"], [role="switch"], body, html`;
    const COMPACT = '[role="toolbar"], [role="tooltip"], [role="note"], [role="alert"], [role="status"], [popover]';
    const DIALOG = 'dialog, [role="dialog"], [role="alertdialog"]';
    const panelOf = (el) => {
      if (box(el).width >= contentWidth(el.parentElement) - EDGE) {
        const isBlock = main.contains(el) && el.matches('div, section, form, aside, [role="region"]') && el.querySelector('h1, h2');
        return isBlock && box(el).width >= lines['content-width'].floor - EDGE ? 'wide' : null;
      }
      return el.matches('section, aside, form, [role="region"]') && el.querySelector('h1, h2, h3') ? 'panel' : null;
    };
    const kindOf = (el) => (isPart(el, 'dialog') || el.matches(DIALOG) ? 'dialog' : isPart(el, 'card') ? 'card' : el.matches(COMPACT) ? 'compact' : panelOf(el));
    const RANGES = { dialog: [v.dialog_lo, v.dialog_hi], wide: [v.dialog_lo, v.dialog_hi], card: [v.card_lo, v.card_hi], panel: [v.card_lo, v.card_hi], compact: [v.compact_lo, v.compact_hi] };
    const held = new Map();
    for (const n of textNodes(document.body).filter((t) => !t.parentElement.closest('legend'))) {
      let e = n.parentElement;
      while (e && e !== document.body && !edged(e)) e = e.parentElement;
      if (!e || e === document.body) continue;
      if (!held.has(e)) held.set(e, []);
      held.get(e).push(n);
    }
    const isFlush = (el) => el.matches(LISTED) && [...el.parentElement.children].some((o) => o !== el && drawn(o) && (Math.abs(box(o).top - box(el).bottom) <= EDGE || Math.abs(box(o).bottom - box(el).top) <= EDGE));
    const LABEL_PARTS = 'span, b, strong, em, i, small, abbr, sup, sub, mark, br, wbr, img, picture, source, svg, svg *';
    const isPhrasingLink = (el) => el.matches('a[href]') && !el.querySelector(`:not(${LABEL_PARTS})`);
    const insets = new Map();
    for (const [el, nodes] of held) {
      const kind = kindOf(el);
      if (isWide(el) || el.matches(SMALL_BOX) || isPart(el, 'badge', 'tag') || /^inline$/.test(css(el).display) || isFlush(el)) continue;
      if (!kind && isPhrasingLink(el)) continue;  // ruling:R978-1
      const rects = nodes.flatMap(lineRects), textLines = lineCount(rects);
      if (!kind && (el.matches(`a[href], ${LISTED}`) ? textLines < 2 : textLines < 2 && box(el).width < contentWidth(el.parentElement) - EDGE)) continue;
      const s = css(el), b = box(el), t = union(rects);
      const spaces = spacesIn(el, t);
      if (nodes.some((n) => sideways(n.parentElement))) { delete spaces.left; delete spaces.right; }
      if (el.scrollHeight > el.clientHeight + EDGE && css(el).overflowY !== 'visible') { delete spaces.top; delete spaces.bottom; }
      if (!Object.keys(spaces).length) continue;
      seen.add('box-padding');
      const [lo, hi] = dense ? [v.dense_lo, v.dense_hi] : RANGES[kind] || [v.least, Infinity];
      const near = Object.entries(spaces).filter(([, n]) => n < lo - EDGE);
      const least = Math.min(...Object.values(spaces)), mid = b.left + b.width / 2, centred = rects.every((r) => Math.abs((r.left + r.right) / 2 - mid) <= EDGE);
      const what = `as ${dense ? 'a box in a dense view' : { dialog: 'a dialog', wide: 'a page-wide panel', card: 'a card', panel: 'a panel', compact: 'a compact box' }[kind] || 'a box'}`;
      if (near.length) fault('box-padding', label(el), `sets its text ${near.map(([side, n]) => `${px(n)} from its ${side} edge`).join(', ')}, under ${lo} px, ${what}`);
      else if (least > hi + EDGE && !centred) fault('box-padding', label(el), `sets its text ${px(least)} from its nearest edge, over ${hi} px, ${what}`);
      if (kind && !centred) {
        const pictures = [...el.querySelectorAll(IMAGE)].filter((e) => isPicture(e) && drawn(e)).map((e) => box(e).left - b.left - num(s.borderLeftWidth)).filter((n) => n > EDGE);
        if (spaces.left !== undefined) insets.set(el, [kind, Math.round(Math.min(spaces.left, ...pictures))]);
      }
    }
    for (const kind of Object.keys(RANGES)) {
      const own = [...insets].filter(([, [k]]) => k === kind), count = {};
      for (const [, [, n]] of own) count[n] = (count[n] || 0) + 1;
      const usual = +Object.keys(count).sort((a, b) => count[b] - count[a])[0];
      for (const [el, [, n]] of own) if (Math.abs(n - usual) > EDGE) fault('box-padding', label(el), `pads its side ${px(n)}, where the page's other boxes of its kind take ${px(usual)}`);
    }
  }

  if (on('gutter-width')) {
    const v = lines['gutter-width'];
    for (const p of all) {
      const s = css(p), grid = /grid/.test(s.display);
      if (!(grid || (/flex/.test(s.display) && /^row/.test(s.flexDirection))) || !drawn(p) || p.closest('nav, [role="navigation"], [role="toolbar"], table') || (banner && banner.contains(p))) continue;
      const kids = flowKids(p);
      if (kids.length < 2 || !kids.every(isColumn)) continue;
      const gaps = [], held = new Map(kids.map((k) => {
        const b = box(k), t = edged(k) || isPicture(k) ? b : insetByPadding(k);
        return [k, { left: lineOn(k, 'Left') ? b.left : t.left, right: lineOn(k, 'Right') ? b.right : t.right }];
      }));
      for (const a of kids) {
        const right = rightOf(a, kids);
        if (right && !['left', 'right'].some((side) => autoMargin(a, side) || autoMargin(right, side))) gaps.push(held.get(right).left - held.get(a).right);
      }
      if (!gaps.length || gaps.every((g) => g <= EDGE)) continue;
      seen.add('gutter-width');
      const least = Math.min(...gaps), most = Math.max(...ungrouped(gaps));
      const wordless = kids.filter((k) => !textBoxes(k).length).length, pictures = wordless === kids.length;
      const like = (pictures || !wordless) && kids.every((k) => k === kids[0] || sameKind(kids[0], k));
      const range = pictures ? [v.pictures, Infinity] : like ? (vw < v.under ? [v.phone_lo, v.phone_hi] : [v.like_lo, v.like_hi]) : [v.unlike_lo, v.unlike_hi];
      if (!grid && most - least > EDGE) fault('gutter-width', label(p), `sets its ${kids.length} columns ${px(least)} to ${px(most)} apart, not one gutter`);
      else if (outside(least, ...range)) fault('gutter-width', label(p), `sets its ${kids.length} ${pictures ? 'pictures' : like ? 'like columns' : 'unlike columns'} ${px(least)} apart, ${range[1] === Infinity ? `under ${range[0]} px` : `outside ${range.join('–')} px`}`);
    }
  }

  if (on('text-tracks')) {
    const PANE = 'nav, aside, [role="navigation"], [role="complementary"]';
    const PICTURE_SHARE = 0.5; // guess, #824 ruling:R824-2
    const textBlocksOf = once((k) => {
      if (k.matches(PANE)) return null;
      const tall = box(k).height;
      const beside = [...k.querySelectorAll(IMAGE)].filter(isPicture).concat(...k.querySelectorAll(PANE));
      if (beside.some((e) => drawn(e) && box(e).height > tall * PICTURE_SHARE)) return null;
      const nodes = textNodes(k);
      const wrapped = nodes.filter((n) => {
        const b = blockOf(n.parentElement);
        return !b.closest('table, h1, h2, h3, h4, h5, h6') && !edgedBelow(b, k.parentElement) && lineCount(textBoxes(b)) > 1;
      });
      return mostOf(wrapped, nodes) ? [...new Set(wrapped.map((n) => blockOf(n.parentElement)))] : null;
    });
    const tracksOf = once((p) => {
      const s = css(p);
      if (!/grid/.test(s.display)) return [];
      const sizes = s.gridTemplateColumns.replace(/\[[^\]]*\]/g, ' ').trim().split(/\s+/).map(parseFloat).filter((size) => size !== 0), gap = num(s.columnGap), n = sizes.length;
      if (sizes.some(Number.isNaN)) return [];
      const free = contentWidth(p) - sizes.reduce((a, b) => a + b) - gap * (n - 1);
      const [lead, between] = { center: [free / 2, 0], end: [free, 0], 'flex-end': [free, 0], 'space-between': [0, free / (n - 1 || 1)],
        'space-around': [free / n / 2, free / n], 'space-evenly': [free / (n + 1), free / (n + 1)] }[s.justifyContent.replace(/^(safe|unsafe) /, '')] || [0, 0];
      let at = lead;
      return sizes.map((size) => { const start = at; at += size + gap + between; return { start, end: start + size }; });
    });
    const spanOf = (k) => {
      const [from, to] = [css(k).gridColumnStart, css(k).gridColumnEnd];
      const spans = /^span (\d+)/.exec(to) || /^span (\d+)/.exec(from);
      return spans ? Number(spans[1]) : Number(to) > Number(from) && Number(from) > 0 ? to - from : 1;
    };
    const iconSet = new Set(drawnIcons);
    const isGlyphed = (e) => !e.childNodes.length && ['::before', '::after'].some((side) => /^"\s*[^"\s]/.test(getComputedStyle(e, side).content));
    const shownPart = (rect, from, position) => {
      let { left, right, top, bottom } = rect;
      for (let e = from; e && e !== document.body; e = e.parentElement) {
        const s = css(e);
        if (position === 'absolute' && s.position === 'static') continue;
        position = s.position;
        const b = box(e);
        if (s.overflowX !== 'visible') { left = Math.max(left, b.left + num(s.borderLeftWidth)); right = Math.min(right, b.right - num(s.borderRightWidth)); }
        if (s.overflowY !== 'visible') { top = Math.max(top, b.top + num(s.borderTopWidth)); bottom = Math.min(bottom, b.bottom - num(s.borderBottomWidth)); }
      }
      return { left, right, top, bottom };
    };
    const markerOf = (e) => {
      const at = (window.__vaultMarkers || new Map()).get(e);
      if (!at || !drawn(e)) return [];
      const b = box(e);
      return [{ holder: e, rect: shownPart({ left: b.left + at.left, right: b.left + at.right, top: b.top + at.top, bottom: b.top + at.bottom }, e, 'static') }];
    };
    const marksOf = once((k) => {
      const words = textNodes(k).flatMap((n) => rectsOf(n).map((r) => ({ holder: n.parentElement, rect: shownPart(r, n.parentElement, 'static') })));
      const shapes = [...k.querySelectorAll('*')]
        .filter((e) => drawn(e) && !e.parentElement.closest('svg') && (isPicture(e) || edged(e) || iconSet.has(e) || isGlyphed(e)))
        .map((e) => ({ holder: e.parentElement, rect: shownPart(box(e), e.parentElement, css(e).position) }));
      const markers = [k, ...k.querySelectorAll('*')].flatMap(markerOf);
      return words.concat(shapes, markers).filter(({ rect: r }) => r.right > r.left && r.bottom > r.top && r.right > EDGE && r.left < vw - EDGE);
    });
    for (const p of all) {
      if (!drawn(p) || p.closest('nav, [role="navigation"]') || sideways(p)) continue;
      const kids = flowKids(p);
      if (kids.filter(textBlocksOf).length < 2) continue;
      const rtl = css(p).direction === 'rtl', endSide = rtl ? 'Left' : 'Right';
      const inkAcross = (k) => union([...textBlocksOf(k).map(insetByPadding), ...marksOf(k).map((m) => m.rect)]);
      const unusedIn = (k) => {
        const tracks = tracksOf(p), b = box(k), inner = insetByPadding(p);
        const from = (x) => (rtl ? inner.right - x : x - inner.left);
        const first = tracks.findIndex((t) => t.end > from(rtl ? b.right : b.left) + EDGE);
        const reached = tracks.findIndex((t) => t.end >= from(rtl ? b.left : b.right) - EDGE);
        const endTrack = tracks[Math.max(reached, first < 0 ? -1 : Math.min(first + spanOf(k), tracks.length) - 1)];
        const end = endTrack ? (rtl ? inner.right - endTrack.end : inner.left + endTrack.end) : rtl ? b.left : b.right;
        const side = endSide.toLowerCase(), blocks = textBlocksOf(k);
        const roomPast = (edge, holder) => {
          let room = Math.abs(end - edge);
          for (let e = holder; ; e = e.parentElement) {
            const pad = num(css(e)[`padding${endSide}`]), content = insetByPadding(e)[side];
            const into = rtl ? content - edge : edge - content;
            room -= pad - Math.min(pad, Math.max(0, into)) + num(css(e)[`border${endSide}Width`]);
            if (e === k) return room;
          }
        };
        const besideText = marksOf(k).filter((m) => blocks.some((block) => beside(m.rect, box(block))));
        return Math.max(0, Math.min(...blocks.map((block) => roomPast(insetByPadding(block)[side], block)), ...besideText.map((m) => roomPast(m.rect[side], m.holder))));
      };
      for (const a of kids.filter(textBlocksOf)) {
        const b = rightOf(a, kids);
        if (!b || !textBlocksOf(b)) continue;
        seen.add('text-tracks');
        const row = union(kids.filter((k) => textBlocksOf(k) && vOverlap(box(a), box(k))).map(inkAcross));
        const margin = rtl ? vw - row.right : row.left, gap = inkAcross(b).left - inkAcross(a).right;
        const [unused, loose] = [a, b].map((k) => [unusedIn(k), k]).sort((x, y) => y[0] - x[0])[0];
        const wide = gap > margin + EDGE;
        if (wide || unused > EDGE) fault('text-tracks', `${label(a)} and ${label(b)}`, `sets their content ${px(gap)} apart, ${wide ? 'over the' : 'against a'} ${px(margin)} side margin, with ${px(unused)} of the track of ${label(loose)} unused`);
      }
    }
  }

  if (on('side-margin')) {
    const v = lines['side-margin'];
    const [lo, hi] = vw < v.small ? [v.phone_lo, v.phone_hi] : vw < v.wide ? [v.tablet_lo, v.tablet_hi] : [v.desk, Infinity];
    const rails = [...navs, ...asides].filter((e) => drawn(e) && isRail(box(e)));
    const centred = (el) => {
      for (let e = el; e && e !== document.body; e = e.parentElement) {
        const sides = ['left', 'right'].map((side) => e.computedStyleMap().get(`padding-${side}`)?.toString() || '');
        if (sides[0] === sides[1] && /(calc|min|max|clamp)\(.*%/.test(sides[0])) return true;
        const p = e.parentElement, room = insetByPadding(p), group = /flex|grid/.test(css(p).display) ? flowKids(p) : [e];
        const free = (side, margin) => side - (autoMargin(e, margin) ? 0 : num(css(e)[margin === 'left' ? 'marginLeft' : 'marginRight']));
        for (const u of [box(e), union(group.map(box))].filter(Boolean)) {
          const left = free(u.left - room.left, 'left'), right = free(room.right - u.right, 'right');
          if (left > EDGE && Math.abs(left - right) <= 2 * EDGE) return true;
        }
      }
      return false;
    };
    for (const region of new Set([banner, main, footer])) {
      if (!region || !drawn(region) || (region !== main && isRail(box(region)))) continue;
      const own = (e) => !(region === main && [banner, footer].some((o) => o && o !== region && o.contains(e))) && !rails.some((r) => r !== region && r.contains(e)) &&
        !(pinned(e) && region.contains(pinned(e)) && pinned(e) !== region && isOverlay(e)) && !sideways(e);
      const texts = textNodes(region).filter((n) => own(n.parentElement));
      const controls = [...region.querySelectorAll(`${BUTTON}, ${FIELD}, a[href]`)].filter((e) => drawn(e) && own(e) && (e.matches(FIELD) || edged(e)));
      const inks = [...texts.flatMap((n) => rectsOf(n).map((r) => [n.parentElement, r])), ...controls.map((e) => [e, box(e)])].filter(([, r]) => r.right > 0 && r.left < vw && r.bottom + scrollY > 0);
      if (!inks.length) continue;
      seen.add('side-margin');
      const left = inks.reduce((a, b) => (b[1].left < a[1].left ? b : a)), right = inks.reduce((a, b) => (b[1].right > a[1].right ? b : a));
      for (const [side, el, n] of [['left', left[0], left[1].left], ['right', right[0], vw - right[1].right]]) {
        if (n < lo - EDGE) fault('side-margin', label(el), `sits ${px(n)} from the viewport's ${side} edge, under ${lo} px`);
      }
      if (hi === Infinity || rails.length || panesBeside(region).length) continue;
      const starts = texts.map((n) => blockOf(n.parentElement, region)).map((e) => [e, insetByPadding(e).left])
        .concat([...region.querySelectorAll('*')].filter((e) => drawn(e) && !isWide(e) && (isPicture(e) || edged(e))).map((e) => [e, box(e).left]));
      const [first, at] = starts.reduce((a, b) => (b[1] < a[1] ? b : a));
      if (at > hi + EDGE && !centred(first)) fault('side-margin', label(first), `starts its content ${px(at)} from the viewport's left edge, over ${hi} px`);
    }
  }

  if (on('column-span') && vw >= lines['column-span'].from) {
    const v = lines['column-span'], c = lines['content-width'];
    const holder = holderOf(main), across = union([insetByPadding(holder), ...panesBeside(main).map(box)]);
    const page = Math.min(Math.max(across.right - across.left, c.floor), c.default), cap = page * v.text / v.whole;
    const items = likeItems(main), inItem = (el) => items.some((i) => i.contains(el));
    const m = mainBox();
    const wide = (el, r, what) => {
      seen.add('column-span');
      if (r.right - r.left > Math.max(cap, brief.page === 'reading' ? c.reading : 0) + EDGE) fault('column-span', label(el), `spans ${px(r.right - r.left)} with ${what}, past ${v.text} of ${v.whole} columns of a ${px(page)} page`);
    };
    for (const p of main.querySelectorAll('p, div, section')) {
      if (!isParagraph(p) || !drawn(p) || p.closest(`${LISTED}, table, form`) || inItem(p) || asides.some((a) => a.contains(p))) continue;
      if (linesOf(p) > shortLines) wide(p, union(textBoxes(p)), 'running text');
    }
    for (const f of main.querySelectorAll('form')) {
      const fields = [...f.querySelectorAll(FIELD)].filter(drawn);
      if (fields.length > 1 && rowsOf(fields).length > 1) wide(f, union(fields.map(box)), "a form's fields");
    }
    const side = m ? asides.filter((a) => drawn(a) && !isOverlay(a) && beside(box(a), m)) : [];
    if (side.length === 1) {
      const a = box(side[0]), gap = Math.max(0, a.left - m.right, m.left - a.right), beyond = m.right - m.left;
      const shares = [a.width / (a.width + beyond), (a.width + gap) / (a.width + beyond + 2 * gap)];
      seen.add('column-span');
      const slack = EDGE / beyond;
      if (!shares.some((share) => share >= v.side_lo / v.side_of - slack && share <= v.side_hi / v.side_of + slack)) fault('column-span', label(side[0]), `takes ${(shares[1] * v.whole).toFixed(1)} of ${v.whole} columns beside the main content, not ${v.side_lo} to ${v.side_hi}`);
    }
    for (const [p, sibs] of byParentOf(items)) {
      for (const row of rowsOf(sibs.filter((i) => drawn(i) && isColumn(i))).filter((r) => r.length > 1)) {
        seen.add('column-span');
        const widths = row.map((i) => box(i).width), least = Math.min(...widths), most = Math.max(...widths);
        if (most - least > EDGE) fault('column-span', label(p), `gives its ${row.length} like items ${px(least)} to ${px(most)} each in one row, not an equal share`);
      }
    }
  }
"""

LANGUAGES_JS = r"""
() => {
  const plain = (href) => href.split('#')[0];
  const here = new Map([[plain(location.href), null]]);
  for (const el of document.querySelectorAll('link[rel~="alternate" i][hreflang], a[hreflang]')) {
    const lang = el.hreflang, url = plain(el.href);
    if (!url || /^x-default$/i.test(lang) || here.has(url)) continue;
    const { protocol, host } = new URL(url), far = protocol !== location.protocol || host !== location.host;
    if (far && el.localName === 'a') continue;
    here.set(url, { lang, url, far });
  }
  return { own: document.documentElement.lang, others: [...here.values()].filter(Boolean) };
}
"""

STATUS_JS = "() => performance.getEntriesByType('navigation')[0]?.responseStatus || 0"

WORDS_JS = (
    r"(EDGE) => {"
    + loads.HEAD_JS
    + r"""
  const UNSPACED = /[\p{sc=Han}\p{sc=Hiragana}\p{sc=Katakana}\p{sc=Hangul}\p{sc=Thai}\p{sc=Lao}\p{sc=Khmer}\p{sc=Myanmar}]/u;
  const blockOf = (el) => { let e = el; while (e !== document.body && /^(inline|contents|ruby)$/.test(getComputedStyle(e).display)) e = e.parentElement; return e; };
  const range = document.createRange(), out = new Map();
  let held = false;
  const glyph = (n, i) => { range.setStart(n, i); range.setEnd(n, i + 1); return [...range.getClientRects()].pop(); };
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walk.nextNode(); n; n = walk.nextNode()) {
    const el = n.parentElement;
    if (!/\S/.test(n.data) || el.closest('svg, pre, code, kbd, samp, script, style') || !drawn(el)) continue;
    const block = blockOf(el), s = getComputedStyle(block);
    held = true;
    if (out.has(block)) continue;
    const hyphenates = getComputedStyle(el).hyphens === 'auto' && !!el.closest('[lang]')?.lang;
    const room = block.clientWidth - parseFloat(s.paddingLeft) - parseFloat(s.paddingRight);
    for (const m of n.data.matchAll(/[\p{L}\p{M}\p{N}]+/gu)) {
      if (m[0].length < 3 || UNSPACED.test(m[0])) continue;
      range.setStart(n, m.index);
      range.setEnd(n, m.index + m[0].length);
      const rects = [...range.getClientRects()].filter((r) => r.width > 0);
      const [start, end] = rects.length > 1 ? [m.index + 1, m.index + m[0].length - 1].map((i) => glyph(n, i)) : [];
      const broken = !!start && end.top > (start.top + start.bottom) / 2;
      if (broken && !hyphenates) out.set(block, [m[0], 'breaks']);
      else if (!broken && rects.length && room > 0 && Math.max(...rects.map((r) => r.width)) > room + EDGE) out.set(block, [m[0], 'overflows']);
      if (out.has(block)) break;
    }
  }
  return { held, faults: [...out].map(([block, [word, how]]) => ({ subject: label(block), word, how })) };
}
"""
)


def space_faults(wide, narrow, v, *, edge):
    out, seen, on_phone = [], False, {s["key"]: s for s in narrow}
    for space in wide:
        desk, there = space["n"], on_phone.get(space["key"])
        if desk < v["from"] or there is None:
            continue
        seen = True
        phone = there["n"]
        if desk * v["least"] - edge <= phone <= desk * v["most"] + edge:
            continue
        out.append(
            {
                "kind": "large-spaces",
                "subject": there["subject"],
                "detail": f"{space['said'].format(phone)}, {phone / desk * 100:.0f}% of the {desk} px at desktop width, not {v['least'] * 100:g}–{v['most'] * 100:g}%",
            }
        )
    return out, seen


def word_faults(found, lang):
    said = {
        "breaks": "breaks {} across lines with no hyphen",
        "overflows": "is narrower than its longest word, {}",
    }
    return [
        {
            "kind": "translated-column",
            "subject": f["subject"],
            "detail": f"{said[f['how']].format(repr(f['word']))}, in {lang}",
        }
        for f in found["faults"]
    ]
