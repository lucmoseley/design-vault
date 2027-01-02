import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

records = siblings.load(HERE, "motion-records.py")
sheets = siblings.load(HERE, "sheets.py")
page_reading = siblings.load(HERE, "page-reading.py")

STOP_SHARE = 0.8  # guess, #945
STOPS_CAP = 20  # guess, #945
POLL_MS = 100  # guess, #945
DWELL_MS = 1000  # guess, #945
STOPPED_MS = (
    1000  # guess, #945: how long a loop may take to stop once off screen or hidden
)
LOOPS_CAP = 10  # guess, #945
FULL_SLACK = 0.02  # guess, #945
PLACE_SLACK = 0.01  # guess, #945
PLACE_PX = 1  # guess, #945
TIMER_CAP_MS = 5000  # guess, #945
CLOCKED_DWELL_MS = 10000 + DWELL_MS  # ruling:R1119-1
STRIDE_MS = 40  # guess, #1119

PROGRESS_JS = "const isProgress = (el) => !!el.closest('progress, [role=progressbar], [role=meter], [role=status], [aria-busy=true]');"

LOG_INIT = (
    "(() => {"
    + f"const SPAN = {page_reading.REWRITE_SPAN_MS}, RUN = {page_reading.REWRITE_FRAMES};"
    + r"""
  const REWRITTEN = ['transform', 'translate', 'scale', 'rotate', 'opacity', 'filter', 'clip-path',
    'left', 'top', 'right', 'bottom', 'width', 'height', 'margin-left', 'margin-top'];
  const log = window.__motionLog = { ran: new Map(), rewritten: new Map(), runs: new Map(), scripted: [],
    rewroteAt: -Infinity, movedAt: -Infinity, timers: new Map() };
  const { setTimeout: set, clearTimeout: clear } = window;
  window.setTimeout = (fn, ms, ...args) => {
    if (typeof fn !== 'function') return set(fn, ms, ...args);
    const id = set((...a) => { log.timers.delete(id); fn.apply(window, a); }, ms, ...args);
    log.timers.set(id, performance.now() + (+ms || 0));
    return id;
  };
  window.clearTimeout = (id) => { log.timers.delete(id); clear(id); };
  const change = (into, el, prop, next) => {
    if (!into.has(el)) into.set(el, new Map());
    into.get(el).set(prop, next(into.get(el).get(prop)));
  };
  const count = (into, el, prop) => change(into, el, prop, (n = 0) => n + 1);
  const countRun = (el, prop) => change(log.runs, el, prop, (run = { length: 0, longest: 0, at: -Infinity }) => {
    const at = performance.now(), length = at - run.at <= SPAN ? run.length + 1 : 1;
    const longest = Math.max(run.longest, length);
    if (longest < RUN) log.movedAt = at;
    return { length, longest, at };
  });
  const slides = (el, prop) => {
    if (!el.style.transitionDuration || !matchMedia('(prefers-reduced-motion: reduce)').matches) return false;
    const { transitionDuration, transitionProperty } = getComputedStyle(el);
    const times = transitionDuration.split(',').map(parseFloat);
    return transitionProperty.split(',').some((p, i) => ['all', prop].includes(p.trim()) && times[i % times.length] >= 1 / 60);
  };
  const propsOf = (a) => [...new Set(a.effect.getKeyframes().flatMap((f) => Object.keys(f)))]
    .filter((k) => !/^(offset|easing|composite|computedOffset)$/.test(k))
    .map((k) => k.replace(/[A-Z]/g, (c) => '-' + c.toLowerCase()));
  const repeats = (a) => a.effect.getComputedTiming().iterations > 1;

  addEventListener('transitionrun', (e) => { if (!e.pseudoElement) count(log.ran, e.target, e.propertyName); }, true);
  addEventListener('animationstart', (e) => {
    if (e.pseudoElement) return;
    const a = e.target.getAnimations().find((b) => b.animationName === e.animationName);
    if (a && !repeats(a)) propsOf(a).forEach((p) => count(log.ran, e.target, p));
  }, true);

  const known = new WeakSet();
  const started = (a) => {
    const el = a.effect && a.effect.target;
    if (!el || known.has(a) || a instanceof CSSAnimation || a instanceof CSSTransition) return;
    known.add(a);
    const props = propsOf(a);
    if (a.effect.getComputedTiming().activeDuration > 0) log.scripted.push({ el, props });
    if (!repeats(a)) props.forEach((p) => count(log.ran, el, p));
  };
  const { animate } = Element.prototype, { play } = Animation.prototype;
  Element.prototype.animate = function (...args) {
    const a = animate.apply(this, args);
    started(a);
    if (window.__noMotion) a.cancel();
    return a;
  };
  Animation.prototype.play = function () {
    started(this);
    if (!window.__noMotion) play.call(this);
  };

  const values = new WeakMap();
  new MutationObserver((changes) => {
    for (const el of new Set(changes.map((c) => c.target))) {
      if (!el.style) continue;
      const before = values.get(el) || {}, now = {};
      for (const p of [...REWRITTEN, ...[...el.style].filter((name) => name.startsWith('--'))]) {
        now[p] = el.style.getPropertyValue(p) + (p === 'transform' ? el.getAttribute('transform') || '' : '');
        if (now[p] === (before[p] || '')) continue;
        count(log.rewritten, el, p);
        countRun(el, p);
        if (slides(el, p)) log.scripted.push({ el, props: [p], inline: true });
        log.rewroteAt = performance.now();
      }
      values.set(el, now);
    }
  }).observe(document, { subtree: true, attributes: true, attributeFilter: ['style', 'transform'] });
})();
"""
)

NO_MOTION_INIT = (
    "window.__noMotion = true; (() => {"
    + sheets.HOLD_CSS_JS
    + " holdCss('*, ::before, ::after, ::backdrop { animation: none !important; transition: none !important; }'); })();"
)

TIMERS_JS = """
(cap) => Math.max(0, ...[...(window.__motionLog ? window.__motionLog.timers.values() : [])]
  .map((due) => due - performance.now()).filter((ms) => ms <= cap))
"""

BUSY_JS = r"""
([quiet, rewrites]) => document.getAnimations().some((a) => a.playState === 'running' && a.timeline === document.timeline
    && a.effect && a.effect.getComputedTiming().iterations <= 1)
  || (rewrites && !!window.__motionLog && performance.now() - window.__motionLog.rewroteAt < quiet)
"""


def sweep(page, cap_ms, read=lambda page: None):
    sweep_together([(page, read)], cap_ms)


def sweep_together(pages, cap_ms, clock=time.monotonic):
    dwelling = []
    for page, read, *more in pages:
        last, advance = (*more, None, None)[:2]
        settle = _settler(page, cap_ms, advance)
        _scroll_through(page, settle, read)
        dwell_ms = max(DWELL_MS, page.evaluate(TIMERS_JS, TIMER_CAP_MS))
        due = clock() + dwell_ms / 1000
        dwelling.append((page, last or read, settle, advance, dwell_ms, due))
    reads = []
    for page, read, settle, advance, dwell_ms, due in dwelling:
        page.wait_for_timeout(max(0, (due - clock()) * 1000))
        if advance:
            advance(dwell_ms)
            advance(CLOCKED_DWELL_MS - dwell_ms, STRIDE_MS)
        settle()
        reads.append(read(page))
    return reads


def _settler(page, cap_ms, advance):
    # #1111
    rewrites = advance is None

    def settle():
        nonlocal rewrites
        page.wait_for_timeout(POLL_MS)
        if advance:
            advance(POLL_MS)
        waited = 0
        while page.evaluate(BUSY_JS, [POLL_MS, rewrites]):
            if waited >= cap_ms:
                rewrites = False
                break
            page.wait_for_timeout(POLL_MS)
            waited += POLL_MS

    return settle


def _scroll_through(page, settle, read):
    y = 0
    for n in range(STOPS_CAP + 1):
        page.evaluate("(y) => scrollTo({ top: y, behavior: 'instant' })", y)
        settle()
        read(page)
        end, tall = page.evaluate(
            "() => [document.scrollingElement.scrollHeight - innerHeight, innerHeight]"
        )
        if y >= end:
            break
        y = end if n + 1 >= STOPS_CAP else min(end, y + tall * STOP_SHARE)


MOVES_JS = r"""
const MOVES = /^(transform|translate|scale|rotate|offset(-.*)?|perspective(-origin)?|clip-path|inset(-.*)?|left|right|top|bottom|margin(-.*)?|padding(-.*)?|(min-|max-)?(width|height|inline-size|block-size)|grid-template(-.*)?|(row-|column-)?gap|flex(-.*)?|background-position(-.)?|object-position|letter-spacing|word-spacing|font-size|line-height|stroke-dashoffset|d|x|y|cx|cy|r|rx|ry)$/;
"""

BASE_RULES_JS = (
    "(frames) => {"
    + "LABEL"
    + records.RULES_JS
    + MOVES_JS
    + PROGRESS_JS
    + r"""
  const NEVER = '(max-width: 0px)', ALWAYS = '(min-width: 0px)';
  const onlyWithMotion = (media) => ![ALWAYS, NEVER].some((other) => matchMedia(
    media.replace(/(?<![\w-])\([^()]*\)/g, (f) => (/prefers-reduced-motion/.test(f) ? NEVER : other))).matches);
  const { rules, keyframes, unread } = readRules(onlyWithMotion);

  const unset = (style, p) => style.getPropertyValue(p) === 'initial'
    || (p.startsWith('background-position') && /^0%(, 0%)*$/.test(style.getPropertyValue(p)) && style.getPropertyValue('background-attachment') !== '');
  const moving = new Set(keyframes
    .filter((k) => [...k.cssRules].some((f) => [...f.style].some((p) => (MOVES.test(p) && !unset(f.style, p)) || (/filter$/.test(p) && /blur\(/.test(f.style.getPropertyValue(p))))))
    .map((k) => k.name));

  const { scripted, rewritten, runs, ran } = window.__motionLog;
  const TRANSFORMS = /^(transform|translate|scale|rotate)$/;
  const STATE = /\.([\w-]*-)?(open|opened|active|show|shown|visible|in|expanded|collapsed|closed|hidden|on|selected|current|entered|scrolled|stuck)(?![\w-])|\[(open|hidden|aria-|data-)/;
  const wanted = (p, only) => MOVES.test(p) && (!only || p === only || p.startsWith(only + '-'));
  const places = (r, p) => !['', 'none'].includes(r.style.getPropertyValue(p)) && !unset(r.style, p);
  const lastClasses = (selector) => selector.split(',').flatMap((s) => s.trim().split(/[\s>+~]+/).pop().match(/\.(\\.|[\w-])+/g) || [])
    .map((c) => c.slice(1).replace(/\\/g, ''));
  const loose = rules.filter((r) => !r.held);
  const reached = (selector, only) => {
    const els = elementsOf(selector), all = new Set(els);
    if (els.some((el) => [ran, rewritten].some((log) => [...(log.get(el) || new Map()).keys()].some((p) => wanted(p, only))))) return true;
    const reaches = (r) => {
      const own = elementsOf(r.selector);
      return own.length ? own.some((el) => all.has(el)) : lastClasses(r.selector).some((c) => els.some((el) => el.classList.contains(c)));
    };
    return loose.some((r) => {
      const state = r.selector.search(DYNAMIC) >= 0 || STATE.test(r.selector);
      const props = [...r.style].filter((p) => wanted(p, only) && (state || TRANSFORMS.test(p)));
      if (!props.length || !(state || !elementsOf(r.selector).length) || !reaches(r)) return false;
      return props.some((p) => places(r, p) || loose.some((other) => other !== r && places(other, p) && reaches(other)));
    });
  };
  const fills = (els, p) => /^((min-|max-)?(width|height)|scale)$/.test(p) && els.length > 0 && els.every(isProgress);

  const movesOf = (style, selector, el) => {
    const sets = [];
    const names = valueOf(style, 'animation-name', selector).split(',').map((n) => n.trim()).filter((n) => moving.has(n));
    if (names.length) sets.push('animation ' + names.join(', '));
    const times = valueOf(style, 'transition-duration', selector).split(',').map(lasts);
    if (times.some(Boolean)) {
      const listed = (valueOf(style, 'transition-property', selector) || 'all').split(',').map((p) => p.trim());
      const colours = listed.some((p) => /color$|^(background|border|fill|stroke|box-shadow)$/.test(p));
      const props = listed.filter((p, i) => {
        if (!times[i % times.length] || (p !== 'all' && !MOVES.test(p))) return false;
        if (el) return p === 'all' ? el.style.transform !== '' : !fills([el], p);
        if (fills(elementsOf(selector), p)) return false;
        return p === 'all' ? reached(selector) : !colours || reached(selector, p);
      });
      if (props.length) sets.push('transition ' + props.join(', '));
    }
    if (style.getPropertyValue('scroll-behavior') === 'smooth') sets.push('scroll-behavior smooth');
    return sets.join('; ');
  };

  const out = [];
  let any = false;
  for (const r of rules) if (r.held && movesOf(r.style, r.selector)) any = true;
  oddSelectors.clear();
  for (const r of rules) {
    const sets = r.held ? '' : movesOf(r.style, r.selector);
    if (!sets) continue;
    any = true;
    out.push({ where: `${r.where}: ${r.selector}`, sets, selector: r.selector, absent: !elementsOf(r.selector).length });
  }
  const styled = new Set();
  for (const el of document.querySelectorAll('[style]')) {
    const sets = movesOf(el.style, null, el);
    if (!sets) continue;
    any = true;
    styled.add(el);
    out.push({ where: `${label(el)}'s style attribute`, sets, selector: null, absent: false });
  }

  const moved = scripted.filter((s) => !(s.inline && styled.has(s.el)) && s.props.some((p) => MOVES.test(p) && !fills([s.el], p))).map((s) => s.el);
  const steering = new Set(rules.filter((r) => !r.held).flatMap((r) => [...r.style].filter((p) => MOVES.test(p))
    .flatMap((p) => [...r.style.getPropertyValue(p).matchAll(/var\(\s*(--[\w-]+)/g)].map((m) => m[1]))));
  for (const [el, props] of runs) {
    const bar = (p) => fills([el], p) || (p === 'transform' && isProgress(el) && /^scale/.test(el.style.transform));
    if ([...props].some(([p, { longest }]) => (MOVES.test(p) || steering.has(p)) && longest >= frames && !bar(p))) moved.push(el);
  }
  return { rules: out, unread, odd: [...oddSelectors], any, scripted: [...new Set(moved)].map((el) => label(el)) };
}
"""
)

PRESENT_JS = (
    "(selectors) => {"
    + records.RULES_JS
    + " return selectors.map((s) => elementsOf(s).length > 0); }"
)


def base_faults(got):
    out = [
        records.fault(
            "motion-base",
            r["where"],
            f"{r['sets']} moves where no prefers-reduced-motion value matches",
            "move it inside @media (prefers-reduced-motion: no-preference)",
        )
        for r in got["rules"]
    ]
    out += [
        records.fault(
            "motion-base",
            name,
            "a script moves it under prefers-reduced-motion: reduce",
            "start it only where matchMedia('(prefers-reduced-motion: no-preference)') matches",
        )
        for name in got["scripted"]
    ]
    return out


LOOPS_JS = (
    "() => {"
    + PROGRESS_JS
    + r"""
  const loops = window.__loops = window.__loops || [];
  for (const a of document.getAnimations()) {
    if (!['running', 'finished'].includes(a.playState) || a.timeline !== document.timeline || !a.effect || !a.effect.target) continue;
    const el = a.effect.target, pseudo = a.effect.pseudoElement, t = a.effect.getComputedTiming();
    if (!(t.iterations > 1 && t.activeDuration > 0) || isProgress(el)) continue;
    if (loops.some((l) => l.el === el && l.pseudo === pseudo && l.name === a.animationName)) continue;
    loops.push({ a, el, pseudo, name: a.animationName, ms: (t.activeDuration + Math.min(0, t.delay)) / Math.abs(a.playbackRate || 1) });
  }
}
"""
)

LOOPS_END_JS = (
    "async ([limit, cap, wait, named, carousel]) => {"
    + "LABEL"
    + r"""
  const running = ({ el, pseudo, name }) => document.getAnimations().some((b) => b.playState === 'running' && b.effect
    && b.effect.target === el && b.effect.pseudoElement === pseudo && b.animationName === name
    && b.effect.getComputedTiming().iterations > 1);
  const frame = () => new Promise((r) => requestAnimationFrame(r));
  const until = async (done) => {
    const end = performance.now() + wait;
    while (!done() && performance.now() < end) await frame();
    return done();
  };
  const inView = (el) => {
    const r = el.getBoundingClientRect();
    return r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth;
  };
  const go = (top) => scrollTo({ top, behavior: 'instant' });
  const show = async (loop) => {
    loop.el.scrollIntoView({ block: 'center', behavior: 'instant' });
    return until(() => running(loop));
  };
  const setHidden = (hidden) => {
    Object.defineProperty(document, 'hidden', { configurable: true, get: () => hidden });
    Object.defineProperty(document, 'visibilityState', { configurable: true, get: () => (hidden ? 'hidden' : 'visible') });
    document.dispatchEvent(new Event('visibilitychange', { bubbles: true }));
  };

  const loops = window.__loops || [], out = [];
  let tried = 0;
  for (const loop of loops) {
    const got = { label: label(loop.el, loop.pseudo), long: loop.ms > limit, endless: !Number.isFinite(loop.ms), ms: Number.isFinite(loop.ms) ? loop.ms : null,
      named: !!named && !!loop.el.closest(named), inCarousel: !!carousel && !!loop.el.closest(carousel), offScreen: false, hidden: false, endsHidden: false, untested: false, stopped: false };
    if (!loop.el.isConnected) continue;
    out.push(got);
    if (got.inCarousel) continue;
    if (!got.long) {
      if (loop.a.playState === 'running') loop.a.finish();
      const shows = loop.el.checkVisibility({ visibilityProperty: true }) && +getComputedStyle(loop.el).opacity > 0;
      got.endsHidden = !loop.pseudo && loop.el.isConnected && !shows && (loop.el.matches('img') || !!loop.el.textContent.trim());
      continue;
    }
    if (++tried > cap) { got.untested = true; continue; }
    if (!(await show(loop))) { got.stopped = got.endless || loop.a.playState === 'idle'; continue; }
    const end = document.scrollingElement.scrollHeight;
    for (const top of [end, 0]) {
      go(top);
      if (inView(loop.el)) continue;
      got.offScreen = !(await until(() => !running(loop)));
      break;
    }
    if (!(await show(loop))) continue;
    setHidden(true);
    got.hidden = !(await until(() => !running(loop)));
    setHidden(false);
  }
  return out;
}
"""
)


def loop_faults(loops, v):
    out = []
    for loop in loops:
        away = " and ".join(
            words
            for key, words in (
                ("offScreen", "off screen"),
                ("hidden", "in a hidden tab"),
            )
            if loop[key]
        )
        long = loop["long"] and not loop["stopped"]
        if loop["named"] and long:
            if away:
                out.append(
                    records.fault(
                        "loop-end",
                        loop["label"],
                        f"goes on {away}",
                        "pause it while it is off screen and while document.hidden is true",
                    )
                )
        elif long:
            lasts = (
                "without end" if loop["endless"] else f"for {loop['ms'] / 1000:.1f} s"
            )
            out.append(
                records.fault(
                    "loop-end",
                    loop["label"],
                    f"repeats {lasts}" + (f", and goes on {away}" if away else ""),
                    f"end it within {v['most']:.0f} s on a complete frame, or, where the brief names it, "
                    "stop it off screen and in a hidden tab",
                )
            )
        elif loop["endsHidden"]:
            out.append(
                records.fault(
                    "loop-end",
                    loop["label"],
                    "comes to rest hidden",
                    "end it on a frame that shows everything",
                )
            )
    return out


SHOWN_JS = r"""
const PLACED = {
  transform: (v) => v === 'none' || [...new DOMMatrix(v).toFloat64Array()].every((n, i) => Math.abs(n - (i % 5 ? 0 : 1)) < PLACE_SLACK),
  translate: (v) => /^(none|0(px|%)?( 0(px|%)?)*)$/.test(v),
  scale: (v) => /^(none|1( 1)*)$/.test(v),
  rotate: (v) => /^(none|0deg)$/.test(v),
  'clip-path': (v) => /^(none|inset\(0(px|%)?( 0(px|%)?)*( round .*)?\))$/.test(v),
  filter: (v) => !/blur\((?!0px)/.test(v),
  ...Object.fromEntries(['left', 'right', 'top', 'bottom', 'margin-left', 'margin-right', 'margin-top', 'margin-bottom']
    .map((p) => [p, (v) => v === 'auto' || Math.abs(parseFloat(v)) < PLACE_PX])),
};
const onPage = (el) => {
  const r = el.getBoundingClientRect();
  return r.width > 0 && r.height > 0 && r.right > 0 && r.left < innerWidth && el.checkVisibility({ visibilityProperty: true });
};
const note = (states, el) => {
  const st = getComputedStyle(el), s = states.get(el) || { opacity: 0, placed: [], pulses: false };
  const opacity = onPage(el) ? +st.opacity : 0;
  s.opacity = Math.max(s.opacity, opacity);
  s.pulses ||= el.getAnimations().some((a) => a.effect.getComputedTiming().iterations > 1 && a.effect.getKeyframes().some((f) => 'opacity' in f));
  s.placed = Object.keys(PLACED).filter((p) => s.placed.includes(p) || PLACED[p](st.getPropertyValue(p)));
  states.set(el, s);
};
const chainOf = (el) => { const up = []; for (let e = el; e && e !== document.body && e !== document.documentElement; e = e.parentElement) up.push(e); return up; };
""".replace("PLACE_SLACK", str(PLACE_SLACK)).replace("PLACE_PX", str(PLACE_PX))

ENTRANCE_RUNS = 2  # guess, #945
ENTRANCES_JS = (
    "([frames, runs, skip]) => {"
    + SHOWN_JS
    + r"""
  const REVEALS = /^(opacity|visibility|transform|translate|scale|rotate|clip-path|filter|left|right|top|bottom|margin-.*|(max-)?(width|height))$/;
  const SKIP = 'dialog, [popover], [role=dialog], [role=alertdialog], [role=status], [role=alert], [aria-roledescription=carousel]' + (skip ? `, ${skip}` : '');
  const { ran, rewritten } = window.__motionLog;
  const gauge = (el, p) => !el.textContent.trim() && !el.matches('img, picture, svg, video, canvas') && !el.querySelector('img, svg, video, canvas')
    && (/^((max-)?(width|height)|scale)$/.test(p) || (p === 'transform' && /^scale/.test(el.style.transform)));
  const entered = new Set();
  for (const [el, props] of ran) if ([...props].some(([p, n]) => REVEALS.test(p) && n <= runs)) entered.add(el);
  for (const [el, props] of rewritten) if ([...props].some(([p, n]) => REVEALS.test(p) && n >= frames && !gauge(el, p))) entered.add(el);
  window.__entered = [...entered].filter((el) => el.isConnected && document.body.contains(el) && el !== document.body && !el.closest(SKIP));
  window.__states = window.__states || new Map();
  for (const el of new Set(window.__entered.flatMap(chainOf))) note(window.__states, el);
}
"""
)

ENTERED_JS = (
    "() => {"
    + "LABEL"
    + SHOWN_JS
    + r"""
  const step = (e) => {
    const kin = [...e.parentElement.children].filter((c) => c.localName === e.localName);
    return [e.localName, kin.indexOf(e), kin.length];
  };
  return window.__entered.map((el) => ({ label: label(el), chain: chainOf(el).map((e) => ({
    path: chainOf(e).map(step).reverse(), id: e.id, classes: [...e.classList], text: e.textContent.trim(), state: window.__states.get(e) })) }));
}
"""
)

MATCHED_JS = (
    "([entered, swaps]) => {"
    + SHOWN_JS
    + r"""
  const find = ({ path, id, classes, text }) => {
    let at = document.body, kin = [], shifted = false;
    for (const [name, n, count] of path) {
      if (!at) return null;
      kin = [...at.children].filter((c) => c.localName === name);
      at = kin[n];
      shifted = kin.length !== count;
    }
    if (id) return kin.find((el) => el.id === id) || null;
    const same = (el) => {
      const own = [...el.classList];
      return (text && el.textContent.trim() === text) || own.every((c) => classes.includes(c)) || (classes.length > 0 && classes.every((c) => own.includes(c)));
    };
    if (at && same(at)) return at;
    const moved = shifted && kin.find((el) => (el.classList.length || text) && same(el));
    return moved || (at && classes.some((c) => at.classList.contains(c)) ? at : null);
  };
  window.__matches = window.__matches || new Map();
  window.__states = window.__states || new Map();
  const flat = (s) => s.replace(/\s+/g, ' ').trim().toLowerCase();
  const swapped = (el) => !el.getClientRects().length && flat(el.textContent) !== ''
    && flat(document.body.innerText).includes(flat(el.textContent));
  return entered.map(({ chain }, i) => {
    let got = window.__matches.get(i);
    if (!got || !got.el.isConnected) {
      got = null;
      for (let at = 0; at < chain.length && !got; at++) { const el = find(chain[at]); if (el) got = { el, at }; }
      if (!got) return null;
      window.__matches.set(i, got);
    }
    if (swaps && swapped(got.el)) return null;
    note(window.__states, got.el);
    return { at: got.at, ...window.__states.get(got.el) };
  });
}
"""
)


def shortfall(final, got):
    if final["opacity"] - got["opacity"] > FULL_SLACK:
        if got["opacity"] <= FULL_SLACK:
            return "is hidden"
        if not (final["pulses"] or got["pulses"]):
            return f"is at opacity {got['opacity']:.2g}"
    off = [p for p in final["placed"] if p not in got["placed"]]
    return f"is off its final place ({', '.join(off)})" if off else None


def entrance_faults(entered, got, when, fix):
    out, absent, told = [], [], set()
    for part, seen in zip(entered, got, strict=True):
        if seen is None:
            absent.append(part["label"])
            continue
        short = shortfall(part["chain"][seen["at"]]["state"], seen)
        if short and part["label"] not in told:
            told.add(part["label"])
            out.append(records.fault("entrance", part["label"], f"{short} {when}", fix))
    return out, absent
