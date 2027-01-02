import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402
from fail_open import expected  # noqa: E402


answering = siblings.load(HERE, "access-answers.py")
prelude = siblings.load(HERE, "access-page.py")
overlay = siblings.load(HERE, "drive-overlay.py")
pointer = siblings.load(HERE, "drive-pointer.py")

WALKED = (
    "vault.skip-link",
    "vault.visual-order",
    "vault.scroller-focus",
    "vault.roving-focus",
    "vault.carousel-focus",
    "vault.ring-outline",
    "vault.focus-colour-kept",
    "vault.focus-visible",
)
DRIVEN = (
    "vault.roving-focus",
    "vault.menu-focus",
    "vault.carousel-focus",
    "vault.focus-visible",
)

ROTATE_MS = 6000  # guess, #501
STILL_SLACK_MS = 500  # guess, #501
ROTATE_POLL_MS = 250  # guess, #501
ROTATE_NOISE = 8  # guess, #501
PRESS_TRIES = 4  # guess, #501
FIELD_TRIES = 2  # guess, #501
CHROMA = 24  # guess, #501
ROW_SHARE = 0.5  # guess, #501
EXAMPLES = 3  # guess, #501

CONTROL_NAMES_JS = r"""
const nameMatches = (e, pattern) => [e.getAttribute('aria-label'), e.title, e.textContent, e.value].some((n) => n && pattern.test(n));
const step = /\b(prev|previous|next|back|forward)\b|^\s*[‹›←→<>]\s*$/i, ahead = /\b(next|forward)\b|^\s*[›→>]\s*$/i;
"""

COMPOSITES_JS = (
    CONTROL_NAMES_JS
    + r"""
const COMPOSITE = {
  tablist: ['[role=tab]', 'ArrowRight'],
  radiogroup: ['[role=radio], input[type=radio]', 'ArrowDown'],
  toolbar: ['button, [role=button], a[href], input, select, [tabindex]', 'ArrowRight'],
  listbox: ['[role=option]', 'ArrowDown'],
  grid: ['[role=gridcell], [role=columnheader], [role=rowheader]', 'ArrowRight'],
  treegrid: ['[role=row]', 'ArrowDown'],
  tree: ['[role=treeitem]', 'ArrowDown'],
  menubar: ['[role=menuitem], [role=menuitemcheckbox], [role=menuitemradio]', 'ArrowRight'],
};
const groups = () => [...document.querySelectorAll(Object.keys(COMPOSITE).map((r) => `[role=${r}]`).join(', '))]
  .filter((g) => onScreen(g) && !g.closest('[inert]'));
const itemsOf = (g) => [...g.querySelectorAll(COMPOSITE[g.getAttribute('role')][0])]
  .filter((e) => onScreen(e) && !disabled(e));
const arrowOf = (g) => {
  const o = g.getAttribute('aria-orientation');
  return o === 'vertical' ? 'ArrowDown' : o === 'horizontal' ? 'ArrowRight' : COMPOSITE[g.getAttribute('role')][1];
};
const current = () => {
  const f = focused();
  const id = f && f.getAttribute('aria-activedescendant');
  return (id && f.ownerDocument.getElementById(id)) || f;
};
const tabbable = (e) => e.tabIndex >= 0 && onScreen(e) && !disabled(e) && !e.closest('[inert]');
const rotation = /\b(pause|stop|play|start|resume)\b/i;
"""
)

MARK_JS = (
    COMPOSITES_JS
    + r"""
(selectors) => {
  const k = window.__keys = { carousels: [] };
  for (const sel of selectors) for (const c of document.querySelectorAll(sel)) {
    const frame = box(c.getBoundingClientRect());
    const within = (q, a) => (!c.contains(a) && scrolls(a) ? q : clipTo(q, a));
    const out = (e) => empty(meet(visiblePart(e, box(e.getBoundingClientRect()), within), frame));
    const unseen = new Set([...c.querySelectorAll(TARGET)].filter((e) => tabbable(e) && out(e)));
    const heard = [...c.querySelectorAll('*')].filter((e) => drawsOwnText(e) &&
      onScreen(e) && out(e) && !e.closest('[inert], [aria-hidden=true]')).map((e) => label(e));
    k.carousels.push({ el: c, unseen, heard });
  }
}
"""
)

RING_JS = r"""
(i) => {
  const el = window.__walk.els[i];
  const stands = [el, ...(el.labels || [])];
  for (let p = el.parentElement, n = 0; p && p !== document.body && n < WRAPPERS; p = p.parentElement, n++) {
    if ([...p.querySelectorAll(TARGET)].some((t) => t !== el && !el.contains(t))) break;
    stands.push(p);
  }
  const r = box(el.getBoundingClientRect());
  const part = meet(visiblePart(el, r), [0, 0, document.documentElement.clientWidth, innerHeight]);
  const colours = (s) => (s.match(/(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color)\([^)]*\)|#[0-9a-f]{3,8}\b/gi) || []).map(rgba);
  return {
    subject: label(el),
    full: !empty(r) && part.every((v, k) => Math.abs(v - r[k]) <= 1),
    looks: stands.map((e) => {
      const cs = css(e);
      const sides = ['Top', 'Right', 'Bottom', 'Left'];
      return {
        outline: [cs.outlineStyle, cs.outlineWidth, cs.outlineColor, cs.outlineOffset].join(' '),
        outlined: cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) > 0,
        outlineColour: rgba(cs.outlineColor),
        auto: cs.outlineStyle === 'auto',
        shadow: cs.boxShadow,
        shadowColours: cs.boxShadow === 'none' ? [] : colours(cs.boxShadow),
        border: sides.map((s) => `${cs['border' + s + 'Style']} ${cs['border' + s + 'Width']} ${cs['border' + s + 'Color']}`).join(', '),
        borderColours: sides.map((s) => rgba(cs['border' + s + 'Color'])),
        background: cs.backgroundColor,
      };
    }),
  };
}
"""

WALKED_JS = (
    COMPOSITES_JS
    + f"const ROW_SHARE = {ROW_SHARE}, EXAMPLES = {EXAMPLES};\n"
    + r"""
(full) => {
  const w = window.__walk, k = window.__keys;
  const order = [...w.forward].filter((e) => e.ownerDocument === document);
  const out = { skip: { faults: [], unmeasured: [] }, visual: [], scroller: [], roving: [], carousel: [], colours: [] };
  const inside = (outer, e) => outer === e || outer.contains(e);
  const W = document.documentElement.scrollWidth, H = document.documentElement.scrollHeight;
  const onPage = (r) => !empty(box(r)) && r.right + scrollX > 0 && r.bottom + scrollY > 0 && r.left + scrollX < W && r.top + scrollY < H;

  const main = document.querySelector('main, [role=main]');
  const banner = (e) => !!e.closest('[role=dialog], [role=alertdialog], [aria-modal=true]') ||
    ancestorsOf(e).concat([e]).some((a) => ['fixed', 'sticky'].includes(css(a).position) && /cookie|consent/i.test(a.textContent));
  const first = window.__scope ? null : order.find((e) => !banner(e));
  if (first && !main && order.some((e) => e.closest('nav, header, [role=navigation], [role=banner]'))) {
    out.skip.unmeasured.push('the page has navigation but no main element, so where its main content starts cannot be found');
  } else if (first && main && !inside(main, first)) {
    const hash = first.localName === 'a' && first.getAttribute('href') && first.getAttribute('href').startsWith('#') ? first.getAttribute('href').slice(1) : null;
    let to = null;
    try { to = hash && document.getElementById(decodeURIComponent(hash)); } catch (e) {}
    if (!hash) out.skip.faults.push({ subject: label(first), detail: `is the page's first Tab stop, and is no link to its main content` });
    else if (!to || !(inside(main, to) || to.contains(main))) out.skip.faults.push({ subject: label(first), detail: `is the page's first Tab stop, and links to #${hash}, which is not the main content` });
    else if (!full[w.els.indexOf(first)]) out.skip.faults.push({ subject: label(first), detail: 'links to the main content first, and is not shown whole in the window when it takes focus' });
  }

  for (const e of document.querySelectorAll('[tabindex]')) {
    if (e.tabIndex > 0 && order.includes(e) && inScope(e)) out.visual.push({ subject: label(e), detail: `has tabindex="${e.getAttribute('tabindex')}", which takes it out of the page's order` });
  }
  const stop = (c) => order.some((e) => inside(c, e));
  const text = (c) => /\S/.test(c.innerText || '');
  for (const p of document.body.querySelectorAll('*')) {
    const cs = css(p);
    if (!shown(p) || cs.display === 'contents') continue;
    const kids = [...p.children].filter((c) => shown(c) && !['fixed', 'sticky'].includes(css(c).position) && onPage(c.getBoundingClientRect()));
    if (kids.length < 2) continue;
    const flex = /flex/.test(cs.display), grid = /grid/.test(cs.display);
    const placed = (c) => { const s = css(c); return [s.gridRowStart, s.gridColumnStart].some((v) => v !== 'auto' && !v.startsWith('span')); };
    const why = [];
    if (flex && /reverse/.test(cs.flexDirection)) why.push(`flex-direction: ${cs.flexDirection}`);
    if (flex && cs.flexWrap === 'wrap-reverse') why.push('flex-wrap: wrap-reverse');
    if ((flex || grid) && kids.some((c) => css(c).order !== '0')) why.push('order');
    if (grid && kids.some(placed)) why.push('grid placement');
    if (grid && /dense/.test(cs.gridAutoFlow)) why.push('grid-auto-flow: dense');
    const lifted = kids.filter((c) => css(c).position === 'absolute' && stop(c));
    if (lifted.length) why.push('position: absolute');
    if (!why.length) continue;
    const items = kids.filter((c) => stop(c) || (why.some((y) => y !== 'position: absolute') && text(c)))
      .map((el) => ({ el, r: el.getBoundingClientRect() }));
    if (items.length < 2) continue;
    const rows = [];
    for (const it of [...items].sort((a, b) => a.r.top - b.r.top)) {
      const row = rows[rows.length - 1];
      const overlap = row && Math.min(row.bottom, it.r.bottom) - Math.max(row.top, it.r.top);
      if (row && overlap >= Math.min(row.bottom - row.top, it.r.height) * ROW_SHARE) {
        row.items.push(it);
        row.bottom = Math.max(row.bottom, it.r.bottom);
      } else rows.push({ top: it.r.top, bottom: it.r.bottom, items: [it] });
    }
    const rtl = cs.direction === 'rtl';
    const seen = rows.flatMap((row) => row.items.sort((a, b) => (rtl ? b.r.right - a.r.right : a.r.left - b.r.left)));
    const at = seen.findIndex((it, n) => it !== items[n]);
    if (at < 0 || !inScope(seen[at].el)) continue;
    out.visual.push({ subject: label(seen[at].el), detail: `shows before ${label(items[at].el)} but follows it in the source, moved by ${why.join(' and ')} on ${label(p)}` });
  }

  for (const e of document.body.querySelectorAll('*')) {
    const cs = css(e);
    const scrolls = (/auto|scroll/.test(cs.overflowX) && e.scrollWidth > e.clientWidth + 1) || (/auto|scroll/.test(cs.overflowY) && e.scrollHeight > e.clientHeight + 1);
    if (!scrolls || !onScreen(e) || e.closest('[inert]') || !inScope(e)) continue;
    if ([...e.querySelectorAll(TARGET)].some(tabbable)) continue;
    const named = (e.getAttribute('aria-labelledby') || '').split(/\s+/).some((id) => id && document.getElementById(id) && /\S/.test(document.getElementById(id).textContent)) ||
      /\S/.test(e.getAttribute('aria-label') || '');
    const lacks = [];
    if (!(e.hasAttribute('tabindex') && e.tabIndex >= 0)) lacks.push('tabindex="0"');
    if (e.getAttribute('role') !== 'region') lacks.push('role="region"');
    if (!named) lacks.push('name');
    if (lacks.length) out.scroller.push({ subject: label(e), detail: `scrolls, holds nothing the Tab key reaches, and has no ${lacks.join(', no ')}` });
  }

  groups().forEach((g, n) => {
    const stops = order.filter((e) => inside(g, e));
    if (!stops.length || !inScope(g)) return;
    if (stops.length > 1) {
      out.roving.push({ subject: label(g), detail: `takes ${stops.length} Tab stops (${stops.slice(0, EXAMPLES).map((e) => label(e)).join(', ')}${stops.length > EXAMPLES ? ', …' : ''}), not one with arrow keys inside` });
      return;
    }
    const items = itemsOf(g);
    if (stops[0] === g || !items.length) return;
    const chosen = items.find((e) => ['aria-selected', 'aria-checked', 'aria-pressed'].some((a) => e.getAttribute(a) === 'true') || e.checked);
    const want = chosen || items[0];
    if (!inside(want, stops[0]) && !stops[0].contains(want)) {
      out.roving.push({ subject: label(g), detail: `takes focus on ${label(stops[0])}, not its ${chosen ? 'selected' : 'first'} item ${label(want)}` });
    }
  });

  for (const { el, unseen, heard } of (k && k.carousels) || []) {
    if (!inScope(el)) continue;
    if (heard.length) out.carousel.push({ subject: label(el), detail: `keeps ${heard.slice(0, EXAMPLES).join(', ')}, on a slide out of view, in the accessibility tree, with no inert or aria-hidden` });
    const landed = order.filter((e) => unseen.has(e));
    if (landed.length) out.carousel.push({ subject: label(el), detail: `lets the Tab key land on ${landed.slice(0, EXAMPLES).map((e) => label(e)).join(', ')}, on a slide out of view` });
    const control = [...el.querySelectorAll(TARGET)].find((e) => tabbable(e) && nameMatches(e, rotation));
    const firstIn = order.find((e) => inside(el, e));
    if (control && firstIn && firstIn !== control) out.carousel.push({ subject: label(el), detail: `puts ${label(firstIn)} before its rotation control ${label(control)} in the Tab order` });
  }

  const use = (e, what, c) => { const v = rgba(c); if (v[3] > 0) out.colours.push({ subject: label(e), what, rgb: v.slice(0, 3) }); };
  for (const a of document.querySelectorAll('a[href]')) if (shown(a)) use(a, 'its text', css(a).color);
  for (const b of document.querySelectorAll('button, [role=button], input[type=button], input[type=submit], input[type=reset], ' +
    '[aria-selected=true], [aria-current]:not([aria-current=false]), [aria-pressed=true], [aria-checked=true]')) {
    if (!shown(b)) continue;
    const cs = css(b), what = b.matches('button, [role=button], input') && !b.matches('[aria-pressed=true], [aria-checked=true]') ? 'its' : 'its selected';
    use(b, `${what} fill`, cs.backgroundColor);
    for (const s of ['Top', 'Right', 'Bottom', 'Left']) if (parseFloat(cs['border' + s + 'Width']) > 0) use(b, `${what} edge`, cs['border' + s + 'Color']);
  }
  return out;
}
"""
)

DRIVE_JS = (
    COMPOSITES_JS
    + r"""
(selectors) => {
  const d = window.__drive = { groups: groups(), carousels: selectors.flatMap((s) => [...document.querySelectorAll(s)]) };
  document.addEventListener('submit', (e) => e.preventDefault(), true);
  d.steps = d.carousels.map((c) => [...c.querySelectorAll(TARGET)].filter((e) => tabbable(e) && !nameMatches(e, rotation) && nameMatches(e, step)));
  return {
    groups: d.groups.map((g) => ({ subject: label(g), items: itemsOf(g).length, arrow: arrowOf(g) })),
    carousels: d.carousels.map((c, n) => ({ subject: label(c), steps: d.steps[n].length })),
  };
}
"""
)

FOCUS_IN_JS = (
    COMPOSITES_JS
    + "(n) => { const c = window.__drive.carousels[n]; ([...c.querySelectorAll(TARGET)].find(tabbable) || c).focus({ preventScroll: true }); }"
)
STEP_JS = (
    "([n, k]) => { const e = window.__drive.steps[n][k]; e.focus(); return label(e); }"
)
MOVED_JS = "([n, k]) => window.__drive.steps[n][k] !== focused()"

ENTER_JS = (
    COMPOSITES_JS
    + r"""
(n) => {
  const g = window.__drive.groups[n];
  const start = [g, ...g.querySelectorAll('*')].find(tabbable);
  if (!start) return null;
  start.focus();
  return label(current());
}
"""
)

WHERE_JS = (
    COMPOSITES_JS
    + "(n) => { const c = current(); return { at: c ? label(c) : null, inside: !!c && window.__drive.groups[n].contains(c) }; }"
)

FRAMES_JS = (
    "() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))"
)

MENU_JS = (
    COMPOSITES_JS
    + r"""
(menu) => {
  let items = [...menu.querySelectorAll('[role=menuitem], [role=menuitemcheckbox], [role=menuitemradio]')];
  if (!items.length) items = [...menu.querySelectorAll(TARGET)];
  items = items.filter((e) => onScreen(e) && !disabled(e));
  const c = current();
  return { items: items.map(label), at: items.findIndex((e) => e === c || e.contains(c)), focus: c && c !== document.body ? label(c) : 'the page' };
}
"""
)

LOOK_JS = r"""
(el) => {
  const cs = getComputedStyle(el);
  return [cs.outlineStyle, cs.outlineWidth, cs.outlineColor, cs.boxShadow,
    ['Top', 'Right', 'Bottom', 'Left'].map((s) => cs['border' + s + 'Color'] + ' ' + cs['border' + s + 'Width']).join(), cs.backgroundColor];
}
"""

PRESSABLE_JS = (
    COMPOSITES_JS
    + r"""
([buttons, fields]) => {
  const focusOnly = /:focus(?![-\w])/g;
  const rules = [];
  let unread = false;
  const walk = (list) => {
    for (const r of list) {
      if (r.selectorText && focusOnly.test(r.selectorText)) rules.push(r.selectorText.replace(focusOnly, ''));
      focusOnly.lastIndex = 0;
      if (r.cssRules) walk(r.cssRules);
    }
  };
  for (const s of document.styleSheets) { try { walk(s.cssRules); } catch (e) { unread = true; } }
  const matching = (e) => rules.flatMap((sel, i) => { try { return e.matches(sel) ? [i] : []; } catch (x) { return []; } }).join();
  const pick = (sel, cap, kindOf) => {
    const kinds = new Set(), out = [];
    for (const e of document.querySelectorAll(sel)) {
      const kind = kindOf(e);
      if (kind === null || !tabbable(e) || kinds.has(kind) || e.closest('[role=menu], [role=dialog], dialog')) continue;
      kinds.add(kind);
      out.push(e);
      if (out.length === cap) break;
    }
    return out;
  };
  const byClass = (e) => `${e.localName} ${e.type || ''} ${e.className}`;
  const byRule = (e) => { const m = matching(e); return m ? m : unread ? byClass(e) : null; };
  const d = window.__drive;
  d.press = [
    ...pick('button, [role=button], input[type=button], input[type=submit], input[type=reset]', buttons, byRule).map((e) => ['button', e]),
    ...pick('textarea, input:not([type]), input[type=text], input[type=email], input[type=search], input[type=tel], input[type=url], input[type=number], input[type=password]', fields, byClass).map((e) => ['field', e]),
  ];
  return d.press.map(([kind, e]) => ({ kind, subject: label(e) }));
}
"""
)


def mark(page, carousels):
    page.evaluate(prelude.labelled_js(MARK_JS), list(carousels))


def ring(frame, i):
    on = frame.evaluate(prelude.labelled_js(RING_JS), i)
    pointer.blur(frame)
    frame.evaluate(prelude.labelled_js("() => settled()"))
    off = frame.evaluate(prelude.labelled_js(RING_JS), i)
    frame.evaluate("(i) => window.__walk.els[i].focus({ preventScroll: true })", i)
    return {
        "subject": on["subject"],
        "full": on["full"],
        "on": on["looks"],
        "off": off["looks"],
    }


def _chromatic(rgb):
    return max(rgb) - min(rgb) > CHROMA


def _hex(rgb):
    return "#" + "".join(f"{round(c):02x}" for c in rgb)


def rings(readings, unseen):
    outline, removed, colours = [], [], []
    for r in readings:
        changed = [
            (on, off) for on, off in zip(r["on"], r["off"], strict=True) if on != off
        ]
        if r["subject"] in unseen and not r["on"][0]["outlined"]:
            removed.append(
                {
                    "subject": r["subject"],
                    "detail": "takes the browser's focus ring off (outline: none) and draws none in its place",
                }
            )
        if not changed:
            continue
        lined = any(
            on["outline"] != off["outline"]
            and on["outlined"]
            or on["outlined"]
            and on["outlineColour"][3] == 0
            for on, off in changed
        )
        if not lined:
            by = sorted(
                {
                    what
                    for on, off in changed
                    for what, key in (
                        ("box-shadow", "shadow"),
                        ("border", "border"),
                        ("background", "background"),
                    )
                    if on[key] != off[key]
                }
            )
            if by:
                outline.append(
                    {
                        "subject": r["subject"],
                        "detail": f"shows focus by its {' and '.join(by)} alone, with no outline, which forced-colours mode takes off or recolours",
                    }
                )
        for on, off in changed:
            if (
                on["outline"] != off["outline"]
                and on["outlined"]
                and not on["auto"]
                and on["outlineColour"][3] > 0
            ):
                colours.append((tuple(on["outlineColour"][:3]), r["subject"]))
            if on["shadow"] != off["shadow"]:
                colours += [
                    (tuple(c[:3]), r["subject"])
                    for c in on["shadowColours"]
                    if c[3] > 0
                ]
            if on["border"] != off["border"]:
                colours += [
                    (tuple(c[:3]), r["subject"])
                    for c, was in zip(
                        on["borderColours"], off["borderColours"], strict=True
                    )
                    if c != was and c[3] > 0
                ]
    return {"vault.ring-outline": outline, "vault.focus-visible": removed}, colours


def kept(colours, uses):
    faults, said = [], set()
    ring_colours = {}
    for rgb, subject in colours:
        if _chromatic(rgb):
            rgb = tuple(round(c) for c in rgb)
            if ring_colours and rgb not in ring_colours:
                first, on = next(iter(ring_colours.items()))
                faults.append(
                    {
                        "subject": subject,
                        "detail": f"draws its focus ring in {_hex(rgb)}, a second focus colour beside {_hex(first)} on {on}",
                    }
                )
            ring_colours.setdefault(rgb, subject)
    for u in uses:
        rgb = tuple(u["rgb"])
        if rgb in ring_colours and (u["subject"], u["what"]) not in said:
            said.add((u["subject"], u["what"]))
            faults.append(
                {
                    "subject": u["subject"],
                    "detail": f"draws {u['what']} in {_hex(rgb)}, the colour focus rings are drawn in, as on {ring_colours[rgb]}",
                }
            )
    return faults


def walked(page, readings, unseen):
    out = {qid: answering.unjudged() for qid in WALKED}
    full = {str(r["i"]): r["full"] for r in readings if r["main"]}
    pointer.blur(page)
    got = page.evaluate(prelude.labelled_js(WALKED_JS), full)
    out["vault.skip-link"].faults.extend(got["skip"]["faults"])
    out["vault.skip-link"].unmeasured.extend(got["skip"]["unmeasured"])
    for qid, key in (
        ("vault.visual-order", "visual"),
        ("vault.scroller-focus", "scroller"),
        ("vault.roving-focus", "roving"),
        ("vault.carousel-focus", "carousel"),
    ):
        out[qid].faults.extend(got[key])
    found, colours = rings(readings, unseen)
    for qid, faults in found.items():
        out[qid].faults.extend(faults)
    out["vault.focus-colour-kept"].faults.extend(kept(colours, got["colours"]))
    if any(not r["main"] for r in readings):
        for qid in WALKED:
            out[qid].notes.append(
                "focus inside a frame was judged for its ring alone, not for its order, widgets or skip link"
            )
    return out


def _frames(page):
    page.evaluate(FRAMES_JS)


def _arrows(page, groups):
    faults = []
    for n, g in enumerate(groups):
        if g["items"] < 2:
            continue
        was = page.evaluate(prelude.labelled_js(ENTER_JS), n)
        if was is None:
            continue
        page.keyboard.press(g["arrow"])
        _frames(page)
        now = page.evaluate(prelude.labelled_js(WHERE_JS), n)
        if not now["inside"]:
            faults.append(
                {
                    "subject": g["subject"],
                    "detail": f"loses focus to {now['at'] or 'the page'} on {g['arrow']}, which should move it to its next item",
                }
            )
        elif now["at"] == was:
            faults.append(
                {
                    "subject": g["subject"],
                    "detail": f"keeps focus on {was} when {g['arrow']} is pressed, which should move it to its next item",
                }
            )
    return faults


def _closed(page, ov):
    from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

    try:
        page.wait_for_function(
            "(el) => {" + overlay.LIB_JS + "return !isOpen(el); }",
            arg=ov.target,
            timeout=overlay.SETTLE_CAP_MS,
        )
    except PlaywrightTimeoutError:
        return False
    return not overlay.settle_overlay(page, ov)["open"]


def _menu(page, ov, wrong):
    def focused():
        return page.evaluate(prelude.labelled_js(MENU_JS), ov.target)

    if not overlay.open(page, ov, by="keyboard")["open"]:
        wrong.append("does not open its menu when Enter is pressed on it")
        return
    got = focused()
    if got["items"] and got["at"] != 0:
        wrong.append(
            f"opening it by Enter leaves focus on {got['focus']}, not its first item"
        )
    if got["at"] == 0 and len(got["items"]) > 1:
        page.keyboard.press("ArrowDown")
        if not overlay.settle_overlay(page, ov)["open"] or focused()["at"] != 1:
            wrong.append("Down Arrow does not move focus to its next item")
    state = overlay.close(page, ov, by="escape")
    if state["open"]:
        wrong.append("Escape does not close it")
    elif not ov.trigger.evaluate(
        "(t) => t === document.activeElement || t.contains(document.activeElement)"
    ):
        wrong.append(
            f"Escape leaves focus on {state['focus'] or 'the page'}, not the button that opened it"
        )
    if not state["open"] and overlay.open(page, ov, by="keyboard")["open"]:
        page.keyboard.press("Tab")
        if not _closed(page, ov):
            wrong.append("Tab leaves it open")
            overlay.close(page, ov, by="escape")
    if overlay.open(page, ov, by="keyboard", key="ArrowUp")["open"]:
        got = focused()
        if got["items"] and got["at"] != len(got["items"]) - 1:
            wrong.append(
                f"opening it by Up Arrow leaves focus on {got['focus']}, not its last item"
            )
        overlay.close(page, ov, by="escape")


def _menus(page):
    faults, unmeasured = [], []
    for ov in overlay.find(page):
        if ov.kind != "menu" or ov.trigger is None:
            continue
        wrong = []
        try:
            _menu(page, ov, wrong)
        except overlay.OverlayError as exc:
            expected(exc, "said as unmeasured")
            unmeasured.append(str(exc))
        if wrong:
            faults.append({"subject": ov.name, "detail": "; ".join(wrong)})
    return faults, unmeasured


SIG_JS = r"""
  const sig = (images = false) => {
    const o = e.getBoundingClientRect();
    return [...(images ? [e] : []), ...e.querySelectorAll('*')].slice(0, limit).map((d) => {
      const r = d.getBoundingClientRect(), s = getComputedStyle(d);
      return [r.left - o.left, r.top - o.top, r.width, r.height].map(Math.round).join(',') + ',' + s.opacity + ',' + s.visibility
        + (images ? `,${d.currentSrc || ''},${s.backgroundImage}` : '');
    }).join(';');
  };
"""
SHOWN_JS = "(e, limit) => {" + SIG_JS + "  return sig(true);\n}"
WATCH_JS = (
    "(e, limit) => {"
    + SIG_JS
    + r"""
  const first = sig(), watch = { moved: false, on: true };
  e.__watch = watch;
  const tick = () => {
    if (!watch.on) return;
    if (sig() !== first) watch.moved = true;
    else requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}
"""
)
STILL_JS = (
    "(e, [limit, ms, within]) => new Promise((done) => {"
    + SIG_JS
    + r"""
  const box = e.getBoundingClientRect();
  const over = (r) => r.left < box.right && box.left < r.right && r.top < box.bottom && box.top < r.bottom;
  const drawnOver = () => document.getAnimations().some((a) => a.playState === 'running' &&
    Number.isFinite(a.effect?.getComputedTiming().endTime) && a.effect.target &&
    !e.contains(a.effect.target) && !a.effect.target.contains(e) && over(a.effect.target.getBoundingClientRect()));
  let last = sig(), since = performance.now();
  const began = since;
  const tick = (now) => {
    const s = sig();
    if (s !== last || drawnOver()) { last = s; since = now; }
    else if (now - since >= ms) return done(true);
    if (now - began >= within) return done(false);
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
})
"""
)
WATCH_LIMIT = 200

Span = collections.namedtuple("Span", "subject span")
Driven = collections.namedtuple("Driven", "answers spans")


def _shot(page, handle, in_window):
    import io

    import numpy as np
    from PIL import Image

    if in_window:  # #647
        handle.scroll_into_view_if_needed()
        box = handle.bounding_box()
        if not box or box["width"] < 1 or box["height"] < 1:
            raise ValueError("the carousel has no box in the window to shoot")
        shot = page.screenshot(clip=box, animations="allow")
    else:
        shot = handle.screenshot(animations="allow")
    return np.asarray(Image.open(io.BytesIO(shot)).convert("RGB")).astype(int)


def _differs(a, b):
    return a.shape != b.shape or bool((abs(a - b) > ROTATE_NOISE).any())


def change(page, handle, within_ms, in_window=False):
    handle.evaluate(WATCH_JS, WATCH_LIMIT)
    clock = prelude.clock(page.context)
    start, began = _shot(page, handle, in_window), clock.now(page)
    try:
        while (waited := clock.now(page) - began) < within_ms:
            clock.wait(page, ROTATE_POLL_MS)
            if handle.evaluate("(e) => e.__watch.moved") or _differs(
                start, _shot(page, handle, in_window)
            ):
                return waited + ROTATE_POLL_MS
        return None
    finally:
        handle.evaluate("(e) => { e.__watch.on = false; }")


def turns_js(selectors, since, until, origin_js):
    return (
        "(([selectors, since, until, limit]) => {"
        + r"""
  const frame = window.requestAnimationFrame.bind(window), wait = window.setTimeout.bind(window);
  const turns = window.__turns = [], origin = """
        + origin_js
        + r""";
  wait(() => {
    for (const e of selectors.flatMap((s) => [...document.querySelectorAll(s)])) {
"""
        + SIG_JS
        + r"""
      const first = sig(true), turn = { el: e, at: null };
      turns.push(turn);
      const tick = (now) => {
        if (now > origin + until) return;
        if (sig(true) !== first) turn.at = now;
        else frame(tick);
      };
      frame(tick);
    }
  }, Math.max(0, origin + since - performance.now()));
})"""
        + f"({json.dumps([list(selectors), since, until, WATCH_LIMIT])});"
    )


TURNED_JS = r"""
(e) => {
  const t = (window.__turns || []).find((t) => t.el === e);
  return t ? t.at !== null : null;
}
"""


def turned(page, handles, until):
    clock = prelude.clock(page.context)
    starts = [_shot(page, h, True) for h in handles]
    read = min(prelude.page_now(page), until)
    moved = [False] * len(handles)

    def judged():
        return [m or h.evaluate(TURNED_JS) for h, m in zip(handles, moved, strict=True)]

    while not all(judged()) and (left := until - prelude.page_now(page)) > 0:
        clock.wait(page, min(ROTATE_POLL_MS, left))
        moved = [
            m or _differs(s, _shot(page, h, True))
            for h, s, m in zip(handles, starts, moved, strict=True)
        ]
    return judged(), read


def still(handle):
    return handle.evaluate(STILL_JS, [WATCH_LIMIT, ROTATE_POLL_MS, ROTATE_MS])


def _carousels(page, carousels):
    faults, unmeasured, spans = [], [], []
    for n, c in enumerate(carousels):
        handle = page.evaluate_handle(
            "(n) => window.__drive.carousels[n]", n
        ).as_element()
        span = _span(page, handle)
        spans.append(Span(c["subject"], span))
        if isinstance(span, str):
            unmeasured.append(f"{c['subject']} {span}")
        elif span is not None:
            hold = span + STILL_SLACK_MS
            page.evaluate(prelude.labelled_js(FOCUS_IN_JS), n)
            if change(page, handle, hold) is not None:
                faults.append(
                    {
                        "subject": c["subject"],
                        "detail": "keeps rotating while focus is inside it",
                    }
                )
            pointer.blur(page)
            still(handle)
            try:
                pointer.hover(page, handle, wait=False)  # #732
                still(handle)
                if change(page, handle, hold) is not None:
                    faults.append(
                        {
                            "subject": c["subject"],
                            "detail": "keeps rotating while the pointer is over it",
                        }
                    )
            except pointer.PointerError as exc:
                unmeasured.append(f"{c['subject']} cannot be hovered: {exc}")
        for k in range(c["steps"]):
            name = page.evaluate(prelude.labelled_js(STEP_JS), [n, k])
            page.keyboard.press("Enter")
            _frames(page)
            moved = page.evaluate(prelude.labelled_js(MOVED_JS), [n, k])
            if moved:
                faults.append(
                    {
                        "subject": c["subject"],
                        "detail": f"moves focus away from {name} when it is pressed",
                    }
                )
    return faults, unmeasured, spans


def _span(page, handle):
    if change(page, handle, ROTATE_MS) is None:
        return None
    if not still(handle):
        return f"never holds still for {ROTATE_POLL_MS} ms within {ROTATE_MS} ms, so its rotation cannot be timed"
    span = change(page, handle, ROTATE_MS)
    if span is None:
        return f"changed once and then held for {ROTATE_MS} ms, so its rotation cannot be timed"
    still(handle)
    return span


BLOCK_JS = r"""
(on) => {
  if (on) {
    window.__block = (e) => { e.stopImmediatePropagation(); e.preventDefault(); };
    addEventListener('click', window.__block, true);
  } else removeEventListener('click', window.__block, true);
}
"""


def _presses(page):
    faults, unmeasured = [], []
    pressed = page.evaluate(
        prelude.labelled_js(PRESSABLE_JS), [PRESS_TRIES, FIELD_TRIES]
    )
    page.evaluate(BLOCK_JS, True)
    away = False
    for n, p in enumerate(pressed):
        el = page.evaluate_handle("(n) => window.__drive.press[n][1]", n).as_element()
        pointer.blur(page)
        try:
            if not away:
                pointer.leave(page, el)
                away = True
            page.evaluate(prelude.labelled_js("() => settled()"))
            rest = el.evaluate(LOOK_JS)
            pointer.click(page, el)
            pointer.leave(page, el)
        except pointer.PointerError as exc:
            unmeasured.append(f"{p['subject']} cannot be clicked: {exc}")
            continue
        if not el.evaluate("(e) => e === document.activeElement"):
            continue
        page.evaluate(prelude.labelled_js("() => settled()"))
        now = el.evaluate(LOOK_JS)
        if p["kind"] == "button" and now[:4] != rest[:4]:
            faults.append(
                {
                    "subject": p["subject"],
                    "detail": "draws a focus ring when clicked with the mouse: its focus style is set on :focus, not :focus-visible",
                }
            )
        elif p["kind"] == "field" and now == rest:
            faults.append(
                {"subject": p["subject"], "detail": "shows no focus when clicked into"}
            )
    pointer.blur(page)
    page.evaluate(BLOCK_JS, False)
    return faults, unmeasured


def driven(context, url, carousels, *, mouse):
    out = {qid: answering.unjudged() for qid in DRIVEN}
    page = context.new_page()
    page.add_init_script(pointer.WATCH_JS)
    page.goto(url, wait_until="load")
    page.evaluate("() => document.fonts.ready")
    got = page.evaluate(prelude.labelled_js(DRIVE_JS), list(carousels))
    out["vault.roving-focus"].faults.extend(_arrows(page, got["groups"]))
    faults, unmeasured, spans = _carousels(page, got["carousels"])
    out["vault.carousel-focus"].faults.extend(faults)
    out["vault.carousel-focus"].unmeasured.extend(unmeasured)
    if mouse:
        faults, unmeasured = _presses(page)
        out["vault.focus-visible"].faults.extend(faults)
        out["vault.focus-visible"].unmeasured.extend(unmeasured)
    faults, unmeasured = _menus(page)
    out["vault.menu-focus"].faults.extend(faults)
    out["vault.menu-focus"].unmeasured.extend(unmeasured)
    page.close()
    return Driven(out, spans)
