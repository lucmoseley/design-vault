import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

page_reading = siblings.load(HERE, "page-reading.py")

# guess, #947
MEASURES = {
    "iconMost": 48,
    "aspectMost": 2,
    "reach": 2,
    "edge": 1,
}

ICONS_JS = (
    r"""
const iconHelpers = ({ logo, iconMost, aspectMost, reach, edge, clips = clipTests({ flatHides: false }) }) => {
  const css = (el) => getComputedStyle(el);
  const box = (el) => el.getBoundingClientRect();
  const px = (value) => parseFloat(value) || 0;
  const isSvg = (el) => el.localName === 'svg';
  const { clippedAway } = clips;
"""
    + page_reading.LAID_OUT_JS
    + r"""
  const fontIcon = (el) => el.children.length === 0 && /icon|symbol/i.test(el.className && el.className.baseVal === undefined ? el.className : '') && el.closest('a, button, [role=button], [role=tab], label, li');
  const all = [...document.querySelectorAll('svg, img, [data-icon], [class*=icon], [class*=symbol]')].filter((el) => {
    if (isSvg(el)) {
      if (el.parentElement && el.parentElement.closest('svg')) return false;
    } else if (el.tagName === 'IMG') {
      if (!el.closest('a, button, [role=button], [role=tab]')) return false;
    } else if (!el.hasAttribute('data-icon') && !fontIcon(el)) return false;
    return laidOut(el);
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
  const masked = (el) => !isSvg(el) && !el.childNodes.length && css(el).maskImage !== 'none';
  const boxSize = (el) => {
    const cs = css(el);
    if (!isSvg(el) && el.tagName !== 'IMG' && !masked(el)) return { w: px(cs.fontSize), h: px(cs.fontSize) };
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
    const { w, h } = boxSize(el), by = scaleOf(el);
    return { w: w * by, h: h * by };
  };
  const sizeOf = (el) => { const { w, h } = drawing(el); return Math.max(w, h); };

  const NOT_OF_THE_SET = /\b(logo|logotype|wordmark|avatar)\b/;
  const FLAG = /\bflags?\b/;
  const ICON_FONT = /icon|symbol|awesome|glyph/i;
  const SIDES = ['::before', '::after'];
  const sideGlyph = (el) => !el.childNodes.length && SIDES.some((side) => {
    const cs = getComputedStyle(el, side);
    return /^"[^"]/.test(cs.content) && ICON_FONT.test(cs.fontFamily);
  });
  const glyph = (el) => {
    if (el.children.length) return false;
    if (ICON_FONT.test(css(el).fontFamily)) return true;
    if (/[\p{L}\p{N}]/u.test(el.textContent)) return false;
    return /\S/.test(el.textContent) || SIDES.some((side) => /^"[^"]/.test(getComputedStyle(el, side).content));
  };
  const svgFile = (el) => el.tagName === 'IMG' && /\.svg\b|^data:image\/svg/i.test(el.currentSrc || el.src);
  const drawings = [...document.querySelectorAll('svg, img, i, span, [data-icon], [class*=icon], [class*=symbol]')].filter((el) => {
    if (all.includes(el)) return isSvg(el) || svgFile(el) || glyph(el) || masked(el);
    const icon = svgFile(el) ? el.closest('label, li') : sideGlyph(el) || (/icon/i.test(el.getAttribute('class') || '') && masked(el));
    return icon && laidOut(el);
  });
  const pictures = drawings.filter((el) => el.tagName !== 'IMG');
  const colours = (svg) => new Set(shapesOf(svg).flatMap(({ get }) => [get('fill'), get('stroke')]).filter((v) => v !== 'none'));
  const bareSvg = (el) => isSvg(el) && !el.hasAttribute('viewBox') && !el.querySelector('use') && !el.closest(CONTROL) && sizeOf(el) <= iconMost;
  const legendKey = (el) => {
    if (!bareSvg(el)) return false;
    const row = [el.parentElement.parentElement, el.parentElement].find((at) => at && at !== document.body && at !== document.documentElement);
    return Boolean(row) && drawings.some((other) => other !== el && bareSvg(other) && row.contains(other));
  };
  const smallDrawings = () => drawings.filter((el) => {
    const name = nameOf(el);
    if ((logo && el.closest(logo)) || NOT_OF_THE_SET.test(name)) return false;
    if (FLAG.test(name) && (el.tagName === 'IMG' || (isSvg(el) && colours(el).size > 1))) return false;
    const { w, h } = drawing(el);
    return Math.min(w, h) > 0 && Math.max(w, h) <= iconMost && Math.max(w, h) <= aspectMost * Math.min(w, h);
  });
  const interfaceIcons = () => smallDrawings().filter((el) => !legendKey(el));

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
  const turnedBy = (el, top) => {
    let by = 1;
    for (let at = el; at && at !== top; at = at.parentElement) {
      const { transform } = css(at), list = at.transform && at.transform.baseVal;
      const written = list && list.numberOfItems ? [...list].map(({ matrix }) => matrix) : [];
      for (const m of transform === 'none' ? written : [new DOMMatrix(transform)]) by *= Math.sqrt(Math.abs(m.a * m.d - m.b * m.c));
    }
    return by;
  };
  const usedShapes = (use, { frame, scale, inherited, depth }) => {
    const href = use.getAttribute('href') || use.getAttribute('xlink:href') || '';
    const target = href.startsWith('#') && document.getElementById(href.slice(1));
    if (!target || depth > 4) return [{ el: use, use, get: inherited, scale }];
    const view = target.viewBox && target.viewBox.baseVal;
    const along = (side) => (use.hasAttribute(side) ? use[side].baseVal.value : frame[side]);
    const by = view && view.width && view.height ? Math.min(along('width') / view.width, along('height') / view.height) : 1;
    const inner = view && view.width ? { width: view.width, height: view.height } : frame;
    const held = [target, ...target.querySelectorAll('*')].filter((el) => {
      if (el === target) return true;
      const inside = el.parentElement.closest(DEFINITIONS);
      return !inside || inside === target || !target.contains(inside);
    });
    return held.flatMap((el) => {
      const get = (prop) => (setter(el, prop, target.parentElement) ? css(el)[prop] : inherited(prop));
      const at = scale * by * turnedBy(el, target.parentElement);
      if (el.matches(SHAPES)) return [{ el, use, target, get, scale: at }];
      return el.localName === 'use' ? usedShapes(el, { frame: inner, scale: at, inherited: get, depth: depth + 1 }) : [];
    });
  };
  const shapesOf = (svg) => {
    const own = svg.viewBox.baseVal, laid = boxSize(svg);
    const frame = own && own.width ? { width: own.width, height: own.height } : { width: laid.w, height: laid.h };
    return [...svg.querySelectorAll(`${SHAPES}, use`)].filter((el) => !el.closest(DEFINITIONS)).flatMap((el) => {
      const get = (prop) => css(el)[prop];
      if (el.localName === 'use') return usedShapes(el, { frame, scale: areaScale(el), inherited: get, depth: 1 });
      return [{ el, use: null, get, scale: areaScale(el) }];
    });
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
      if (!/\p{L}|\d\D*\d\D*\d/u.test(t.data) || beside.contains(t) || pictures.some((icon) => icon.contains(t))) continue;
      if ((button && !button.contains(beside)) || !laidOut(el) || clippedAway(el)) continue;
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

  return { all, words, isSvg, shown: laidOut, nameOf, sizeOf, smallDrawings, interfaceIcons, scaleOf, shapesOf, strokesOf, setter, attribute, labelOf, CONTROL };
};
"""
)

GROWTH_JS = r"""
({ logo, asked, ...measures }) => {
  const icons = iconHelpers({ logo, ...measures });
  const said = (el) => [el.getAttribute('class'), icons.isSvg(el) ? el.innerHTML : el.textContent].join('|');
  const saying = new Map();
  const alike = (tag, words) => {
    if (!saying.has(tag)) saying.set(tag, Map.groupBy(document.getElementsByTagName(tag), said));
    return saying.get(tag).get(words) ?? [];
  };
  const place = (el) => {
    if (el === document.body) return null;
    const [tag, words] = [el.localName, said(el)];
    return [tag, words, alike(tag, words).indexOf(el)];
  };
  const at = (found) => (found ? alike(found[0], found[1])[found[2]] : document.body);
  const label = %LABEL%;
  const read = (icon, text) => ({ size: icons.sizeOf(icon), text: parseFloat(getComputedStyle(text).fontSize) });
  if (asked) {
    return asked.map(([icon, text]) => {
      const [a, b] = [at(icon), at(text)];
      return a && b && icons.shown(a) ? read(a, b) : null;
    });
  }
  return icons.interfaceIcons().flatMap((icon) => {
    const beside = icons.labelOf(icon);
    if (!beside && !icon.closest(icons.CONTROL)) return [];
    const text = beside ? beside.near.el : document.body;
    return [{ at: [place(icon), place(text)], subject: label(icon), of: beside ? 'its label' : "the page's text", ...read(icon, text) }];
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


def measures(parts):
    return {"logo": parts.get("logo"), **MEASURES}
