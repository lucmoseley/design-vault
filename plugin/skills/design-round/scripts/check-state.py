#!/usr/bin/env python3
"""Drives a candidate page into the states only a visitor reaches, hover,
press, a key, focus, a submit, an open overlay, a drag, a wheel, a pinch, the
passing of time, and answers the rule records about what each state shows.

USAGE
  python3 check-state.py <page> --out DIR [--parts FILE] [--part NAME=SELECTOR]…
        [--handover SELECTOR]… [--table FILE]
        [--date YYYY-MM-DD] [--timeout MS] [--jobs N]

The page is a URL or a local HTML file. Every check opens it afresh at the
desktop viewport, under any condition its rule names (no hover, right to
left). Forms are really filled and submitted: run it on a candidate, never
a live site.

--parts is the building session's parts declaration, {"declared": {<part>:
<its CSS selector, or null>}} (design-round §1c); --part gives one
part by hand. A line that reads a part is not judged where the part is not
declared, and has no match where it is declared null. --handover names a
link the project's rules file keeps a handover notice for, which the exit
line passes (vault.exit-warning).

THE TABLE, by default check-state.table beside this script, gives each line
as fields split by " | ": the record id, the check, and its value where it
reads one; a value's items are split by "; ". Blank lines and lines
starting with # are skipped.

A page may change by itself. Where the reveal, persist, release, single-key,
space, expanded, inverse or toast check would report a miss or a review, the page is first
opened afresh and watched with no input, and the input repeated on fresh
pages: a change that does not come again is not reported, nor, for reveal and
persist, one the page makes too; space apart, which listens for its player to
play or pause.
reveal and persist say a part the page changes itself is not judged, and
release says so of a failed undo while any of the page changes.

Where single-key, release, expanded, inverse or toast finds a change the page
also makes, the input is repeated on held pages instead: what the page had
queued (timeouts,
intervals, animation and idle callbacks, posted tasks) does nothing, its
running animations are paused, and what the input queues still runs. Where
the page changes even so (a worker, a socket) and the input's change does not
come again, or the change is still coming in two watches after the input (the
input restarted the page's loop or reset its timer), it is not judged. Not caught: an input that only sets a flag the
page's own loop reads, on a part the page also changes.

Expanded presses a button a second time where the first press shows no panel.
Where a page changes by itself, it also presses each button it has not failed
on held pages; where a held page still changes more than its text after the
press, a button it sees nothing for is not judged.

  reveal          what resting the pointer on a part draws is drawn too when
                  the part, or the first focusable part inside it, takes
                  focus, and is drawn at load where no input can hover
  persist         stays ms >= N: what hover draws closes on Escape with the
                  pointer still, stays as the pointer moves onto it, and is
                  still drawn N ms later
  click-opens     every overlay a navigation landmark holds opens on a click
                  and on Enter, and nothing hover opens there lacks one
  editable        part NAME: each declared editable value changes its look,
                  or draws a cue, on hover and on focus; a look is compared as
                  states compares it
  reflow          shift px <= N: hover, focus and a tab's selection move no
                  text part's box, nor its neighbours', by more than N px
  states          hover, focus and, for buttons and links, :active differ
                  from rest, :active differs from hover, and a disabled
                  control differs from an enabled one: in the control's
                  computed style or, where that is the same, in screenshots of
                  its box and a margin round it, which take in pseudo-elements
                  and children; hover is set against the pointer resting beside
                  the control, nothing beside it drawn, and an endless animation is held at the same
                  points in both; a control that still moves by itself, or sits
                  off the screen, is not judged on its screenshots
  inverse         split luminance N: a tooltip or toast a hover or a button
                  draws sits on the other side of luminance N from the page,
                  and its text's luminance crosses N again against it
  default         not WORD, …: the button a dialog focuses, or else its
                  form's Return button, is not named one of the words
  toggle          pressing an aria-pressed button flips it, and its on and
                  off states differ by more than colour, in the button, what it
                  holds or their ::before and ::after, a part there painted or
                  moved counting
  release         undone by WORDS: pressing a button or link down, before
                  release, acts on nothing (no markup change, submit, window
                  or page load) that sliding off it and releasing leaves in
                  place, save where the press shows a control named with a
                  word in WORDS whose press leaves the page as it was before
  single-key      turned off by WORDS: with focus on the page, no printable
                  key acts or moves focus; where a control named with a word
                  in WORDS is on the page, an acting key is put to review, as
                  a setting that may turn it off or remap it
  on-focus        focusing each part the Tab key reaches loads no page, opens
                  no window or dialog, submits nothing and keeps focus there
  space           part NAME: Space toggles each player whose media or play
                  button has focus, and toggles none with focus elsewhere;
                  a native player with controls needs no declaring
  slider-keys     each slider rises on Right and Up, falls on Left and Down,
                  goes to its ends on Home and End, and moves on a track click
  direction       each slider's lowest value sits at the reading start, left
                  to right and right to left, and Left raises it right to left
  drag            a drawn slider dragged past its end and off its track keeps
                  following to its top value, passes no pointerover to
                  another part and selects no text
  slider-wheel    a wheel turn each way over each slider, focused and not,
                  leaves its value and scrolls whatever scrolls beneath it; a
                  slider nothing scrolls beneath is not judged
  wheel           each horizontal scroller moves on a sideways wheel and on
                  Shift with the wheel, and a carousel holds a previous and a
                  next control that move it
  whole           inset px N: a composite part with one control and a drawn
                  extent hits that control at its corners and edge middles,
                  N px in; a part whose one link sits in a sentence, or in
                  one of several rows or items inside it, is not judged
  pinch           part NAME; zoom ratio >= Z; drift px <= N: a two-finger
                  spread on a declared zoomable part keeps the point between
                  the fingers within N px; a part it grows by less than Z
                  times is not judged
  target          fill contrast <= N: a fragment link's target takes a side
                  mark, or a fill other than its ground at N:1 or less
  visited         contrast >= N: a link in a list in main draws less saturated
                  once visited and at N:1 on its ground, where no words come
                  before it on its line or it holds at least half the line's
                  letters, words in an element beside it not counted; a
                  navigation link draws the same (Playwright's full Chromium)
  underline       contrast >= N; words apart >= M: a text link's underline
                  stands N:1 or more on its ground, unless the link's colour
                  stands M:1 or more from the words around it, and is no
                  fainter while the pointer rests on the link; a navigation's
                  links and one with a fill are left out
  timing          a checked field shows no error while a first entry is typed,
                  one on leaving it in a form of several fields and none till
                  submit on a one-question page, and clears on the fixing key
  paste           each field outside sign-in takes a paste and a drop
  auth-paste      each sign-in field takes a paste and a drop, a split code
                  box takes the whole code on one paste, and no password
                  field turns autocomplete off
  on-input        choosing or entering a value loads no page, opens no
                  window, submits nothing, moves no focus and hides the
                  control, save where the control has a description
  enter           Enter in a form's single-line field submits it
  kept            the fields keep their values through an error submit,
                  and all but password fields keep them after history Back
  reload          a form of several fields or a free-text one brings each
                  answer back after a reload before it is sent, save a
                  password, card number or security code, which it does not
                  bring back, and brings none back once it is sent; where no
                  send goes through, the clear is not judged
  summary-focus   a submit with every field wrong focuses a part in main,
                  below any breadcrumbs or back link, above the h1, linking
                  to a field
  suggest         type TEXT; axe RULE …: a field that draws suggestions as
                  TEXT is typed is a combobox, expanded, controlling a listbox
                  whose option ArrowDown makes active, with a status region
                  saying how many, and the axe rules find nothing
  mixed           part NAME: a group checkbox shows mixed when some of its
                  group are checked, checked when all are, clear when none
  submenu         closing a menu leaves no submenu it opened open
  interrupt       shut ms >= N: each overlay open with nothing opening it has
                  a control that shuts it, and it is still shut N ms later
  dialog-name     axe RULE …: each dialog is a dialog element or role, holds
                  aria-modal where it blocks the page, and has a name
  ellipsis        a menu item ending in "…" opens a dialog that asks for
                  more, one that does not ends without it, and no label
                  writes three full stops or a busy button "…"
  expanded        axe RULE …: each overlay trigger reads aria-expanded false
                  shut and true open, a menu trigger aria-haspopup, and no
                  other button shows and hides a panel; one whose second click
                  puts different text where the first drew some is put to
                  review, and one that only redraws text already there
                  passes
  live-region     after each button and each failed submit, no live region
                  shows a message it held hidden at load, and none but
                  role=alert arrives with its message
  toast           part NAME; stays ms >= N: a toast a button draws leaves
                  focus on the button, sits in a live region, and where it
                  holds an action stays N ms and has that action elsewhere
  exit            a link to another site goes there, no dialog asking first
                  and no other address held on the way for as long as settling
                  waits on a still page
  time-limit      warn ms >= N; horizon ms H: under a fake clock, a page that
                  leaves itself for another document within H warns N ms or
                  more before, and one button in the warning restarts the
                  limit; each new address after load that keeps the document
                  is put to review, as a view a limit ends or only a
                  carousel's next slide

Each record id's finding is fail where any check misses, else not judged
where a check could not run, else pass, or no match where nothing applied.
Under review, which never changes an answer, go a described control on-input
finds a change on, a key single-key leaves to a setting, what axe cannot
decide, a button expanded finds swapping one text for another, and
time-limit's changes of address. DIR/state.json holds every finding; an
earlier run's is deleted.

EXITS 0 no miss / 1 a miss (each printed) / 2 the arguments or the table are
wrong / 3 Playwright, its browser, numpy or Pillow is missing / 4 the page did not load in time
/ 5 the browser refused the page / 6 a web face the page uses never loaded / 7 a
call hung that would never return. Exits 0, 1 and 6 print on stdout; the rest
print on stderr.
An exception it does not handle exits 2, its traceback on stderr.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import crash_exit  # noqa: E402

crash_exit.guard(__name__)

import argparse  # noqa: E402
import collections  # noqa: E402
import colorsys  # noqa: E402
import contextlib  # noqa: E402
import functools  # noqa: E402
import io  # noqa: E402
import math  # noqa: E402
import re  # noqa: E402
import shutil  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
import urllib.parse  # noqa: E402

import siblings  # noqa: E402
from fail_open import expected, fail_open  # noqa: E402


runner = siblings.load(HERE, "runner.py")
answers_file = siblings.load(HERE, "answers-file.py")
form = siblings.load(HERE, "drive-form.py")
pointer = siblings.load(HERE, "drive-pointer.py")
overlay = siblings.load(HERE, "drive-overlay.py")
rule_table = siblings.load(HERE, "rule-table.py")
conditions = siblings.load(HERE, "conditions.py")
markup = siblings.load(HERE, "check-markup.py")
probe = siblings.load(HERE, "probe.py")
sheets = siblings.load(HERE, "sheets.py")
page_shot = siblings.load(HERE, "page-shot.py")
progress = siblings.load(HERE, "progress.py")
colour_space = siblings.load(
    HERE, os.path.join("..", "..", "design-project", "scripts", "colour_space.py")
)

TABLE = os.path.join(HERE, "check-state.table")
ITEMS = "; "
VIEWPORT = dict(zip(("width", "height"), conditions.DESKTOP_WINDOW, strict=True))
LEAVE_POLL_MS = 50  # guess, #868
WATCH_MS = 1500  # measured: clears a swap every 700 ms, #1067
# set on a page's window while it is watched with no input
WATCHED = "__dpWatched"
REPEATS = 2  # measured: 2 clear a swap every 700 ms, #1067
LEAVE_MARGIN_MS = 1000  # guess, #868
STOP_SHORT_MS = 1000  # measured: warning heard in 128 of 128 runs, #1067
VIEWS_SAID = 5  # guess, #868
TRACK_CLICK = 0.25  # guess, #312
TRACK_ENDS = (0.03, 0.97)  # guess, #312
DRAG_PAST = (40, 60)  # guess, #312
WHEEL_MIN = 40  # guess, #312
SLIDER_WHEEL = 100  # guess, #721
PINCH_AT = 0.3  # guess, #312
PINCH_SPREAD = 0.25  # guess, #312
PINCH_START, PINCH_STEPS = 10, 10  # guess, #312
NUM = r"(?P<n_{}>\d+(?:\.\d+)?)"
PART = r"part (?P<part>[a-z][a-z-]*)"
AXE = r"axe (?P<rules>[a-z][a-z-]*(?: [a-z][a-z-]*)*)"
CHECKS = {
    "reveal": None,
    "persist": r"stays ms >= " + NUM.format("ms"),
    "click-opens": None,
    "editable": PART,
    "reflow": r"shift px <= " + NUM.format("px"),
    "states": None,
    "inverse": r"split luminance " + NUM.format("lum"),
    "default": r"not (?P<words>\S.*)",
    "toggle": None,
    "release": r"undone by (?P<words>\S.*)",
    "single-key": r"turned off by (?P<words>\S.*)",
    "on-focus": None,
    "space": PART,
    "slider-keys": None,
    "direction": None,
    "drag": None,
    "slider-wheel": None,
    "wheel": None,
    "whole": r"inset px " + NUM.format("px"),
    "pinch": PART
    + ITEMS
    + r"zoom ratio >= "
    + NUM.format("zoom")
    + ITEMS
    + r"drift px <= "
    + NUM.format("px"),
    "target": r"fill contrast <= " + NUM.format("ratio"),
    "visited": r"contrast >= " + NUM.format("ratio"),
    "underline": r"contrast >= "
    + NUM.format("ratio")
    + ITEMS
    + r"words apart >= "
    + NUM.format("apart"),
    "timing": None,
    "paste": None,
    "auth-paste": None,
    "on-input": None,
    "enter": None,
    "kept": None,
    "reload": None,
    "summary-focus": None,
    "suggest": r"type (?P<text>\S+)" + ITEMS + AXE,
    "mixed": PART,
    "submenu": None,
    "interrupt": r"shut ms >= " + NUM.format("ms"),
    "dialog-name": AXE,
    "ellipsis": None,
    "expanded": AXE,
    "live-region": None,
    "toast": PART + ITEMS + r"stays ms >= " + NUM.format("ms"),
    "exit": None,
    "time-limit": r"warn ms >= "
    + NUM.format("warn")
    + ITEMS
    + r"horizon ms "
    + NUM.format("horizon"),
}

# guess, #312
PASTED = "4242"
KEYS = [chr(c) for c in range(0x21, 0x7F)] + [" "]
SHUT_WORDS = ("close", "cancel", "dismiss", "done", "hide", "×")
SHAPE_PROPS = [
    *(
        f"border-{s}-{p}"
        for s in ("top", "right", "bottom", "left")
        for p in ("width", "style")
    ),
    "outline-style",
    "outline-width",
    "box-shadow",
    "font-weight",
    "font-style",
    "text-decoration-line",
    "background-image",
    "transform",
]
LOOK_PROPS = SHAPE_PROPS + [
    *(f"border-{s}-color" for s in ("top", "right", "bottom", "left")),
    "background-color",
    "color",
    "outline-color",
    "text-decoration-color",
    "opacity",
    "filter",
]
MARK_PROPS = SHAPE_PROPS + [
    "content",
    "width",
    "height",
    "left",
    "top",
    "translate",
    "scale",
    "rotate",
]
# measured, #806: an outset underline changed 0 pixels at 0 px and 180 at 8
SHOT_MARGIN_PX = 8
UNSEEN = "it moves by itself or sits off the screen"
OWN = "the page changes it by itself, so an input's effect on it cannot be told apart"
# guess, #806
CYCLE_PARTS = (0, 0.25, 0.75)
TARGET_PROPS = [
    "background-color",
    "background-image",
    "box-shadow",
    *(f"border-{s}-width" for s in ("top", "right", "bottom", "left")),
]

TAP_JS = r"""
(() => {
  if (window.__st) return;
  const seen = new WeakMap();
  const add = EventTarget.prototype.addEventListener;
  EventTarget.prototype.addEventListener = function (type, fn, options) {
    let types = seen.get(this);
    if (!types) seen.set(this, (types = new Set()));
    types.add(type);
    return add.call(this, type, fn, options);
  };
  const clear = (colour) => colour === "transparent" || /^rgba\(.*,\s*0\)$/.test(colour);
  const drawn = (el) => {
    if (!el || !el.isConnected || el.nodeType !== 1) return false;
    if (!el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return false;
    const r = el.getBoundingClientRect();
    return r.width >= 2 && r.height >= 2;  // guess, #312
  };
  const text = (el) => (el ? (el.innerText ?? el.textContent ?? "") : "").replace(/\s+/g, " ").trim();
  const nameOf = (el) => ((el.getAttribute("aria-labelledby") || "").split(/\s+/)
      .map((id) => document.getElementById(id)).filter(Boolean).map(text).join(" ") ||
    el.getAttribute("aria-label") || [...(el.labels || [])].map(text).join(" ") ||
    text(el) || el.getAttribute("title") || el.value || "").trim();
  const describe = (el) => {
    if (!el || el.nodeType !== 1) return null;
    const n = nameOf(el).slice(0, 40);
    return el.localName + (el.id ? "#" + el.id : "") + (n ? ` "${n}"` : "");
  };
  const pathOf = (el) => {
    const parts = [];
    for (let e = el; e && e.nodeType === 1 && e !== document.documentElement; e = e.parentElement) {
      let i = 1;
      for (let s = e.previousElementSibling; s; s = s.previousElementSibling) if (s.localName === e.localName) i++;
      parts.unshift(`${e.localName}:nth-of-type(${i})`);
    }
    return ["html", ...parts].join(" > ");
  };
  const late = new WeakSet();
  add.call(window, "load", () => new MutationObserver((rs) => rs.forEach((r) => r.addedNodes.forEach((n) => late.add(n))))
    .observe(document, { subtree: true, childList: true }));
  // #1067
  const stable = (el) => {
    const parts = [];
    for (let e = el; e && e.nodeType === 1 && e !== document.documentElement; e = e.parentElement) {
      let i = 1;
      for (let s = e.previousElementSibling; s; s = s.previousElementSibling) if (s.localName === e.localName && late.has(s) === late.has(e)) i++;
      parts.unshift(`${e.localName}:${late.has(e) ? "late-" : ""}${i}`);
    }
    return ["html", ...parts].join(" > ");
  };
  const find = (key) => [...document.querySelectorAll("*")].find((e) => stable(e) === key) || null;
  const fault = (el) => el?.closest?.("[data-fault]")?.getAttribute("data-fault") ?? null;
  const listens = (el, types) => types.some((t) => seen.get(el)?.has(t) || el.hasAttribute?.("on" + t));
  const all = () => [...document.querySelectorAll("body *")];
  const LIVE = '[role="alert"], [role="status"], [role="log"], [aria-live]:not([aria-live="off"])';
  const DIALOGS = 'dialog[open], [role="dialog"], [role="alertdialog"]';
  let log = null, skip = null, observer = null, marked = null, live0 = null, texts0 = null, dialogs0 = null, overs = null;
  const dialogsInView = () => [...document.querySelectorAll(DIALOGS)].filter((el) => {
    const r = el.getBoundingClientRect();
    return drawn(el) && r.right > 0 && r.bottom > 0 && r.left < innerWidth && r.top < innerHeight;
  });
  const note = (kind, what, el, detail = "") => {
    if (log) log.push({ kind, what, key: `${kind}\t${el ? stable(el) : ""}\t${detail}` });
  };
  const take = (records) => {
    for (const r of records) {
      if (r.type === "attributes" && skip && (skip.contains(r.target) || r.target.contains(skip))) continue;
      if (r.type === "childList") {
        const nodes = [...r.addedNodes, ...r.removedNodes].map((n) => n.nodeName);
        note("markup", `changed what ${describe(r.target)} holds`, r.target, [...new Set(nodes)].sort().join());
      } else if (r.type === "characterData") {
        note("markup", `changed the text of ${describe(r.target.parentElement)}`, r.target.parentElement, "text");
      } else note("markup", `set ${r.attributeName} on ${describe(r.target)}`, r.target, r.attributeName);
    }
  };
  const open = window.open;
  window.open = function (...args) { note("window", "opened a window", null); return open.apply(this, args); };
  add.call(document, "submit", (e) => note("submit", `submitted ${describe(e.target)}`, e.target), true);
  add.call(document, "pointerover", (e) => overs?.push(e.target), true);
  const hoverSelectors = () => {
    const out = new Set();
    const split = (s) => {
      const parts = []; let depth = 0, start = 0;
      for (let i = 0; i < s.length; i++) {
        if (s[i] === "(") depth++;
        else if (s[i] === ")") depth--;
        else if (s[i] === "," && !depth) { parts.push(s.slice(start, i)); start = i + 1; }
      }
      return [...parts, s.slice(start)].map((p) => p.trim());
    };
    const walk = (rules) => {
      for (const r of rules) {
        if (r.selectorText) {
          for (const s of split(r.selectorText)) {
            const i = s.indexOf(":hover");
            const head = s.slice(0, i);
            const reaches = /^(:[\w-]+(\([^)]*\))?)*\s*[\s>+~]\s*\S/.test(s.slice(i + 6));
            if (i > 0 && reaches && (head.split("(").length === head.split(")").length)) {
              out.add(head.replace(/:(focus-visible|focus-within|focus|active|visited|link)\b/g, ""));
            }
          }
        }
        if (r.cssRules) walk(r.cssRules);
      }
    };
    if (window.__stSheets) {
      for (const text of window.__stSheets) {
        const sheet = new CSSStyleSheet();
        try { sheet.replaceSync(text); walk(sheet.cssRules); } catch {}
      }
    } else for (const sheet of document.styleSheets) { try { walk(sheet.cssRules); } catch {} }
    return out;
  };
  window.__st = {
    drawn, text, nameOf, describe, pathOf, stable, find, fault, LIVE, DIALOGS,
    info: (el) => ({ where: describe(el), fault: fault(el), path: stable(el) }),
    background(el) {
      for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
        const c = getComputedStyle(e).backgroundColor;
        if (!clear(c)) return c;
      }
      return "rgb(255, 255, 255)";
    },
    style: (el, props) => {
      const cs = getComputedStyle(el);
      return Object.fromEntries(props.map((p) => [p, cs.getPropertyValue(p)]));
    },
    edged(el) {
      const cs = getComputedStyle(el);
      if (this.background(el) !== this.background(el.parentElement)) return true;
      if (cs.boxShadow !== "none") return true;
      return ["Top", "Right", "Bottom", "Left"].some((s) =>
        parseFloat(cs[`border${s}Width`]) > 0 && cs[`border${s}Style`] !== "none" && !clear(cs[`border${s}Color`]));
    },
    distinct(els) {
      const seen = new Set();
      const sig = (e) => [e.localName, e.type, e.getAttribute("role"), e.className, e.getAttribute("aria-pressed") !== null].join("|");
      return els.filter((e) => {
        const key = sig(e) + "/" + (e.parentElement ? sig(e.parentElement) : "");
        if (seen.has(key)) return false;
        seen.add(key);
        return true;
      });
    },
    shown: (el) => [...el.querySelectorAll("*")].filter(drawn).map(pathOf),
    watch(el) {
      log = []; skip = el || null;
      observer?.disconnect();
      observer = new MutationObserver(take);
      observer.observe(document, { subtree: true, childList: true, characterData: true, attributes: true });
    },
    acts(kinds) {
      if (observer) take(observer.takeRecords());
      return [...new Set((log || []).filter((e) => !kinds || kinds.includes(e.kind)).map((e) => e.what))];
    },
    keyed() {
      if (observer) take(observer.takeRecords());
      return (log || []).map((e) => [e.key, e.what]);
    },
    dialogs: () => [...document.querySelectorAll(DIALOGS)].filter(drawn).length,
    dialogOpened: () => dialogsInView().some((el) => !dialogs0?.has(el)),
    mark() {
      marked = new WeakSet(all().filter(drawn));
      dialogs0 = new WeakSet(dialogsInView());
    },
    isMarked: () => !!marked,
    revealed() {
      const fresh = new Set(all().filter((el) => drawn(el) && !marked.has(el)));
      return [...fresh].filter((el) => !fresh.has(el.parentElement));
    },
    textsByParent() {
      const texts = new Map();
      for (const el of all().filter(drawn)) {
        if (!texts.has(el.parentElement)) texts.set(el.parentElement, new Set());
        texts.get(el.parentElement).add(text(el));
      }
      return texts;
    },
    snapTexts() { texts0 = this.textsByParent(); },
    stoodAtSnap: (el) => !!texts0.get(el.parentElement)?.has(text(el)),
    hoverTargets() {
      const found = new Set();
      for (const s of hoverSelectors()) {
        try { document.querySelectorAll(s).forEach((el) => found.add(el)); } catch {}
      }
      for (const el of all()) {
        if (listens(el, ["mouseenter", "mouseover", "pointerenter", "pointerover"])) found.add(el);
        const ids = (el.getAttribute("aria-describedby") || "").split(/\s+/).filter(Boolean);
        if (ids.some((id) => document.getElementById(id)?.getAttribute("role") === "tooltip")) found.add(el);
      }
      return [...found].filter((el) => el !== document.body && drawn(el));
    },
    focusable: (el) => (el.tabIndex >= 0 && !el.disabled) ? el
      : el.querySelector('a[href], button:not([disabled]), input:not([disabled]), select, textarea, [tabindex]:not([tabindex="-1"])'),
    tabbables() {
      const sel = 'a[href], button, input, select, textarea, summary, [tabindex], audio[controls], video[controls], [contenteditable="true"]';
      const els = [...document.querySelectorAll(sel)].filter((el) =>
        el.tabIndex >= 0 && !el.disabled && el.type !== "hidden" && drawn(el) && !el.closest("[inert]"));
      return [...els.filter((el) => el.tabIndex > 0).sort((a, b) => a.tabIndex - b.tabIndex),
        ...els.filter((el) => el.tabIndex === 0)];
    },
    controls(kinds) {
      const sel = {
        button: 'button, [role="button"], input[type="button"], input[type="submit"], input[type="reset"]',
        link: 'a[href], [role="link"]',
        box: 'input[type="checkbox"], [role="checkbox"], [role="switch"]',
        field: 'input:not([type="hidden"]):not([type="button"]):not([type="submit"]):not([type="reset"]):not([type="checkbox"]):not([type="radio"]):not([type="range"]):not([type="file"]):not([type="color"]), select, textarea',
      };
      return [...document.querySelectorAll(kinds.map((k) => sel[k]).join(", "))].filter(drawn);
    },
    sliders: () => [...document.querySelectorAll('input[type="range"], [role="slider"]')].filter(drawn),
    sliderValue: (el) => el.localName === "input" ? +el.value : +el.getAttribute("aria-valuenow"),
    sliderEnds: (el) => el.localName === "input"
      ? [el.min === "" ? 0 : +el.min, el.max === "" ? 100 : +el.max]
      : [+el.getAttribute("aria-valuemin"), +el.getAttribute("aria-valuemax")],
    track(el) {
      if (el.localName === "input") return el;
      const r = el.getBoundingClientRect();
      // guess, #501
      return r.width < 3 * r.height ? el.parentElement : el;
    },
    liveOf: (el) => el.closest(LIVE),
    snapLive() {
      live0 = new Map([...document.querySelectorAll(LIVE)].map((el) => [el, { text: text(el), drawn: drawn(el) }]));
    },
    liveFaults() {
      const out = [];
      for (const el of document.querySelectorAll(LIVE)) {
        const now = text(el);
        if (!drawn(el) || !now) continue;
        const was = live0.get(el);
        if (!was) {
          if (el.getAttribute("role") !== "alert") out.push([el, "arrives with its message, not written into a live region the first markup holds"]);
        } else if (!was.drawn && was.text && was.text === now) {
          out.push([el, "held its message hidden at load and showed it later"]);
        }
      }
      return out;
    },
    oversStart() { overs = []; },
    oversStop() { const got = overs || []; overs = null; return got; },
  };
})();
"""


TableError = rule_table.TableError


def parse(text):
    return rule_table.parse(text, CHECKS, _line_value)


def _line_value(n, check, m):
    value = {}
    for key, got in (m.groupdict() if m else {}).items():
        if key.startswith("n_"):
            value[key[2:]] = float(got)
        elif key == "words":
            value[key] = [w.strip().lower() for w in got.split(",") if w.strip()]
        elif key == "rules":
            value[key] = tuple(got.split())
        else:
            value[key] = got
    return value


def _off_site(page_url, href):
    u, p = urllib.parse.urlsplit(href), urllib.parse.urlsplit(page_url)
    return u.scheme in ("http", "https") and (u.scheme, u.netloc) != (
        p.scheme,
        p.netloc,
    )


def guard(context, start):

    def answer(route):
        if route.request.is_navigation_request():
            route.fulfill(
                status=200, content_type="text/html", body="<title>outside</title>"
            )
        else:
            route.continue_()

    context.route(lambda url: _off_site(start, url), answer)


def _watched(page):
    page.evaluate(
        "(mark) => { window[mark] = true; __st.watch(); __st.mark(); }", WATCHED
    )
    page.wait_for_timeout(WATCH_MS)
    return frozenset(
        page.evaluate(
            "(mark) => window[mark] ? [...__st.keyed().map(([key]) => key),"
            " ...__st.revealed().map(__st.stable)] : []",
            WATCHED,
        )
    )


def _still_coming(page, found, shared):
    going = found
    for _ in range(2):
        if going:
            after = _watched(page)
            going = {k: w for k, w in going.items() if shared(k, w, after)}
    return going


def _under(changes, path):
    return any(
        at == path or at.startswith(path + " > ")
        for at in (key.split("\t")[1] if "\t" in key else key for key in changes)
    )


def _may_hide(changes):
    return any(not key.endswith(("\ttext", "\t#text")) for key in changes)


def _same_key(key, _what, changes):
    return key in changes


def _same_panel(_key, lost, changes):
    return _under(changes, lost.path)


def _same_part(key, _what, changes):
    return _under(changes, key[0])


Lost = collections.namedtuple("Lost", "was now path")


class Run:
    def __init__(self, browser, url, *, parts, absent, handover, timeout):
        self.browser = browser
        self.url = url
        self.parts = parts
        self.absent = absent
        self.handover = handover
        self.timeout = timeout
        self.devtools = browser.new_browser_cdp_session()
        self._own = {}
        self.holding = set()
        self.unsure = False

    def own(self, hold=False):
        if hold not in self._own:
            with self.page(hold=hold) as page:
                self._own[hold] = _watched(page)
        return self._own[hold]

    def changes_itself(self, path):
        return _under(self.own(), path)

    def repeats(self, found, again, shared=None):
        hold = shared is not None
        restarted = False
        for _ in range(REPEATS):
            if not found:
                break
            own = self.own(hold)
            with self.page(hover_sheets=True, hold=hold) as page:
                now = again(page, own)
                found = {key: what for key, what in now.items() if key in found}
                if hold:
                    going = _still_coming(page, found, shared)
                    restarted = restarted or bool(going)
                    found = {k: w for k, w in found.items() if k not in going}
        return found, restarted

    def comes_again(self, found, again, shared=None):
        self.unsure = False
        theirs = (
            {k: w for k, w in found.items() if shared(k, w, self.own())}
            if shared
            else {}
        )
        ours = {k: w for k, w in found.items() if k not in theirs}
        kept, _ = self.repeats(ours, again)
        if theirs:
            still, restarted = self.repeats(theirs, again, shared)
            kept.update(still)
            self.unsure = not kept and (restarted or bool(self.own(hold=True)))
        return {key: kept[key] for key in found if key in kept}

    # #1071
    def comes_held(self, again, shared):
        after = frozenset()
        with self.page(hold=True) as page:
            found = again(page, self.own(hold=True))
            if not found and not left_since_mark(page):
                after = _watched(page)
        kept, restarted = self.repeats(found, again, shared)
        changing = _may_hide(after | self.own(hold=True))
        self.unsure = not kept and (self.unsure or restarted or changing)
        return kept

    def tabs(self):
        # Playwright reports a tab once its first response loads, Chromium as it opens:
        # https://playwright.dev/python/docs/api/class-browsercontext#browser-context-event-page
        targets = self.devtools.send("Target.getTargets")["targetInfos"]
        return {t["targetId"] for t in targets if t["type"] == "page"}

    def opened_since(self, tabs):
        return self.tabs() - tabs

    @contextlib.contextmanager
    def page(self, url=None, *, hover_sheets=False, hold=False, **cond):
        with conditions.open_page(
            self.browser,
            url or self.url,
            init_scripts=(pointer.WATCH_JS, TAP_JS),
            viewport=VIEWPORT,
            timeout=self.timeout,
            **cond,
        ) as page:
            page.set_default_timeout(overlay.ACTION_TIMEOUT_MS)
            page.set_default_navigation_timeout(self.timeout)
            guard(page.context, self.url)
            pointer.settle(page)
            if hold:
                self.holding.add(page)
                pointer.hold(page)
            if hover_sheets:
                stash_sheets(page)
            try:
                yield page
            finally:
                self.holding.discard(page)

    def part(self, line, ans):
        name = line.value["part"]
        if name in self.parts:
            return self.parts[name]
        if name not in self.absent:
            ans.unjudged(
                line, None, f"no selector for the part {name}: declare it in --parts"
            )
        return None


def _items(handle):
    props = handle.get_properties()
    return [props[str(i)] for i in range(len(props))]


def elements(page, js, arg=None):
    return [h.as_element() for h in _items(page.evaluate_handle(js, arg))]


def count(page, js, arg=None):
    return page.evaluate(f"(arg) => ({js}\n)(arg).length", arg)


def nth(page, js, i, arg=None):
    return page.evaluate_handle(
        f"([i, arg]) => ({js}\n)(arg)[i] ?? null", [i, arg]
    ).as_element()


def info(page, el):
    return page.evaluate("(el) => __st.info(el)", el)


def describe(page, el):
    return page.evaluate("(el) => __st.describe(el)", el)


def drawn(page, el):
    return page.evaluate("(el) => __st.drawn(el)", el)


def style(page, el, props=LOOK_PROPS):
    return page.evaluate("([el, props]) => __st.style(el, props)", [el, props])


def quick(page):
    page.evaluate(
        "() => new Promise((f) => requestAnimationFrame(() => requestAnimationFrame(f)))"
    )


def rest(page):
    page.mouse.move(0, 0)
    pointer.blur(page)
    quick(page)


def stash_sheets(page):
    texts = [text for _, text in sheets.attached(page)]
    page.evaluate("(texts) => { window.__stSheets = texts; }", texts)


def reload(run, page):
    from playwright.sync_api import Error as PlaywrightError

    try:
        page.goto(run.url)
    except PlaywrightError as exc:
        if "ERR_ABORTED" not in str(exc):
            raise
        expected(exc, "the page was leaving, so it is opened again")
        page.goto(run.url)
    pointer.settle(page)
    if page in run.holding:
        pointer.hold(page)


def gone(page, url0):
    from playwright.sync_api import Error as PlaywrightError

    try:
        return page.url != url0 or not page.evaluate("() => !!window.__st")
    except PlaywrightError as exc:
        expected(exc, "the page has left")
        return True


def still_holds(page, js):
    from playwright.sync_api import Error as PlaywrightError

    try:
        return page.evaluate(js)
    except PlaywrightError as exc:
        if "context was destroyed" not in str(exc):
            raise
        expected(exc, "the page has left")
        return False


def left_since_mark(page):
    return not still_holds(page, "() => !!window.__st?.isMarked()")


def rgb(css):
    nums = [float(n) for n in re.findall(r"-?\d+(?:\.\d+)?", css)]
    if "srgb" in css:
        return tuple(round(n * 255) for n in nums[:3])
    return tuple(nums[:3])


def reveals(page, el, skip=frozenset()):
    pointer.leave(page, el)
    page.evaluate("() => __st.mark()")
    pointer.hover(page, el)
    pairs = page.evaluate_handle(
        "() => __st.revealed().map((e) => ({ e, path: __st.stable(e) }))"
    )
    shown = []
    for pair in _items(pairs):
        path = pair.get_property("path").json_value()
        if path not in skip:
            shown.append((pair.get_property("e").as_element(), path))
    return shown


def gone_paths(page, shown):
    return [path for el, path in shown if not drawn(page, el)]


def names(page, els):
    return ", ".join(page.evaluate("(els) => els.map(__st.describe)", els))


def undrawn(page, els):
    return page.evaluate(
        "(els) => els.filter((e) => !__st.drawn(e)).map(__st.describe)", els
    )


FIND_BUTTONS = (
    "(keep) => __st.controls(['button']).filter((b) => (b.type !== 'submit' || !b.form) && !b.disabled"
    " && b.getAttribute('aria-disabled') !== 'true' && !b.closest('[inert]')"
    " && (!keep || b.matches(keep)))"
)


def tried(run, page, i, *, keep=None, before=None, after=None):
    from playwright.sync_api import Error as PlaywrightError

    reload(run, page)
    button = nth(page, FIND_BUTTONS, i, keep)
    if button is None:
        return None
    if before:
        before(page)
    page.evaluate("() => __st.mark()")
    try:
        pointer.click(page, button)
        at, shown = info(page, button), elements(page, "() => __st.revealed()")
        got = after(page, button, shown) if after else shown
    except pointer.PointerError as exc:
        expected(exc, "nothing to judge")
        return None
    except PlaywrightError as exc:
        if not left_since_mark(page):
            raise
        expected(exc, "the press left the page, so nothing to judge")
        return None
    return button, at, got


def trial(run, page, **steps):
    for i in range(count(page, FIND_BUTTONS, steps.get("keep"))):
        done = tried(run, page, i, **steps)
        if done:
            yield i, *done


def pressed_again(run, i, judge):
    def again(fresh, _own):
        done = tried(run, fresh, i, after=judge)
        return done[2][0] if done else {}

    return again


def _reveal_faults(page, el, skip=frozenset()):
    shown = reveals(page, el, skip)
    if not shown:
        return {}, []
    what = names(page, [e for e, _ in shown])
    pointer.leave(page, el)
    target = page.evaluate_handle("(el) => __st.focusable(el)", el).as_element()
    faults = {}
    if target is None:
        faults["no focus"] = (
            f"hover shows {what}, and nothing there takes focus to show it"
        )
    else:
        page.keyboard.press("Shift")
        target.focus()
        pointer.settle(page)
        missing = undrawn(page, [e for e, _ in shown])
        if missing:
            faults["focus"] = (
                f"focus does not show {', '.join(missing)}, which hover shows"
            )
        pointer.blur(page)
    return faults, [path for _, path in shown]


HOVER_TARGETS = "() => __st.hoverTargets()"


def at_path(path, judge):
    def again(fresh, own):
        target = fresh.evaluate_handle("(k) => __st.find(k)", path).as_element()
        return (target and judge(fresh, target, own)) or {}

    return again


def check_reveal(run, line, ans):
    found = []
    with run.page(hover_sheets=True) as page:
        for el in elements(page, HOVER_TARGETS):
            try:
                at = info(page, el)
                faults, paths = _reveal_faults(page, el)
                if not paths:
                    continue
                kept = run.comes_again(
                    faults,
                    at_path(at["path"], lambda *a: _reveal_faults(*a)[0]),
                )
            except pointer.PointerError as exc:
                expected(exc, "said as not judged")
                unreached(page, line, ans, el, exc=exc)
                continue
            for what in kept.values():
                ans.miss(line, at, what)
            if faults and not kept and run.changes_itself(at["path"]):
                ans.unjudged(line, at, OWN)
            found.append((at, paths))
    if not found:
        return
    with run.page(pointer="coarse") as touch:
        for at, paths in found:
            hidden = touch.evaluate(
                "(ps) => ps.filter((p) => !__st.drawn(__st.find(p)))",
                paths,
            )
            if hidden:
                hidden = [path for path in hidden if path not in run.own()]
            if hidden:
                ans.miss(
                    line,
                    at,
                    f"where no input can hover, {len(hidden)} part(s) hover shows are not shown",
                )
            ans.met(line)


def _persist_faults(run, page, el, ms, *, skip=frozenset()):
    shown = reveals(page, el, skip)
    if not shown:
        return None
    faults = {}
    page.keyboard.press("Escape")
    pointer.settle(page)
    closed = gone_paths(page, shown)
    if closed and len(closed) < len(shown):
        closed = [path for path in closed if path not in run.own()]
    if not closed:
        faults["escape"] = f"Escape leaves {names(page, [e for e, _ in shown])} up"
    shown = reveals(page, el, skip)
    if shown:
        try:
            pointer.hover(page, shown[0][0])
            if gone_paths(page, shown[:1]):
                faults["onto"] = "what hover shows goes as the pointer moves onto it"
        except pointer.PointerError as exc:
            expected(exc, "said as a miss")
            faults["onto"] = f"the pointer cannot reach what hover shows: {exc}"
    shown = reveals(page, el, skip)
    page.wait_for_timeout(ms)
    if gone_paths(page, shown):
        faults["stays"] = (
            f"what hover shows goes within {ms:.0f} ms with the pointer still on it"
        )
    return faults


def check_persist(run, line, ans):
    ms = line.value["ms"]
    with run.page(hover_sheets=True) as page:
        for el in elements(page, HOVER_TARGETS):
            try:
                at = info(page, el)
                faults = _persist_faults(run, page, el, ms)
                if faults is None:
                    continue
                kept = run.comes_again(
                    faults,
                    at_path(
                        at["path"],
                        lambda f, t, own: _persist_faults(run, f, t, ms, skip=own),
                    ),
                )
            except pointer.PointerError as exc:
                expected(exc, "said as not judged")
                unreached(page, line, ans, el, exc=exc)
                continue
            for what in kept.values():
                ans.miss(line, at, what)
            if faults and not kept and run.changes_itself(at["path"]):
                ans.unjudged(line, at, OWN)
            ans.met(line)


def _shut(page, ov):
    if overlay.close(page, ov, by="escape")["open"]:
        overlay.close(page, ov, by="click")


def check_click_opens(run, line, ans):
    with run.page(hover_sheets=True) as page:
        for nav in elements(
            page,
            "() => [...document.querySelectorAll('nav, [role=navigation]')].filter(__st.drawn)",
        ):
            ovs = [
                o
                for o in overlay.find(page, within=nav)
                if o.trigger is not None and o.kind != "dialog"
            ]
            for ov in ovs:
                overlay.refind(page, ov)
                at = info(page, ov.trigger)
                if not overlay.open(page, ov, by="click")["open"]:
                    ans.miss(line, at, "a click does not open it")
                _shut(page, ov)
                if not overlay.open(page, ov, by="keyboard")["open"]:
                    ans.miss(line, at, "Enter does not open it")
                _shut(page, ov)
                ans.met(line)
            targets = elements(
                page, "(nav) => __st.hoverTargets().filter((e) => nav.contains(e))", nav
            )
            for el in targets:
                try:
                    shown = [e for e, _ in reveals(page, el)]
                except pointer.PointerError as exc:
                    expected(exc, "said as not judged")
                    unreached(page, line, ans, el, exc=exc)
                    continue
                if not shown:
                    continue
                at = info(page, el)
                pointer.leave(page, el)
                opened = False
                for ov in ovs:
                    overlay.open(page, ov, by="click")
                    opened = not undrawn(page, shown[:1])
                    _shut(page, ov)
                    if opened:
                        break
                if not opened:
                    ans.miss(
                        line,
                        at,
                        f"hover alone opens {names(page, shown[:1])}: no click or key does",
                    )
                ans.met(line)


CLIP_JS = r"""([el, margin]) => {
  const r = el.getBoundingClientRect();
  const x = Math.max(0, r.left - margin), y = Math.max(0, r.top - margin);
  return { x, y, width: Math.min(innerWidth, r.right + margin) - x, height: Math.min(innerHeight, r.bottom + margin) - y };
}"""
HOLD_JS = """(el, part) => el.getAnimations({ subtree: true })
  .filter((a) => a.effect.getComputedTiming().endTime === Infinity)
  .map((a) => {
    const { delay, duration } = a.effect.getComputedTiming();
    a.wasRunning ||= a.playState === "running";
    a.pause();
    a.currentTime = delay + duration * part;
  }).length"""
RELEASE_JS = """(el) => el.getAnimations({ subtree: true })
  .filter((a) => a.wasRunning)
  .forEach((a) => a.play())"""
BESIDE_JS = """(el) => {
  const r = el.getBoundingClientRect();
  const x = r.left + r.width / 2, y = r.top + r.height / 2;
  return [[r.left - 2, y], [r.right + 2, y], [x, r.top - 2], [x, r.bottom + 2]].find(([px, py]) => {
    const hit = document.elementFromPoint(px, py);
    return hit && hit !== el && hit.contains(el);
  }) ?? null;
}"""
ASIDE_JS = """(el) => {
  for (let n = el; n.parentElement; n = n.parentElement) {
    n.parentElement.setAttribute("data-dv-up", "");
    for (const s of n.parentElement.children) if (s !== n) s.setAttribute("data-dv-aside", "");
  }
  if (document.querySelector("[data-dv-sheet]")) return;
  const sheet = document.head.appendChild(document.createElement("style"));
  sheet.setAttribute("data-dv-sheet", "");
  sheet.textContent = `[data-dv-aside] { opacity: 0 !important; transition: none !important }
    [data-dv-aside], [data-dv-aside] * { pointer-events: none !important }
    [data-dv-up]::before, [data-dv-up]::after { visibility: hidden !important; transition: none !important }`;
}"""
BACK_JS = """() => {
  document.querySelectorAll("[data-dv-sheet]").forEach((e) => e.remove());
  ["data-dv-up", "data-dv-aside"].forEach((a) =>
    document.querySelectorAll(`[${a}]`).forEach((e) => e.removeAttribute(a)));
}"""
CENTRE_JS = """(el) => el.scrollIntoView({ block: "center", inline: "nearest", behavior: "instant" })"""
ENABLE_JS = """(el) => {
  const was = [el.disabled, el.getAttribute("aria-disabled")];
  el.disabled = false;
  el.removeAttribute("aria-disabled");
  return was;
}"""
DISABLE_JS = """(el, [disabled, aria]) => {
  if (disabled) el.disabled = true;
  if (aria !== null) el.setAttribute("aria-disabled", aria);
}"""


@contextlib.contextmanager
def beside(page, el):
    at = page.evaluate(BESIDE_JS, el)
    if at:
        page.mouse.move(*at)
    yield
    pointer.leave(page, el)


@contextlib.contextmanager
def hovered(page, el):
    pointer.hover(page, el)
    yield
    pointer.leave(page, el)


@contextlib.contextmanager
def focused(page, el):
    page.keyboard.press("Shift")
    el.focus()
    pointer.settle(page)
    yield
    pointer.blur(page)


@contextlib.contextmanager
def pressed(page, el):
    pointer.hover(page, el)
    pointer.press(page, el)
    yield
    pointer.leave(page, el)
    pointer.release(page)
    pointer.blur(page)


@contextlib.contextmanager
def enabled(page, el):
    was = page.evaluate(ENABLE_JS, el)
    pointer.settle(page)
    yield
    el.evaluate(DISABLE_JS, was)


def _drawn_alike(page, el, one, other):
    el.evaluate(CENTRE_JS)
    clip = page.evaluate(CLIP_JS, [el, SHOT_MARGIN_PX])
    if clip["width"] <= 0 or clip["height"] <= 0:
        return None

    def settled_shot():
        pointer.settle(page)
        el.evaluate(ASIDE_JS)
        return page_shot.shot(page, clip=clip)

    def frames(state):
        with state():
            if not el.evaluate(HOLD_JS, CYCLE_PARTS[0]):
                return [settled_shot()] * len(CYCLE_PARTS)
            got = []
            for part in CYCLE_PARTS:
                el.evaluate(HOLD_JS, part)
                got.append(settled_shot())
            return got

    try:
        first, second = frames(one), frames(other)
        moved = frames(one) != first  # ruling:R806-1
    finally:
        page.evaluate(BACK_JS)
    el.evaluate(RELEASE_JS)
    return None if moved else first == second


def _differs(page, el, rest, kids):
    return (
        style(page, el) != rest or page.evaluate("(el) => __st.shown(el)", el) != kids
    )


def check_editable(run, line, ans):
    sel = run.part(line, ans)
    if sel is None:
        return
    with run.page() as page:
        for el in page.query_selector_all(sel):
            if not drawn(page, el):
                continue
            at = info(page, el)
            pointer.leave(page, el)
            rest, kids = style(page, el), page.evaluate("(el) => __st.shown(el)", el)
            with hovered(page, el):
                same = not _differs(page, el, rest, kids)
            if same:
                alike = _drawn_alike(
                    page,
                    el,
                    functools.partial(beside, page, el),
                    functools.partial(hovered, page, el),
                )
                _judge_cue(line, ans, at, state="hover", alike=alike)
            target = page.evaluate_handle("(el) => __st.focusable(el)", el).as_element()
            if target is None:
                ans.miss(line, at, "nothing in it takes focus")
            else:
                page.keyboard.press("Shift")
                own = style(page, target)
                with focused(page, target):
                    same = not (
                        _differs(page, el, rest, kids) or style(page, target) != own
                    )
                if same:
                    alike = _drawn_alike(
                        page,
                        el,
                        contextlib.nullcontext,
                        functools.partial(focused, page, target),
                    )
                    _judge_cue(line, ans, at, state="focus", alike=alike)
            ans.met(line)


def _judge_cue(line, ans, at, *, state, alike):
    if alike:
        ans.miss(line, at, f"{state} leaves its look as it was")
    elif alike is None:
        ans.unjudged(line, at, f"{state} may change its look: {UNSEEN}")


BOX_JS = r"""(el) => {
  const box = (e) => { const r = e.getBoundingClientRect(); return [r.left + scrollX, r.top + scrollY, r.width, r.height]; };
  return [el, el.previousElementSibling, el.nextElementSibling].filter(Boolean).map(box);
}"""


def _moved(before, after, px):
    worst = max(
        (
            abs(a - b)
            for bs, as_ in zip(before, after, strict=False)
            for a, b in zip(bs, as_, strict=False)
        ),
        default=0,
    )
    return worst if worst > px else None


def check_reflow(run, line, ans):
    px = line.value["px"]
    find = (
        "() => __st.distinct([...new Set([...__st.hoverTargets(), ...__st.controls(['button', 'link']),"
        " ...document.querySelectorAll('[role=tab]')])].filter((e) => __st.drawn(e) && __st.text(e)))"
    )
    with run.page(hover_sheets=True) as page:
        for el in elements(page, find):
            at = info(page, el)
            el.scroll_into_view_if_needed()
            try:
                pointer.leave(page, el)
            except pointer.PointerError as exc:
                expected(exc, "said as not judged")
                unreached(page, line, ans, el, exc=exc)
                continue
            before = page.evaluate(BOX_JS, el)
            try:
                pointer.hover(page, el)
            except pointer.PointerError as exc:
                expected(exc, "said as not judged")
                unreached(page, line, ans, el, exc=exc)
                continue
            worst = _moved(before, page.evaluate(BOX_JS, el), px)
            if worst:
                ans.miss(
                    line, at, f"hover moves it or its neighbours by {worst:.1f} px"
                )
            pointer.leave(page, el)
            with focused(page, el):
                worst = _moved(before, page.evaluate(BOX_JS, el), px)
                if worst:
                    ans.miss(
                        line, at, f"focus moves it or its neighbours by {worst:.1f} px"
                    )
            if page.evaluate(
                "(el) => el.getAttribute('role') === 'tab' && el.getAttribute('aria-selected') !== 'true'",
                el,
            ):
                pointer.click(page, el)
                pointer.leave(page, el)
                worst = _moved(before[:1], page.evaluate(BOX_JS, el)[:1], px)
                if worst:
                    ans.miss(
                        line, at, f"selecting it changes its box by {worst:.1f} px"
                    )
            ans.met(line)


def check_states(run, line, ans):
    with run.page() as page:
        find = "() => __st.distinct(__st.controls(['button', 'link', 'field']))"
        for i in range(count(page, find)):
            el = nth(page, find, i)
            if el is None:
                break
            at = info(page, el)
            kind = page.evaluate(
                "(el) => el.matches('a[href], [role=link]') ? 'link' : el.matches('input, select, textarea') ? 'field' : 'button'",
                el,
            )
            disabled = page.evaluate(
                "(el) => el.disabled || el.getAttribute('aria-disabled') === 'true'", el
            )
            el.scroll_into_view_if_needed()
            try:
                pointer.leave(page, el)
            except pointer.PointerError as exc:
                expected(exc, "said as not judged")
                unreached(page, line, ans, el, exc=exc)
                continue
            rest = style(page, el)
            if disabled:
                with enabled(page, el):
                    same = style(page, el) == rest
                if same:
                    alike = _drawn_alike(
                        page,
                        el,
                        contextlib.nullcontext,
                        functools.partial(enabled, page, el),
                    )
                    if alike:
                        ans.miss(line, at, "its disabled look is its live look")
                    elif alike is None:
                        ans.unjudged(
                            line,
                            at,
                            f"its disabled look may be its live look: {UNSEEN}",
                        )
                reload(run, page)
                ans.met(line)
                continue
            states = {
                "hover": functools.partial(hovered, page, el),
                "focus": functools.partial(focused, page, el),
            }
            if kind != "field":
                states["press"] = functools.partial(pressed, page, el)
            pointer_rest = functools.partial(beside, page, el)
            alike, reached = {}, True
            try:
                seen = {}
                for name, state in states.items():
                    with state():
                        seen[name] = style(page, el)
                    if seen[name] == rest:
                        before = (
                            contextlib.nullcontext if name == "focus" else pointer_rest
                        )
                        alike[name] = _drawn_alike(page, el, before, state)
                if (
                    "press" in seen
                    and seen["press"] == seen["hover"]
                    and alike.get("hover", False) is False
                    and alike.get("press", False) is False
                ):
                    alike["press, as hover"] = _drawn_alike(
                        page, el, states["hover"], states["press"]
                    )
            except pointer.PointerError as exc:
                expected(exc, "said as not judged")
                unreached(page, line, ans, el, exc=exc)
                reached = False
            same = [k for k, v in alike.items() if v]
            if same:
                ans.miss(
                    line, at, f"its {', '.join(same)} state looks as its rest state"
                )
            unsure = [k for k, v in alike.items() if v is None]
            if unsure:
                ans.unjudged(
                    line,
                    at,
                    f"its {', '.join(unsure)} state may look as its rest state: {UNSEEN}",
                )
            if reached:
                if gone(page, page.url):
                    reload(run, page)
                ans.met(line)


def _inverse(page, el, lum):
    read = page.evaluate(
        "(el) => el.isConnected ? [__st.background(el),"
        " __st.background(el.parentElement), getComputedStyle(el).color] : null",
        el,
    )
    if read is None:
        return None
    surface, ground, ink = map(rgb, read)
    if (colour_space.luminance(surface) > lum) == (
        colour_space.luminance(ground) > lum
    ):
        return "sits on a surface of the page's own lightness, not the inverse"
    if (colour_space.luminance(ink) > lum) == (colour_space.luminance(surface) > lum):
        return "its text is not the inverse text"
    return None


def _toasts(page, shown, sel):
    return elements(
        page,
        "([els, sel]) => els.filter((e) => __st.text(e) && ((sel && e.matches(sel)) || __st.liveOf(e)))",
        [shown, sel],
    )


def _report_repeated(run, line, ans, at, *, faults, met, again):
    kept = run.comes_again(faults, again, _same_part)
    for where, what in kept.values():
        ans.miss(line, where, what)
    if run.unsure:
        ans.unjudged(line, at, OWN)
    for _ in range(met):
        ans.met(line)


def _wrong_colours(page, els, lum, kind):
    faults = {}
    for el in els:
        wrong = _inverse(page, el, lum)
        if wrong:
            at = info(page, el)
            faults[(at["path"], wrong)] = (at, f"a {kind} {wrong}")
    return faults, len(els)


def _tip_faults(page, el, lum):
    shown = [e for e, _ in reveals(page, el)]
    tips = elements(
        page,
        "(els) => els.flatMap((e) => [e, ...e.querySelectorAll('[role=tooltip]')]).filter((e) => e.getAttribute('role') === 'tooltip')",
        shown,
    )
    return _wrong_colours(page, tips, lum, "tooltip")


def _toast_colours(page, _button, shown, *, sel, lum):
    return _wrong_colours(page, _toasts(page, shown, sel), lum, "toast")


def check_inverse(run, line, ans):
    lum = line.value["lum"]

    with run.page(hover_sheets=True) as page:
        for el in elements(page, HOVER_TARGETS):
            try:
                at = info(page, el)
                faults, met = _tip_faults(page, el, lum)
                again = at_path(at["path"], lambda p, t, _: _tip_faults(p, t, lum)[0])
                _report_repeated(
                    run, line, ans, at, faults=faults, met=met, again=again
                )
            except pointer.PointerError as exc:
                expected(exc, "said as not judged")
                unreached(page, line, ans, el, exc=exc)
        toast = functools.partial(_toast_colours, sel=run.parts.get("toast"), lum=lum)
        for i, button, at, shown in trial(run, page):
            faults, met = toast(page, button, shown)
            again = pressed_again(run, i, toast)
            _report_repeated(run, line, ans, at, faults=faults, met=met, again=again)


DEFAULT_JS = r"""(dialog) => {
  const buttons = [...dialog.querySelectorAll('button, input[type=submit], input[type=button], [role=button]')].filter(__st.drawn);
  if (buttons.length < 2) return null;
  const active = document.activeElement;
  if (active && dialog.contains(active) && buttons.includes(active)) return active;
  const f = dialog.querySelector('form');
  return f ? f.querySelector('button:not([type=button]):not([type=reset]), input[type=submit]') : null;
}"""


def check_default(run, line, ans):
    words = line.value["words"]
    with run.page() as page:
        for ov in overlay.find(page):
            if ov.kind != "dialog":
                continue
            if (
                ov.trigger is not None
                and not overlay.open(page, ov, by="click")["open"]
            ):
                continue
            got = page.evaluate_handle(DEFAULT_JS, ov.target).as_element()
            if got is not None:
                name = page.evaluate("(el) => __st.nameOf(el)", got).lower().strip(" ×")
                if name in words:
                    ans.miss(
                        line,
                        info(page, got),
                        f"the button the dialog opens on, or Return presses, is {name}",
                    )
                ans.met(line)
            _shut(page, ov)


SHAPE_JS = r"""([el, props, markProps]) => {
  const colours = /\b(rgba?|hsla?|hwb|(ok)?lab|(ok)?lch|color)\([^()]*\)/g;
  const shape = (cs, names) => names.map((p) => cs.getPropertyValue(p).replace(colours, ""));
  const painted = (cs) => ["background-color", "fill", "stroke"].map((p) =>
    !/^(none|transparent)?$|[,/]\s*0\)$/.test(cs.getPropertyValue(p)));
  const pseudo = (e, which) => {
    const cs = getComputedStyle(e, which);
    const none = ["none", "normal"].includes(cs.content) || cs.display === "none" ||
      cs.visibility === "hidden" || cs.opacity === "0";
    return none ? null : [shape(cs, markProps), painted(cs)];
  };
  const held = [...el.querySelectorAll("*")].filter(__st.drawn);
  const from = el.getBoundingClientRect();
  const part = (e) => {
    const cs = getComputedStyle(e), r = e.getBoundingClientRect();
    return [shape(cs, markProps), painted(cs), [r.x - from.x, r.y - from.y].map(Math.round)];
  };
  return {
    pressed: el.getAttribute("aria-pressed"),
    shape: shape(getComputedStyle(el), props),
    text: __st.text(el),
    shown: __st.shown(el),
    held: held.map(part),
    pseudo: [el, ...held].map((e) => [pseudo(e, "::before"), pseudo(e, "::after")]),
  };
}"""


def check_toggle(run, line, ans):
    with run.page() as page:
        for el in elements(
            page,
            "() => [...document.querySelectorAll('[aria-pressed]')].filter(__st.drawn)",
        ):
            at = info(page, el)
            try:
                pointer.leave(page, el)
                pointer.blur(page)
                el.evaluate(HOLD_JS, 0)
                off = page.evaluate(SHAPE_JS, [el, SHAPE_PROPS, MARK_PROPS])
                pointer.click(page, el)
                pointer.leave(page, el)
                pointer.blur(page)
            except pointer.PointerError as exc:
                expected(exc, "said as not judged")
                unreached(page, line, ans, el, exc=exc)
                continue
            el.evaluate(HOLD_JS, 0)
            on = page.evaluate(SHAPE_JS, [el, SHAPE_PROPS, MARK_PROPS])
            if on["pressed"] == off["pressed"]:
                ans.miss(
                    line, at, f"pressing it leaves aria-pressed at {off['pressed']}"
                )
            elif {**on, "pressed": None} == {**off, "pressed": None}:
                ans.miss(line, at, "its on and off states differ only in colour")
            pointer.click(page, el)
            ans.met(line)


PRESSABLE = (
    "() => [...document.querySelectorAll('button, a[href], [role=button], [role=link], [role=tab],"
    " [role=menuitem], [role=option], summary, input[type=submit], input[type=button]')]"
    ".filter((e) => __st.drawn(e) && !e.disabled)"
)


def _press(run, page, el, words, *, own=frozenset()):
    url0 = page.url
    pointer.hover(page, el)
    el.focus()
    quick(page)
    changing = [key.split("\t")[1] for key in own if "\t" in key]
    was, undo0 = page.evaluate(SEEN_JS, changing), _named(page, words)
    page.evaluate("(el) => __st.watch(el)", el)
    tabs = run.tabs()
    pointer.press(page, el)
    acted = (
        {"left": "loaded another page"}
        if gone(page, url0)
        else dict(page.evaluate("() => __st.keyed()"))
    )
    if run.opened_since(tabs):
        acted["window"] = "opened a window"
    undo = (
        _control(page, words) if acted and not gone(page, url0) and not undo0 else None
    )
    if not gone(page, url0):
        pointer.leave(page, el)
    pointer.release(page)
    quick(page)
    changed = acted and (
        gone(page, url0)
        or run.opened_since(tabs)
        or page.evaluate(SEEN_JS, changing) != was
    )
    return (acted if changed else {}), undo, was


def check_release(run, line, ans):
    words = line.value["words"]
    with run.page() as page:
        for i in range(count(page, PRESSABLE)):
            el = nth(page, PRESSABLE, i)
            if el is None:
                break
            at = info(page, el)
            acted = {}

            def pressed(fresh, target, own):
                did = _press(run, fresh, target, words, own=own)[0]
                return {key: what for key, what in did.items() if key not in own}

            try:
                acted, undo, was = _press(run, page, el, words)
                if acted:
                    undone = undo is not None and _undoes(page, undo, was)
                    shown = None if undo is None or undone else describe(page, undo)
                    kept = run.comes_again(
                        acted, at_path(at["path"], pressed), _same_key
                    )
                    said = f"acts on the press, before release: {'; '.join(list(dict.fromkeys(kept.values()))[:3])}"
                    if not kept:
                        if run.unsure:
                            ans.unjudged(line, at, OWN)
                    elif undo is None:
                        ans.miss(line, at, said)
                    elif not undone:
                        undoes = f"{said}, and pressing the {shown} it shows does not undo it"
                        if run.own():
                            ans.unjudged(
                                line,
                                at,
                                f"{said}; whether the {shown} it shows undoes it cannot be read while the page changes by itself",
                            )
                        else:
                            ans.miss(line, at, undoes)
            except pointer.PointerError as exc:
                # #312
                expected(exc, "said as not judged")
                unreached(page, line, ans, el, exc=exc)
            if acted:
                page.goto(run.url)
                pointer.settle(page)
            ans.met(line)


SEEN_JS = r"""(own) => [(own || []).reduce((said, key) => {
    const el = __st.find(key);
    return el && el !== document.body ? said.replace(el.innerText ?? "", "") : said;
  }, document.body.innerText),
  ...[...document.querySelectorAll('[aria-pressed], [aria-expanded], [aria-checked], [aria-selected], input')]
    .map((el) => [el.getAttribute('aria-pressed'), el.getAttribute('aria-expanded'),
      el.getAttribute('aria-checked'), el.getAttribute('aria-selected'), el.checked, el.value].join())]"""


def _undoes(page, undo, was):
    url0 = page.url
    pointer.click(page, undo)
    quick(page)
    return not gone(page, url0) and page.evaluate(SEEN_JS) == was


def _control(page, words):
    return page.evaluate_handle(
        """(words) => __st.controls(['button', 'link', 'box'])
          .find((c) => words.some((w) => __st.nameOf(c).toLowerCase().includes(w))) || null""",
        words,
    ).as_element()


def _named(page, words):
    el = _control(page, words)
    return describe(page, el) if el else None


def _press_key(run, page, key):
    url0 = page.url
    pointer.blur(page)
    page.evaluate("() => __st.watch()")
    tabs = run.tabs()
    page.keyboard.press(key)
    quick(page)
    if gone(page, url0):
        return {"left": "loads another page"}, None
    acted = dict(page.evaluate("() => __st.keyed()"))
    moved = page.evaluate(
        "() => document.activeElement !== document.body && __st.info(document.activeElement)"
    )
    if run.opened_since(tabs):
        acted["window"] = "opened a window"
    if moved:
        acted[f"focus\t{moved['path']}"] = f"moved focus to {moved['where']}"
    return acted, moved or None


def check_single_key(run, line, ans):
    words = line.value["words"]
    with run.page() as page:
        for key in KEYS:

            def again(fresh, own, key=key):
                did = _press_key(run, fresh, key)[0]
                return {k: what for k, what in did.items() if k not in own}

            acted, at = _press_key(run, page, key)
            if not acted:
                continue
            kept = run.comes_again(acted, again, _same_key)
            if run.unsure:
                ans.unjudged(line, at, f"the key {key!r}: {OWN}")
            if "left" in kept:
                ans.miss(line, None, f"the key {key!r} loads another page")
                page.goto(run.url)
                pointer.settle(page)
                continue
            if kept:
                setting = _named(page, words)
                said = list(dict.fromkeys(kept.values()))
                (ans.review if setting else ans.miss)(
                    line,
                    at,
                    f"the key {key!r}, pressed with focus on the page, {'; '.join(said[:3])}"
                    + (f"; {setting} may turn it off" if setting else ""),
                )
                reload(run, page)
        ans.met(line)


def check_on_focus(run, line, ans):
    with run.page() as page:
        find = "() => __st.tabbables()"
        for i in range(count(page, find)):
            el, url0 = nth(page, find, i), page.url
            if el is None:
                break
            at = info(page, el)
            dialogs = page.evaluate("() => __st.dialogs()")
            page.evaluate("(el) => __st.watch(el)", el)
            tabs = run.tabs()
            el.focus()
            quick(page)
            if gone(page, url0):
                ans.miss(line, at, "taking focus loads another page")
                page.goto(run.url)
                pointer.settle(page)
                continue
            changed = page.evaluate("() => __st.acts(['submit', 'window'])")
            if run.opened_since(tabs) and not changed:
                changed.append("opened a window")
            if page.evaluate("() => __st.dialogs()") > dialogs:
                changed.append("opened a dialog")
            if not page.evaluate("(el) => document.activeElement === el", el):
                moved = page.evaluate("() => __st.describe(document.activeElement)")
                changed.append(f"moved focus to {moved}")
            if changed:
                ans.miss(line, at, f"taking focus {'; '.join(changed)}")
                reload(run, page)
            ans.met(line)


PLAYERS_JS = r"""(sel) => {
  const out = [];
  for (const m of document.querySelectorAll("video[controls], audio[controls]")) if (__st.drawn(m)) out.push([m, m]);
  for (const box of sel ? document.querySelectorAll(sel) : []) {
    const m = box.matches("video, audio") ? box : box.querySelector("video, audio");
    if (!m || m.controls) continue;
    const buttons = [...box.querySelectorAll('button, [role=button]')].filter(__st.drawn);
    const play = buttons.find((b) => /play|pause/i.test(__st.nameOf(b))) || buttons[0];
    if (play) out.push([m, play]);
  }
  return out;
}"""


# #1067
TURNS_JS = """(m) => {
  m.__stTurned = false;
  for (const type of ["play", "pause"]) m.addEventListener(type, () => { m.__stTurned = true; }, { once: true });
}"""


def _players(page, sel):
    return [
        [h.as_element() for h in _items(p)]
        for p in _items(page.evaluate_handle(PLAYERS_JS, sel))
    ]


def _space(page, players):
    for media in players:
        media.evaluate(TURNS_JS)
    page.keyboard.press(" ")
    pointer.settle(page)
    return [m for m in players if m.evaluate("(m) => m.__stTurned")]


def check_space(run, line, ans):
    sel = run.parts.get(line.value["part"])
    with run.page() as page:
        pairs = _players(page, sel)
        for media, control in pairs:
            at = info(page, control)
            control.focus()
            if not _space(page, [media]):
                ans.miss(
                    line,
                    at,
                    "Space with the player focused neither plays nor pauses it",
                )
            page.evaluate("(m) => m.pause()", media)
            ans.met(line)
        if pairs:

            def elsewhere(at_page, players):
                pointer.blur(at_page)
                return {
                    info(at_page, m)["path"]: info(at_page, m)
                    for m in _space(at_page, players)
                }

            def again(fresh, _own):
                return elsewhere(fresh, [m for m, _ in _players(fresh, sel)])

            for at in run.comes_again(
                elsewhere(page, [m for m, _ in pairs]), again
            ).values():
                ans.miss(line, at, "Space with focus elsewhere plays or pauses it")
    if sel is None and line.value["part"] not in run.absent and not pairs:
        ans.unjudged(
            line,
            None,
            f"no native player, and no selector for the part {line.value['part']}",
        )


def _value(page, el):
    return page.evaluate("(el) => __st.sliderValue(el)", el)


def _click_track(page, el, fraction):
    track = page.evaluate_handle("(el) => __st.track(el)", el).as_element()
    pointer.click(page, track, at=(fraction, 0.5))


def check_slider_keys(run, line, ans):
    find = "() => __st.sliders()"
    with run.page() as page:
        url0 = page.url
        for i in range(count(page, find)):
            if gone(page, url0):
                reload(run, page)
            el = nth(page, find, i)
            if el is None:
                break
            at = info(page, el)
            low, high = page.evaluate("(el) => __st.sliderEnds(el)", el)
            wrong = []

            def key(name, el=el):
                page.keyboard.press(name)
                quick(page)
                return _value(page, el)

            el.focus()
            if key("Home") != low:
                wrong.append("Home")
            if key("End") != high:
                wrong.append("End")
            key("Home")
            last = low
            for name, rises in (
                ("ArrowRight", True),
                ("ArrowUp", True),
                ("ArrowLeft", False),
                ("ArrowDown", False),
            ):
                now = key(name)
                if (now > last) != rises or now == last:
                    wrong.append(name)
                last = now
            key("End")
            try:
                _click_track(page, el, TRACK_CLICK)
                if gone(page, url0):
                    wrong.append("a click on its track (leaves the page)")
                elif _value(page, el) >= high:
                    wrong.append("a click on its track")
            except pointer.PointerError as exc:
                expected(exc, "said as a miss")
                wrong.append("a click on its track (covered)")
            if wrong:
                ans.miss(
                    line,
                    at,
                    f"{', '.join(wrong)} does not move it as the slider keys do",
                )
            ans.met(line)


def check_direction(run, line, ans):
    for rtl in (False, True):
        with run.page(direction="rtl" if rtl else None) as page:
            for el in elements(page, "() => __st.sliders()"):
                at = info(page, el)
                start, end = TRACK_ENDS[::-1] if rtl else TRACK_ENDS
                try:
                    _click_track(page, el, start)
                    at_start = _value(page, el)
                    _click_track(page, el, end)
                    at_end = _value(page, el)
                except pointer.PointerError as exc:
                    expected(exc, "said as not judged")
                    unreached(page, line, ans, el, exc=exc)
                    continue
                side = "right to left" if rtl else "left to right"
                if not at_start < at_end:
                    ans.miss(
                        line,
                        at,
                        f"in a {side} page its lowest value is not at the reading start",
                    )
                if rtl:
                    el.focus()
                    page.keyboard.press("Home")
                    low = _value(page, el)
                    page.keyboard.press("ArrowLeft")
                    quick(page)
                    if not _value(page, el) > low:
                        ans.miss(
                            line,
                            at,
                            "in a right to left page ArrowLeft does not raise it",
                        )
                ans.met(line)


def check_drag(run, line, ans):
    find = "() => __st.sliders().filter((e) => e.localName !== 'input')"
    with run.page() as page:
        for i in range(count(page, find)):
            reload(run, page)
            el = nth(page, find, i)
            if el is None:
                break
            at = info(page, el)
            track = page.evaluate_handle("(el) => __st.track(el)", el).as_element()
            t, b = track.bounding_box(), el.bounding_box()
            if not t or not b:
                continue
            dx = t["x"] + t["width"] + DRAG_PAST[0] - (b["x"] + b["width"] / 2)
            dy = t["height"] + DRAG_PAST[1]
            _, high = page.evaluate("(el) => __st.sliderEnds(el)", el)
            page.evaluate(
                "() => { getSelection().removeAllRanges(); __st.oversStart(); }"
            )
            try:
                pointer.drag(page, el, (dx, dy), hold=True)
            except pointer.PointerError as exc:
                expected(exc, "said as not judged")
                unreached(page, line, ans, el, exc=exc)
                continue
            value = _value(page, el)
            others = page.evaluate(
                "(track) => [...new Set(__st.oversStop().filter((e) => !track.contains(e) && !e.contains(track)))].map(__st.describe)",
                track,
            )
            selected = page.evaluate("() => getSelection().toString().trim()")
            page.mouse.up()
            if value != high:
                ans.miss(
                    line,
                    at,
                    "it stops following the pointer once the pointer leaves it",
                )
            if others:
                ans.miss(
                    line,
                    at,
                    f"while dragged, the pointer passes over {', '.join(others[:3])}",
                )
            if selected:
                ans.miss(line, at, "dragging it selects text")
            ans.met(line)


BENEATH_JS = r"""(el) => {
  const room = (s) => s.scrollHeight - s.clientHeight > 1;
  for (let at = el.parentElement; at && at !== document.documentElement; at = at.parentElement) {
    if (/auto|scroll/.test(getComputedStyle(at).overflowY) && room(at)) return at;
  }
  const page = document.scrollingElement;
  return page && room(page) ? page : null;
}"""


def check_slider_wheel(run, line, ans):
    find = "() => __st.sliders()"
    with run.page() as page:
        for i in range(count(page, find)):
            changed, unscrolled = [], []
            for focused in (False, True):
                reload(run, page)
                el = nth(page, find, i)
                if el is None:
                    break
                el.scroll_into_view_if_needed()
                if focused:
                    el.focus()
                at = info(page, el)
                beneath = page.evaluate_handle(BENEATH_JS, el).as_element()
                if beneath is None:
                    break
                top, span = page.evaluate(
                    "(s) => [s.scrollTop, s.scrollHeight - s.clientHeight]", beneath
                )
                dy = SLIDER_WHEEL if top < span - 1 else -SLIDER_WHEEL
                was = _value(page, el)
                try:
                    pointer.wheel(page, el, dy=dy)
                    quick(page)
                    turned = _value(page, el)
                    scrolled = page.evaluate("(s) => s.scrollTop", beneath) != top
                    pointer.wheel(page, el, dy=-dy)
                    quick(page)
                except pointer.PointerError as exc:
                    expected(exc, "said as not judged")
                    unreached(page, line, ans, el, exc=exc)
                    break
                state = "focused" if focused else "unfocused"
                if turned != was or _value(page, el) != turned:
                    changed.append(state)
                if not scrolled:
                    unscrolled.append(state)
            else:
                if changed:
                    ans.miss(
                        line,
                        at,
                        f"a wheel turn over it changes its value ({' and '.join(changed)})",
                    )
                if unscrolled:
                    ans.miss(
                        line,
                        at,
                        f"a wheel turn over it does not scroll what lies beneath ({' and '.join(unscrolled)})",
                    )
                ans.met(line)


SCROLLERS_JS = r"""() => [...document.querySelectorAll("body *")].filter((el) => {
  const cs = getComputedStyle(el);
  return /auto|scroll/.test(cs.overflowX) && el.scrollWidth > el.clientWidth + 1 && __st.drawn(el);
})"""

CAROUSEL_JS = r"""(el) => {
  const named = el.closest('[aria-roledescription="carousel"]');
  if (named) return named;
  return /x|both|inline/.test(getComputedStyle(el).scrollSnapType) ? el.parentElement : null;
}"""


def check_wheel(run, line, ans):
    with run.page() as page:
        for el in elements(page, SCROLLERS_JS):
            at = info(page, el)
            half = max(WHEEL_MIN, page.evaluate("(el) => el.clientWidth / 2", el))

            def moved(shift, el=el, half=half):
                page.evaluate("(el) => { el.scrollLeft = 0; }", el)
                if shift:
                    page.keyboard.down("Shift")
                try:
                    pointer.wheel(page, el, dy=half) if shift else pointer.wheel(
                        page, el, dx=half
                    )
                finally:
                    if shift:
                        page.keyboard.up("Shift")
                return page.evaluate("(el) => el.scrollLeft", el) > 0

            try:
                if not moved(False):
                    ans.miss(
                        line, at, "a sideways wheel or trackpad swipe does not move it"
                    )
                if not moved(True):
                    ans.miss(line, at, "Shift with the wheel does not move it")
            except pointer.PointerError as exc:
                expected(exc, "said as not judged")
                unreached(page, line, ans, el, exc=exc)
                continue
            box = page.evaluate_handle(CAROUSEL_JS, el).as_element()
            if box is not None:
                ways = set()
                for b in elements(
                    page,
                    "(box) => [...box.querySelectorAll('button, [role=button]')].filter(__st.drawn)",
                    box,
                ):
                    for start, way in (("0", "next"), ("el.scrollWidth", "previous")):
                        page.evaluate(
                            f"(el) => {{ el.scrollTo({{ left: {start}, behavior: 'instant' }}); }}",
                            el,
                        )
                        left = page.evaluate("(el) => el.scrollLeft", el)
                        try:
                            pointer.click(page, b)
                        except pointer.PointerError as exc:
                            expected(exc, "not a way to move it")
                            continue
                        now = page.evaluate("(el) => el.scrollLeft", el)
                        if (now > left and way == "next") or (
                            now < left and way == "previous"
                        ):
                            ways.add(way)
                if ways != {"next", "previous"}:
                    ans.miss(
                        line,
                        at,
                        "a carousel with no previous and next controls inside it that move it",
                    )
            ans.met(line)


LINES_JS = (
    probe.FLOW_OF_JS
    + r"""
const linkLines = (link, item) => {
  const inline = (el) => flowOf(el, getComputedStyle(el)) === "inline";
  let block = link.parentElement;
  while (block !== item && inline(block)) block = block.parentElement;
  const lines = [];
  let line;
  const offLine = (el, cs) => cs.display === "none" || flowOf(el, cs) === "apart";
  const shownWords = (n) => {
    if (n.nodeType === 3) return n.data;
    if (n.nodeType !== 1 || n.localName === "svg" || offLine(n, getComputedStyle(n))) return "";
    return [...n.childNodes].map(shownWords).join("");
  };
  const newLine = () => lines.push((line = { holdsLink: false, linked: "", before: "", after: "" }));
  const read = (n) => {
    if (n.nodeType === 3) {
      const keepsBreaks = /pre|break-spaces/.test(getComputedStyle(n.parentElement).whiteSpace);
      for (const [i, words] of (keepsBreaks ? n.data.split("\n") : [n.data]).entries()) {
        if (i) newLine();
        if (link.contains(n)) {
          line.holdsLink ||= /\S/.test(words);
          line.linked += words;
        } else if (n.parentElement.contains(link)) line[line.holdsLink ? "after" : "before"] += words;
      }
    }
    if (n.nodeType !== 1) return;
    const cs = getComputedStyle(n);
    if (offLine(n, cs)) return;
    const endsLines = flowOf(n, cs) === "block";
    if (endsLines) newLine();
    const aroundLink = n !== link && n.contains(link);
    const readsAsOne = n.localName === "svg" || (cs.display.startsWith("inline-") && !aroundLink);
    if (n.firstChild && !readsAsOne) n.childNodes.forEach(read);
    else if (link.contains(n)) {
      line.holdsLink = true;
      line.linked += shownWords(n);
    }
    if (endsLines) newLine();
  };
  newLine();
  block.childNodes.forEach(read);
  return lines.filter((l) => l.holdsLink);
};
"""
)

WHOLE_JS = (
    r"""(inset) => {"""
    + LINES_JS
    + r"""
  const ACT = 'a[href], button, [role=button], [role=link], summary, input, select, textarea';
  const ROWS = 'li, tr, [role=row], [role=listitem], [role=option], article';
  const inSentence = (link, row) => linkLines(link, row).some((l) => /\p{L}/u.test(l.before + l.after));
  const inInnerList = (link, row) => {
    for (let item = link.closest(ROWS); item !== row; item = item.parentElement.closest(ROWS)) {
      if ([...item.parentElement.children].some((o) => o !== item && o.matches(ROWS) && __st.drawn(o))) return true;
    }
    return false;
  };
  const out = [];
  for (const c of document.querySelectorAll(ROWS)) {
    if (!__st.drawn(c) || c.matches(ACT)) continue;
    const acts = [...c.querySelectorAll(ACT)].filter(__st.drawn);
    if (acts.length !== 1 || !__st.edged(c)) continue;
    const t = acts[0];
    if (t.matches('a[href], [role=link]') && (inSentence(t, c) || inInnerList(t, c))) continue;
    c.scrollIntoView({ block: "center", behavior: "instant" });
    const r = c.getBoundingClientRect();
    const xs = [r.left + inset, (r.left + r.right) / 2, r.right - inset];
    const ys = [r.top + inset, (r.top + r.bottom) / 2, r.bottom - inset];
    const off = [];
    for (const x of xs) for (const y of ys) {
      const hit = document.elementFromPoint(x, y);
      if (!hit || !(hit === t || t.contains(hit))) off.push(`${Math.round(x - r.left)},${Math.round(y - r.top)}`);
    }
    out.push({ at: __st.info(c), target: __st.describe(t), off });
  }
  return out;
}"""
)


def check_whole(run, line, ans):
    with run.page() as page:
        for got in page.evaluate(WHOLE_JS, line.value["px"]):
            if got["off"]:
                ans.miss(
                    line,
                    got["at"],
                    f"only part of it reaches {got['target']}: not at {'; '.join(got['off'][:4])}",
                )
            ans.met(line)


RECT_JS = r"""(el) => {
  const c = el.querySelector("img, svg, canvas, video") || el;
  const r = c.getBoundingClientRect();
  return [r.left, r.top, r.width, r.height];
}"""


def check_pinch(run, line, ans):
    sel = run.part(line, ans)
    if sel is None:
        return
    with run.page(pointer="coarse") as page:
        cdp = page.context.new_cdp_session(page)
        for i in range(len(page.query_selector_all(sel))):
            reload(run, page)
            el = page.query_selector_all(sel)[i]
            if not drawn(page, el):
                continue
            at = info(page, el)
            el.scroll_into_view_if_needed()
            box = el.bounding_box()
            mx = box["x"] + PINCH_AT * box["width"]
            my = box["y"] + PINCH_AT * box["height"]
            x0, y0, w0, h0 = page.evaluate(RECT_JS, el)
            spread = min(box["width"], box["height"]) * PINCH_SPREAD

            def touch(kind, d, mx=mx, my=my):
                points = (
                    []
                    if d is None
                    else [
                        {"x": mx - d, "y": my, "id": 1},
                        {"x": mx + d, "y": my, "id": 2},
                    ]
                )
                cdp.send(
                    "Input.dispatchTouchEvent", {"type": kind, "touchPoints": points}
                )

            touch("touchStart", PINCH_START)
            for step in range(1, PINCH_STEPS + 1):
                touch("touchMove", PINCH_START + spread * step / PINCH_STEPS)
            quick(page)
            x1, y1, w1, h1 = page.evaluate(RECT_JS, el)
            touch("touchEnd", None)
            if w1 / w0 < line.value["zoom"]:
                ans.unjudged(line, at, "a two-finger spread did not zoom it")
                continue
            px = x1 + (mx - x0) / w0 * w1
            py = y1 + (my - y0) / h0 * h1
            drift = math.hypot(px - mx, py - my)
            if drift > line.value["px"]:
                ans.miss(
                    line,
                    at,
                    f"the point between the fingers drifts {drift:.0f} px as they spread",
                )
            ans.met(line)


FRAGMENTS_JS = r"""() => [...document.querySelectorAll('a[href^="#"]')].filter((a) => {
  if (!__st.drawn(a) || a.getAttribute("href").length < 2) return false;
  const t = document.getElementById(decodeURIComponent(a.hash.slice(1)));
  return t && !t.matches("main, body, html");
})"""


def check_target(run, line, ans):
    ratio = line.value["ratio"]
    with run.page() as page:
        for i in range(count(page, FRAGMENTS_JS)):
            page.goto(run.url)
            pointer.settle(page)
            link = nth(page, FRAGMENTS_JS, i)
            if link is None:
                break
            target = page.evaluate_handle(
                "(a) => document.getElementById(decodeURIComponent(a.hash.slice(1)))",
                link,
            ).as_element()
            at = info(page, target)
            before = style(page, target, TARGET_PROPS)
            try:
                pointer.click(page, link)
            except pointer.PointerError as exc:
                expected(exc, "said as not judged")
                unreached(page, line, ans, link, exc=exc)
                continue
            after = style(page, target, TARGET_PROPS)
            sides = [
                p
                for p in TARGET_PROPS
                if p.startswith("border") and after[p] != before[p]
            ]
            if sides or after["box-shadow"] != before["box-shadow"]:
                ans.met(line)
                continue
            if (
                after["background-color"] == before["background-color"]
                and after["background-image"] == before["background-image"]
            ):
                ans.miss(
                    line, at, "the part a fragment link lands on takes no highlight"
                )
            else:
                fill = rgb(page.evaluate("(el) => __st.background(el)", target))
                ground = rgb(
                    page.evaluate("(el) => __st.background(el.parentElement)", target)
                )
                got = colour_space.contrast(fill, ground)
                if got > ratio:
                    ans.miss(
                        line,
                        at,
                        f"its :target fill is {got:.2f}:1 on its ground, louder than {ratio}:1",
                    )
            ans.met(line)


VISITED_JS = (
    r"""() => {"""
    + LINES_JS
    + r"""
  const page = location.href.split("#")[0];
  const visits = (a) => ["http:", "https:", "file:"].includes(a.protocol) && ["", "_self"].includes(a.target) && !a.hasAttribute("download");
  const ok = (a) => __st.drawn(a) && visits(a) && !a.getAttribute("href").startsWith("#") && a.href.split("#")[0] !== page;
  const chrome = 'nav, [role=navigation], header, footer';
  const letters = (text) => (text.match(/\p{L}/gu) ?? []).length;
  const isItsItemsPoint = (a) => {
    const [line] = linkLines(a, a.closest("li"));
    if (!line || !/[\p{L}\p{N}]/u.test(line.before)) return true;
    const linkedCount = letters(line.linked);
    // guess, #918
    return linkedCount > 0 && linkedCount >= letters(line.before + line.after);
  };
  const content = [...document.querySelectorAll("main li a[href]")]
    .filter((a) => ok(a) && !a.closest(chrome) && !a.querySelector("h1, h2, h3, h4, h5, h6, img, p") && !__st.edged(a.closest("li")) && isItsItemsPoint(a));
  const nav = [...document.querySelectorAll(`:is(${chrome}) a[href]`)].filter(ok);
  return [...content.map((a) => ["content", __st.pathOf(a), a.href]), ...nav.map((a) => ["nav", __st.pathOf(a), a.href])];
}"""
)


def _ink(png):
    from PIL import Image

    img = Image.open(io.BytesIO(png)).convert("RGB")
    counts = img.getcolors(img.width * img.height)
    ground = max(counts)[1]
    ink = max((c for _, c in counts), key=lambda c: colour_space.contrast(c, ground))
    return ground, ink


def _saturation(c):
    return colorsys.rgb_to_hsv(*(v / 255 for v in c))[1]


def check_visited(run, line, ans):
    from playwright.sync_api import Error as PlaywrightError

    ratio = line.value["ratio"]
    folder = tempfile.mkdtemp(prefix="check-state-")
    try:
        try:
            context = run.browser.browser_type.launch_persistent_context(
                folder, channel="chromium", viewport=VIEWPORT
            )
        except PlaywrightError as exc:
            fail_open(exc, "visited colours are said as not judged")
            ans.unjudged(
                line,
                None,
                f":visited needs Playwright's full Chromium, which did not start: {runner.first_line(exc)}",
            )
            return
        try:
            guard(context, run.url)
            runner.set_date(context, run.browser)
            context.add_init_script(pointer.WATCH_JS)
            context.add_init_script(TAP_JS)
            page = context.new_page()
            page.set_default_timeout(overlay.ACTION_TIMEOUT_MS)
            page.set_default_navigation_timeout(run.timeout)
            page.goto(run.url)
            pointer.settle(page)
            links, seen = [], set()
            for kind, path, href in page.evaluate(VISITED_JS):
                if href not in seen:
                    seen.add(href)
                    links.append((kind, path))
            rest(page)
            before = {path: page.query_selector(path).screenshot() for _, path in links}
            for _, path in links:
                with page.expect_navigation():
                    page.query_selector(path).click(no_wait_after=True)
                page.go_back()
                pointer.settle(page)
            rest(page)
            for kind, path in links:
                el = page.query_selector(path)
                at, after = info(page, el), el.screenshot()
                if kind == "nav":
                    if after != before[path]:
                        ans.miss(line, at, "a navigation link shows a visited colour")
                elif after == before[path]:
                    ans.miss(line, at, "once visited it looks as it did")
                else:
                    ground, was = _ink(before[path])
                    _, now = _ink(after)
                    if not _saturation(now) < _saturation(was):
                        ans.miss(
                            line,
                            at,
                            "its visited colour is no less saturated than its link colour",
                        )
                    if colour_space.contrast(now, ground) < ratio:
                        ans.miss(
                            line,
                            at,
                            f"its visited colour is {colour_space.contrast(now, ground):.2f}:1 on its ground, under {ratio}:1",
                        )
                ans.met(line)
        finally:
            context.close()
    finally:
        shutil.rmtree(folder, ignore_errors=True)


TEXT_LINKS_JS = r"""() => {
  const looks = new Set();
  const look = (a) => {
    const cs = getComputedStyle(a), around = a.parentElement;
    return [a.className, around.localName, around.className, cs.color, cs.textDecoration, cs.borderBottom, __st.background(a), getComputedStyle(around).color].join("|");
  };
  return [...document.querySelectorAll("a[href]:not(nav *, [role=navigation] *, [role=tab])")]
    .filter((a) => __st.drawn(a) && __st.text(a) && /^rgba\(.*, 0\)$/.test(getComputedStyle(a).backgroundColor) && !looks.has(look(a)) && looks.add(look(a)));
}"""
UNDERLINED = "data-vault-underlined"
UNDERLINES = probe.parse(
    "\n".join(
        f"underline | all css:[{UNDERLINED}] | {read} | present"
        for read in ("underline:drawn", "underline:contrast", "around-contrast")
    )
)


def _underline(page):
    return [result.subjects[0] for result in probe.read(page, UNDERLINES)]


def check_underline(run, line, ans):
    with run.page() as page:
        for el in elements(page, TEXT_LINKS_JS):
            at = info(page, el)
            page.evaluate("([el, name]) => el.setAttribute(name, '')", [el, UNDERLINED])
            try:
                pointer.leave(page, el)
                drawn, stands, apart = _underline(page)
                if drawn.why:
                    ans.unjudged(line, at, drawn.why)
                    continue
                if not drawn.value:
                    continue
                if stands.value < line.value["ratio"] and (
                    apart.value < line.value["apart"]
                ):
                    ans.miss(
                        line,
                        at,
                        f"its underline is {stands.value:.2f}:1 on its ground, under {line.value['ratio']:g}:1, and its colour is {apart.value:.2f}:1 from the words around it",
                    )
                pointer.hover(page, el)
                kept, hovered, _ = _underline(page)
                if kept.why:
                    ans.unjudged(line, at, f"on hover, {kept.why}")
                elif not kept.value:
                    ans.miss(line, at, "hover takes its underline away")
                elif hovered.value < stands.value:
                    ans.miss(
                        line,
                        at,
                        f"hover fades its underline from {stands.value:.2f}:1 to {hovered.value:.2f}:1",
                    )
                ans.met(line)
            except pointer.PointerError as exc:
                expected(exc, "said as not judged")
                unreached(page, line, ans, el, exc=exc)
            finally:
                page.evaluate(
                    "([el, name]) => el.removeAttribute(name)", [el, UNDERLINED]
                )


FORMS_JS = (
    "() => [...document.querySelectorAll('form')].filter(__st.drawn).map(__st.pathOf)"
)


def _checked_fields(page, sel):
    return [
        f
        for f in form.fields(page, sel)
        if (
            f.required
            or f.pattern
            or f.min_length
            or f.type in ("email", "url", "tel", "number")
        )
        and f.tag != "select"
        and f.type not in ("radio", "checkbox")
    ]


def _checked_field(page, sel):
    return next(iter(_checked_fields(page, sel)), None)


def _planted(page, sel, key, bad):
    for f in form.fill(page, sel, bad=[key] if bad else ()):
        if f.key == key:
            return f.value if isinstance(f.value, str) else None
    return None


def _error(page, key, base):
    for f in form.read(page)["fields"]:
        if f["key"] == key:
            return f["invalid"] or f["described"] != base
    return False


def _described(page, key):
    for f in form.read(page)["fields"]:
        if f["key"] == key:
            return f["described"]
    return []


def check_timing(run, line, ans):
    with run.page() as page:
        for sel in page.evaluate(FORMS_JS):
            reload(run, page)
            for field in _checked_fields(page, sel):
                bad = _planted(page, sel, field.key, True)
                reload(run, page)
                good = _planted(page, sel, field.key, False)
                reload(run, page)
                if bad and good:
                    break
            else:
                continue
            at = info(page, page.query_selector(field.key))
            several = len(form.fields(page, sel)) > 1
            base = _described(page, field.key)
            page.focus(field.key)
            for ch in bad:
                page.keyboard.type(ch)
                quick(page)
                if _error(page, field.key, base):
                    ans.miss(
                        line, at, "shows an error while a first entry is still typed"
                    )
                    break
            page.keyboard.press("Tab")
            pointer.settle(page)
            shown = _error(page, field.key, base)
            if several and not shown:
                ans.miss(
                    line,
                    at,
                    "shows no error on leaving the field, in a form of several fields",
                )
            if not several:
                if shown:
                    ans.miss(
                        line,
                        at,
                        "a one-question page checks it on leaving the field, before submit",
                    )
                url0 = page.url
                if _submit(page, sel) is None or gone(page, url0):
                    ans.met(line)
                    continue
                if not _error(page, field.key, base):
                    ans.miss(line, at, "shows no error on submit")
            if _error(page, field.key, base):
                page.focus(field.key)
                page.keyboard.press("Control+A")
                page.keyboard.press("Backspace")
                for ch in good:
                    page.keyboard.type(ch)
                quick(page)
                if _error(page, field.key, base):
                    ans.miss(
                        line, at, "keeps its error after the keystroke that fixes it"
                    )
            ans.met(line)


AUTH_JS = r"""() => {
  const TOKENS = ["username", "current-password", "new-password", "one-time-code"];
  const text = 'input:not([type]), input[type=text], input[type=email], input[type=password], input[type=tel],'
    + ' input[type=number], input[type=url], input[type=search], textarea';
  const auth = (el) => el.type === "password" || TOKENS.some((t) => (el.autocomplete || "").split(/\s+/).includes(t))
    || !!el.form?.querySelector('input[type=password], [autocomplete~="one-time-code"]');
  const fields = [...document.querySelectorAll(text)].filter((el) => __st.drawn(el) && !el.disabled && !el.readOnly);
  const boxes = fields.filter((el) => el.maxLength === 1);
  const groups = [];
  for (const el of boxes) {
    const g = boxes.filter((b) => b.parentElement === el.parentElement);
    if (g.length > 1 && g[0] === el) groups.push(g);
  }
  return { fields: fields.filter((el) => el.maxLength !== 1).map((el) => [el, auth(el)]), groups };
}"""

DROP_JS = r"""([el, text]) => {
  const before = el.value;
  const data = new DataTransfer();
  data.setData("text/plain", text);
  const e = new DragEvent("drop", { bubbles: true, cancelable: true, dataTransfer: data });
  el.dispatchEvent(e);
  return e.defaultPrevented && el.value === before;
}"""

CLIPBOARD = ("clipboard-read", "clipboard-write")


def _paste(page, el, text):
    el.fill("")
    page.evaluate("(t) => navigator.clipboard.writeText(t)", text)
    el.focus()
    page.keyboard.press("Control+V")
    quick(page)


def _paste_check(run, line, ans, want_auth):
    with run.page(permissions=list(CLIPBOARD)) as page:
        got = page.evaluate_handle(AUTH_JS)
        for pair in _items(got.get_property("fields")):
            el, auth = (
                pair.get_property("0").as_element(),
                pair.get_property("1").json_value(),
            )
            if auth != want_auth:
                continue
            at = info(page, el)
            _paste(page, el, PASTED)
            if not el.input_value():
                ans.miss(line, at, "a paste into it is blocked")
            if page.evaluate(DROP_JS, [el, PASTED]):
                ans.miss(line, at, "a drop into it is cancelled")
            if want_auth and page.evaluate(
                "(el) => el.type === 'password' && el.autocomplete === 'off'", el
            ):
                ans.miss(
                    line, at, 'autocomplete="off" stops a password manager filling it'
                )
            ans.met(line)
        if want_auth:
            for group in _items(got.get_property("groups")):
                boxes = [b.as_element() for b in _items(group)]
                code = "".join(str((i % 9) + 1) for i in range(len(boxes)))
                _paste(page, boxes[0], code)
                if "".join(b.input_value() for b in boxes) != code:
                    ans.miss(
                        line,
                        info(page, boxes[0]),
                        "pasting the whole code fills only part of its boxes",
                    )
                ans.met(line)


def check_paste(run, line, ans):
    _paste_check(run, line, ans, False)


def check_auth_paste(run, line, ans):
    _paste_check(run, line, ans, True)


INPUTS_JS = r"""() => [...document.querySelectorAll(
  'select, input[type=radio], input[type=checkbox], input[type=range], textarea,'
  + ' input:not([type]), input[type=text], input[type=email], input[type=tel], input[type=number], input[type=search], input[type=url]')]
  .filter((el) => __st.drawn(el) && !el.disabled && !el.readOnly && !(el.type === "radio" && el.checked))"""


def check_on_input(run, line, ans):
    from playwright.sync_api import Error as PlaywrightError

    with run.page() as page:
        for i in range(count(page, INPUTS_JS)):
            reload(run, page)
            el, url0 = nth(page, INPUTS_JS, i), page.url
            if el is None:
                break
            at = info(page, el)
            kind = page.evaluate(
                "(el) => el.localName === 'select' ? 'select' : el.type", el
            )
            text = kind not in ("select", "radio", "checkbox", "range")
            el.focus()
            page.evaluate("(el) => __st.watch(el)", el)
            tabs = run.tabs()
            if kind == "select":
                options = page.evaluate(
                    "(el) => [...el.options].map((o) => o.value)", el
                )
                current = el.input_value()
                other = next((o for o in options if o != current), None)
                if other is None:
                    continue
                el.select_option(other)
            elif kind in ("radio", "checkbox"):
                el.click()
            elif kind == "range":
                page.keyboard.press("ArrowRight")
            else:
                page.keyboard.type("4")
                page.evaluate("(el) => el.blur()", el)
            try:
                pointer.settle(page)
            except PlaywrightError as exc:
                expected(exc, "gone() reads the navigation")
            changed = []
            if gone(page, url0):
                changed.append("loads another page")
            else:
                changed += page.evaluate("() => __st.acts(['submit', 'window'])")
                if run.opened_since(tabs) and "opened a window" not in changed:
                    changed.append("opened a window")
                if not drawn(page, el):
                    changed.append("moves on: the control is gone")
                elif not text and not page.evaluate(
                    "(el) => document.activeElement === el", el
                ):
                    changed.append(
                        f"moves focus to {page.evaluate('() => __st.describe(document.activeElement)')}"
                    )
            if changed:
                described = not gone(page, url0) and page.evaluate(
                    "(el) => !!el.getAttribute('aria-describedby')", el
                )
                what = f"choosing a value {'; '.join(changed)}"
                (ans.review if described else ans.miss)(line, at, what)
                page.goto(run.url)
                pointer.settle(page)
            ans.met(line)


def check_enter(run, line, ans):
    with run.page() as page:
        for sel in page.evaluate(FORMS_JS):
            reload(run, page)
            single = page.evaluate(
                "(sel) => [...document.querySelector(sel).elements].some((el) => el.localName === 'input'"
                " && /^(text|email|tel|number|search|url|password)$/.test(el.type) && __st.drawn(el))",
                sel,
            )
            if not single:
                continue
            at = info(page, page.query_selector(sel))
            form.fill(page, sel)
            try:
                got = form.submit(page, sel, by="enter")
            except form.FormError as exc:
                expected(exc, "said as a miss")
                ans.miss(line, at, f"Enter cannot submit it: {exc}")
                continue
            if not got.submits and not got.navigated:
                ans.miss(line, at, "Enter in its single-line field does not submit it")
            ans.met(line)


def unreached(page, line, ans, el, *, exc):
    ans.unjudged(
        line, info(page, el), f"the pointer cannot reach it: {runner.first_line(exc)}"
    )


def _submit(page, sel):
    try:
        return form.submit(page, sel)
    except form.FormError as exc:
        expected(exc, "no submission to read")
        return None


def _values(state):
    return {f["key"]: f["value"] for f in state["fields"]}


def check_kept(run, line, ans):
    with run.page() as page:
        for sel in page.evaluate(FORMS_JS):
            reload(run, page)
            at = info(page, page.query_selector(sel))
            field = _checked_field(page, sel)
            if field is not None:
                typed = {
                    f.key: f.value
                    for f in form.fill(page, sel, bad=[field.key])
                    if f.value is not None
                }
                got = _submit(page, sel)
                now = _values(got.state) if got else {}
                lost = [k for k, v in typed.items() if k in now and now[k] != v]
                if lost:
                    ans.miss(
                        line, at, f"clears {', '.join(lost)} when it shows its errors"
                    )
                ans.met(line)
            reload(run, page)
            secret = set(
                page.evaluate(
                    "() => [...document.querySelectorAll('input[type=password]')].map((e) => e.id ? '#' + e.id : '')"
                )
            )
            typed = {
                f.key: f.value
                for f in form.fill(page, sel)
                if f.value is not None and f.key not in secret
            }
            page.goto("about:blank")
            page.go_back()
            pointer.settle(page)
            now = _values(form.read(page))
            lost = [k for k, v in typed.items() if now.get(k) != v]
            if lost:
                ans.miss(
                    line,
                    at,
                    f"loses {', '.join(lost)} when the visitor goes Back to it",
                )
            ans.met(line)


SECRET_TOKENS = {"cc-number", "cc-csc"}
SECRET_NAMES = re.compile(
    r"card.?num|cc.?num|cvc|cvv|csc|security.?code", re.IGNORECASE
)
FREE_TEXT = {"text", "textarea"}


def _cleared(run, page):
    reload(run, page)
    page.evaluate(
        "() => { try { sessionStorage.clear(); localStorage.clear(); } catch {} }"
    )
    reload(run, page)


def _reload_tab(page):
    page.reload()
    pointer.settle(page)


def _typed(page, sel, start):
    return {
        f.key: f.value
        for f in form.fill(page, sel)
        if f.value is not None and f.value != start.get(f.key)
    }


def _called(page, key):
    return page.locator(key).first.evaluate(
        "(e) => [e.name, e.id, ...[...(e.labels || [])].map((l) => l.textContent)].join(' ')"
    )


def _same(now, was):
    return now.strip() == was.strip() if isinstance(now, str) else now == was


def _sent(got):
    return got.submits > 0 and not any(
        f["invalid"] or not f["valid"] for f in got.state["fields"]
    )


def check_reload(run, line, ans):
    with run.page() as page:
        for sel in page.evaluate(FORMS_JS):
            _cleared(run, page)
            at = info(page, page.query_selector(sel))
            asked = form.fields(page, sel)
            if len(asked) < 2 and not any(f.type in FREE_TEXT for f in asked):
                continue
            start = {f.key: f.value for f in asked}
            secret = {
                f.key
                for f in asked
                if f.type == "password"
                or form.name_of(f.token) in SECRET_TOKENS
                or SECRET_NAMES.search(_called(page, f.key))
            }
            typed = _typed(page, sel, start)
            _reload_tab(page)
            now = _values(form.read(page))
            lost = [
                k
                for k, v in typed.items()
                if k not in secret and not _same(now.get(k), v)
            ]
            back = [k for k, v in typed.items() if k in secret and _same(now.get(k), v)]
            if lost:
                ans.miss(
                    line,
                    at,
                    f"loses {', '.join(lost)} when the page reloads before it is sent",
                )
            if back:
                ans.miss(line, at, f"brings {', '.join(back)} back after a reload")
            _cleared(run, page)
            typed = _typed(page, sel, start)
            got = _submit(page, sel)
            if got is None or not _sent(got):
                ans.unjudged(line, at, "no send went through to read the clear after")
                continue
            reload(run, page)
            now = _values(form.read(page))
            kept = [k for k, v in typed.items() if _same(now.get(k), v)]
            if kept:
                ans.miss(
                    line,
                    at,
                    f"still brings {', '.join(kept)} back once it is sent",
                )
            ans.met(line)


SUMMARY_JS = r"""() => {
  const a = document.activeElement;
  if (!a || a === document.body) return ["focus stays on the page"];
  if (a.matches("input, select, textarea, button")) return [`focus lands on ${__st.describe(a)}, not an error summary`];
  const out = [];
  const main = document.querySelector("main");
  if (main && !main.contains(a)) out.push("the summary is outside main");
  const h1 = (main || document).querySelector("h1");
  if (h1 && !(a.compareDocumentPosition(h1) & Node.DOCUMENT_POSITION_FOLLOWING)) out.push("the summary is not above the h1");
  const crumbs = [...document.querySelectorAll('nav[aria-label*="readcrumb" i], a[href]')]
    .filter((e) => e.localName === "nav" || /^back$/i.test(__st.text(e)));
  if (crumbs.some((c) => !(c.compareDocumentPosition(a) & Node.DOCUMENT_POSITION_FOLLOWING) && !c.contains(a)))
    out.push("the summary is above the breadcrumbs or back link");
  const fields = [...a.querySelectorAll('a[href^="#"]')].filter((l) =>
    document.getElementById(decodeURIComponent(l.hash.slice(1)))?.matches("input, select, textarea, fieldset"));
  if (!fields.length) out.push("the summary links to no field");
  return out.map((o) => `${o} (${__st.describe(a)})`);
}"""


def check_summary_focus(run, line, ans):
    with run.page() as page:
        for sel in page.evaluate(FORMS_JS):
            reload(run, page)
            if _checked_field(page, sel) is None:
                continue
            at = info(page, page.query_selector(sel))
            form.fill(page, sel, bad=form.ALL)
            url0 = page.url
            if _submit(page, sel) is None or gone(page, url0):
                continue
            for wrong in page.evaluate(SUMMARY_JS):
                ans.miss(line, at, f"after a submit with errors, {wrong}")
            ans.met(line)


SUGGEST_FIELDS_JS = r"""() => [...document.querySelectorAll(
  'input[type=search], input[role=combobox], input[list], input[aria-autocomplete], [role=search] input, search input')]
  .filter((el) => __st.drawn(el) && !el.disabled)"""

COMBO_JS = r"""(el) => {
  const out = [];
  if (el.getAttribute("role") !== "combobox") return ['it is not role="combobox"'];
  if (el.getAttribute("aria-expanded") !== "true") out.push('it is not aria-expanded="true" while its suggestions show');
  const list = document.getElementById(el.getAttribute("aria-controls") || "");
  if (!list || list.getAttribute("role") !== "listbox" || !__st.drawn(list)) out.push("its aria-controls names no listbox drawn");
  return out;
}"""

LIVE_TEXT_JS = (
    "() => [...document.querySelectorAll(__st.LIVE)].map((e) => __st.text(e))"
)


def _axe(page, line, ans, at, *, el):
    got = (
        markup.axe_on(
            page, line.value["rules"], page.evaluate("(el) => __st.pathOf(el)", el)
        )
        or {}
    )
    for n in got.get("incomplete", []):
        ans.review(line, at, f"axe {n['rule']} could not decide: {n['why']}")
    return [f"axe {v['rule']}: {v['why']}" for v in got.get("violations", [])]


def check_suggest(run, line, ans):
    with run.page() as page:
        for i in range(count(page, SUGGEST_FIELDS_JS)):
            reload(run, page)
            el = nth(page, SUGGEST_FIELDS_JS, i)
            if el is None:
                break
            at = info(page, el)
            status = page.evaluate(LIVE_TEXT_JS)
            el.focus()
            page.evaluate("() => __st.mark()")
            page.keyboard.type(line.value["text"])
            pointer.settle(page)
            shown = elements(page, "() => __st.revealed()")
            listed = page.evaluate(
                "(els) => els.some((e) => e.matches('[role=listbox], ul, ol, [role=option], li') || e.querySelector('[role=option], li'))",
                shown,
            )
            combo = page.evaluate("(el) => el.getAttribute('role') === 'combobox'", el)
            if not listed and not combo:
                continue
            wrong = page.evaluate(COMBO_JS, el)
            if combo:
                page.keyboard.press("ArrowDown")
                quick(page)
                if not page.evaluate(
                    "(el) => { const o = document.getElementById(el.getAttribute('aria-activedescendant') || '');"
                    " return !!o && o.getAttribute('role') === 'option'; }",
                    el,
                ):
                    wrong.append("ArrowDown makes no option its aria-activedescendant")
            now = page.evaluate(LIVE_TEXT_JS)
            if not any(
                t != was and re.search(r"\d|\bno\b", t, re.I)
                for t, was in zip(now, status + [""] * len(now), strict=False)
            ):
                wrong.append("no status region says how many suggestions there are")
            wrong += _axe(page, line, ans, at, el=el)
            if wrong:
                ans.miss(line, at, "; ".join(wrong))
            ans.met(line)


GROUP_JS = r"""([sel]) => {
  const boxes = 'input[type=checkbox], [role=checkbox]';
  const groups = new Set([...(sel ? document.querySelectorAll(sel) : []), ...document.querySelectorAll('input[type=checkbox][aria-controls]')]);
  return [...groups].filter(__st.drawn).map((g) => {
    const ids = (g.getAttribute("aria-controls") || "").split(/\s+/).filter(Boolean);
    let members = ids.flatMap((id) => {
      const el = document.getElementById(id);
      return !el ? [] : el.matches(boxes) ? [el] : [...el.querySelectorAll(boxes)];
    });
    if (!members.length) {
      const box = g.closest("fieldset, table, [role=group], ul, ol");
      members = box ? [...box.querySelectorAll(boxes)] : [];
    }
    return [g, ...members.filter((m) => m !== g && __st.drawn(m))];
  });
}"""

STATE_JS = r"""(el) => el.indeterminate || el.getAttribute("aria-checked") === "mixed" ? "mixed"
  : el.checked || el.getAttribute("aria-checked") === "true" ? "checked" : "clear" """


def check_mixed(run, line, ans):
    sel = run.parts.get(line.value["part"])
    with run.page() as page:
        groups = [
            [h.as_element() for h in _items(g)]
            for g in _items(page.evaluate_handle(GROUP_JS, [sel]))
        ]
        for group, *members in groups:
            if len(members) < 2:
                continue
            at = info(page, group)

            def state(el):
                return page.evaluate(STATE_JS, el)

            for m in members:
                if state(m) == "checked":
                    m.click()
            members[0].click()
            quick(page)
            if state(group) != "mixed":
                ans.miss(
                    line,
                    at,
                    f"with some of its group checked it shows {state(group)}, not mixed",
                )
            for m in members[1:]:
                m.click()
            quick(page)
            if state(group) != "checked":
                ans.miss(
                    line, at, f"with all its group checked it shows {state(group)}"
                )
            for m in members:
                m.click()
            quick(page)
            if state(group) != "clear":
                ans.miss(
                    line, at, f"with none of its group checked it shows {state(group)}"
                )
            ans.met(line)
    if sel is None and line.value["part"] not in run.absent and not groups:
        ans.unjudged(
            line,
            None,
            f"no group checkbox names its group, and no selector for the part {line.value['part']}",
        )


def _submenus(page, ov, line, ans):
    if not overlay.open(page, ov, by="click")["open"]:
        return
    subs = [
        s
        for s in overlay.find(page, within=ov.target)
        if s.trigger is not None and s.kind != "dialog"
    ]
    for sub in subs:
        if not overlay.open(page, sub, by="click")["open"]:
            continue
        if (
            overlay.close(page, ov, by="click")["open"]
            and overlay.close(page, ov, by="escape")["open"]
        ):
            raise overlay.OverlayError(ov, "does not shut")
        if not overlay.open(page, ov, by="click")["open"]:
            raise overlay.OverlayError(ov, "does not open again once shut")
        got = overlay.read(page, sub)
        if got["open"] or got["expanded"] == "true":
            ans.miss(
                line,
                info(page, sub.trigger),
                "closing its menu leaves this submenu open",
            )
        elif got["gone"]:
            raise overlay.OverlayError(sub, "is not there when its menu opens again")
        ans.met(line)


def check_submenu(run, line, ans):
    with run.page() as page:
        for ov in overlay.find(page):
            if ov.trigger is None or ov.kind == "dialog":
                continue
            overlay.refind(page, ov)
            at = info(page, ov.trigger)
            try:
                _submenus(page, ov, line, ans)
            except overlay.OverlayError as exc:
                expected(exc, "said as not judged")
                ans.unjudged(line, at, str(exc))
            _shut(page, ov)


def check_interrupt(run, line, ans):
    ms = line.value["ms"]
    with run.page() as page:
        for ov in overlay.find(page):
            if ov.trigger is not None:
                continue
            at = info(page, ov.target)
            got = overlay.close(page, ov, by="click")
            if got["control"] is None or got["open"]:
                ans.miss(
                    line, at, "it opened by itself and has no control that puts it off"
                )
            else:
                page.wait_for_timeout(ms)
                if overlay.read(page, ov)["open"]:
                    ans.miss(line, at, f"it is back within {ms:.0f} ms of being shut")
            ans.met(line)


NAME_JS = r"""(el) => {
  const ids = (el.getAttribute("aria-labelledby") || "").split(/\s+/).filter(Boolean);
  return ids.map((id) => __st.text(document.getElementById(id))).join(" ").trim() || (el.getAttribute("aria-label") || "").trim();
}"""


def check_dialog_name(run, line, ans):
    with run.page() as page:
        for ov in overlay.find(page):
            if ov.kind != "dialog":
                continue
            state = (
                overlay.read(page, ov)
                if ov.trigger is None
                else overlay.open(page, ov, by="click")
            )
            if not state["open"] or ov.target is None:
                continue
            el, at = ov.target, info(page, ov.target)
            native, role, modal = page.evaluate(
                "(el) => [el.localName === 'dialog', el.getAttribute('role'), el.getAttribute('aria-modal')]",
                el,
            )
            wrong = []
            if not native and role not in ("dialog", "alertdialog"):
                wrong.append("it is neither a dialog element nor role=dialog")
            elif not native and state["modal"] and modal != "true":
                wrong.append('it blocks the page without aria-modal="true"')
            if native and not page.evaluate(NAME_JS, el):
                wrong.append("it has no accessible name")
            elif role in ("dialog", "alertdialog"):
                wrong += _axe(page, line, ans, at, el=el)
            if wrong:
                ans.miss(line, at, "; ".join(wrong))
            ans.met(line)
            if ov.trigger is not None:
                _shut(page, ov)


ITEMS_JS = r"""(menu) => [...menu.querySelectorAll('[role^=menuitem], button, a[href]')].filter(__st.drawn)"""

ASKS_JS = r"""() => {
  const open = [...document.querySelectorAll(__st.DIALOGS)].filter(__st.drawn);
  return open.some((d) => d.querySelector("input, select, textarea")
    || [...d.querySelectorAll("button, [role=button]")].filter(__st.drawn).length >= 2);
}"""

LABELS_JS = r"""() => {
  const out = [];
  const labels = [...document.querySelectorAll(`${__st.LIVE}, button, [role=button], [role^=menuitem]`)].filter(__st.drawn);
  for (const el of labels) {
    const t = __st.text(el);
    if (/\.\.\.$/.test(t)) out.push([__st.info(el), `"${t}" ends in three full stops, not the ellipsis character`]);
    else if (el.getAttribute("aria-busy") === "true" && /…$/.test(t)) out.push([__st.info(el), `a busy button "${t}" ends in an ellipsis`]);
    else if (el.matches(__st.LIVE) && /…$/.test(t) && !/\w+ing…$/.test(t)) out.push([__st.info(el), `an in-progress label "${t}" does not read as an -ing verb`]);
  }
  return out;
}"""


def check_ellipsis(run, line, ans):
    with run.page() as page:
        for at, what in page.evaluate(LABELS_JS):
            ans.miss(line, at, what)
        menus = [
            i
            for i, ov in enumerate(overlay.find(page))
            if ov.kind in ("menu", "popover") and ov.trigger
        ]
        for m in menus:
            reload(run, page)
            ov = overlay.find(page)[m]
            overlay.open(page, ov, by="click")
            for i in range(count(page, ITEMS_JS, ov.target)):
                reload(run, page)
                ov = overlay.find(page)[m]
                overlay.open(page, ov, by="click")
                item = nth(page, ITEMS_JS, i, ov.target)
                if item is None:
                    break
                at = info(page, item)
                label = page.evaluate("(el) => __st.text(el)", item)
                submenu = page.evaluate(
                    "(el) => el.hasAttribute('aria-haspopup') && el.getAttribute('aria-haspopup') !== 'dialog'",
                    item,
                )
                url0 = page.url
                try:
                    pointer.click(page, item)
                except pointer.PointerError as exc:
                    expected(exc, "said as not judged")
                    unreached(page, line, ans, item, exc=exc)
                    continue
                asks = not gone(page, url0) and not submenu and page.evaluate(ASKS_JS)
                if asks and not label.endswith("…"):
                    ans.miss(
                        line,
                        at,
                        f'"{label}" opens a dialog that asks for more, yet ends with no "…"',
                    )
                elif not asks and label.endswith("…"):
                    ans.miss(
                        line, at, f'"{label}" asks for nothing more, yet ends with "…"'
                    )
                for at2, what in [] if gone(page, url0) else page.evaluate(LABELS_JS):
                    ans.miss(line, at2, what)
                ans.met(line)


PLAIN_BUTTON = (
    "button:not([aria-expanded]):not([aria-haspopup]):not([popovertarget]):not([commandfor]):not([aria-pressed]),"
    " [role=button]:not([aria-expanded]):not([aria-haspopup]):not([aria-pressed])"
)


# #1067
PANELS_JS = """(els) => els.flatMap(function parts(e) {
  return e.querySelector(__st.LIVE) && ![...e.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim())
    && [...e.children].some((c) => __st.drawn(c) && __st.text(c) && !c.matches(__st.LIVE) && !c.querySelector(__st.LIVE))
    ? [...e.children].filter(__st.drawn).flatMap(parts) : [e];
}).filter((e) => __st.text(e) && !e.closest(__st.DIALOGS)
  && !__st.liveOf(e) && !e.closest('[role=tooltip]'))"""
LOST_JS = """([panels, beside, fresh]) => panels.filter(({ el }) => !__st.drawn(el)).flatMap(({ el, parent, text, path }) => {
  const there = fresh.filter((e) => e.parentElement === parent);
  if (there.some((e) => __st.text(e) === text)) return [];
  return [[__st.describe(el), __st.describe(there.find((e) => !beside.get(parent)?.has(__st.text(e)))), path]];
})"""


def _lost_panels(page, button, shown, skip=frozenset()):
    opened = elements(page, PANELS_JS, shown)
    panels = elements(
        page,
        "([els, skip]) => els.filter((e) => !__st.stoodAtSnap(e) && !skip.includes(__st.stable(e)))",
        [opened, list(skip)],
    )
    if not panels:
        return {}
    before = page.evaluate_handle(
        "(els) => els.map((el) => ({ el, parent: el.parentElement, text: __st.text(el), path: __st.stable(el) }))",
        panels,
    )
    beside = page.evaluate_handle("() => __st.textsByParent()")
    page.evaluate("() => __st.mark()")
    pointer.click(page, button)
    fresh = elements(page, PANELS_JS, elements(page, "() => __st.revealed()"))
    lost = {}
    for was, now, path in page.evaluate(LOST_JS, [before, beside, fresh]):
        lost.setdefault("hidden" if now is None else "moved", Lost(was, now, path))
    return lost


def _lost_pressing_twice(page, button, shown, skip=frozenset()):
    if not elements(page, PANELS_JS, shown) and drawn(page, button):
        page.evaluate("() => { __st.snapTexts(); __st.mark(); }")
        try:
            pointer.click(page, button)
        except pointer.PointerError as exc:
            expected(exc, "the first press covered the button, so nothing to judge")
            return {}
        shown = elements(page, "() => __st.revealed()")
    return _lost_panels(page, button, shown, skip)


def _lost_again(run, i, steps):
    def again(fresh, own):
        after = functools.partial(_lost_pressing_twice, skip=own)
        done = tried(run, fresh, i, after=after, **steps)
        return done[2] if done else {}

    return again


def check_expanded(run, line, ans):
    with run.page() as page:
        for ov in overlay.find(page):
            if ov.trigger is None or ov.kind == "dialog":
                continue
            shut = overlay.read(page, ov)
            if shut["gone"]:
                ans.unjudged(
                    line, {"where": ov.name}, "another menu took it off the page"
                )
                continue
            native = page.evaluate(
                "(el) => el.localName === 'summary' || el.hasAttribute('popovertarget') || el.hasAttribute('commandfor')",
                ov.trigger,
            )
            if native:
                continue
            at = info(page, ov.trigger)
            if shut["expanded"] != "false":
                ans.miss(
                    line,
                    at,
                    f'shut, it reads aria-expanded {shut["expanded"]!r}, not "false"',
                )
            got = overlay.open(page, ov, by="click")
            if got["gone"]:
                ans.unjudged(line, at, "opening its menu took it off the page")
                _shut(page, ov)
                continue
            if got["open"] and got["expanded"] != "true":
                ans.miss(
                    line,
                    at,
                    f'open, it reads aria-expanded {got["expanded"]!r}, not "true"',
                )
            if ov.kind == "menu" and page.evaluate(
                "(el) => el.getAttribute('aria-haspopup')", ov.trigger
            ) not in ("menu", "true"):
                ans.miss(line, at, 'a menu trigger with no aria-haspopup="menu"')
            for wrong in _axe(page, line, ans, at, el=ov.trigger):
                ans.miss(line, at, wrong)
            _shut(page, ov)
            ans.met(line)

        def snap(p):
            return p.evaluate("() => __st.snapTexts()")

        steps = {"keep": PLAIN_BUTTON, "before": snap}
        for i, _, at, lost in trial(run, page, after=_lost_pressing_twice, **steps):
            again = _lost_again(run, i, steps)
            kept = run.comes_again(lost, again, _same_panel)
            if not kept and run.own():
                kept = run.comes_held(again, _same_panel)
            if run.unsure:
                ans.unjudged(line, at, OWN)
            if "hidden" in kept:
                ans.miss(
                    line,
                    at,
                    f"shows and hides {kept['hidden'].was} with no aria-expanded",
                )
            elif kept:
                was, now, _ = kept["moved"]
                ans.review(
                    line,
                    at,
                    f"a second click puts {now} where {was} was: "
                    "see whether it shows and hides a panel, which needs aria-expanded",
                )
            ans.met(line)


def _live_faults(page, found, by=None):
    for h in _items(page.evaluate_handle("() => __st.liveFaults()")):
        region = info(page, h.get_property("0").as_element())
        what = h.get_property("1").json_value()
        at = by or region
        if by:
            what = f"the live region it shows, {region['where']}, {what}"
        found.setdefault((at["where"], region["where"]), (at, what))


def check_live_region(run, line, ans):
    found = {}
    with run.page() as page:

        def snap(p):
            return p.evaluate("() => __st.snapLive()")

        for _, _, at, _ in trial(run, page, before=snap):
            _live_faults(page, found, at)
            ans.met(line)
        for sel in page.evaluate(FORMS_JS):
            reload(run, page)
            snap(page)
            form.fill(page, sel, bad=form.ALL)
            url0 = page.url
            if _submit(page, sel) is not None and not gone(page, url0):
                _live_faults(page, found)
            ans.met(line)
    for at, what in found.values():
        ans.miss(line, at, what)


def _toast_faults(page, button, shown, *, sel, ms):
    at = info(page, button)
    toasts = [
        (
            t,
            info(page, t),
            page.evaluate("(t) => t.isConnected ? !!__st.liveOf(t) : null", t),
        )
        for t in _toasts(page, shown, sel)
    ]
    faults, met = {}, 0
    for t, where, live in toasts:
        if live is None:
            continue

        def fault(kind, what, where=where):
            faults[(where["path"], kind)] = (where, what)

        if not page.evaluate(
            "([b, t]) => document.activeElement === b || b.contains(document.activeElement)",
            [button, t],
        ):
            moved = page.evaluate("() => __st.describe(document.activeElement)")
            fault("focus", f"it moves focus from {at['where']} to {moved}")
        if not live:
            fault("live", "it sits in no live region")
        action = page.evaluate_handle(
            "([t, shut]) => [...t.querySelectorAll('button, a[href]')].find((b) =>"
            " !shut.includes(__st.nameOf(b).toLowerCase())) || null",
            [t, list(SHUT_WORDS)],
        ).as_element()
        met += 1
        if action is not None:
            page.wait_for_timeout(ms)
            left = left_since_mark(page)
            if left or not drawn(page, t):
                fault(
                    "goes",
                    f"it holds an action, yet goes within {ms:.0f} ms, before it is dismissed",
                )
            if left:
                break
            if not page.evaluate(
                "([t, a]) => __st.controls(['button', 'link']).some((c) => !t.contains(c) && __st.nameOf(c) === __st.nameOf(a))",
                [t, action],
            ):
                fault("elsewhere", "its action is offered nowhere else on the page")
    return faults, met


def check_toast(run, line, ans):
    judge = functools.partial(
        _toast_faults, sel=run.parts.get(line.value["part"]), ms=line.value["ms"]
    )
    with run.page() as page:
        for i, button, at, shown in trial(run, page):
            faults, met = judge(page, button, shown)
            again = pressed_again(run, i, judge)
            _report_repeated(run, line, ans, at, faults=faults, met=met, again=again)


def _navigations(page):
    seen = []

    def watch(tab):
        tab.on(
            "framenavigated",
            lambda frame: (
                frame == tab.main_frame
                and seen.append((time.monotonic(), tab, frame.url))
            ),
        )
        # #1067
        tab.on(
            "request",
            lambda request: (
                request.is_navigation_request()
                and request.frame == tab.main_frame
                and seen.append((time.monotonic(), tab, None))
            ),
        )

    watch(page)
    page.context.on("page", watch)
    return seen


def _stayed_at(navigations, host, url0):
    for i, (when, tab, url) in enumerate(navigations):
        if url is None:
            continue
        parts = urllib.parse.urlsplit(url)
        if parts.netloc == host:
            return None
        if (
            parts.scheme not in ("http", "https", "file")
            or url.split("#")[0] == url0.split("#")[0]
        ):
            continue
        left = next(
            (
                at
                for at, other, to in navigations[i + 1 :]
                if other is tab and to is None
            ),
            None,
        )
        if left is not None and (left - when) * 1000 >= pointer.QUIET_MS:
            return url
    return None


def _kept_from_its_site(run, page, href, *, asked, tabs, url0, navigations):
    from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

    host = urllib.parse.urlsplit(href).netloc

    def elsewhere(p):
        return (
            urllib.parse.urlsplit(p.url).scheme in ("http", "https", "file")
            and p.url.split("#")[0] != url0.split("#")[0]
        )

    def arrived():
        return any(
            urllib.parse.urlsplit(p.url).netloc == host for p in page.context.pages
        )

    def reached():
        first = _stayed_at(navigations, host, url0)
        return first and f"it goes to {first} first, not to {href}"

    end = time.monotonic() + run.timeout / 1000
    while True:
        if asked:
            return f"leaving the site asks first: a {asked[0]} dialog"
        if arrived():
            return reached()
        pages = page.context.pages
        if len(pages) > len(run.opened_since(tabs)):
            other = next(filter(elsewhere, pages), None)
            if other:
                first = other.url
                try:
                    if other is page:
                        pointer.settle(page)
                    else:
                        other.wait_for_load_state(timeout=run.timeout)
                except PlaywrightTimeoutError as exc:
                    expected(exc, "the page reached is read")
                return (
                    reached()
                    if arrived()
                    else f"it goes to {first} first, not to {href}"
                )
            if still_holds(page, "() => __st.dialogOpened()"):
                return "leaving the site opens a warning dialog"
        if time.monotonic() >= end:
            return f"it goes to {page.url} first, not to {href}"
        page.wait_for_timeout(LEAVE_POLL_MS)


def check_exit(run, line, ans):
    from playwright.sync_api import Error as PlaywrightError

    keep = ", ".join(run.handover) or None
    with run.page() as page:
        hrefs = page.evaluate(
            "(keep) => [...document.querySelectorAll('a[href]')].filter((a) => __st.drawn(a) && !(keep && a.matches(keep))).map((a) => a.href)",
            keep,
        )
    for href in hrefs:
        if not _off_site(run.url, href):
            continue
        with run.page() as page:
            asked = []
            page.on(
                "dialog", lambda d, asked=asked: (asked.append(d.type), d.dismiss())
            )
            link = page.query_selector_all("a[href]")[
                [
                    *page.evaluate(
                        "() => [...document.querySelectorAll('a[href]')].map((a) => a.href)"
                    )
                ].index(href)
            ]
            at = info(page, link)
            tabs, url0 = run.tabs(), page.url
            try:
                pointer.hover(page, link)
                page.evaluate("() => __st.mark()")
                navigations = _navigations(page)
                pointer.click(page, link)
            except pointer.PointerError as exc:
                expected(exc, "said as not judged")
                unreached(page, line, ans, link, exc=exc)
                continue
            try:
                page.wait_for_load_state()
            except PlaywrightError as exc:
                expected(exc, "the page reached is read")
            kept = _kept_from_its_site(
                run,
                page,
                href,
                asked=asked,
                tabs=tabs,
                url0=url0,
                navigations=navigations,
            )
            if kept:
                ans.miss(line, at, kept)
            ans.met(line)


TIME_JS = r"""
(() => {
  const doc = window.__stDoc = Math.random();
  const tell = (kind, extra, at) => window.__stTime?.({ kind, at: at ?? Date.now(), extra: extra ?? null, doc });
  const told = new Set();
  const asked = new Set();
  let here = location.href, last = null, turned = null, loaded = false;
  addEventListener("pageshow", () => { loaded = true; });
  for (const [owner, names] of [[History, ["back", "forward", "go"]], [window.Navigation, ["back", "forward", "traverseTo"]]]) {
    for (const name of owner ? names : []) {
      const turn = owner.prototype[name];
      owner.prototype[name] = function (...to) {
        turned = Date.now();
        tell("turning");
        return turn.apply(this, to);
      };
    }
  }
  window.navigation?.addEventListener("navigate", (e) => {
    const { url, sameDocument } = e.destination;
    last = { url, asks: !sameDocument, at: (e.navigationType === "traverse" && turned) || Date.now() };
    if (sameDocument || asked.has(url) || !/^(https?|file|data|blob|about):/.test(url)) return;
    asked.add(url);
    tell("leaving", url, last.at);
  });
  window.navigation?.addEventListener("currententrychange", (e) => {
    const was = here;
    here = navigation.currentEntry.url;
    if (e.navigationType && last?.asks) {
      asked.delete(last.url);
      tell("staying", last.url);
    }
    if (!loaded || here === was || told.has(here)) return;
    told.add(here);
    tell("view", here, last.at);
  });
  addEventListener("DOMContentLoaded", () => {
    tell("load");
    const find = () => [...document.querySelectorAll('dialog[open], [role=alertdialog], [role=alert]')]
      .find((el) => el.checkVisibility() && el.textContent.trim());
    new MutationObserver((_, ob) => {
      const w = find();
      if (!w) return;
      ob.disconnect();
      tell("warn", [...w.querySelectorAll("button, [role=button]")].map((b) => b.textContent.trim()));
    }).observe(document, { subtree: true, childList: true, attributes: true, characterData: true });
  });
})();
"""

PRESS_JS = r"""(name) => {
  const w = [...document.querySelectorAll('dialog[open], [role=alertdialog], [role=alert]')].find((el) => el.textContent.trim());
  const b = w && [...w.querySelectorAll("button, [role=button]")].find((x) => x.textContent.trim() === name);
  if (b) b.click();
  return !!b;
}"""


def _timed(run, run_for, press=None, then=0, *, stops=()):
    from playwright.sync_api import Error as PlaywrightError

    docs, shown = collections.defaultdict(lambda: {"leaving": {}}), None
    source, asking = {}, set()
    with conditions.open_page(
        run.browser,
        "about:blank",
        viewport=VIEWPORT,
        timeout=run.timeout,
        steps_clock=True,
    ) as page:

        def heard(src, told):
            nonlocal shown
            kind, at, extra = told["kind"], told["at"], told["extra"]
            if src["frame"] == page.main_frame:
                shown = told["doc"]
            elif kind != "warn":
                return
            seen = docs[shown]
            if kind == "view":
                seen.setdefault(kind, []).append((at, extra))
            elif kind == "leaving":
                seen[kind][extra] = at
            elif kind == "staying":
                seen["leaving"].pop(extra, None)
            elif kind == "turning":
                seen[kind] = at
            else:
                seen.setdefault(kind, (at, extra))

        def requested(request):
            if request.is_navigation_request() and request.frame == page.main_frame:
                asking.add(request)
            if request.redirected_from:
                was = request.redirected_from.url
                source[request.url] = source.get(was, was)

        def downloaded(download):
            docs[shown]["leaving"].pop(source.get(download.url, download.url), None)

        def ask(js):
            try:
                return page.evaluate(js)
            except PlaywrightError as exc:
                expected(exc, "read as no answer")
                return None

        def after_leaving(doc):
            end = time.monotonic() + run.timeout / 1000
            while True:
                page.wait_for_timeout(LEAVE_POLL_MS)
                now = ask("window.__stDoc") or doc
                # #1109: a leave the page hid is still the browser's open request
                left = now != doc or not (docs[doc]["leaving"] or asking)
                if left or time.monotonic() >= end:
                    return now

        def pass_time(ms):
            stopped, ends = None, (ask("Date.now()") or math.inf) + ms
            try:
                page.clock.run_for(int(ms))
            except PlaywrightError as exc:
                expected(exc, "raised below unless the page left or the time passed")
                stopped = exc
            if after_leaving(doc) != doc:
                seen["expire"] = (
                    min(seen["leaving"].values(), default=seen.get("turning")),
                    None,
                )
            elif stopped and (ask("Date.now()") or 0) < ends:
                raise stopped

        page.context.expose_binding("__stTime", heard)
        page.context.add_init_script(TIME_JS)
        guard(page.context, run.url)
        page.clock.install(time=runner.start_time(run.browser))
        page.on("request", requested)
        page.on("requestfinished", asking.discard)
        page.on("requestfailed", asking.discard)
        page.on("download", downloaded)
        page.goto(run.url)
        doc, end = None, time.monotonic() + run.timeout / 1000
        while time.monotonic() < end:
            landed = after_leaving(doc)
            if landed == doc and doc is not None:
                break
            page.wait_for_load_state()
            doc = landed
        seen = docs[doc]
        for stop in stops:
            pass_time(max(0, seen["load"][0] + stop - ask("Date.now()")))
            if "expire" in seen or seen["leaving"]:
                return seen
        pass_time(run_for)
        if (
            press is not None
            and "expire" not in seen
            and any(
                frame.evaluate(PRESS_JS, press)
                for frame in pointer.scriptable_frames(page)
            )
        ):
            pass_time(then)
    return seen


def check_time_limit(run, line, ans):
    warn, horizon = line.value["warn"], line.value["horizon"]
    seen = _timed(run, horizon)
    if "load" in seen and seen["leaving"]:
        # #1067
        asked = sorted(at - seen["load"][0] for at in seen["leaving"].values())
        stops = [asked[0] - STOP_SHORT_MS]
        if len(asked) > 1:
            stops += [at + LEAVE_MARGIN_MS for at in asked]
        seen = _timed(run, horizon, stops=stops)
    if "load" not in seen:
        ans.unjudged(line, None, "its load was not seen")
        return
    load, ends = seen["load"][0], seen.get("expire", (math.inf, None))[0]
    if ends is None:
        ans.unjudged(line, None, "it leaves for another page, at a time not seen")
        return
    if "expire" not in seen and seen["leaving"]:
        address, at = next(iter(seen["leaving"].items()))
        ans.unjudged(
            line,
            None,
            f"it asks for {address} {(at - load) / 1000:.0f} s after load, "
            f"and nothing came within {run.timeout / 1000:g} s",
        )
    views = [view for view in seen.get("view", []) if view[0] < ends]
    said = [*views[: VIEWS_SAID - 1], *views[VIEWS_SAID - 1 :][-1:]]
    for at, address in said:
        ans.review(
            line,
            None,
            f"its address becomes {address} {(at - load) / 1000:.0f} s after load in the same document: "
            "see whether a time limit ends there",
        )
    if len(views) > len(said):
        ans.review(
            line,
            None,
            f"{len(views) - len(said)} more changes of address come before the last one",
        )
    if "expire" not in seen:
        return
    ans.met(line)
    warned = seen["warn"][0] if "warn" in seen else math.inf
    if ends - warned < warn:
        ans.miss(
            line,
            None,
            f"the page leaves itself {(ends - load) / 1000:.0f} s after load, "
            + (
                f"warning only {(ends - warned) / 1000:.0f} s before"
                if warned <= ends
                else "with no warning"
            ),
        )
        return
    since = warned - load
    for name in seen["warn"][1] or []:
        again = _timed(run, since + 1, press=name, then=ends - warned + 1000)
        if "expire" not in again and not again["leaving"]:
            return
    ans.miss(line, None, "no button in the time-limit warning restarts the limit")


RUNS = {name: globals()["check_" + name.replace("-", "_")] for name in CHECKS}


def _answers(table):
    return rule_table.Answers(table, "where", "fault", review=True)


def judge(run, table, line):
    from playwright.sync_api import Error as PlaywrightError

    ans = _answers(table)
    try:
        RUNS[line.check](run, line, ans)
    except (PlaywrightError, form.FormError, overlay.OverlayError) as exc:
        fail_open(exc, f"{line.check} is said as not judged")
        ans.unjudged(line, None, f"the check stopped: {runner.first_line(exc)}")
    return ans


def gathered(table, judged):
    ans = _answers(table)
    for one in judged:
        ans.absorb(one)
    return ans.done()


def report(url, found):
    lines = [f"check-state: {url}"]
    for f in found:
        lines.append(f"{f['id']}: {f['answer']}")
        for mark, key in (("-", "misses"), ("?", "unjudged"), ("~", "review")):
            for m in f[key]:
                lines.append(
                    f"  {mark} [{m['check']}] {m['where'] or 'the page'}: {m['what']}"
                )
    return "\n".join(lines)


def parse_args(argv):
    p = argparse.ArgumentParser(
        prog="check-state.py",
        description="Drive a page into the states a visitor reaches, and answer the rule records about what each shows.",
    )
    p.add_argument("url", help="the page: an http(s) URL, or a local HTML file")
    p.add_argument("--out", required=True, metavar="DIR", help="where state.json goes")
    p.add_argument(
        "--parts",
        dest="declaration",
        metavar="FILE",
        help="the building session's parts declaration",
    )
    p.add_argument(
        "--part",
        action="append",
        default=[],
        metavar="NAME=SELECTOR",
        help="a declared part's name and its CSS selector",
    )
    p.add_argument(
        "--handover",
        action="append",
        default=[],
        metavar="SELECTOR",
        help="a link the project keeps a handover notice for",
    )
    p.add_argument("--table", default=TABLE, metavar="FILE", help="the check table")
    p.add_argument(
        "--timeout",
        type=int,
        default=runner.LOAD_TIMEOUT_MS,
        metavar="MS",
        help="for each load, and for a link to reach the site it leaves for",
    )
    runner.jobs_argument(p, "check the records")
    conditions.add_date(p)
    at = p.parse_args(argv)
    at.parts, at.absent = {}, {}
    if at.declaration:
        try:
            with open(at.declaration, encoding="utf8") as fh:
                at.parts, at.absent = probe.declared_parts(fh.read())
        except OSError as exc:
            p.error(f"cannot read --parts {at.declaration}: {exc.strerror}")
        except probe.DeclarationError as exc:
            p.error(f"--parts {at.declaration}: {exc}")
    for given in at.part:
        name, eq, selector = given.partition("=")
        if not eq or not name.strip() or not selector.strip():
            p.error(f"--part wants NAME=SELECTOR, got {given!r}")
        at.parts[name.strip()] = selector.strip()
    try:
        with open(at.table, encoding="utf8") as fh:
            at.lines = parse(fh.read())
    except OSError as exc:
        p.error(f"cannot read --table {at.table}: {exc.strerror}")
    except TableError as exc:
        p.error(f"--table {at.table}: {exc}")
    at.url = runner.page_url(p, at.url)
    return p, at


def main(argv):
    _, at = parse_args(argv)
    when, json_path = answers_file.start(at.out, "state.json")

    def work():
        with conditions.chromium(at) as browser:
            with conditions.open_page(
                browser, at.url, viewport=VIEWPORT, timeout=at.timeout
            ) as page:
                pointer.settle(page)
                conditions.refuse_failed_faces(page)

            def share(own, lines, step):
                run = Run(
                    own,
                    at.url,
                    parts=at.parts,
                    absent=at.absent,
                    handover=at.handover,
                    timeout=at.timeout,
                )
                judged = []
                for line in lines:
                    judged.append(judge(run, at.lines, line))
                    step()
                return judged

            return gathered(
                at.lines,
                runner.spread_records(
                    browser,
                    at.lines,
                    share,
                    jobs=at.jobs,
                    tick=progress.Progress("state").tick,
                ),
            )

    found, code = runner.run_browser(
        work, at.timeout, at.url, conditions.cannot_check(at.url)
    )
    if code:
        return code
    answers_file.write(
        json_path,
        at.url,
        when,
        answers={f["id"]: f["answer"] for f in found},
        findings=found,
    )
    print(report(at.url, found))
    print(conditions.shown_line(at))
    return 1 if any(f["misses"] for f in found) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
