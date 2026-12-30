import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

conditions = siblings.load(HERE, "conditions.py")

# An iPhone 15 Pro: https://useyourloaf.com/blog/iphone-15-screen-sizes/
# Its height less Safari's bars is a guess, #795.
Notch = collections.namedtuple("Notch", "width height top right bottom left")
NOTCHES = (Notch(393, 659, 59, 0, 34, 0), Notch(852, 340, 0, 59, 21, 59))
# A 1280 by 1024 px window at 400% zoom:
# https://www.w3.org/WAI/WCAG22/Understanding/reflow.html
ZOOMED_IN = (320, 256)
TALL = conditions.HEIGHTS[1]
# guess, #795: the share of its room a fluid container takes, margins aside
FILLED = 0.8
EDGES = ("top", "right", "bottom", "left")
MIRRORED_AT = (conditions.PHONE_WIDTH, conditions.DESKTOP_WIDTH)

HEAD_JS = r"""
  const label = %LABEL%;
  const box = (el) => el.getBoundingClientRect();
  const laidOut = (el) => {
    if (!el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return false;
    const r = box(el);
    return r.width > 0 && r.height > 0;
  };
  const clips = clipTests({ flatHides: false });
  const drawn = (el) => laidOut(el) && !clips.clippedAway(el);
  const pinnedBox = (el) => {
    for (let e = el; e && e !== document.documentElement; e = e.parentElement) {
      if (['fixed', 'sticky'].includes(getComputedStyle(e).position)) return e;
    }
    return null;
  };
  const CONTROLS = 'a[href], button, input:not([type=hidden]), select, textarea, summary, [role=button], [role=link], [tabindex]:not([tabindex^="-"])';
"""

CONTAINERS_JS = (
    r"(EDGE) => {"
    + HEAD_JS
    + r"""
  const main = document.querySelector('main, [role=main]');
  const letters = (el) => (el.innerText || '').replace(/\s/g, '').length;
  const blocks = (el) => [...el.children].filter((c) => drawn(c) && !pinnedBox(c)
    && getComputedStyle(c).position !== 'absolute' && getComputedStyle(c).display !== 'inline');
  const biggest = (el) => blocks(el).sort((a, b) => letters(b) - letters(a))[0];
  const start = main && drawn(main) ? main : biggest(document.body);
  if (!start || !letters(start)) return [];
  const chain = [];
  for (let e = start; e && e !== document.body; e = e.parentElement) chain.unshift(e);
  for (let e = start; blocks(e).length === 1;) { e = blocks(e)[0]; chain.push(e); }
  const seen = new Map([...document.body.querySelectorAll('*')].map((e, i) => [e, i]));
  return chain.filter((e) => drawn(e) && getComputedStyle(e).display !== 'contents').map((e) => {
    const s = getComputedStyle(e), p = getComputedStyle(e.parentElement);
    const n = (v) => parseFloat(v) || 0;
    const width = box(e).width;
    const room = e.parentElement.clientWidth - n(p.paddingLeft) - n(p.paddingRight);
    const own = s.boxSizing === 'border-box' ? 0
      : n(s.paddingLeft) + n(s.paddingRight) + n(s.borderLeftWidth) + n(s.borderRightWidth);
    const cap = s.maxWidth.endsWith('px') ? n(s.maxWidth) + own : null;
    const was = e.getAttribute('style');
    e.style.setProperty('width', 'max-content', 'important');
    const content = box(e).width;
    if (was === null) e.removeAttribute('style'); else e.setAttribute('style', was);
    return { at: seen.get(e), label: label(e), width, room,
      capped: cap !== null && width >= cap - EDGE, hugs: Math.abs(content - width) <= EDGE };
  });
}
"""
)

PINNED_JS = (
    r"([EDGE, HIDING_WORDS]) => {"
    + HEAD_JS
    + r"""
  document.documentElement.style.setProperty('scroll-behavior', 'auto', 'important');
  const vw = document.documentElement.clientWidth, vh = innerHeight;
  const scrolls = document.documentElement.scrollHeight > vh + EDGE;
  scrollTo(0, (document.documentElement.scrollHeight - vh) / 2);
  const frame = () => new Promise(requestAnimationFrame);
  return (async () => {
    await frame();
    await frame();
    for (const a of document.getAnimations()) {
      if (a.timeline !== document.timeline) a.play();
      else if (a.effect.getComputedTiming().endTime !== Infinity) a.finish();
    }
    await frame();
    await frame();
    const hides = new RegExp(HIDING_WORDS, 'i');
    const named = (c) => c.getAttribute('aria-label') || c.innerText || c.value || c.title || '';
    // guess, #795
    const BAR_SHARE = 0.5;
    const bars = [];
    for (const el of document.body.querySelectorAll('*')) {
      const position = getComputedStyle(el).position;
      if (position !== 'fixed' && !(position === 'sticky' && scrolls)) continue;
      if (el.matches('table *') || pinnedBox(el.parentElement) || !drawn(el)) continue;
      const r = box(el);
      if (r.bottom <= EDGE || r.top >= vh - EDGE || r.width < vw * BAR_SHARE) continue;
      if (r.top > EDGE && r.bottom < vh - EDGE) continue;
      if (!el.innerText.trim() && !el.querySelector(CONTROLS)) continue;
      const controls = [...document.querySelectorAll('button, [role=button], summary, a[href^="#"], input[type=button], input[type=submit]')].filter(drawn);
      const hideable = controls.some((c) => (el.contains(c) && hides.test(named(c)))
        || (el.id && (c.getAttribute('aria-controls') || '').split(/\s+/).includes(el.id)))
        || (el.matches('details') || !!el.querySelector(':scope > details:only-child'));
      bars.push({ label: label(el), height: Math.round(Math.min(r.bottom, vh) - Math.max(r.top, 0)), hideable });
    }
    return bars;
  })();
}
"""
)

COVERED_JS = (
    r"(EDGE) => {"
    + HEAD_JS
    + r"""
  const controls = [...document.querySelectorAll(CONTROLS)].filter((c) => !c.disabled && c.tabIndex >= 0 && drawn(c));
  const covered = new Map();
  // guess, #795
  const COVER_GRID = [0.02, 0.25, 0.5, 0.75, 0.98];
  const over = (el) => {
    const r = box(el);
    const left = Math.max(r.left, 0), right = Math.min(r.right, innerWidth);
    const top = Math.max(r.top, 0), bottom = Math.min(r.bottom, innerHeight);
    if (right - left <= EDGE || bottom - top <= EDGE) return null;
    let cover = null;
    for (const x of COVER_GRID) {
      for (const y of COVER_GRID) {
        const hit = document.elementFromPoint(left + (right - left) * x, top + (bottom - top) * y);
        const bar = hit && pinnedBox(hit);
        if (!bar || bar.contains(el) || el.contains(hit)) return null;
        cover = bar;
      }
    }
    return cover;
  };
  scrollTo(0, 0);
  for (const order of [controls, [...controls].reverse()]) {
    for (const el of order) {
      el.focus();
      if (document.activeElement !== el) continue;
      const bar = over(el);
      if (bar) covered.set(el, bar);
    }
  }
  return [...covered].map(([el, bar]) => [label(el), label(bar)]);
}
"""
)

# guess, #795
HIDING_WORDS = r"\b(close|hide|dismiss|collapse|minimi[sz]e|accept|reject|decline|got it|ok)\b|^\s*[×✕✖x]\s*$"

COVER_JS = """
() => {
  const meta = [...document.querySelectorAll('meta[name="viewport" i]')].pop();
  return !!meta && /viewport-fit\\s*=\\s*cover/i.test(meta.content);
}
"""

EDGES_JS = (
    r"([inset, EDGE]) => {"
    + HEAD_JS
    + r"""
  document.documentElement.style.setProperty('scroll-behavior', 'auto', 'important');
  const vw = document.documentElement.clientWidth, vh = innerHeight;
  const things = [];
  const range = document.createRange();
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walk.nextNode(); n; n = walk.nextNode()) {
    const el = n.parentElement;
    if (!n.data.trim() || el.closest('script, style, noscript, svg, option') || !drawn(el)) continue;
    things.push([el, () => { range.selectNodeContents(n); return [...range.getClientRects()]; }]);
  }
  for (const el of document.body.querySelectorAll(CONTROLS)) if (drawn(el)) things.push([el, () => [face(el)]]);
  const face = (el) => {
    const r = box(el), s = getComputedStyle(el), n = (v) => parseFloat(v) || 0;
    if (el.matches('input, select, textarea')) return r;
    const left = r.left + (r.left <= EDGE ? n(s.paddingLeft) : 0), right = r.right - (r.right >= vw - EDGE ? n(s.paddingRight) : 0);
    const top = r.top + (r.top <= EDGE ? n(s.paddingTop) : 0), bottom = r.bottom - (r.bottom >= vh - EDGE ? n(s.paddingBottom) : 0);
    return { left, right, top, bottom, width: right - left, height: bottom - top };
  };
  const slides = (el) => {
    for (let e = el; e && e !== document.body; e = e.parentElement) {
      if (/auto|scroll/.test(getComputedStyle(e).overflowX) && e.scrollWidth > e.clientWidth + EDGE) return true;
    }
    return false;
  };
  const deep = new Map();
  const note = (el, edge, by) => {
    if (by <= EDGE) return;
    const held = deep.get(el) || {};
    held[edge] = Math.max(held[edge] || 0, by);
    deep.set(el, held);
  };
  const read = (at) => {
    for (const [el, rects] of things) {
      const pinned = pinnedBox(el);
      for (const r of rects()) {
        if (!r.width || !r.height || r.right <= 0 || r.left >= vw) continue;
        if (at === 'top' && inset.left && !slides(el)) note(el, 'left', inset.left - r.left);
        if (at === 'top' && inset.right && !slides(el)) note(el, 'right', r.right - (vw - inset.right));
        if (r.bottom <= 0 || r.top >= vh) continue;
        if (inset.top && (at === 'top' || pinned)) {
          if (!pinned || box(pinned).top <= EDGE) note(el, 'top', inset.top - r.top);
        }
        if (inset.bottom && at === 'end' && !pinned) note(el, 'bottom', r.bottom - (vh - inset.bottom));
      }
    }
  };
  const settled = () => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)));
  return (async () => {
    scrollTo(0, 0);
    await settled();
    read('top');
    scrollTo(0, document.documentElement.scrollHeight);
    await settled();
    read('end');
    return { seen: things.length > 0, deep: [...deep].map(([el, by]) => [label(el), by]) };
  })();
}
"""
)

MIRROR_JS = (
    r"([logo, EDGE]) => {"
    + HEAD_JS
    + r"""
  // guess, #795: the middle tenth of the page is neither side
  const MIDDLE = 0.05;
  // guess, #795
  const PANE_SHARE = 0.5;
  // guess, #795
  const FILL_INSET = EDGE * 2;
  const vw = document.documentElement.clientWidth;
  const at = new Map([...document.querySelectorAll('*')].map((e, i) => [e, i]));
  const KEPT = '[dir=ltr]:not(html), pre, code, kbd, samp, svg, math, canvas, video, audio, iframe, [role=application], [class~=map i], [class*=leaflet i], [class*=mapbox i]';
  const kept = (el) => !!el.closest(KEPT);
  const sides = [], rows = [], fills = [];
  const inline = (el) => getComputedStyle(el).display.startsWith('inline');
  const PARTS = `label, ${CONTROLS}`;
  const reads = (n) => n.nodeType === Node.TEXT_NODE || n.nodeType === Node.ELEMENT_NODE && drawn(n)
    && !['absolute', 'fixed'].includes(getComputedStyle(n).position) && !n.matches(PARTS) && !n.querySelector(PARTS);
  const wordsBetween = (a, b) => {
    for (let n = a.nextSibling; n && n !== b; n = n.nextSibling) {
      if (reads(n) && /\p{L}/u.test(n.textContent)) return true;
    }
    return false;
  };
  const side = (el, what, r) => {
    const from = ((r.left + r.right) / 2 / vw) - 0.5;
    sides.push({ at: at.get(el), label: label(el), what, side: Math.abs(from) < MIDDLE ? 'middle' : from < 0 ? 'left' : 'right' });
  };
  const spread = (els) => {
    const all = els.map(box);
    return { left: Math.min(...all.map((r) => r.left)), right: Math.max(...all.map((r) => r.right)) };
  };
  const banner = document.querySelector('header, [role=banner]');
  const logos = logo ? [...document.querySelectorAll(logo)] : [];
  for (const el of logos) if (drawn(el) && !kept(el)) side(el, 'logo', box(el));
  for (const nav of document.querySelectorAll('nav, [role=navigation]')) {
    if (!banner || !banner.contains(nav) || !drawn(nav) || kept(nav)) continue;
    const links = [...nav.querySelectorAll('a[href], button')].filter(drawn);
    if (links.length) side(nav, 'navigation', spread(links));
  }
  const panes = [...document.querySelectorAll('aside, [role=complementary], [role=navigation], nav')]
    .filter((el) => drawn(el) && !kept(el) && !(banner && banner.contains(el)) && box(el).width < vw * PANE_SHARE && box(el).height > innerHeight * PANE_SHARE);
  for (const el of panes) side(el, 'side pane', box(el));
  for (const c of document.querySelectorAll('[aria-controls]')) {
    const ids = c.getAttribute('aria-controls').split(/\s+/);
    if (drawn(c) && !kept(c) && panes.some((p) => ids.includes(p.id))) side(c, 'pane toggle', box(c));
  }
  for (const el of document.body.querySelectorAll('*')) {
    if (kept(el)) continue;
    const items = [...el.children].filter((c) => getComputedStyle(c).display !== 'inline'
      && !['absolute', 'fixed'].includes(getComputedStyle(c).position) && drawn(c));
    if (items.length < 2 || items.every((c) => c.matches('input[maxlength="1"]'))) continue;
    const sentence = items.some((c, i) => i && inline(items[i - 1]) && inline(c) && wordsBetween(items[i - 1], c));
    let on = 0, back = 0;
    for (let i = 1; i < items.length; i++) {
      if (sentence && inline(items[i - 1]) && inline(items[i])) continue;
      const a = box(items[i - 1]), b = box(items[i]);
      if (Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) <= EDGE) continue;
      if (b.left >= a.right - EDGE) on++;
      else if (b.right <= a.left + EDGE) back++;
    }
    if (on || back) rows.push({ at: at.get(el), label: label(el), runs: on && back ? 'both' : on ? 'on' : 'back' });
  }
  for (const el of document.querySelectorAll('[role=progressbar], [role=meter]')) {
    if (!drawn(el) || kept(el) || el.matches('progress, meter')) continue;
    const r = box(el);
    const fill = [...el.querySelectorAll('*')].filter(drawn).map((e) => [e, box(e)])
      .filter(([, b]) => b.width < r.width - EDGE).sort((a, b) => b[1].width - a[1].width)[0];
    if (!fill) continue;
    const [, b] = fill;
    fills.push({ at: at.get(el), label: label(el),
      side: Math.abs(b.left - r.left) <= FILL_INSET ? 'left' : Math.abs(b.right - r.right) <= FILL_INSET ? 'right' : 'middle' });
  }
  return { rtl: getComputedStyle(document.body).direction === 'rtl', sides, rows, fills };
}
"""
)


def container_faults(read, edge):
    # guess, #795
    unchanged = edge / 2
    faults = collections.defaultdict(list)
    held = collections.defaultdict(dict)
    for width, chain in read:
        for c in chain:
            held[c["at"], c["label"]][width] = c
    order = sorted(width for width, _ in read)
    fixed = collections.defaultdict(dict)
    for key, by_width in held.items():
        most = max(c["width"] for c in by_width.values())
        grows = any(
            c["width"] < most - edge and c["width"] >= c["room"] * FILLED
            for c in by_width.values()
        )
        for a, b in zip(order, order[1:], strict=False):
            if a not in by_width or b not in by_width:
                continue
            low, high = by_width[a], by_width[b]
            if (
                abs(high["width"] - low["width"]) <= unchanged
                and high["room"] - low["room"] > edge
                and high["width"] < high["room"] - edge
                and not (high["capped"] or low["capped"] or high["hugs"])
                and not (grows and high["width"] >= most - edge)
            ):
                for w in (a, b):
                    fixed[w].setdefault(
                        key,
                        f"stays {low['width']:.0f} px wide from {a} to {b} px, "
                        f"with {by_width[w]['room']:.0f} px to fill",
                    )
        for w, c in by_width.items():
            if c["width"] > c["room"] + edge and not c["hugs"]:
                fixed[w][key] = (
                    f"is {c['width']:.0f} px wide in {c['room']:.0f} px of room"
                )
    for width, chain in read:
        for c in chain:
            why = fixed[width].get((c["at"], c["label"]))
            if why:
                faults[width].append(_fault("fluid-width", c["label"], why))
                break
    return dict(faults)


def _fault(kind, subject, detail):
    return {"kind": kind, "subject": subject, "detail": detail}


def pinned_faults(page, load, js, *, under, edge):
    found, seen = {}, False
    across = conditions.PHONE_ACROSS[0]
    for view in ((across, round(under) - 1), ZOOMED_IN):  # ruling:R795-1
        size = f"{view[0]} by {view[1]} px"
        load(page, view)
        bars = page.evaluate(js["pinned"], [edge, HIDING_WORDS])
        seen = seen or bool(bars)
        faults = [
            _fault(
                "short-viewport",
                bar["label"],
                f"stays pinned over {bar['height']} px of a {size} viewport, "
                "with nothing to hide it",
            )
            for bar in bars
            if not bar["hideable"]
        ]
        if bars:
            load(page, view)
            faults += [
                _fault(
                    "short-viewport",
                    control,
                    f"is wholly under {bar} when focused in a {size} viewport",
                )
                for control, bar in page.evaluate(js["covered"], edge)
            ]
        found[view[0]] = faults
    for view in ((across, TALL), (ZOOMED_IN[0], TALL)):
        if not seen:
            load(page, view)
            seen = bool(page.evaluate(js["pinned"], [edge, HIDING_WORDS]))
    return found, seen


def edge_faults(page, load, js, *, edge):
    cdp = page.context.new_cdp_session(page)
    found, seen = {}, False
    for notch in NOTCHES:
        insets = {side: getattr(notch, side) for side in EDGES}
        cdp.send("Emulation.setSafeAreaInsetsOverride", {"insets": insets})
        load(page, (notch.width, notch.height))
        if not page.evaluate(COVER_JS):
            return {}, False
        got = page.evaluate(js["edges"], [insets, edge])
        seen = seen or got["seen"]
        found[notch.width] = [
            _fault(
                "safe-area",
                subject,
                "; ".join(
                    f"runs {round(by[side])} px into the {insets[side]} px a phone's "
                    f"{side} edge takes, as nothing pads it by "
                    f"env(safe-area-inset-{side})"
                    for side in EDGES
                    if side in by
                ),
            )
            for subject, by in got["deep"]
        ]
    return found, seen


def unmirrored(ltr, rtl):
    if ltr["rtl"]:
        return "the page stays right to left under dir=ltr, with no left-to-right render to set it against"
    if not rtl["rtl"]:
        return "the page stays left to right under dir=rtl, with no right-to-left render to judge"
    return None


def mirror_faults(ltr, rtl):
    out = []

    def pairs(name):
        there = {(x["at"], x["label"]): x for x in rtl[name]}
        for here in ltr[name]:
            other = there.get((here["at"], here["label"]))
            if other:
                yield here, other

    def stays(here, other):
        return here["side"] == other["side"] != "middle"

    def fault(here, detail):
        out.append(_fault("rtl-layout", here["label"], detail))

    for here, other in pairs("sides"):
        if stays(here, other):
            fault(here, f"the {here['what']} stays at the {here['side']} right to left")
    for here, other in pairs("rows"):
        if here["runs"] == other["runs"] == "on":
            fault(here, "its items keep their left-to-right order right to left")
    for here, other in pairs("fills"):
        if stays(here, other):
            fault(here, f"its bar still fills from the {here['side']} right to left")
    return out


def mirrored(ltr):
    return any(ltr[name] for name in ("sides", "rows", "fills"))
