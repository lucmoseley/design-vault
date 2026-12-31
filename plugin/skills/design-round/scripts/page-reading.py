import json

REWRITE_FRAMES = 5  # guess, #60
REWRITE_SPAN_MS = 250  # guess, #60
REWRITE_CHAIN = 2  # guess, #617
NAMES_SHOWN = 3  # guess, #182


COLLECTOR_JS = r"""
(() => {
  const seen = new Map();
  const rewrites = new Map();
  const morphs = new Map();
  const pending = new Map();
  const repeats = new Map();
  const state = { seen, rewrites, morphs, pending, repeats, frame: 0, firstFrame: null, frameAt: null, prevFrameAt: null,
    lastNew: 0, lastPageFrame: -1, stopped: false, link: null, links: 0, sweptFrom: Infinity };
  window.__flow = state;
  const [setT, setI, clearT] = [window.setTimeout, window.setInterval, window.clearTimeout];
  const run = (fn, self, a) => (typeof fn === 'function' ? fn.apply(self, a) : (0, eval)(String(fn)));
  const timer = (ms) => ({ due: performance.now() + (Number(ms) || 0), ms: Number(ms) || 0 });
  window.setTimeout = function (fn, ms, ...args) {
    const id = setT.call(this, function (...a) {
      pending.delete(id);
      state.lastNew = performance.now();
      return run(fn, this, a);
    }, ms, ...args);
    pending.set(id, timer(ms));
    return id;
  };
  // #686
  window.setInterval = function (fn, ms, ...args) {
    const id = setI.call(this, function (...a) { return run(fn, this, a); }, ms, ...args);
    repeats.set(id, timer(ms));
    return id;
  };
  // clearTimeout and clearInterval clear one list of timers, either kind:
  // https://html.spec.whatwg.org/multipage/timers-and-user-prompts.html#dom-cleartimeout
  window.clearTimeout = window.clearInterval = function (id) { pending.delete(id); repeats.delete(id); return clearT.call(this, id); };
  // #135 #326
  const raf = window.requestAnimationFrame.bind(window);
  window.requestAnimationFrame = function (cb) {
    state.lastPageFrame = state.frame;
    if (typeof cb !== 'function') return raf(cb);
    // #617
    const link = { id: ++state.links, from: state.link && state.link.id, cb };
    return raf((t) => {
      state.link = link;
      try { return cb(t); } finally { state.link = null; state.take(link); state.scan(t); }
    });
  };
  state.raf = raf;
  // #652
  state.neverStarted = () => [...seen].filter(([a, rec]) => a.startTime === null && rec.start === null && a.playState === 'paused'
    && rec.ran < state.sweptFrom).map(([a]) => a);
  state.markSweep = () => {
    state.scan();
    state.sweptFrom = performance.now();
    state.pausedAtSweep = state.neverStarted();
    return seen.size;
  };
  // #368
  const keep = (a) => {
    if (!seen.has(a)) {
      const rec = { start: null, held: null, ended: false, ran: -Infinity };
      seen.set(a, rec);
      a.addEventListener('finish', () => { rec.ended = true; });
      state.lastNew = performance.now();
    }
    return seen.get(a);
  };
  // #326
  state.scan = (at) => {
    for (const a of document.getAnimations()) {
      const rec = keep(a);
      if (a.playState === 'running') rec.ran = performance.now();
      if (a.startTime !== null) rec.start = a.startTime;
      else if (at !== undefined && rec.held === null && a.pending && a.playState === 'running') rec.held = at;
    }
  };
  // #359
  const rev = Animation.prototype.reverse;
  Animation.prototype.reverse = function () {
    rev.call(this);
    const el = this.effect && this.effect.target;
    if (el && el.isConnected) keep(this);
  };
  // #369
  const afterPaint = new MessageChannel();
  afterPaint.port1.onmessage = () => state.scan();
  const collect = (now) => {
    if (state.firstFrame === null) state.firstFrame = now;
    state.prevFrameAt = state.frameAt;
    state.frameAt = now;
    state.frame++;
    state.scan(now);
    afterPaint.port2.postMessage(null);
    if (!state.stopped) raf(collect);
  };
  raf(collect);
  const WATCHED = ['style', 'class', 'transform', 'd', 'points', 'x', 'y', 'cx', 'cy', 'r',
    'rx', 'ry', 'x1', 'y1', 'x2', 'y2', 'width', 'height', 'opacity', 'offset', 'fill',
    'stroke', 'stroke-width', 'stroke-dasharray', 'stroke-dashoffset', 'viewBox', 'href', 'src'];
  const observer = new MutationObserver((records) => record(records, null));
  const record = (records, link) => {
    if (state.stopped) return;
    for (const m of records) {
      const value = m.target.getAttribute(m.attributeName);
      if (m.oldValue === value) continue;
      if (m.attributeName === 'd') {
        const log = morphs.get(m.target) || [];
        const last = log[log.length - 1];
        if (last && last.frame === state.frame) last.value = value;
        else log.push({ frame: state.frame, at: performance.now(), frameAt: state.frameAt, prevFrameAt: state.prevFrameAt, link, old: m.oldValue, value });
        morphs.set(m.target, log);
        state.lastNew = performance.now();
        continue;
      }
      const log = rewrites.get(m.target) || [];
      const last = log[log.length - 1];
      if (!last || last.frame !== state.frame) {
        const prior = last && last.link;
        const chained = link && prior && link.from === prior.id && link.cb === prior.cb;
        log.push({ frame: state.frame, frameAt: state.frameAt, link, chain: chained ? last.chain + 1 : 1 });
      }
      rewrites.set(m.target, log);
    }
  };
  state.take = (link) => record(observer.takeRecords(), link);
  observer.observe(document, { subtree: true, attributes: true, attributeOldValue: true,
    attributeFilter: WATCHED });
})();
"""


LABEL_JS = r"""
const label = (el, pseudo) => {
  const one = (e) => {
    let s = e.localName;
    if (e.id) return s + '#' + e.id;
    const cls = [...e.classList].slice(0, 2);
    if (cls.length) s += '.' + cls.join('.');
    const same = e.parentElement ? [...e.parentElement.children].filter((c) => c.localName === e.localName) : [];
    if (same.length > 1) s += ':nth-of-type(' + (same.indexOf(e) + 1) + ')';
    return s;
  };
  const parts = [one(el)];
  // guess, #501
  for (let p = el.parentElement; p && parts.length < 3 && !el.id; p = p.parentElement) {
    if (p.localName === 'body' || p.localName === 'html') break;
    parts.unshift(one(p));
    if (p.id) break;
  }
  return parts.join(' > ') + (pseudo || '');
};
"""


NAMING_JS = r"""
const listed = (names, shown) => names.slice(0, shown).join(', ') + (names.length > shown ? ', …' : '');
const animationName = (a) => a.effect && a.effect.target ? label(a.effect.target, a.effect.pseudoElement) : 'an animation with no target';
const animationNames = (as, shown) => listed([...new Set(as.map(animationName))].sort(), shown);
"""


def listed(names):
    return ", ".join(names[:NAMES_SHOWN]) + (", …" if len(names) > NAMES_SHOWN else "")


def animation_names(found):
    return listed(sorted(set(found)))


# #610
CSS_PAUSED_JS = r"""
const cssPaused = (a) => {
  if (!(a instanceof CSSAnimation) || !a.effect || !a.effect.target) return false;
  const { target, pseudoElement } = a.effect;
  const style = getComputedStyle(target, pseudoElement);
  const splitList = (v) => v.split(',').map((x) => x.trim());
  const states = splitList(style.animationPlayState);
  const twins = target.getAnimations({ subtree: true }).filter((b) => b instanceof CSSAnimation && b.effect.target === target && b.effect.pseudoElement === pseudoElement && b.animationName === a.animationName);
  let nth = twins.indexOf(a);
  const entry = splitList(style.animationName).findIndex((n) => n === a.animationName && nth-- === 0);
  return entry >= 0 && states[entry % states.length] === 'paused';
};
"""


LOOP_JS = (
    f"const LOOP = {json.dumps({'frames': REWRITE_FRAMES, 'span': REWRITE_SPAN_MS, 'chain': REWRITE_CHAIN})};"
    + r"""
const loop = (log) => log.some((w, i) => {
  if (w.chain >= LOOP.chain) return true;
  const run = log.slice(i, i + LOOP.frames);
  const last = run[LOOP.frames - 1];
  // #617
  const linked = (x, prev) => x.link && prev.link && x.link.from === prev.link.id;
  const close = run.every((x, k) => k === 0 || x.frameAt - run[k - 1].frameAt < LOOP.span || linked(x, run[k - 1]));
  // #658
  return last && (last.frameAt - w.frameAt <= LOOP.span || (last.frame - w.frame === LOOP.frames - 1 && close));
});
"""
)


DRAWN_JS = r"""
const listing = (els, shown) => listed(els.map((e) => label(e)), shown);
const looping = (logs) => [...logs].filter(([, log]) => loop(log)).map(([e]) => e);
const drawn = (f, { shown, morphs }) => {
  const reasons = [];
  const visible = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const kinds = [
    ['canvas', 'draws on a canvas', true],
    ['video', 'plays a video', true],
    ['iframe, object, embed', 'embeds another document', true],
    ['animate, animateTransform, animateMotion, set', 'animates SVG with SMIL', false],
  ];
  for (const [sel, why, onlyVisible] of kinds) {
    const els = [...document.querySelectorAll(sel)].filter((e) => !onlyVisible || visible(e));
    if (els.length) reasons.push(why + ' (' + listing(els, shown) + ')');
  }
  const shadowed = [...document.querySelectorAll('*')].filter((e) => e.shadowRoot);
  if (shadowed.length) reasons.push('has shadow DOM (' + listing(shadowed, shown) + ')');
  const rewritten = looping(f.rewrites);
  if (rewritten.length) reasons.push('moves ' + rewritten.length + ' element(s) by rewriting their style or attributes from a script, frame by frame (' + listing(rewritten, shown) + ')');
  const morphed = morphs ? looping(f.morphs) : [];
  if (morphed.length) reasons.push('morphs ' + morphed.length + ' path(s) by rewriting their d from a script, frame by frame (' + listing(morphed, shown) + ')');
  return reasons;
};
"""


LUM_JS = r"""
const lum = ([r, g, b]) => {
  const lin = (c) => { c /= 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; };
  return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b);
};
"""


CLIP_JS = r"""
const clipRectGone = (cs, box) => {
  const m = /^rect\((.*)\)$/.exec(cs.clip);
  if (!m || (cs.position !== 'absolute' && cs.position !== 'fixed')) return false;
  const [top, right, bottom, left] = m[1].split(/[\s,]+/)
    .map((v, i) => (v === 'auto' ? [0, box.width, box.height, 0][i] : parseFloat(v)));
  return bottom <= top || right <= left;
};
const insetSides = (el, cs) => {
  const m = /^inset\(\s*(.*?)(?:\s+round\b.*)?\)$/.exec(cs.clipPath);
  if (!m) return null;
  const v = m[1].split(/\s+/);
  const r = el.getBoundingClientRect();
  const [w, h] = 'offsetWidth' in el ? [el.offsetWidth, el.offsetHeight] : [r.width, r.height];
  const px = (s, size) => (s.endsWith('%') ? (parseFloat(s) / 100) * size : parseFloat(s));
  const [t, rt, b, l] = [v[0], v[1] ?? v[0], v[2] ?? v[0], v[3] ?? v[1] ?? v[0]];
  const out = { top: px(t, h), right: px(rt, w), bottom: px(b, h), left: px(l, w), w, h };
  return Object.values(out).every(Number.isFinite) ? out : null;
};
const insetGone = (el, cs) => {
  const s = insetSides(el, cs);
  return !!s && (s.top + s.bottom >= s.h || s.left + s.right >= s.w);
};
const insetToPoint = (el, cs) => {
  const s = insetSides(el, cs);
  return !!s && s.top + s.bottom >= s.h && s.left + s.right >= s.w;
};
const READER_ONLY_PX = 1; // https://www.w3.org/WAI/WCAG22/Techniques/css/C7
const clipTests = ({ flatHides }) => {
  const TOP_LAYER = ':modal, :popover-open';
  // https://www.w3.org/TR/css-overflow-3/#overflow-control
  const NO_OVERFLOW = /^(contents|inline|table-row|table-(row|header|footer)-group)$/;
  const REPLACED = 'img, video, canvas, iframe, embed, object, svg, svg *';
  // https://developer.mozilla.org/en-US/docs/Web/CSS/Guides/Display/Containing_block
  const holdsFixed = (cs) => ['transform', 'translate', 'scale', 'rotate', 'perspective', 'filter', 'backdropFilter'].some((p) => cs[p] !== 'none')
    || cs.transformStyle === 'preserve-3d' || /\b(paint|layout|strict|content)\b/.test(cs.contain) || cs.contentVisibility !== 'visible'
    || /\b(transform|translate|scale|rotate|perspective|filter|contain)\b/.test(cs.willChange);
  const boxes = new Map();
  const boxOf = (el) => {
    if (!boxes.has(el)) {
      const cs = getComputedStyle(el), r = el.getBoundingClientRect();
      const boxed = cs.display !== 'contents';
      boxes.set(el, {
        outOfFlow: boxed && (cs.position === 'absolute' || cs.position === 'fixed') ? cs.position : null,
        holds: (position) => boxed && ((position === 'absolute' && cs.position !== 'static') || holdsFixed(cs)),
        clip: boxed && (clipRectGone(cs, r) || insetGone(el, cs)),
        readerClip: boxed && (clipRectGone(cs, r) || insetToPoint(el, cs)),
        overflow: (el.matches(REPLACED) || !NO_OVERFLOW.test(cs.display)) && el !== document.body && el !== document.documentElement
          && ((r.width <= READER_ONLY_PX && r.height <= READER_ONLY_PX && (cs.overflowX !== 'visible' || cs.overflowY !== 'visible'))
            || (flatHides && ((r.width === 0 && cs.overflowX !== 'visible') || (r.height === 0 && cs.overflowY !== 'visible')))),
        inTopLayer: el.matches(TOP_LAYER),
      });
    }
    return boxes.get(el);
  };
  const above = (el) => el.assignedSlot ?? el.parentElement ?? el.getRootNode().host ?? null;
  const hiddenBy = (clip) => (el) => {
    const own = boxOf(el);
    if (clip(own) || own.overflow) return true;
    let { outOfFlow, inTopLayer } = own;
    for (let up = above(el); up && !inTopLayer; up = above(up)) {
      const box = boxOf(up);
      if (clip(box)) return true;
      if (!outOfFlow || box.holds(outOfFlow)) {
        if (box.overflow) return true;
        outOfFlow = box.outOfFlow;
      }
      inTopLayer = box.inTopLayer;
    }
    return false;
  };
  return { clippedAway: hiddenBy((box) => box.clip), readerOnly: hiddenBy((box) => box.readerClip) };
};
const askew = (el) => {
  for (let p = el; p; p = p.parentElement) {
    const cs = getComputedStyle(p);
    if (cs.rotate !== 'none' && parseFloat(cs.rotate) !== 0) return true;
    if (cs.scale !== 'none' && cs.scale.split(/\s+/).some((v) => parseFloat(v) < 0)) return true;
    if (cs.transform !== 'none') {
      const m = new DOMMatrixReadOnly(cs.transform);
      if (m.b || m.c || m.a < 0 || m.d < 0) return true;
    }
  }
  return false;
};
const insetBox = (el, cs, box) => {
  const s = insetSides(el, cs);
  if (!s || askew(el)) return null;
  const sx = s.w ? box.width / s.w : 1, sy = s.h ? box.height / s.h : 1;
  return { left: box.left + s.left * sx, top: box.top + s.top * sy,
    right: box.right - s.right * sx, bottom: box.bottom - s.bottom * sy };
};
"""

LAID_OUT_JS = r"""
  const laidOut = (el) => {
    if (!el || !el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0;
  };
"""

CHILD_PATH_JS = r"""
const pathOf = (el) => {
  const out = [];
  for (let e = el; e.parentElement; e = e.parentElement) out.unshift([...e.parentElement.children].indexOf(e));
  return out;
};
"""
