# guess, #947
MEASURES = {
    "iconMost": 48,
    "aspectMost": 2,
    "reach": 2,
    "edge": 1,
}

ICONS_JS = r"""
const iconHelpers = ({ logo, iconMost, aspectMost, reach, edge }) => {
  const css = (el) => getComputedStyle(el);
  const box = (el) => el.getBoundingClientRect();
  const px = (value) => parseFloat(value) || 0;
  const isSvg = (el) => el.localName === 'svg';
  const { clippedAway } = clipTests({ flatHides: false });
  const drawn = (el) => {
    if (!el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return false;
    const r = box(el);
    return r.width > 0 && r.height > 0;
  };

  const fontIcon = (el) => el.children.length === 0 && /icon|symbol/i.test(el.className && el.className.baseVal === undefined ? el.className : '') && el.closest('a, button, [role=button], [role=tab], label, li');
  const all = [...document.querySelectorAll('svg, img, [data-icon], [class*=icon], [class*=symbol]')].filter((el) => {
    if (isSvg(el)) {
      if (el.parentElement && el.parentElement.closest('svg')) return false;
    } else if (el.tagName === 'IMG') {
      if (!el.closest('a, button, [role=button], [role=tab]')) return false;
    } else if (!el.hasAttribute('data-icon') && !fontIcon(el)) return false;
    return drawn(el);
  });
  const words = (...texts) => texts.filter(Boolean).join(' ').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  const nameOf = (el) => {
    const svg = isSvg(el);
    const use = svg ? [...el.querySelectorAll('use')].map((u) => u.getAttribute('href') || u.getAttribute('xlink:href')).join(' ') : '';
    const title = svg ? (el.querySelector('title') || {}).textContent : '';
    const cls = typeof el.className === 'string' ? el.className : el.getAttribute('class');
    const text = !svg && el.tagName !== 'IMG' ? el.textContent : '';
    return words(cls, el.getAttribute('data-icon'), el.getAttribute('aria-label'), title, use, el.getAttribute('src'), el.getAttribute('alt'), text);
  };

  const scaleOf = (el) => {
    let by = 1;
    for (let at = el; at; at = at.parentElement) {
      const cs = css(at);
      if (cs.transform !== 'none') { const m = new DOMMatrix(cs.transform); by *= Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)); }
      if (cs.scale !== 'none') { const [x, y = x] = cs.scale.split(/\s+/).map(Number); by *= Math.sqrt(Math.abs(x * y)); }
    }
    return by;
  };
  const laidOut = (el) => {
    const cs = css(el);
    if (!isSvg(el) && el.tagName !== 'IMG') return { w: px(cs.fontSize), h: px(cs.fontSize) };
    let w = px(cs.width), h = px(cs.height);
    if (cs.boxSizing === 'border-box') {
      w -= px(cs.paddingLeft) + px(cs.paddingRight) + px(cs.borderLeftWidth) + px(cs.borderRightWidth);
      h -= px(cs.paddingTop) + px(cs.paddingBottom) + px(cs.borderTopWidth) + px(cs.borderBottomWidth);
    }
    const view = isSvg(el) && el.viewBox.baseVal;
    if (!view || !view.width || !view.height || el.getAttribute('preserveAspectRatio') === 'none') return { w, h };
    const by = Math.min(w / view.width, h / view.height);
    return { w: view.width * by, h: view.height * by };
  };
  const drawing = (el) => {
    const { w, h } = laidOut(el), by = scaleOf(el);
    return { w: w * by, h: h * by };
  };
  const sizeOf = (el) => { const { w, h } = drawing(el); return Math.max(w, h); };

  const NOT_OF_THE_SET = /\b(logo|logotype|wordmark|flags?|avatar)\b/;
  const glyph = (el) => {
    if (el.children.length) return false;
    if (/icon|symbol|awesome|glyph/i.test(css(el).fontFamily)) return true;
    if (/[\p{L}\p{N}]/u.test(el.textContent)) return false;
    return /\S/.test(el.textContent) || ['::before', '::after'].some((side) => /^"[^"]/.test(getComputedStyle(el, side).content));
  };
  const pictures = all.filter((el) => isSvg(el) || glyph(el));
  const interfaceIcons = () => all.filter((el) => {
    if (el.tagName === 'IMG' ? !/\.svg\b|^data:image\/svg/i.test(el.currentSrc || el.src) : !isSvg(el) && !glyph(el)) return false;
    if ((logo && el.closest(logo)) || NOT_OF_THE_SET.test(nameOf(el))) return false;
    const { w, h } = drawing(el);
    return Math.min(w, h) > 0 && Math.max(w, h) <= iconMost && Math.max(w, h) <= aspectMost * Math.min(w, h);
  });

  const SHAPES = 'path, circle, rect, line, polyline, polygon, ellipse';
  const DEFINITIONS = 'defs, symbol, clipPath, mask, marker, pattern';
  const attribute = (prop) => prop.replace(/[A-Z]/g, (c) => `-${c.toLowerCase()}`);
  const setter = (el, prop, top) => {
    for (let at = el; at && at !== top; at = at.parentElement) {
      if (at.hasAttribute(attribute(prop)) || at.style[prop]) return at;
      if (!at.parentElement || css(at)[prop] !== css(at.parentElement)[prop]) return at;
    }
    return null;
  };
  const areaScale = (el) => { const m = el.getCTM && el.getCTM(); return m ? Math.sqrt(Math.abs(m.a * m.d - m.b * m.c)) : 1; };
  const shapesOf = (svg) => {
    const out = [...svg.querySelectorAll(SHAPES)].filter((el) => !el.closest(DEFINITIONS))
      .map((el) => ({ el, use: null, get: (prop) => css(el)[prop], scale: areaScale(el) }));
    for (const use of svg.querySelectorAll('use')) {
      if (use.closest(DEFINITIONS)) continue;
      const href = use.getAttribute('href') || use.getAttribute('xlink:href') || '';
      const target = href.startsWith('#') && document.getElementById(href.slice(1));
      if (!target) { out.push({ el: use, use, get: (prop) => css(use)[prop], scale: areaScale(use) }); continue; }
      const view = target.viewBox && target.viewBox.baseVal;
      const { w, h } = laidOut(svg);
      const own = svg.viewBox.baseVal;
      const by = view && view.width && !(own && own.width) ? Math.min(w / view.width, h / view.height) : 1;
      const shapes = target.matches(SHAPES) ? [target] : [...target.querySelectorAll(SHAPES)].filter((el) => {
        const held = el.parentElement.closest(DEFINITIONS);
        return !held || held === target || !target.contains(held);
      });
      for (const el of shapes) {
        out.push({ el, use, target, get: (prop) => css(setter(el, prop, target.parentElement) ? el : use)[prop], scale: areaScale(use) * by });
      }
    }
    return out;
  };
  const strokesOf = (svg) => shapesOf(svg)
    .filter(({ get }) => get('stroke') !== 'none' && px(get('strokeWidth')) > 0 && parseFloat(get('strokeOpacity')) !== 0)
    .map((shape) => ({ ...shape, scale: shape.get('vectorEffect') === 'non-scaling-stroke' ? 1 : shape.scale }));

  const CONTROL = 'a, button, label, summary, [role=button], [role=link], [role=tab], [role=menuitem], [role=option]';
  const BUTTON = 'button, [role=button]';
  const BOUND = `${CONTROL}, li, p, td, th, dt, dd, h1, h2, h3, h4, h5, h6, figure, article, section, main, nav, form, body`;
  const range = document.createRange();
  const linesIn = (holder, beside) => {
    const out = [];
    const walk = document.createTreeWalker(holder, NodeFilter.SHOW_TEXT);
    for (let t = walk.nextNode(); t; t = walk.nextNode()) {
      const el = t.parentElement, button = el.closest(BUTTON);
      if (!/\p{L}/u.test(t.data) || beside.contains(t) || pictures.some((icon) => icon.contains(t))) continue;
      if ((button && !button.contains(beside)) || !drawn(el) || clippedAway(el)) continue;
      range.selectNodeContents(t);
      for (const r of range.getClientRects()) {
        if (r.width <= 0) continue;
        const tall = px(css(el).lineHeight) || r.height, mid = (r.top + r.bottom) / 2;
        out.push({ el, tall, left: r.left, right: r.right, top: mid - tall / 2, bottom: mid + tall / 2 });
      }
    }
    return out;
  };
  const labelOf = (lead) => {
    const at = box(lead);
    const level = (l) => Math.min(l.bottom, at.bottom) - Math.max(l.top, at.top) > edge;
    for (let holder = lead.parentElement; holder; holder = holder.parentElement) {
      const lines = linesIn(holder, lead);
      if (lines.length) {
        const sides = {
          left: lines.filter((l) => l.right <= at.left + edge).map((l) => ({ ...l, gap: at.left - l.right })),
          right: lines.filter((l) => l.left >= at.right - edge).map((l) => ({ ...l, gap: l.left - at.right })),
        };
        const [near] = [...sides.left, ...sides.right].filter(level).sort((a, b) => a.gap - b.gap);
        if (!near || near.gap > reach * at.width) return null;
        const side = sides.right.includes(near) ? 'right' : 'left';
        const start = css(holder).direction === 'rtl' ? 'right' : 'left';
        const column = { left: near.left, right: near.right }, block = new Set([near]);
        for (let grew = true; grew;) {
          grew = false;
          for (const l of sides[side]) {
            if (block.has(l) || l.left >= column.right || l.right <= column.left) continue;
            block.add(l);
            column.left = Math.min(column.left, l.left);
            column.right = Math.max(column.right, l.right);
            grew = true;
          }
        }
        const rows = [...block].sort((a, b) => a.top - b.top);
        return {
          holder, near, first: rows[0], gap: near.gap,
          top: rows[0].top, bottom: Math.max(...rows.map((l) => l.bottom)),
          leads: !sides[start].some(level),
        };
      }
      if (holder.matches(BOUND)) return null;
    }
    return null;
  };

  return { all, isSvg, drawn, nameOf, sizeOf, interfaceIcons, scaleOf, shapesOf, strokesOf, setter, attribute, labelOf, CONTROL };
};
"""

GROWTH_JS = r"""
({ logo, asked, ...measures }) => {
  const icons = iconHelpers({ logo, ...measures });
  const everything = [...document.querySelectorAll('*')];
  const place = new Map(everything.map((el, i) => [el, i]));
  const label = %LABEL%;
  const read = (icon, text) => ({ size: icons.sizeOf(icon), text: parseFloat(getComputedStyle(text).fontSize) });
  if (asked) {
    return asked.map(([icon, text]) => {
      const [a, b] = [everything[icon], everything[text]];
      return a && b && icons.drawn(a) ? read(a, b) : null;
    });
  }
  return icons.interfaceIcons().flatMap((icon) => {
    const beside = icons.labelOf(icon);
    if (!beside && !icon.closest(icons.CONTROL)) return [];
    const text = beside ? beside.near.el : document.body;
    return [{ at: [place.get(icon), place.get(text)], subject: label(icon), of: beside ? 'its label' : "the page's text", ...read(icon, text) }];
  });
}
"""


def growth_faults(base, sized, *, size, slack):
    out = []
    for was, now in zip(base, sized, strict=True):
        if now is None:
            continue
        icon, text = now["size"] / was["size"], now["text"] / was["text"]
        if icon < text * (1 - slack):
            out.append(
                {
                    "kind": "icon-grow",
                    "subject": was["subject"],
                    "detail": f"grows to {round(icon * 100)}% ({was['size']:.4g} to {now['size']:.4g} px) where {was['of']} grows to {round(text * 100)}%, with text at {size * 100:g}%",
                }
            )
    return out
