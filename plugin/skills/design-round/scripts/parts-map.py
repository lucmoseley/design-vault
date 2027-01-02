#!/usr/bin/env python3
"""Maps what each part of a web candidate does, for the function records in
design-critique's rules/: whether a visitor can act on it, read from the DOM.

USAGE
  python3 parts-map.py <url or file> --out DIR [--date YYYY-MM-DD] [--timeout MS]

It loads the page at conditions.py's desktop and phone widths, the phone's
with a touch screen, lets it settle as conditions.py does, and lists each
part:

- every part a visitor can act on: a link, button, form control, summary, an
  element with an ARIA widget role a visitor operates (gridcell, tabpanel,
  progressbar and separator, which hold or report, are not), an element inside
  a link or button that takes focus by a tabindex of 0 or more (a focusable
  element anywhere else, such as a scrolling region, needs another of these),
  an inline `onclick`, a click listener the page added (`addEventListener`, React's `onClick` or Vue's), and an iframe,
  whose own parts are not read. A disabled control cannot be acted on. A
  listener alone makes nothing actable where it delegates: on the root, on an
  element holding every other part a visitor can act on, or on one that holds
  any such part and itself shows no pointer cursor, as a pane does that hands
  its clicks to the buttons in it. A clickable card that holds a button and
  shows no pointer cursor reads the same, so it passes vault.one-target. What a
  listener above it acts on, such as a table's clickable row, is found by
  probe clicks (below) and counted as if the listener were its own;
- every part a visitor cannot act on that could look as if they can: an
  element holding text and no actable part that sets `cursor: pointer`, draws
  its own box (a fill unlike what is behind it, an edge on all four sides, or
  a shadow) narrower than the page, is underlined, is matched by a `:hover`
  rule, or sets text in a colour a link on the page has that is not the
  page's commonest text colour.

Where the page listens on the window, the document or an element with others
inside it, each width is loaded once more, the measured load left alone, and
each shown element outside the native controls is sent the events that count
as acting, with requests refused and history held still. An element is acted
on by delegation where a handler tests it and the test comes out true:
`closest` returns it, `matches` or `classList.contains` is true of it, or a
`dataset` read finds a value on it, as does `getAttribute` or `hasAttribute`
of anything but `class` and `id`. It counts only where it holds or is the
event's target, and sits strictly inside what is listening, never the body or
the root. An element tested true for a target outside it is struck, unless the
same handler has already matched, in the same event, an element that holds the
target and not the tested one: so a row compared with the chosen one is spared,
and a child of the matched row is struck. Of nested elements one `matches`
selector finds, only the outermost counts. The handler is stopped at a match,
before it acts.

A second pass in the same load then reads what a handler tests after a guard on
a wrapper: a matched element that holds a child element and shows no pointer
cursor. Each wrapper the first pass found, and every probed element inside it,
is probed again, and at a wrapper the handler runs on. The finds of both passes
are read together. A row that holds an element and shows no pointer cursor
reads as a wrapper, so its handler runs on too, with sends over an open
WebSocket held.

After every event of both passes the DOM is put back as it was: the same nodes,
order, attributes and text. An element keeps the path it had before the first
event, and one drawn during an event is ignored when tested.

Not seen: a handler that identifies its element another way (`tagName`, `id`,
`parentNode`, jQuery's delegated matching of a tag or class); rows inside a
wrapper that itself shows a pointer cursor; what a handler tests after a match
on a pointer row, such as a star inside the row. The DOM alone is put back: a
handler that runs on and keeps its own state, such as a flag that makes it
return early or a hold on an element it drew, which is gone once the DOM is put
back, can lose the rows probed after it. Read as acting: an element a handler
matches only to ignore, where it holds no other part. A handler that matches
nothing runs to its end in that load.

Each closed <details> whose <summary> a person could click is then opened, as
check-access.py opens it, and what it holds is listed too: a part there names
under `image` the key image it is drawn in, DIR/key-<width>-opened-<n>.png. One
that could not be read open is named under `unopened`.

For each it gives its role, `href`, box and hit area at each width (the share
of its box where a click lands on it, and what takes the rest), the part it
is nested in, the part whose click area surrounds it, and the `:hover` and
`:focus` rules that select it. Rules in a stylesheet the browser will not let
a page read are listed as unread.

A link that goes nowhere is marked `dead` with its target. The suspects are a
link to `#` alone, or to a fragment of this page that no element carries as
its id, nor an `a` as its name. `#top` goes to the page's top by the HTML
standard, and a link given a click of its own may act through `#`, so neither
is one. The page may route a suspect's fragment by script, so it is followed,
in a load of its own: the fragment is navigated to, never clicked, so a click
the page handles from an outer element is not seen. The link is dead only
where that changes nothing the page shows, its drawn text, images, frames,
canvases and videos, both from load and from a route that did change
something: another suspect, or one of the first five other fragments the page
links to. Scroll position is no change, nor is content that changes by
itself, such as a clock. Where a router shows its default page for a fragment
it does not know, a link to a broken route is not marked. A link is marked
though its route works where the route takes over 1.5 s to draw once its data
is in, or draws only what also differs by chance from one load of the page to
the next. gate.js tally fails
vault.affordance on each dead part, whatever it looks like.

scroll-reveal.py scrolls a page that watches its scrolling once through at each
width before its parts are listed or probed, and inside each <details> opened.
Text it could not judge is listed as
text not judged, in the report and parts.json's "text_not_judged", and a
vault.one-target that would have passed answers "not judged".

It answers vault.one-target. A part fails it where it sits in another
actable part: in the markup, or with that part's click area on two or more
of its sides, as for a button flush in a card's corner. A tree item in another
item's child group does neither against it. An element that only a listener
acts on is the item's own row, and no second part, where it holds all the
item's text, child items aside, and the item has no listener and holds no
other action beside it.

Each part gets an id, p1 onwards in document order, that says nothing of what
it does; gate.js tally compares the critics' vault.affordance answers with it.

It writes DIR/parts.json (every part and the answer, for the building session
and the tally), DIR/key.txt (each id and its text, for the critics) and
DIR/key-desktop.png and DIR/key-phone.png (the page with each part outlined
and its id beside it), deleting any an earlier run left there.

EXITS 0 vault.one-target passes / 1 it fails (each fault printed) / 2 the
arguments are wrong / 3 Playwright, its browser, numpy or Pillow is missing / 4
the page did not render in time / 5 the browser refused the page / 6 a web face
the page uses never loaded, or text went unjudged (named), or a page that
watches its scrolling never ends / 7 a call hung that would never return. Exits 0, 1
and 6 print on stdout; the rest print on stderr.
"""

import argparse
import contextlib
import functools
import itertools
import json
import os
import sys
import time
import typing

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402
from fail_open import expected  # noqa: E402

conditions = siblings.load(HERE, "conditions.py")
details = siblings.load(HERE, "drive-details.py")
reveal = siblings.load(HERE, "scroll-reveal.py")
prelude = siblings.load(HERE, "access-page.py")
page_reading = siblings.load(HERE, "page-reading.py")
form = siblings.load(HERE, "drive-form.py")
runner = siblings.load(HERE, "runner.py")
answers_file = siblings.load(HERE, "answers-file.py")
page_shot = siblings.load(HERE, "page-shot.py")
stepped = siblings.load(HERE, "stepped.py")

KEY_FILES = (
    "key.txt",
    "key-*-opened-*.png",
    *(f"key-{name}.png" for name, _, _ in conditions.VIEWPORTS),
)
# guess, #501
KEY_TEXT = 40
STEP_MS = 100  # guess, #863
LOOK_STEPS = (15, 5)  # guess, #863
ALONE_S = 30  # guess, #863
RENDER_MS = 20  # guess, #863
ANSWER_MS = 5000  # guess, #863
OWN_ROUTES = 5  # guess, #863
CLOCK_LEAD_S = 60  # guess, #863

POINTER_JS = r"""  const showsPointer = (el) => /(^|\s)pointer$/.test(getComputedStyle(el).cursor);
"""

PATH_JS = (
    page_reading.CHILD_PATH_JS
    + """  const atPath = (path) => path.reduce((e, i) => e?.children[i], document.documentElement);
"""
)

LISTEN_JS = r"""
(() => {
  const TYPES = new Set(ACT_EVENTS_JSON);
  const add = EventTarget.prototype.addEventListener;
  EventTarget.prototype.addEventListener = function (type, ...rest) {
    if (TYPES.has(type) && this instanceof Element) this.__partsMapClick = true;
    if (TYPES.has(type) && (this === window || this === document)) window.__partsMapAbove = true;
    return add.call(this, type, ...rest);
  };
})();
""".replace("ACT_EVENTS_JSON", json.dumps(prelude.ACT_EVENTS))

ABOVE_JS = r"""
() => !!window.__partsMapAbove || [window, document, ...document.querySelectorAll('*')].some((n) =>
  (!(n instanceof Element) || n.firstElementChild) && (n.__partsMapClick || ACT_EVENTS_JSON.some((k) => typeof n['on' + k] === 'function')))
""".replace("ACT_EVENTS_JSON", json.dumps(prelude.ACT_EVENTS))

PROBE_JS = (
    r"""
(() => {
PATH_JS_HERE
POINTER_JS_HERE
  const STOP = {};
  const contains = Node.prototype.contains;
  const lists = new WeakMap();
  const found = new Map();
  const elsewhere = new Set();
  const wrappers = new Set();
  const kept = new WeakMap();
  const matched = [];
  const forgetMatched = () => { matched.length = 0; };
  let holders = null;
  let secondPass = false;
  const changes = new MutationObserver(() => {});
  const undo = () => { // ruling:R1053-1
    for (const r of changes.takeRecords().reverse()) {
      if (r.type === 'characterData') r.target.data = r.oldValue;
      else if (r.type === 'childList') {
        for (const n of r.addedNodes) n.remove();
        for (const n of r.removedNodes) r.target.insertBefore(n, r.nextSibling);
      } else if (r.oldValue === null) r.target.removeAttributeNS(r.attributeNamespace, r.attributeName);
      else if (r.attributeNamespace === null) r.target.setAttribute(r.attributeName, r.oldValue);
      else r.target.setAttributeNS(r.attributeNamespace, r.attributeName, r.oldValue);
    }
    changes.takeRecords();
  };
  const record = (el, selector) => {
    const by = window.event?.currentTarget;
    if (!holders || !by || !el.isConnected || !kept.has(el) || el === document.body || el === document.documentElement) return;
    const key = kept.get(el).join(' ');
    if (!holders.has(el)) {
      if (matched.every((m) => contains.call(m, el))) elsewhere.add(key); // ruling:R1053-1
      return;
    }
    if (by !== window && by !== document && (by === el || !contains.call(by, el))) return;
    found.set(key, selector);
    matched.push(el);
    const wrapper = el.firstElementChild !== null && !showsPointer(el);
    if (wrapper) wrappers.add(key);
    if (!(secondPass && wrapper)) { forgetMatched(); throw STOP; } // ruling:R1032-1
  };
  const watch = (name, test) => {
    const real = Element.prototype[name];
    Element.prototype[name] = function (...args) {
      const got = real.apply(this, args);
      if (test(got, args[0])) record(name === 'closest' ? got : this, name === 'matches' ? args[0] : null);
      return got;
    };
  };
  const names = (attribute) => !['class', 'id'].includes(String(attribute).toLowerCase());
  watch('closest', (got) => got !== null);
  watch('matches', (got) => got);
  watch('getAttribute', (got, attribute) => got !== null && names(attribute));
  watch('hasAttribute', (got, attribute) => got && names(attribute));
  const has = DOMTokenList.prototype.contains;
  DOMTokenList.prototype.contains = function (token) {
    const got = has.call(this, token);
    if (got && lists.has(this)) record(lists.get(this), null);
    return got;
  };
  const wrap = (proto, name, give) => {
    const real = Object.getOwnPropertyDescriptor(proto, name);
    Object.defineProperty(proto, name, { ...real, get() { return give(this, real.get.call(this)); } });
  };
  wrap(Element.prototype, 'classList', (el, list) => { lists.set(list, el); return list; });
  wrap(HTMLElement.prototype, 'dataset', (el, data) => new Proxy(data, {
    get: (all, key) => {
      const got = Reflect.get(all, key);
      if (got !== undefined && Object.hasOwn(all, key)) record(el, null);
      return got;
    },
  }));
  for (const [type, key] of [['error', 'error'], ['unhandledrejection', 'reason']]) {
    addEventListener(type, (e) => {
      if (e[key] !== STOP) return;
      e.preventDefault();
      e.stopImmediatePropagation();
    }, true);
  }
  const kindOf = (type) => (type.startsWith('pointer') ? PointerEvent : type.startsWith('touch') ? window.TouchEvent || Event : MouseEvent);
  window.__partsMapProbe = () => {
    window.open = () => null;
    history.back = history.forward = history.go = () => {};
    WebSocket.prototype.send = () => {};
    const NATIVE = 'a[href], button, input, select, textarea, summary, iframe';
    const all = [...document.body.querySelectorAll('*')];
    for (const el of all) kept.set(el, pathOf(el));
    const probed = all.filter((el) => !el.closest(NATIVE) && !el.closest('svg') && el.checkVisibility({ opacityProperty: true, visibilityProperty: true }));
    changes.observe(document, { subtree: true, childList: true, attributeOldValue: true, characterDataOldValue: true });
    const probe = (list) => {
      for (const el of list) {
        for (const type of ACT_EVENTS_JSON) {
          const event = new (kindOf(type))(type, { bubbles: true, cancelable: true, composed: true });
          forgetMatched();
          holders = new Set();
          for (let e = el; e; e = e.parentNode) holders.add(e);
          el.dispatchEvent(event);
          holders = null;
          undo(); // ruling:R1053-1
        }
      }
    };
    probe(probed);
    const firstWrappers = [...wrappers];
    const within = (el) => firstWrappers.some((w) => (kept.get(el).join(' ') + ' ').startsWith(w + ' '));
    secondPass = true;
    probe(probed.filter(within));
    const nested = (key, selector) => selector !== null && [...found].some(([outer, same]) => same === selector && key.startsWith(outer + ' '));
    return [...found].filter(([key, selector]) => !elsewhere.has(key) && !nested(key, selector)).map(([key]) => key.split(' ').map(Number));
  };
})();
""".replace("PATH_JS_HERE", page_reading.CHILD_PATH_JS)
    .replace("POINTER_JS_HERE", POINTER_JS)
    .replace("ACT_EVENTS_JSON", json.dumps(prelude.ACT_EVENTS))
)

MAP_JS = (
    page_reading.LABEL_JS
    + r"""
([delegatedPaths, opened = null]) => {
PATH_JS_HERE
POINTER_JS_HERE
HOLDS_JS_HERE
TREE_JS_HERE
  const inScope = (el) => !opened || opened.some((d) => holds(d, el));
  const ACTION = NAMED_TARGET_JSON + ', iframe';
  // The HTML standard bars a descendant with a tabindex from both: https://html.spec.whatwg.org/multipage/text-level-semantics.html#the-a-element
  const nestedStop = (el) => !el.matches(ACTION) && el.hasAttribute('tabindex') && el.tabIndex >= 0 &&
    !!el.parentElement.closest('a[href], button, [role=link], [role=button]');
  const isAction = (el) => el.matches(ACTION) || nestedStop(el);
  const CLICKS = REACT_PROPS_JSON;
  const EVENTS = ACT_EVENTS_JSON;
  const css = (el) => getComputedStyle(el);
  const shown = (el) => {
    if (!el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return false;
    const r = el.getBoundingClientRect();
    return r.width >= 1 && r.height >= 1;
  };
  const disabled = (el) => !!el.closest(':disabled, [aria-disabled="true"]');
  const frameworkClick = (el) => {
    const react = Object.keys(el).find((k) => k.startsWith('__reactProps$'));
    if (react && el[react] && CLICKS.some((k) => typeof el[react][k] === 'function')) return true;
    return !!(el._vei && CLICKS.some((k) => el._vei[k]));
  };
  const all = [...document.body.querySelectorAll('*')].filter((el) => !el.closest('svg') || el.localName === 'svg');
  const listened = (el) => el !== document.body && (el.__partsMapClick || frameworkClick(el) || EVENTS.some((k) => typeof el['on' + k] === 'function'));
  const delegated = new Set(delegatedPaths.map(atPath));
  const clicked = (el) => listened(el) || delegated.has(el);
  const isItemRow = (el) => {
    const item = !isAction(el) && el.parentElement.closest('[role=treeitem]');
    if (!item || clicked(item)) return false;
    const beside = (o) => !el.contains(o) && !o.contains(el) && o.closest('[role=treeitem]') === item;
    if ([...item.querySelectorAll('*')].some((o) => beside(o) && (isAction(o) || clicked(o)))) return false;
    const words = document.createTreeWalker(item, NodeFilter.SHOW_TEXT);
    for (let n = words.nextNode(); n; n = words.nextNode())
      if (/\S/.test(n.data) && !el.contains(n) && n.parentElement.closest('[role=treeitem]') === item) return false;
    return true;
  };
  const marked = all.filter((el) => (isAction(el) || (clicked(el) && !isItemRow(el))) && !disabled(el) && shown(el)); // ruling:R925-1
  const holdsPart = (el) => marked.some((o) => o !== el && el.contains(o));
  const holdsEveryPart = (el) => marked.every((o) => el.contains(o));
  const actable = new Set(marked.filter((el) => isAction(el) || (!holdsEveryPart(el) && (!holdsPart(el) || showsPointer(el))))); // ruling:R864-1
  const actableOf = (el) => { for (let e = el; e; e = e.parentElement) if (actable.has(e)) return e; return null; };

  // A fragment indicates the element with that id, else an <a> with that name, else the top for `top`: https://html.spec.whatwg.org/multipage/browsing-the-web.html#the-indicated-part-of-the-document
  const here = location.href.split('#')[0];
  const deadOf = (el) => {
    if (el.localName !== 'a' || !el.hasAttribute('href') || listened(el) || !el.href.includes('#') || el.href.split('#')[0] !== here) return null;
    // What follows `:~:` is the fragment directive, not part of the fragment: https://wicg.github.io/scroll-to-text-fragment/#fragment-directive
    const [fragment, directive] = el.href.slice(el.href.indexOf('#') + 1).split(':~:');
    if (!fragment) return directive === undefined ? '#' : null;
    let decoded = fragment;
    try { decoded = decodeURIComponent(fragment); } catch (e) { decoded = fragment; }
    const carried = (name) => document.getElementById(name) || [...document.getElementsByName(name)].some((n) => n.localName === 'a');
    return carried(fragment) || carried(decoded) || decoded.toLowerCase() === 'top' ? null : '#' + fragment;
  };

  const roleOf = (el) => {
    if (el.getAttribute('role')) return el.getAttribute('role');
    const t = el.localName;
    if (nestedStop(el)) return 'focusable ' + t;
    if (t === 'a') return el.hasAttribute('href') ? 'link' : 'a';
    if (t === 'input') return { checkbox: 'checkbox', radio: 'radio', range: 'slider', button: 'button', submit: 'button', reset: 'button', image: 'button' }[el.type] || 'textbox';
    return { button: 'button', select: 'combobox', textarea: 'textbox', summary: 'button', iframe: 'iframe' }[t] ||
      (actable.has(el) ? 'click handler on ' + t : t);
  };
  const textOf = (el) => (el.getAttribute('aria-label') || (el.labels?.length ? el.labels[0].innerText : '') || el.innerText ||
    el.getAttribute('alt') || el.getAttribute('placeholder') || el.getAttribute('title') ||
    (/^(button|submit|reset)$/.test(el.type) ? el.value : '') || '').replace(/\s+/g, ' ').trim();
  const ownText = (el) => [...el.childNodes].some((n) => n.nodeType === 3 && /\S/.test(n.data));

  const rules = new Map();
  const unread = [];
  const STATES = /:(hover|focus-visible|focus)(?![\w-])/;
  const note = (el, state, text) => {
    if (!rules.has(el)) rules.set(el, { hover: [], focus: [] });
    const got = rules.get(el)[state === 'hover' ? 'hover' : 'focus'];
    if (!got.includes(text)) got.push(text);
  };
  const read = (list) => {
    for (const r of list) {
      if (r.selectorText !== undefined) {
        for (const s of r.selectorText.split(/,(?![^(]*\))/)) {
          const m = s.match(STATES);
          if (!m) continue;
          const rest = s.slice(m.index).search(/[\s>+~]/);
          const subject = (rest < 0 ? s : s.slice(0, m.index + rest))
            .replace(/:(hover|focus-visible|focus-within|focus|active)(?![\w-])/g, '').replace(/::?(before|after)\b/g, '').trim();
          try {
            for (const el of document.querySelectorAll(subject)) note(el, m[1], s.trim());
          } catch (e) { continue; }
        }
      }
      if (r.cssRules) read(r.cssRules);
    }
  };
  for (const sheet of document.styleSheets) {
    try { read(sheet.cssRules); } catch (e) { unread.push(sheet.href || 'an inline sheet'); }
  }

  const linkColours = new Set([...actable].filter((el) => el.matches('a[href]')).map((el) => css(el).color));
  const counts = new Map();
  for (const el of all) if (ownText(el) && shown(el)) counts.set(css(el).color, (counts.get(css(el).color) || 0) + el.textContent.length);
  const body = [...counts].sort((a, b) => b[1] - a[1])[0]?.[0];

  const paint = (c) => c && !/^rgba\(.*, 0\)$/.test(c) && c !== 'transparent';
  const fillOf = (el) => { for (let e = el; e; e = e.parentElement) if (paint(css(e).backgroundColor)) return css(e).backgroundColor; return 'rgb(255, 255, 255)'; };
  const edged = (cs) => ['Top', 'Right', 'Bottom', 'Left'].every((s) =>
    parseFloat(cs['border' + s + 'Width']) > 0 && !/none|hidden/.test(cs['border' + s + 'Style']) && paint(cs['border' + s + 'Color']));
  const pageWidth = document.documentElement.clientWidth;
  const whyListed = (el) => {
    const cs = css(el), why = [];
    if (showsPointer(el) && (!el.parentElement || !showsPointer(el.parentElement))) why.push('cursor: pointer');
    const ownFill = paint(cs.backgroundColor) && cs.backgroundColor !== fillOf(el.parentElement);
    if ((ownFill || edged(cs) || cs.boxShadow !== 'none') && el.getBoundingClientRect().width < pageWidth - 1) why.push('draws its own box');
    if (/underline/.test(cs.textDecorationLine)) why.push('underlined');
    if (rules.get(el)?.hover.length) why.push('a :hover rule selects it');
    if (ownText(el) && cs.color !== body && linkColours.has(cs.color)) why.push("a link's colour");
    return why;
  };

  const parts = [];
  for (const el of all) {
    let listed = null;
    if (actable.has(el)) listed = [];
    else if (shown(el) && textOf(el) && !actableOf(el) && ![...actable].some((a) => el.contains(a)) && !(el.localName === 'label' && el.control)) {
      const why = whyListed(el);
      if (why.length) listed = why;
    }
    if (!listed) continue;
    const r = el.getBoundingClientRect();
    parts.push({
      el, path: pathOf(el), actable: actable.has(el), role: roleOf(el), text: textOf(el), selector: label(el),
      href: el.href && typeof el.href === 'string' ? el.href : null, dead: actable.has(el) ? deadOf(el) : null, listed, cursor: css(el).cursor,
      hover: rules.get(el)?.hover || [], focus: rules.get(el)?.focus || [],
      box: [r.left + scrollX, r.top + scrollY, r.width, r.height].map(Math.round),
    });
  }

  const index = new Map(parts.map((p, i) => [p.el, i]));
  const landing = (x, y) => {
    const hit = document.elementFromPoint(x, y);
    if (!hit) return null;
    const a = actableOf(hit);
    return a ? { part: index.get(a) } : { other: label(hit) };
  };
  // guess, #501
  const GRID = 5;
  // guess, #501
  const BESIDE_PX = 4;
  for (const [i, p] of parts.entries()) {
    let outer = actableOf(p.el.parentElement);
    while (outer && inChildGroup(p.el, outer)) outer = actableOf(outer.parentElement);
    p.inside = outer ? index.get(outer) : null;
    p.hit = null;
    p.takenBy = [];
    p.enclosedBy = null;
    if (!p.actable) continue;
    p.el.scrollIntoView({ block: 'center', inline: 'center', behavior: 'instant' });
    const r = p.el.getBoundingClientRect();
    const others = new Map();
    let mine = 0, seen = 0;
    for (let gx = 0; gx < GRID; gx++) for (let gy = 0; gy < GRID; gy++) {
      const x = r.left + (gx + 0.5) * r.width / GRID, y = r.top + (gy + 0.5) * r.height / GRID;
      if (x < 0 || y < 0 || x >= innerWidth || y >= innerHeight) continue;
      seen++;
      const at = landing(x, y);
      if (at && at.part === i) { mine++; continue; }
      const who = !at ? 'nothing' : at.part !== undefined ? at.part : at.other;
      others.set(who, (others.get(who) || 0) + 1);
    }
    p.hit = seen ? Math.round((100 * mine) / seen) : null;
    p.takenBy = [...others].sort((a, b) => b[1] - a[1]).map(([who]) => who);
    const around = new Map();
    for (const [x, y] of [[r.left - BESIDE_PX, r.top + r.height / 2], [r.right + BESIDE_PX, r.top + r.height / 2], [r.left + r.width / 2, r.top - BESIDE_PX], [r.left + r.width / 2, r.bottom + BESIDE_PX]]) {
      const by = landing(x, y)?.part;
      if (by !== undefined && by !== i && !inChildGroup(p.el, parts[by].el)) around.set(by, (around.get(by) || 0) + 1);
    }
    p.enclosedBy = [...around].find(([by, sides]) => sides >= 2 && (!inScope(p.el) || inScope(parts[by].el)))?.[0] ?? null;
  }
  scrollTo({ top: 0, left: 0, behavior: 'instant' });
  const fragments = all.filter((el) => el.localName === 'a' && el.hasAttribute('href') && el.href.split('#')[0] === here && el.hash).map((el) => el.hash);
  const at = (i) => (typeof i === 'number' ? parts[i].path : i);
  const taker = (i) => (typeof i === 'number' && !inScope(parts[i].el) ? label(parts[i].el) : at(i));
  const listed = parts.filter((p) => inScope(p.el)).map(({ el, ...p }) => ({
    ...p, takenBy: p.takenBy.map(taker), inside: p.inside === null ? null : at(p.inside), enclosedBy: p.enclosedBy === null ? null : at(p.enclosedBy),
  }));
  return { unread, fragments, parts: listed };
}
""".replace("PATH_JS_HERE", PATH_JS)
    .replace("POINTER_JS_HERE", POINTER_JS)
    .replace("HOLDS_JS_HERE", details.HOLDS_JS)
    .replace("TREE_JS_HERE", prelude.TREE_JS)
    .replace("NAMED_TARGET_JSON", json.dumps(prelude.NAMED_TARGET))
    .replace("REACT_PROPS_JSON", json.dumps(prelude.REACT_PROPS))
    .replace("ACT_EVENTS_JSON", json.dumps(prelude.ACT_EVENTS))
)

KEY_JS = r"""
(boxes) => {
  const layer = document.createElement('div');
  layer.id = '__parts_map_key';
  layer.style.cssText = 'position:absolute;left:0;top:0;width:0;height:0;z-index:2147483647;pointer-events:none';
  for (const [id, [x, y, w, h]] of boxes) {
    const box = document.createElement('div');
    box.style.cssText = `position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px;outline:2px solid #e0007a;outline-offset:1px`;
    const tag = document.createElement('div');
    tag.textContent = id;
    tag.style.cssText = `position:absolute;left:${x}px;top:${Math.max(0, y - 16)}px;font:bold 12px/14px sans-serif;color:#fff;background:#e0007a;padding:1px 3px`;
    layer.append(box, tag);
  }
  document.documentElement.append(layer);
}
"""
OPEN_ALL_JS = r"""
() => {
  for (const d of document.querySelectorAll('details')) { d.removeAttribute('name'); d.open = true; }
  for (const a of document.getAnimations()) if (a.effect?.getComputedTiming().endTime !== Infinity) a.finish();
}
"""
UNKEY_JS = "() => document.getElementById('__parts_map_key')?.remove()"

SHOWN_JS = (
    "() => {"
    + details.SHUT_JS
    + r"""
  for (const a of document.getAnimations()) { try { a.finish(); } catch (e) { a.cancel(); } }
  const pixels = (c) => { try { return c.toDataURL(); } catch (e) { return ''; } };
  const MEDIA = {
    img: (e) => e.currentSrc, video: (e) => e.currentSrc, canvas: pixels, svg: (e) => e.innerHTML,
  };
  const cuts = (value) => value === 'hidden' || value === 'clip';
  const cutBy = (area, cs, box) => ({
    left: cuts(cs.overflowX) ? Math.max(area.left, box.left) : area.left,
    right: cuts(cs.overflowX) ? Math.min(area.right, box.right) : area.right,
    top: cuts(cs.overflowY) ? Math.max(area.top, box.top) : area.top,
    bottom: cuts(cs.overflowY) ? Math.min(area.bottom, box.bottom) : area.bottom,
  });
  const inside = (rects, area) => [...rects].some((r) =>
    Math.min(r.right, area.right) > Math.max(r.left, area.left) &&
    Math.min(r.bottom, area.bottom) > Math.max(r.top, area.top));
  const shown = {};
  const range = document.createRange();
  const page = [document.documentElement, document.body].map((e) => getComputedStyle(e)).reduce(
    (area, cs) => cutBy(area, cs, { left: 0, top: 0, right: innerWidth, bottom: innerHeight }),
    { left: -scrollX, top: -scrollY, right: Infinity, bottom: Infinity });
  const view = { left: 0, top: 0, right: innerWidth, bottom: innerHeight };
  const walk = (el, path, flow, positioned) => {
    const cs = getComputedStyle(el);
    if ((cs.display !== 'contents' && !el.checkVisibility()) || cs.opacity === '0') return;
    const visible = cs.visibility === 'visible';
    const area = { fixed: view, absolute: positioned }[cs.position] || flow;
    if (Object.hasOwn(MEDIA, el.localName)) {
      if (visible && inside(el.getClientRects(), area)) shown[path] = MEDIA[el.localName](el);
      return;
    }
    if (visible && cs.backgroundImage !== 'none' && inside(el.getClientRects(), area)) shown[path + ' background'] = cs.backgroundImage;
    const within = el === document.body ? area : cutBy(area, cs, el.getBoundingClientRect());
    const holds = cs.position !== 'static' || cs.transform !== 'none' ? within : positioned;
    const counts = {};
    for (const n of [...(el.shadowRoot?.childNodes ?? []), ...el.childNodes]) {
      counts[n.nodeName] = (counts[n.nodeName] || 0) + 1;
      const at = `${path}/${n.nodeName}${counts[n.nodeName]}`;
      if (shutIn(el, n)) continue;
      if (n.nodeType === 1) walk(n, at, within, holds);
      else if (n.nodeType === 3 && visible && /\S/.test(n.data)) {
        range.selectNodeContents(n);
        if (inside(range.getClientRects(), within)) shown[at] = n.data.replace(/\s+/g, ' ').trim();
      }
    }
  };
  walk(document.body, '', page, page);
  return shown;
}
"""
)
FOLLOW_JS = "(target) => { location.href = location.href.split('#')[0] + target; }"
TO_TOP_JS = "() => scrollTo({ top: 0, left: 0, behavior: 'instant' })"
PLACE_JS = "(el) => {" + PATH_JS + "return 'frame at ' + pathOf(el).join(' '); }"


class Load(typing.NamedTuple):
    page: object
    flying: set


class Twins:
    def __init__(self, followed, control):
        self.followed, self.control = followed, control
        self.unanswered, self.departed = set(), False
        self.restless = set.union(*self._differences())
        followed.page.on("domcontentloaded", self._depart)

    def _depart(self, _page):
        self.departed = True

    def start_from(self, route):
        for load in (self.followed, self.control):
            load.page.evaluate(FOLLOW_JS, route)
        self.restless |= set.union(*self._differences())

    def follow(self, target):
        self.followed.page.evaluate(FOLLOW_JS, target)
        return set.intersection(*self._differences()) - self.restless

    def differ_by_chance(self):
        return set().union(*(self._difference(1, ms=1000) for _ in range(ALONE_S)))

    def _differences(self):
        first = self._difference(LOOK_STEPS[0])
        self.followed.page.evaluate(TO_TOP_JS)
        return [first, self._difference(LOOK_STEPS[1])]

    def _difference(self, steps, ms=STEP_MS):
        for _ in range(steps):
            for load in (self.followed, self.control):
                _run_clock(load.page, ms)
            self.unanswered |= _await_answers(
                (self.followed, self.control), self.unanswered
            )
        a, b = _shown(self.followed.page), _shown(self.control.page)
        return {k for k in a.keys() | b.keys() if a.get(k) != b.get(k)}


def _await_answers(loads, given_up):
    deadline = time.monotonic() + ANSWER_MS / 1000
    while True:
        loads[0].page.wait_for_timeout(RENDER_MS)
        waited = set().union(*(load.flying for load in loads)) - given_up
        if not waited or time.monotonic() > deadline:
            return waited


def _run_clock(page, ms):
    from playwright.sync_api import Error as PlaywrightError

    try:
        page.clock.run_for(ms)
    except PlaywrightError as exc:
        expected(exc, "a timer of the page's own threw, or left the page")


def _shown(page):
    page.wait_for_load_state("load")
    return page.evaluate(SHOWN_JS) | _frame_addresses(page)


def _frame_addresses(page):
    from playwright.sync_api import Error as PlaywrightError

    found = {}
    for frame in page.main_frame.child_frames:
        try:
            element = frame.frame_element()
            if element.is_visible():
                found[element.evaluate(PLACE_JS)] = frame.url
        except PlaywrightError as exc:
            expected(exc, "the page has removed the frame")
    return found


class Follower:
    def __init__(self, browser, at, width):
        self.browser, self.at, self.width = browser, at, width
        self.departing = set()

    @contextlib.contextmanager
    def twins(self):
        now = runner.start_time(self.browser)
        with contextlib.ExitStack() as opened:
            loads = []
            for _ in range(2):
                page = opened.enter_context(
                    conditions.open_page(
                        self.browser,
                        "about:blank",
                        width=self.width,
                        timeout=self.at.timeout,
                        steps_clock=True,
                    )
                )
                flying = opened.enter_context(form.in_flight(page))
                stepped.set_clock(page.context, now, paused=True, lead_s=CLOCK_LEAD_S)
                page.goto(self.at.url, wait_until="load")
                loads.append(Load(page, flying))
            yield Twins(*loads)

    @functools.cached_property
    def chance(self):
        with self.twins() as twins:
            return twins.differ_by_chance()

    def changes(self, twins, target):
        changed = twins.follow(target)
        return bool(changed and changed - self.chance)

    def first_route(self, targets):
        if not targets:
            return None
        with self.twins() as twins:
            return next((t for t in targets if self.changes(twins, t)), None)

    def routes_among(self, targets, *, route=None):
        found, untried = [], list(targets)
        while untried:
            with self.twins() as twins:
                if route is not None:
                    twins.start_from(route)
                while untried:
                    target = untried.pop(0)
                    if self.changes(twins, target):
                        found.append(target)
                        if twins.departed:
                            self.departing.add(target)
                        break
        return found

    def dead(self, suspects, others):
        live = self.routes_among(suspects)  # ruling:R863-2
        quiet = [t for t in suspects if t not in live]
        if live:
            route = min(live, key=self.departing.__contains__)
        else:
            route = self.first_route(others[:OWN_ROUTES]) if quiet else None
        if route is not None:
            live += self.routes_among(quiet, route=route)  # ruling:R863-2
        return set(suspects) - set(live)


def with_dead_links_followed(browser, at, width, got):
    suspects = list(dict.fromkeys(p["dead"] for p in got["parts"] if p["dead"]))
    others = [f for f in dict.fromkeys(got["fragments"]) if f not in suspects]
    dead = Follower(browser, at, width).dead(suspects, others)
    parts = [
        p | {"dead": p["dead"] if p["dead"] in dead else None} for p in got["parts"]
    ]
    return got | {"parts": parts}


def run(at):
    with conditions.chromium(at) as browser:
        found, unopened, not_judged = mapped(browser, at)
        found = [
            (name, with_dead_links_followed(browser, at, width, got))
            for (name, got), (_, width, _) in zip(
                found, conditions.VIEWPORTS, strict=True
            )
        ]
        return (
            number(found),
            sorted({u for _, got in found for u in got["unread"]}),
            unopened,
            reveal.listed(not_judged),
        )


def mapped(browser, at):
    with contextlib.ExitStack() as opened:
        found, pages, unopened, not_judged = [], [], [], {}
        for name, width, _ in conditions.VIEWPORTS:
            page = opened.enter_context(
                reveal.open_watched(
                    browser,
                    at.url,
                    width=width,
                    timeout=at.timeout,
                    init_scripts=(LISTEN_JS,),
                )
            )
            revealed = reveal.through(page, conditions.settle(page))
            above = page.evaluate(ABOVE_JS)
            conditions.refuse_failed_faces(page)
            paths = delegated(browser, at, width) if above else []
            got, unopened_here, missed = listed_in_every_state(page, name, paths)
            reveal.tally(not_judged, revealed.unread + missed, width)
            pages.append((page, paths))
            found.append((name, got))
            unopened += [u for u in unopened_here if u not in unopened]
        parts = number(found)
        for (page, paths), (name, got) in zip(pages, found, strict=True):
            draw_keys(page, at.out, name, ids_at(parts, got), paths=paths)
        return found, unopened, not_judged


def key_image(viewport, n):
    return f"key-{viewport}-opened-{n}.png"


def map_opened(page, opened, paths):
    conditions.settle(page)
    return page.evaluate(MAP_JS, [paths, opened])


def listed_in_every_state(page, name, paths):
    got = page.evaluate(MAP_JS, [paths])
    readings, unopened, missed = reveal.read_each_opened(
        page, functools.partial(map_opened, paths=paths)
    )
    for n, more in enumerate((r for r in readings if r["parts"]), 1):
        got["parts"] += [p | {"image": key_image(name, n)} for p in more["parts"]]
        got["fragments"] += more["fragments"]
    return got, unopened, missed


def draw_keys(page, out, name, listed, *, paths):
    def draw(image):
        boxes = [[i, p["box"]] for i, p in listed if p.get("image") == image]
        page.evaluate(KEY_JS, boxes)
        page_shot.save(page, os.path.join(out, image or f"key-{name}.png"))
        page.evaluate(UNKEY_JS)

    draw(None)
    images = {p["image"] for _, p in listed if "image" in p}
    if not images:
        return
    shown = itertools.count(1)

    def draw_state(page, opened):
        if map_opened(page, opened, paths)["parts"]:
            image = key_image(name, next(shown))
            if image in images:
                draw(image)

    reveal.read_each_opened(page, draw_state)


def delegated(browser, at, width):
    with reveal.open_watched(
        browser,
        at.url,
        width=width,
        timeout=at.timeout,
        init_scripts=(PROBE_JS,),
    ) as page:
        looping = conditions.settle(page)
        page.evaluate(OPEN_ALL_JS)
        reveal.through(page, looping)
        page.route("**/*", lambda route: route.abort())
        return page.evaluate("() => window.__partsMapProbe()")


def ids_at(parts, got):
    by_path = {tuple(p["path"]): p["id"] for p in parts}
    return [(by_path[tuple(p["path"])], p) for p in got["parts"]]


def number(found):
    merged = {}
    for name, got in found:
        listed = got["parts"]
        for p in listed:
            entry = merged.setdefault(
                tuple(p["path"]),
                {
                    k: p[k]
                    for k in (
                        "path",
                        "actable",
                        "role",
                        "text",
                        "selector",
                        "href",
                        "dead",
                        "cursor",
                        "hover",
                        "focus",
                    )
                }
                | {"listed": [], "at": {}},
            )
            entry["dead"] = entry["dead"] or p["dead"]
            for why in p["listed"]:
                if why not in entry["listed"]:
                    entry["listed"].append(why)
            entry["at"][name] = {
                "box": p["box"],
                "hit": p["hit"],
                "taken_by": [w for w in p["takenBy"]],
                "inside": p["inside"],
                "enclosed_by": p["enclosedBy"],
            } | ({"image": p["image"]} if "image" in p else {})
    ordered = sorted(merged.values(), key=lambda e: e["path"])
    ids = {tuple(e["path"]): f"p{i}" for i, e in enumerate(ordered, 1)}

    def named(w):
        return ids[tuple(w)] if isinstance(w, list) else w

    for e in ordered:
        e["id"] = ids[tuple(e["path"])]
        for geo in e["at"].values():
            geo["taken_by"] = [named(w) for w in geo["taken_by"]]
            for k in ("inside", "enclosed_by"):
                geo[k] = None if geo[k] is None else named(geo[k])
    return [{"id": e.pop("id"), **e} for e in ordered]


def one_target(parts):
    names = {p["id"]: p for p in parts}
    faults = {}
    for p in parts:
        for name, geo in p["at"].items():
            for k, how in (
                ("inside", "is nested inside"),
                ("enclosed_by", "sits inside the click area of"),
            ):
                outer = geo[k]
                if outer is None:
                    continue
                key = (p["id"], outer)
                held = faults.setdefault(
                    key,
                    {
                        "subject": f'{p["id"]} ({p["role"]}, "{short(p["text"])}")',
                        "detail": f'{how} {outer} ({names[outer]["role"]}, "{short(names[outer]["text"])}")',
                        "at": [],
                    },
                )
                if name not in held["at"]:
                    held["at"].append(name)
    found = list(faults.values())
    return {"answer": "fail" if found else "pass", "faults": found}


def short(text):
    return text if len(text) <= KEY_TEXT else text[: KEY_TEXT - 1] + "…"


def key(parts):
    lines = [
        "Each part of the page, outlined with its id in key-<width>.png. Say for each whether it looks",
        "as if a visitor can act on it. A part inside a closed <details> is outlined in the image its",
        "line names, with the <details> open.",
        "",
    ]
    for p in parts:
        where = "; ".join(
            f"{name} at {g['box'][0]},{g['box'][1]}, {g['box'][2]}x{g['box'][3]} px"
            + (f" in {g['image']}" if "image" in g else "")
            for name, g in p["at"].items()
        )
        lines.append(f'{p["id"]}  "{short(p["text"])}"  {where}')
    return "\n".join(lines) + "\n"


def report(found, out):
    parts, answer = found["parts"], found["answers"]["vault.one-target"]
    actable = sum(p["actable"] for p in parts)
    lines = [
        f"parts-map: {found['url']}",
        f"{len(parts)} part(s): {actable} a visitor can act on, {len(parts) - actable} that could look as if they can",
        f"vault.one-target, one action per tap target: {answer['answer'].upper()}",
    ]
    for f in answer["faults"]:
        lines.append(f"  {', '.join(f['at'])}: {f['subject']} {f['detail']}")
    dead = [p for p in parts if p["dead"]]
    if dead:
        lines.append(
            f"{len(dead)} link(s) going nowhere, each failing vault.affordance at the tally:"
        )
    for p in dead:
        where = (
            "# alone"
            if p["dead"] == "#"
            else f"{p['dead']}, which nothing on the page carries"
        )
        lines.append(f'  {p["id"]} ("{short(p["text"])}") goes to {where}')
    for u in found["unopened"]:
        lines.append(f"not opened, its parts not listed: {u}")
    lines += reveal.listed_lines(found["text_not_judged"])
    for u in found["unread_stylesheets"]:
        lines.append(f"unread stylesheet, its :hover and :focus rules not listed: {u}")
    lines.append(
        f"every part: {os.path.join(out, 'parts.json')}; the critics' key: {os.path.join(out, 'key.txt')}"
    )
    return "\n".join(lines)


def parse(argv):
    p = argparse.ArgumentParser(
        prog="parts-map.py",
        description="List what each part of a page does, at desktop and phone width, and whether any tap target carries two actions.",
    )
    p.add_argument("url", help="an http(s) URL, or a local HTML file")
    p.add_argument(
        "--out", required=True, metavar="DIR", help="where parts.json and the key go"
    )
    p.add_argument(
        "--timeout",
        type=int,
        default=runner.LOAD_TIMEOUT_MS,
        metavar="MS",
        help="for each load",
    )
    conditions.add_date(p)
    at = p.parse_args(argv)
    at.url = runner.page_url(p, at.url)
    return at


def main(argv):
    at = parse(argv)
    when, json_path = answers_file.start(at.out, "parts.json", *KEY_FILES)
    got, code = runner.run_browser(
        lambda: run(at), at.timeout, at.url, conditions.cannot_check(at.url)
    )
    if code:
        return code
    parts, unread, unopened, not_judged = got
    answer = one_target(parts)
    answer["answer"] = reveal.held_back(answer["answer"], not_judged)
    for p in parts:
        del p["path"]
    found = {
        "viewports": {name: [w, h] for name, w, h in conditions.VIEWPORTS},
        "unread_stylesheets": unread,
        "unopened": unopened,
        "text_not_judged": not_judged,
        "answers": {"vault.one-target": answer},
        "parts": parts,
    }
    answers_file.write(json_path, at.url, when, **found)
    with open(os.path.join(at.out, "key.txt"), "w", encoding="utf8") as fh:
        fh.write(key(parts))
    print(report({"url": at.url, **found}, at.out))
    print(conditions.shown_line(at))
    return {"fail": 1, "pass": 0, "not judged": 6}[answer["answer"]]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
