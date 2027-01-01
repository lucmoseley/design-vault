#!/usr/bin/env python3
"""Answers the rule records whose answer is a DOM fact (a count, an
attribute, an element's presence or place, a head tag), one table line or
more per record, through probe.py.

USAGE
  python3 check-dom.py <page> --out DIR [--table FILE] [--parts FILE]
        [--part NAME=SELECTOR]… [--date YYYY-MM-DD] [--timeout MS] [--jobs N]

The page is a URL or a local HTML file. It is loaded afresh at phone and
desktop width, as check-markup.py loads it.

A page that watches its scrolling is scrolled through first, as
scroll-reveal.py does. Text still not drawn or still moving is listed, with its
load, under "text not judged".

THE TABLE, by default check-dom.table beside this script, holds probe.py's
lines (its docstring gives their form) in blocks. A block runs from its
header to the next header or `end`; lines before any header run on the page
as it loads:

  when SELECTS       only at a width where SELECTS, in probe.py's form,
                     finds an element; elsewhere its lines find nothing
  under rtl          on the page loaded right to left (conditions.py)
  under orientation  on the page at a phone's and a tablet's portrait and
                     landscape, in place of the two widths, each set against
                     the same width turned the other way round
  on missing page    on what the page's site serves for an address it does
                     not have; a local file has no site, and its lines are
                     not judged

`define $NAME = TEXT` lines name text the lines below use as $NAME.

Before any line is read, the page's DOM facts that probe.py has no read for
are written onto it as attributes, for attr: lines to read:

  data-vault-listens     on an element, and on the root for the window and
                         the document: the events it listens for, by
                         addEventListener or an on- handler, space-joined
  data-vault-paste       on an input or textarea: blocked where a paste
                         event dispatched on it is cancelled
  data-vault-value       on an input: its current value, where not empty
  data-vault-href        on a link: its address, resolved
  data-vault-name        on a button: its aria-label, else its text or value
  data-vault-field       on a single-line field of a form: next, or last on
                         the form's last
  data-vault-questions   on the root: the questions the page's forms ask, a
                         fieldset or a field outside one each, a radio or
                         checkbox group once, a search form none
  data-vault-links       on a form: the names and addresses of the links and
                         buttons it holds, " / "-joined
  data-vault-icon-name   on an icon (an outer svg, an image or a font icon
                         in a control): the words naming it, from its class,
                         data-icon, aria-label, title, use reference, image
                         address or ligature
  data-vault-mirrored    on an icon: 1 where it and its ancestors' transforms
                         draw it mirrored, else 0
  data-vault-stroke-scale on an outer svg with stroked shapes: the median
                         factor its drawing scales their stroke by, 1 for a
                         non-scaling stroke
  data-vault-ink-want    on an outer svg in a nav or tab list: 1, marking
                         it for the ink shot
  data-vault-ink         on an outer svg in a nav or tab list: the share of
                         its box its drawing covers, by its pixels' distance
                         from the box's commonest colour
  data-vault-ink-lead    on the icon of a current or selected item: its ink
                         over the median of its set's other icons'
  data-vault-side        on a button holding one icon and text: before or
                         after, where the icon sits in the reading direction
  data-vault-side-icon   on that button: its icon's data-vault-icon-name
  data-vault-loaded      on a link to an icon: 1 where the file loads as an
                         image, else 0
  data-vault-size        on that link: the image's WIDTHxHEIGHT in px
  data-vault-label       on a progress element: its name from a label,
                         aria-labelledby or aria-label, where it has one
  data-vault-counter     on an element in a pre or code block that is not
                         aria-hidden: the computed content of a ::before or
                         ::after that draws a counter
  data-vault-spaced-text on the outermost element of each run whose
                         white-space keeps spaces (pre, pre-wrap or
                         break-spaces): its text as written, each space,
                         tab and line break shown as ␠, ␉ and ␤
  data-vault-dated       on the smallest element holding a line of text with
                         four digits together, as a year has: those lines,
                         " ␤ "-joined
  data-vault-lone-link   on a link to another page whose line holds no words
                         outside links and buttons, which no fixed box holds
                         and whose address no link in a footer has: its name
  data-vault-top-logo    on the declared logo, and on a link that holds an
                         image, leads to the site's home and is not named as a
                         way back: 1 where it starts in the first screen and
                         comes before main, unless a header holds another such
  data-vault-heads       on a div or span drawn as a block, holding phrasing
                         text alone, outside a heading, label, control,
                         nav or element with a role, and followed by a
                         sibling holding text: 1
  data-vault-size-ratio  on that element: its font size over its sibling's
  data-vault-next-weight on that element: its sibling's font weight
  data-vault-next-style  on that element: its sibling's font style
  data-vault-heading     on each heading a screen reader is given, by its element
                         or role="heading": its level
  data-vault-headings    on the root: how many of those the page has
  data-vault-step-down   on a heading of the main content: its level less the
                         level of the heading before it, a page's h1 set above
                         the main content, and what follows it there, counted
                         as before its first
  data-vault-heading-levels on the root: how many levels the main content's
                         headings use, that h1 counted. The main content is
                         main, or with none the page outside its header, footer
                         and asides; a nav or dialog in it is left out
  data-vault-contents    on the root: 1 where one nav or list links to most of
                         the main content's sections, on the same page
  data-vault-heading-indents on a column with two or more heading levels: how
                         many different start edges its headings have, its
                         text's own edge and centred headings aside. A column
                         ends at an element set beside another, inset evenly
                         from both sides, or drawn as a box of its own
  data-vault-marker-size on a list item with a bullet or number, drawn by its
                         ::marker, typed into its ::before, or, a bullet
                         alone, typed in an element of its own, unless an icon
                         or a badge: the marker's font size over its text's
  data-vault-dot-size    on a list item with a drawn dot for its bullet, in place
                         of data-vault-marker-size: the dot's width over its
                         text's size. A drawn dot is an empty element, or an
                         empty ::before of the item or of an element inside it,
                         as wide as it is tall, filled or a round ring, at most
                         1.5 times its text's size and set before its text and
                         level with a line of it, with nothing drawn on it and
                         no box around it. A drawn dot, or a bullet typed in an
                         element of its own, is a list bullet only where every
                         item has one, in one colour or its text's; no line
                         joins them (a timeline); no item is a card; and not
                         every item opens on a time or holds a heading, picture
                         or control
  data-vault-marker-colour on either item: text where the marker's colour, a
                         drawn dot's being its fill's or its ring's, is its
                         item's text's or another grey of the page's plain
                         text, or a grey on a page with one text colour, its
                         quotes aside; link, status,
                         grey or accent by whose else it is; number-accent for
                         a number's accent
  data-vault-marker-place on an item with any marker: its list-style-position;
                         a typed one is inside where the item's second line
                         starts under it, else outside
  data-vault-indent      on a list whose markers sit outside: its text's start
                         edge from the edge around the list, in em of its text
  data-vault-indent-least, data-vault-indent-most  on that list: the range
                         vault.list-indent's lookup gives its widest marker, in
                         em; "letters" for a marker it gives no width
  data-vault-marker-room on a list with no indent, in place of
                         data-vault-indent: the space from its text to the
                         edge of the screen or of the box that holds it, in em
  data-vault-marker-width  on that list: how wide vault.list-indent's lookup
                         makes its widest marker, in em, or "letters"
  data-vault-item-gap-least, data-vault-item-gap-most  on a marked list in the
                         main content's running text, a list of links alone
                         aside: the narrowest and widest space between its
                         items, in em of its text
  data-vault-items-wrap  on that list: 1 where any item runs to a second line
                         of its own text, else 0
  data-vault-paragraph-gap  on that list, where the page spaces its paragraphs:
                         the space between two of them, in em of the list's text
  data-vault-icon-size   on an interface icon: its drawing's longer side, in
                         px. An interface icon is an svg, an svg file in a
                         control, label or list item, a glyph of an icon font
                         or a masked element of an icon class, at most 48 px,
                         no logo, many-coloured flag, avatar or chart legend key
                         (an svg at most 48 px with no viewBox or <use>, in no
                         control, its parent or grandparent, short of the body,
                         holding another)
  data-vault-label-share, data-vault-line-share  on an interface icon in no
                         tile with a label beside it: its size over the
                         label's text size, and over its line height; neither
                         where the icon is vault.icon-label-size's exception
                         for a label no allowed size fits
  data-vault-tile-off    on a filled or bordered box holding one icon alone,
                         beside text: how far its height is from the height of
                         that text, in px
  data-vault-label-off   on an icon or tile beside text: how far its middle is
                         from where vault.icon-label-place puts it, in em of
                         the text; a wrapped label takes its whole in a
                         banner, its first line where the icon leads a list
                         item or paragraph, and its nearest line or its whole
                         elsewhere, as in a control inside that item or
                         paragraph
  data-vault-lead-gap    on an avatar, or an icon or tile taller than a line of
                         its text, that leads its text: the gap to it, in px;
                         no icon that is only the list's nearest
  data-vault-lead-gaps   on the parent of like rows holding those: how many
                         different gaps they have, to the px
  data-vault-stroke-thinnest on an interface svg with stroked lines: its
                         thinnest, in px as drawn
  data-vault-stroke      on that svg, up to 24 px, dark, and beside no lighter
                         or heavier text: its median stroke, in px as drawn
  data-vault-stroke-least, data-vault-stroke-most  on that svg: the range
                         vault.icon-stroke's output gives its size
  data-vault-caps, data-vault-joins  on that svg: how its open lines end, round
                         or square, and how its corners join, round, bevel or
                         mitre, space-joined
  data-vault-fixed-fill, data-vault-fixed-stroke  on the element that sets it:
                         a colour in an interface icon that does not follow the
                         text's, unless the icon is a brand's or a file type's
  data-vault-icon-file   on such an icon drawn from an image file: 1
  data-vault-name-leads-to on a link a screen reader reads, where the page has
                         two or more: every address a link of its name leads
                         to, space-joined
  data-vault-new-tab     on a link whose target opens a tab or window: its name
  data-vault-new-tab-lang on that link: the language it is in, en where unset
  data-vault-sentence-links, data-vault-paragraph-links  on a block of running
                         text outside a nav that holds a link: the most links
                         one sentence of it holds, and how many it holds, a
                         footnote or citation mark and a link to a definition
                         aside, and links parted by bars, dots or space alone.
                         A block mostly links is a list of them, unless it ends
                         in a full stop or opens on a few words and no colon
  data-vault-external-mark on a text link to another site, a subdomain aside,
                         where the page marks any with an external-link icon:
                         "drawing" and a number for each different one, or
                         none. An icon is one by its name or glyph, or as a
                         drawing after the words that no link within the site
                         has
  data-vault-file-said   on a link to a file, by its address's extension or its
                         download attribute: the end of its name and the words
                         straight after it
  data-vault-file-format on that link: 1 where those name the file's format,
                         else 0
  data-vault-phone       on the link or element holding a phone number: the
                         number, "→" and the tel: address it leads to, or "no
                         phone link". A number is one by its plus sign, its
                         leading 0, its North American form or a word such as
                         "call" before it; a fax, WhatsApp, reference or
                         example number and one of under 7 digits is none
  data-vault-phone-same  on that element: 1 where each tel: address ends as its
                         number does, else 0
  data-vault-buttons     on a declared part's element: the drawn buttons it
                         holds
  data-vault-top-control on a declared part's element: 1 where its topmost
                         drawn descendant is a button, else 0
  data-vault-said        on a declared part's element: the accessible name
                         of the link or button holding it, else its own
  data-vault-link-name   on a declared part's element in or holding a link:
                         that link's accessible name
  data-vault-link-href   on that element: that link's address, resolved
  data-vault-link-site   on that element: 1 where that link's name holds the
                         site's name, from og:site_name or application-name,
                         else the title before its first separator; else 0
  data-vault-head-cols   on a declared part's table: its thead's th cells
                         with scope="col"; 0 with no thead
  data-vault-head-loose  on that table: its thead's td cells and th cells
                         without scope="col"
  data-vault-row-loose   on that table: its tbody th cells without
                         scope="row"
  data-vault-button-names on the root: every drawn button's name, " / "-joined
  data-vault-locks       on the root: each orientation the page's script asked
                         screen.orientation.lock() for while it loaded
  data-vault-turned      on the root, under orientation: how far most of the
                         page's text stands turned, where that is a quarter
                         turn from how it stands the other way round
  data-vault-shown-share on the root, under orientation: the letters drawn
                         over those drawn the other way round
  data-vault-turn-asked  on the root, under orientation: an English message,
                         generated content included, to turn the device to
                         landscape, portrait or sideways or that it works in
                         one of them, or, where it is not shown the other way
                         round, one to turn it at all or that names an
                         orientation, a mode or sideways
  data-vault-status      on the root, on the missing page: the HTTP status
  data-vault-jsonld      on a JSON-LD script: typed where it parses and every
                         item, or every item of an @graph, has an @type; else
                         what is wrong
  data-vault-loaded      on an og:image tag too: 1 or 0 as on an icon, or words
                         (so not judged) where an image on another host than
                         the page does not load; an image still loading after
                         IMAGE_WAIT_MS has not loaded
  data-vault-unlisted    on the root: 1 where the page is not meant to be found
                         by search or share: a robots noindex, or a drawn
                         current password, one-time code or card number field
                         outside
                         the header, footer, navigation, asides and dialogs
  data-vault-js-only     on the root: the head tags and h1 that scripts add
                         and the server does not send
  data-vault-canonical-moved  on the root: the canonical address as served and
                         as it stands, where scripts changed a served one

data-vault-js-only and data-vault-canonical-moved compare the page with the
HTML its server sends, which is read once with scripts off.

--parts is the building session's parts declaration, {"declared": {<part>:
<its CSS selector, or null>}} (design-round §1c); --part gives one
part's selector and wins. A part declared null, or not named, is one the
page has none of: it selects nothing, so a count of it is 0 and a line on its
attributes finds nothing to judge.

Each record id's finding is fail where any line misses in any block, else
not judged where any could not be compared, else pass, else no match. A record
that would pass is not judged where a load it has lines on left text unread.
Each miss names its block and width. DIR/dom.json holds every finding; an earlier
run's is deleted.

EXITS 0 no miss / 1 a miss (each printed) / 2 the arguments, the table or a
selector is wrong / 3 Playwright, its browser, numpy or Pillow is missing / 4 a page did not
render in time / 5 the browser refused the page / 6 a web face a page uses never
loaded, or a page that watches its scrolling never ends / 7 a call hung that would never return. Exits 0, 1 and 6 print on stdout;
the rest print on stderr.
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
import io  # noqa: E402
import re  # noqa: E402
import secrets  # noqa: E402
import urllib.parse  # noqa: E402

import siblings  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402


page_reading = siblings.load(HERE, "page-reading.py")
probe = siblings.load(HERE, "probe.py")
reveal = siblings.load(HERE, "scroll-reveal.py")
conditions = siblings.load(HERE, "conditions.py")
rule_table = siblings.load(HERE, "rule-table.py")
runner = siblings.load(HERE, "runner.py")
progress = siblings.load(HERE, "progress.py")
answers_file = siblings.load(HERE, "answers-file.py")
page_icons = siblings.load(HERE, "page-icons.py")

TABLE = os.path.join(HERE, "check-dom.table")
WIDTHS = (conditions.PHONE_WIDTH, conditions.DESKTOP_WIDTH)
EDGE = 1  # guess, #949
IMAGE_WAIT_MS = 10_000  # guess, #803
GREY_CHROMA = 0.05  # guess, #949
SAME_ROW = 0.5  # guess, #949
DOT_MOST = 1.5  # guess, #958
LINE_LONG = 4  # guess, #958
BULLET_EM = 0.63  # measured, #790
LIST_INDENT = {
    "bullet": BULLET_EM,
    "least": 1,
    "most": 2.5,
    "digit": 0.55,
    "point": 0.3,
    "spare": 0.75,
}
ICON_STROKES = [
    [12, 1, 1.5],
    [16, 1.5, 1.5],
    [18, 1.5, 1.75],
    [20, 1.5, 1.75],
    [24, 1.75, 2],
]
STROKE_SLACK = 0.1  # ruling:R947-1
# guess, #947
ICON_FACTS = {
    "leadMost": 96,
    "tileDeep": 3,
    "rowDeep": 4,
    "weights": {"regular": 400, "slack": 50},
    "lightInk": 0.5,
    "darkGround": 0.18,
    "cornerTurn": 40,
}
# guess, #960
LINK_FACTS = {
    "tail": 40,
    "cueReach": 30,
    "leadWords": 4,
    "sameDigits": 6,
    "leastDigits": 7,
    "leastAbroad": 8,
    "leastTrunk": 9,
    "mostTrunk": 12,
    "bareTrunk": [10, 11],
    "mostDigits": 15,
}
PAGE, RTL, MISSING = "page", "under rtl", "on missing page"
ORIENTED = "under orientation"
ORIENTATIONS = dict(
    [
        (WIDTHS[0], conditions.HEIGHTS[0]),
        (conditions.BANDS[1][1], conditions.HEIGHTS[1]),
        conditions.PHONE_ACROSS,
        (conditions.BANDS[2][1], conditions.HEIGHTS[2]),
    ]
)
DEFINE = re.compile(r"define (\$[\w-]+) = (.+)")
NAME = re.compile(r"\$[\w-]+")

Block = collections.namedtuple("Block", "load when rules")


TableError = rule_table.TableError


def parse(text):
    blocks, names = [], {}
    load, when, pending = PAGE, None, []

    def close():
        if pending:
            try:
                rules = probe.parse("\n".join(line for _, line in pending))
            except probe.TableError as exc:
                raise TableError(f"near line {pending[0][0]}: {exc}") from None
            blocks.append(Block(load, when, rules))
        pending.clear()

    for n, line in rule_table.lines(text):
        if line.startswith("define "):
            m = DEFINE.fullmatch(line)
            if not m:
                raise TableError(f"line {n}: define wants $NAME = TEXT: {line}")
            names[m.group(1)] = _expand(n, m.group(2), names)
            continue
        line = _expand(n, line, names)
        if line in (RTL, MISSING, ORIENTED, "end") or line.startswith("when "):
            close()
            load, when = (
                (PAGE if line == "end" or line.startswith("when ") else line),
                None,
            )
            if line.startswith("when "):
                when = _when(n, line[5:])
            continue
        pending.append((n, line))
    close()
    if not blocks:
        raise TableError("the table holds no rule")
    return blocks


def _expand(n, text, names):
    def name(m):
        if m.group(0) not in names:
            raise TableError(f"line {n}: {m.group(0)} is not defined above it")
        return names[m.group(0)]

    return NAME.sub(name, text)


def _when(n, text):
    try:
        return probe.parse(f"when | {text} | count | >= 1")[0]
    except probe.TableError as exc:
        raise TableError(f"line {n}: when wants a SELECTS: {exc}") from None


def part_names(rule):
    selects = [rule.select]
    if rule.must.ref and rule.must.ref.select:
        selects.append(rule.must.ref.select)
    return {s.value for s in selects if s.source == "part"}


LISTEN_JS = r"""
(() => {
  const heard = new WeakMap();
  const add = EventTarget.prototype.addEventListener;
  EventTarget.prototype.addEventListener = function (type, ...rest) {
    if (!heard.has(this)) heard.set(this, new Set());
    heard.get(this).add(String(type));
    return add.call(this, type, ...rest);
  };
  const read = (target, key) => {
    try { return target[key]; } catch (e) { return null; }
  };
  const locks = [];
  const turn = window.ScreenOrientation?.prototype;
  if (turn?.lock) {
    const lock = turn.lock;
    turn.lock = function (...way) {
      locks.push(String(way[0]));
      return lock.apply(this, way);
    };
  }
  window.__vaultLocks = () => locks.join(' ');
  window.__vaultHeard = (target) => {
    const types = new Set(heard.get(target) || []);
    for (const key in target) {
      if (key.startsWith('on') && typeof read(target, key) === 'function') types.add(key.slice(2));
    }
    return [...types].sort().join(' ');
  };
})();
"""

TURN_JS = r"""
() => {
  const NEAR = 5; // guess, #795: degrees
  const letters = {}, said = [];
  const turned = (cs) => {
    const m = new DOMMatrix(cs.transform === 'none' ? '' : cs.transform);
    const own = /^(-?[\d.e-]+)deg$/.exec(cs.rotate);
    return (Math.atan2(m.b, m.a) * 180) / Math.PI + (own ? Number(own[1]) : 0);
  };
  const quarter = (deg) => {
    const near = Math.round(deg / 90) * 90;
    return Math.abs(deg - near) <= NEAR ? ((near % 360) + 360) % 360 : 'askew';
  };
  const visit = (el, deg) => {
    const cs = getComputedStyle(el);
    if (cs.display === 'none' || Number(cs.opacity) === 0) return;
    const at = deg + turned(cs);
    const r = el.getBoundingClientRect();
    const seen = cs.visibility === 'visible' && (cs.display === 'contents' || (r.width > 1 && r.height > 1));
    if (seen) {
      let own = '';
      for (const n of el.childNodes) if (n.nodeType === 3) own += n.data;
      for (const side of ['::before', '::after']) {
        const made = /^"(.*)"$/s.exec(getComputedStyle(el, side).content);
        if (made) said.push(made[1]);
      }
      const count = (own.match(/\p{L}/gu) || []).length;
      if (count) {
        letters[quarter(at)] = (letters[quarter(at)] || 0) + count;
        said.push(el.textContent.trim().replace(/\s+/g, ' '));
      }
    }
    for (const c of el.children) if (!c.matches('script, style, noscript, template')) visit(c, at);
  };
  if (document.body) visit(document.documentElement, 0);
  return { letters, said };
}
"""
STAMP_ROOT_JS = r"""
(facts) => {
  for (const [name, value] of Object.entries(facts)) {
    if (value !== null) document.documentElement.setAttribute('data-vault-' + name, value);
  }
}
"""
DEVICE = r"(?:device|phone|tablet|screen|ipad|iphone|mobile)"
TURN = r"(?:rotate|turn|flip|tilt|switch|hold|use|view|change)"
WAY = r"(?:landscape|portrait)"
WORKS = r"(?:works?|runs|viewed|viewable|played|playable|enjoyed|supported)"
HELD_WAY = rf"{WAY}\b(?!\s+(?!mode|orientation|view|only|to\b|for\b)\w)"
HELD = rf"(?:in|to|into)\s+{HELD_WAY}"
# guess, #795
SIDEWAYS = re.compile(
    rf"\b{TURN}\b[^.!?]{{0,40}}\b(?:sideways\b|{HELD}|landscape\s+mode\b|{WAY}\s+orientation\b)"
    rf"|\b{WORKS}\b[^.!?]{{0,40}}\b{HELD}",
    re.I,
)
# guess, #795
ONE_WAY = re.compile(
    rf"\b(?:sideways\b|{HELD}|for\s+{HELD_WAY}|{WAY}\s+(?:mode|orientation|only)\b)",
    re.I,
)
# guess, #795
TURN_IT = re.compile(rf"\b(?:rotate|turn|flip|tilt)\b[^.!?]{{0,20}}\b{DEVICE}\b", re.I)
MESSAGE_CHARS = 200  # guess, #795
QUARTER_TURNS = (90, 270)

NAMES_JS = r"""
const nameHelpers = () => {
  const squash = (text) => text.replace(/\s+/g, ' ').trim();
  const labelOf = (el) => {
    const by = el.getAttribute('aria-labelledby');
    if (by) return squash(by.split(/\s+/).map((id) => (document.getElementById(id) || {}).textContent || '').join(' '));
    const label = squash(el.getAttribute('aria-label') || '');
    if (label) return label;
    return el.labels ? squash([...el.labels].map((l) => l.textContent).join(' ')) : '';
  };
  const boxed = (el) => (el.parentElement && getComputedStyle(el).display === 'contents' ? boxed(el.parentElement) : el);
  const isRead = (el) => boxed(el).checkVisibility({ visibilityProperty: true });
  const accessible = (el) => {
    const label = labelOf(el);
    if (label) return label;
    const said = [];
    const hidden = !isRead(el);
    const walk = (n) => {
      if (n.nodeType === Node.TEXT_NODE) return said.push(n.textContent);
      if (n.nodeType !== Node.ELEMENT_NODE || n.getAttribute('aria-hidden') === 'true' || !(hidden || isRead(n))) return;
      if (n.tagName === 'IMG') return said.push(n.getAttribute('alt') || '');
      if (n.tagName.toLowerCase() === 'svg') return said.push(n.getAttribute('aria-label') || (n.querySelector('title') || {}).textContent || '');
      n.childNodes.forEach(walk);
    };
    walk(el);
    return squash(said.join(' '));
  };
  return { squash, labelOf, accessible, isRead, boxed };
};
"""

STAMP_JS = (
    page_reading.CLIP_JS
    + NAMES_JS
    + page_icons.ICONS_JS
    + r"""
({ parts, logo, places, iconMeasures }) => {
  const round = (x) => Math.round(x * 10 ** places) / 10 ** places;
  const CONTROLS = 'button, [role=button], input[type=button], input[type=submit]';
"""
    + page_reading.LAID_OUT_JS
    + r"""  const drawn = laidOut;
  const root = document.documentElement;
  const locks = window.__vaultLocks?.();
  if (locks) root.setAttribute('data-vault-locks', locks);
  const set = (el, name, value) => el.setAttribute(`data-vault-${name}`, String(value));
  const { squash, labelOf, accessible } = nameHelpers();
  const name = (el) => accessible(el) || squash(el.value || '');

  const heard = window.__vaultHeard;
  if (heard) {
    const page = [heard(window), heard(document), heard(root)].join(' ').split(' ').filter(Boolean);
    if (page.length) set(root, 'listens', [...new Set(page)].sort().join(' '));
    for (const el of document.body.querySelectorAll('*')) {
      const types = heard(el);
      if (types) set(el, 'listens', types);
    }
  }

  for (const el of document.querySelectorAll('input, textarea')) {
    const paste = new ClipboardEvent('paste', { bubbles: true, cancelable: true, clipboardData: new DataTransfer() });
    if (!el.dispatchEvent(paste)) set(el, 'paste', 'blocked');
    if (el.value) set(el, 'value', el.value);
  }
  for (const a of document.querySelectorAll('a[href]')) set(a, 'href', a.href);
  for (const c of document.querySelectorAll(CONTROLS)) set(c, 'name', name(c));

  const SINGLE = new Set(['text', 'email', 'tel', 'url', 'search', 'password', 'number']);
  const single = (el) => el.tagName === 'INPUT' && SINGLE.has(el.type) && drawn(el);
  const asking = (el) => {
    if (el.tagName === 'SELECT' || el.tagName === 'TEXTAREA') return true;
    return el.tagName === 'INPUT' && !['hidden', 'submit', 'button', 'reset', 'image'].includes(el.type);
  };
  const searchForm = (form) => {
    if (form.getAttribute('role') === 'search' || form.closest('[role=search], search')) return true;
    const fields = [...form.elements].filter((f) => asking(f) && drawn(f));
    return fields.length > 0 && fields.every((f) => f.type === 'search');
  };
  let questions = 0;
  for (const form of document.querySelectorAll('form')) {
    const fields = [...form.querySelectorAll('input, select, textarea')].filter(single);
    fields.forEach((f, i) => set(f, 'field', i === fields.length - 1 ? 'last' : 'next'));
    const links = [...form.querySelectorAll('a, button')].filter(drawn).map((a) => [name(a), a.href || ''].filter(Boolean).join(' '));
    set(form, 'links', links.join(' / '));
    if (searchForm(form)) continue;
    const groups = new Set();
    for (const f of form.querySelectorAll('fieldset, input, select, textarea')) {
      if (!drawn(f)) continue;
      const outer = f.parentElement && f.parentElement.closest('fieldset');
      if (outer && form.contains(outer)) continue;
      if (f.tagName === 'FIELDSET') { questions += 1; continue; }
      if (!asking(f)) continue;
      if ((f.type === 'radio' || f.type === 'checkbox') && f.name) {
        if (groups.has(f.name)) continue;
        groups.add(f.name);
      }
      questions += 1;
    }
  }
  set(root, 'questions', questions);

  const pageIcons = iconHelpers(iconMeasures);
  const icons = pageIcons.all;
  for (const el of icons) {
    set(el, 'icon-name', pageIcons.nameOf(el));
    let m = new DOMMatrix(), flipped = false;
    for (let at = el; at && at !== root; at = at.parentElement) {
      const cs = getComputedStyle(at);
      if (cs.transform && cs.transform !== 'none') m = new DOMMatrix(cs.transform).multiply(m);
      if (cs.scale && cs.scale !== 'none') {
        const [sx, sy = sx] = cs.scale.split(/\s+/).map(Number);
        if (sx * sy < 0) flipped = !flipped;
      }
    }
    if (m.a * m.d - m.b * m.c < 0) flipped = !flipped;
    set(el, 'mirrored', flipped ? 1 : 0);
    if (pageIcons.isSvg(el)) {
      const scales = pageIcons.strokesOf(el).map(({ scale }) => scale);
      if (scales.length) {
        scales.sort((x, y) => x - y);
        set(el, 'stroke-scale', round(scales[Math.floor(scales.length / 2)]));
      }
      if (el.closest('nav, [role=navigation], [role=tablist]')) set(el, 'ink-want', 1);
    }
  }
  for (const button of document.querySelectorAll(CONTROLS)) {
    if (!drawn(button)) continue;
    const held = icons.filter((i) => button.contains(i) && i !== button);
    if (held.length !== 1) continue;
    const icon = held[0];
    const range = document.createRange();
    const boxes = [];
    const walk = document.createTreeWalker(button, NodeFilter.SHOW_TEXT);
    for (let t = walk.nextNode(); t; t = walk.nextNode()) {
      if (!t.textContent.trim() || icon.contains(t)) continue;
      range.selectNodeContents(t);
      boxes.push(...range.getClientRects());
    }
    if (!boxes.length) continue;
    const textX = boxes.reduce((s, b) => s + b.left + b.width / 2, 0) / boxes.length;
    const r = icon.getBoundingClientRect();
    const left = r.left + r.width / 2 < textX;
    const rtl = getComputedStyle(button).direction === 'rtl';
    set(button, 'side', left !== rtl ? 'before' : 'after');
    set(button, 'side-icon', icon.getAttribute('data-vault-icon-name'));
  }

  for (const p of document.querySelectorAll('progress')) {
    const label = labelOf(p);
    if (label) set(p, 'label', label);
  }
  for (const el of document.querySelectorAll('pre, pre *, code, code *')) {
    if (el.closest('[aria-hidden=true]')) continue;
    for (const pseudo of ['::before', '::after']) {
      const content = getComputedStyle(el, pseudo).content;
      if (/counter\(/.test(content)) set(el, 'counter', content);
    }
  }

  const KEEPS = new Set(['pre', 'pre-wrap', 'break-spaces']);
  const shown = { ' ': '\u2420', '\t': '\u2409', '\n': '\u2424' };
  for (const el of document.body.querySelectorAll('*')) {
    if (!KEEPS.has(getComputedStyle(el).whiteSpace)) continue;
    const outer = el.parentElement && KEEPS.has(getComputedStyle(el.parentElement).whiteSpace);
    if (!outer && el.textContent.trim()) set(el, 'spaced-text', el.textContent.replace(/[ \t\n]/g, (c) => shown[c]));
  }

  const lines = [[]];
  const readLines = (n) => {
    if (n.nodeType === Node.TEXT_NODE) return lines[lines.length - 1].push(n);
    if (n.nodeType !== Node.ELEMENT_NODE) return;
    const { display } = getComputedStyle(n);
    if (display === 'none') return;
    const boxes = /flex|grid/.test(getComputedStyle(n.parentElement).display);
    const inSentence = boxes && [...n.parentElement.childNodes].some((c) => c.nodeType === Node.TEXT_NODE && c.textContent.trim());
    const breaks = n.tagName === 'BR' || !(inSentence || /^(inline|contents)/.test(display));
    if (breaks) lines.push([]);
    n.childNodes.forEach(readLines);
    if (breaks) lines.push([]);
  };
  readLines(document.body);
  const inFixed = (el) => {
    for (let at = el; at; at = at.parentElement) if (getComputedStyle(at).position === 'fixed') return true;
    return false;
  };
  const inFooters = new Set([...document.querySelectorAll('footer a[href]')].map((a) => a.href));
  const elsewhere = (a) => a instanceof HTMLAnchorElement && a.href.split('#')[0] !== location.href.split('#')[0];
  const range = document.createRange();
  for (const line of lines) {
    const held = line.filter((t) => t.textContent.trim());
    if (!held.length) continue;
    const text = squash(line.map((t) => t.textContent).join(''));
    if (/\d{4}/.test(text)) {
      range.setStart(held[0], 0);
      range.setEnd(held[held.length - 1], 0);
      const at = range.commonAncestorContainer;
      const holder = at.nodeType === Node.TEXT_NODE ? at.parentElement : at;
      const before = holder.getAttribute('data-vault-dated');
      set(holder, 'dated', before ? `${before} \u2424 ${text}` : text);
    }
    if (held.some((t) => /\p{L}/u.test(t.textContent) && !t.parentElement.closest('a, button'))) continue;
    for (const t of held) {
      const link = t.parentElement.closest('a[href]');
      if (link && elsewhere(link) && !inFixed(link) && !inFooters.has(link.href)) set(link, 'lone-link', accessible(link));
    }
  }

  const mains = [...document.querySelectorAll('main, [role=main i]')].filter(drawn);
  const folder = new URL('.', location.href).pathname;
  const home = (a) => {
    if (a.origin !== location.origin || a.search || a.hash) return false;
    const path = a.pathname.replace(/index\.html?$/, '');
    return path === '/' || /^\/[a-z]{2}(-[a-z]{2})?\/?$/i.test(path) || (location.protocol === 'file:' && path === folder);
  };
  const logos = logo ? [...document.querySelectorAll(logo)] : [];
  const homeImages = [...document.querySelectorAll('a[href]')]
    .filter((a) => home(a) && a.querySelector('img, svg') && !/\bback\b/i.test(accessible(a)) && !logos.some((l) => l.contains(a) || a.contains(l)));
  const candidates = [...logos, ...homeImages];
  for (const el of candidates.some((c) => c.closest('header') && drawn(c)) ? [] : candidates) {
    const first = el.getBoundingClientRect().top + scrollY < innerHeight;  // ruling:R878-3
    const leads = mains.every((m) => m.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_PRECEDING);  // ruling:R878-3
    if (first && leads) set(el, 'top-logo', 1);
  }

  const PHRASING = 'br, b, strong, i, em, span, a, small, sup, sub, abbr, cite, q, mark';
  const HOLDERS = 'h1, h2, h3, h4, h5, h6, [role], label, legend, caption, summary, th, dt, button, a, nav, pre, code';
  for (const el of document.body.querySelectorAll('div, span')) {
    if (el.closest(HOLDERS) || !drawn(el) || !/block|flex|grid/.test(getComputedStyle(el).display)) continue;
    if (!el.textContent.trim() || [...el.querySelectorAll('*')].some((d) => !d.matches(PHRASING))) continue;
    const next = el.nextElementSibling;
    if (!next || !drawn(next) || !next.textContent.trim()) continue;
    const own = getComputedStyle(el), after = getComputedStyle(next);
    set(el, 'heads', 1);
    set(el, 'size-ratio', round(parseFloat(own.fontSize) / parseFloat(after.fontSize)));
    set(el, 'next-weight', after.fontWeight);
    set(el, 'next-style', after.fontStyle);
  }

  const meta = document.querySelector('meta[property="og:site_name" i], meta[name=application-name i]');
  const site = squash((meta && meta.content) || document.title.split(/\s+[|\u2013\u2014-]\s+|:\s/)[0] || '');
  const controls = (el) => [...el.querySelectorAll(CONTROLS)].filter(drawn);
  for (const selector of parts) {
    for (const part of document.querySelectorAll(selector)) {
      set(part, 'buttons', controls(part).length);
      let top = null;
      for (const d of part.querySelectorAll('*')) {
        if (!drawn(d) || d.children.length && !d.matches('button, [role=button]')) continue;
        const y = d.getBoundingClientRect().top;
        if (!top || y < top.y) top = { el: d, y };
      }
      set(part, 'top-control', top && top.el.closest('button, [role=button]') && part.contains(top.el.closest('button, [role=button]')) ? 1 : 0);
      set(part, 'said', accessible(part.closest('a[href], button, [role=button]') || part));
      const link = part.closest('a[href]') || part.querySelector('a[href]');
      if (link) {
        const said = accessible(link);
        set(part, 'link-name', said);
        set(part, 'link-href', link.href);
        set(part, 'link-site', site && said.toLowerCase().includes(site.toLowerCase()) ? 1 : 0);
      }
      if (part.tagName === 'TABLE') {
        const head = part.tHead;
        set(part, 'head-cols', head ? head.querySelectorAll('th[scope=col i]').length : 0);
        set(part, 'head-loose', head ? head.querySelectorAll('td, th:not([scope=col i])').length : 0);
        set(part, 'row-loose', [...part.tBodies].reduce((n, b) => n + b.querySelectorAll('th:not([scope=row i])').length, 0));
      }
    }
  }
  set(root, 'button-names', controls(document.body).map(name).join(' / '));
}
"""
)

IMAGES_JS = r"""
async (waitMs) => {
  const load = (src) => new Promise((done) => {
    if (!src) return done(null);
    const img = new Image();
    img.onload = () => done(img);
    img.onerror = () => done(null);
    setTimeout(() => done(null), waitMs);
    img.src = src;
  });
  const icons = [...document.querySelectorAll('link[rel~=icon i], link[rel~=apple-touch-icon i]')].map(async (link) => {
    const img = await load(link.href);
    link.setAttribute('data-vault-loaded', img ? '1' : '0');
    if (img) link.setAttribute('data-vault-size', `${img.naturalWidth}x${img.naturalHeight}`);
  });
  const shares = [...document.querySelectorAll('meta[property="og:image" i]')].map(async (tag) => {
    const named = (tag.getAttribute('content') || '').trim();
    const url = named ? URL.parse(named, document.baseURI) : null;
    const img = await load(url && url.href);
    const elsewhere = url && /^https?:$/.test(url.protocol) && url.host !== location.host;
    tag.setAttribute('data-vault-loaded', img ? '1' : elsewhere ? 'not loaded from another host' : '0');
  });
  await Promise.all([...icons, ...shares]);
}
"""

HEAD_FACTS_JS = r"""
() => {
  const all = (selector) => [...document.querySelectorAll(selector)];
  const filled = (selector) => all(selector).some((el) => (el.getAttribute('content') || '').trim());
  const has = {
    h1: all('h1').some((el) => el.textContent.trim() || el.querySelector('img[alt]:not([alt=""]), [aria-label]')),
    title: !!document.title.trim(),
    'meta description': filled('meta[name=description i]'),
  };
  for (const tag of ['og:title', 'og:type', 'og:image', 'og:url']) has[tag] = filled(`meta[property="${tag}" i]`);
  return { has, canonical: all('link[rel~=canonical i]').map((el) => el.getAttribute('href') || '') };
}
"""

HEAD_JS = r"""
({ served, live }) => {
  const root = document.documentElement;
  const all = (selector) => [...document.querySelectorAll(selector)];
  const noindex = all('meta[name=robots i], meta[name=googlebot i]').some((el) => el.content.split(',').some((d) => ['noindex', 'none'].includes(d.trim().toLowerCase())));
  const secret = all('input[type=password i], [autocomplete~=current-password i], [autocomplete~=one-time-code i], [autocomplete~=cc-number i]')
    .some((el) => !el.closest('header, nav, aside, footer, dialog, [role=dialog]') && el.checkVisibility({ opacityProperty: true, visibilityProperty: true }));
  if (noindex || secret) root.setAttribute('data-vault-unlisted', '1');
  const late = Object.keys(live.has).filter((what) => live.has[what] && !served.has[what]);
  if (late.length) root.setAttribute('data-vault-js-only', late.join(', '));
  const said = (hrefs) => hrefs.join(' and ') || 'none';
  if (served.canonical.length && said(served.canonical) !== said(live.canonical))
    root.setAttribute('data-vault-canonical-moved', `served ${said(served.canonical)}, now ${said(live.canonical)}`);
  const typed = (data) => {
    const top = Array.isArray(data) ? data : [data];
    const items = top.flatMap((node) => (node && node['@graph'] !== undefined ? [node['@graph']].flat() : [node]));
    return items.length > 0 && items.every((node) => node && typeof node === 'object' && [node['@type']].flat().every((t) => typeof t === 'string' && t.trim()));
  };
  for (const script of all('script[type="application/ld+json" i]')) {
    let verdict;
    try { verdict = typed(JSON.parse(script.textContent)) ? 'typed' : 'an item has no @type'; } catch { verdict = 'does not parse'; }
    script.setAttribute('data-vault-jsonld', verdict);
  }
}
"""

INK_LEAD_JS = r"""
(places) => {
  const round = (x) => Math.round(x * 10 ** places) / 10 ** places;
  const current = '[aria-current]:not([aria-current=false i]), [role=tab][aria-selected=true i]';
  for (const icon of document.querySelectorAll('[data-vault-ink]')) {
    const item = icon.closest(current);
    const set = item && item.closest('nav, [role=navigation], [role=tablist]');
    if (!set) continue;
    const others = [...set.querySelectorAll('[data-vault-ink]')]
      .filter((o) => !o.closest(current))
      .map((o) => parseFloat(o.getAttribute('data-vault-ink')))
      .sort((x, y) => x - y);
    if (!others.length) continue;
    const mid = others.length % 2 ? others[(others.length - 1) / 2] : (others[others.length / 2 - 1] + others[others.length / 2]) / 2;
    if (mid > 0) icon.setAttribute('data-vault-ink-lead', round(parseFloat(icon.getAttribute('data-vault-ink')) / mid));
  }
}
"""

MARKER_COLOURS_JS = (
    probe.RGBA_JS
    + r"""
() => {
  const drawn = [...document.querySelectorAll('li')].flatMap((li) => {
    const before = getComputedStyle(li, '::before');
    return [getComputedStyle(li, '::marker').color, before.color, before.backgroundColor, before.borderTopColor,
      ...[...li.querySelectorAll('*')].flatMap((el) => [getComputedStyle(el), getComputedStyle(el, '::before')]
        .flatMap((cs) => [cs.color, cs.backgroundColor, cs.borderTopColor]))];
  });
  return Object.fromEntries([...new Set(drawn)].map((colour) => [colour, rgba(colour)]));
}
"""
)

PAGE_JS = (
    page_reading.CLIP_JS
    + r"""
const pageHelpers = ({ places }) => {
  const round = (x, to = places) => Math.round(x * 10 ** to) / 10 ** to;
  const EM_PLACES = 2;
  const root = document.documentElement;
  const css = (el, side) => getComputedStyle(el, side);
  const box = (el) => el.getBoundingClientRect();
  const px = (value) => parseFloat(value) || 0;
  const set = (el, name, value) => el.setAttribute(`data-vault-${name}`, String(value));
  const { clippedAway } = clipTests({ flatHides: false });
"""
    + page_reading.LAID_OUT_JS
    + r"""  const drawn = (el) => laidOut(el) && !clippedAway(el);
  const isRtl = (el) => css(el).direction === 'rtl';
  const range = document.createRange();
  const textNodes = (el, skip) => {
    const out = [];
    const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    for (let t = walk.nextNode(); t; t = walk.nextNode()) {
      const inner = skip && t.parentElement.closest(skip);
      if (/\S/.test(t.data) && !(inner && inner !== el && el.contains(inner)) && drawn(t.parentElement)) out.push(t);
    }
    return out;
  };
  const rectsOf = (nodes) => nodes.flatMap((t) => { range.selectNodeContents(t); return [...range.getClientRects()]; }).filter((r) => r.width > 0);
  const lettersBy = (nodes, key) => {
    const sums = new Map();
    for (const t of nodes) sums.set(key(t), (sums.get(key(t)) || 0) + t.data.trim().length);
    return sums;
  };
  const most = (sums) => [...sums].reduce((a, b) => (b[1] > a[1] ? b : a), [null, 0])[0];

  const NAV = 'nav, [role=navigation]';
  const DIALOG = 'dialog, [role=dialog], [role=alertdialog]';
  const ASIDE = 'aside, [role=complementary]';
  const HEADER_OR_FOOTER = 'header, footer, [role=banner], [role=contentinfo]';
  const main = document.querySelector('main, [role=main]');
  const inMain = (el) => {
    if (el.closest(`${NAV}, ${DIALOG}`)) return false;
    if (main) return main.contains(el);
    if (el.closest(ASIDE)) return false;
    const mark = el.closest(HEADER_OR_FOOTER);
    return !mark || !!mark.parentElement.closest('article, section');
  };
  const transparent = (colour) => /^rgba\(.*,\s*0\)$|\/\s*0\)$/.test(colour) || colour === 'transparent';
  const filled = (cs) => !transparent(cs.backgroundColor) || ['Left', 'Right'].some((s) => px(cs[`border${s}Width`]) > 0 && !transparent(cs[`border${s}Color`]));
  const boxed = (el) => filled(css(el)) || css(el).boxShadow !== 'none';
  const contentEdges = (el) => {
    const r = box(el), cs = css(el);
    return { left: r.left + px(cs.borderLeftWidth) + px(cs.paddingLeft), right: r.right - px(cs.borderRightWidth) - px(cs.paddingRight) };
  };
  return { round, EM_PLACES, root, css, box, px, set, drawn, isRtl, textNodes, rectsOf, lettersBy, most, NAV, DIALOG, ASIDE, main, inMain, transparent, filled, boxed, contentEdges };
};
"""
)

HEADINGS_JS = (
    PAGE_JS
    + r"""
(options) => {
  const EDGE = options.edge;
  const { root, css, box, px, set, drawn, isRtl, most, NAV, DIALOG, ASIDE, main, inMain, boxed, contentEdges } = pageHelpers(options);
  const levelOf = (el) => {
    const role = (el.getAttribute('role') || '').trim().toLowerCase();
    const own = /^H([1-6])$/.exec(el.tagName);
    if (role && role !== 'heading') return null;
    const given = parseInt(el.getAttribute('aria-level'), 10);
    if (given > 0) return given;
    // ARIA gives a heading with no aria-level level 2: https://www.w3.org/TR/wai-aria-1.2/#heading
    return own ? Number(own[1]) : 2;
  };
  const announced = (el) => el.checkVisibility({ visibilityProperty: true }) && !el.closest('[aria-hidden=true], [inert]');
  const headings = [...document.querySelectorAll('h1, h2, h3, h4, h5, h6, [role=heading]')]
    .filter(announced).map((el) => ({ el, level: levelOf(el) })).filter((h) => h.level !== null);
  for (const { el, level } of headings) set(el, 'heading', level);
  if (headings.length) set(root, 'headings', headings.length);
  const content = headings.filter((h) => inMain(h.el));
  const comesBefore = (a, b) => !!(a.compareDocumentPosition(b) & Node.DOCUMENT_POSITION_FOLLOWING);
  const ahead = content.some((h) => h.level === 1) || !content.length ? []
    : headings.filter((h) => !h.el.closest(`${NAV}, ${DIALOG}, ${ASIDE}`) && comesBefore(h.el, content[0].el));
  const h1At = ahead.findLastIndex((h) => h.level === 1);
  const above = h1At < 0 ? [] : ahead.slice(h1At);
  const outline = [...above, ...content];
  for (let i = Math.max(above.length, 1); i < outline.length; i++) set(outline[i].el, 'step-down', outline[i].level - outline[i - 1].level);
  if (content.length) set(root, 'heading-levels', new Set([...above.slice(0, 1), ...content].map((h) => h.level)).size);

  const under = content.filter((h) => h.level > 1);
  const top = Math.min(...under.map((h) => h.level));
  const sections = under.filter((h) => h.level === top).map((h) => h.el);
  const targetOf = (a) => {
    if (!(a instanceof HTMLAnchorElement) || a.href.split('#')[0] !== location.href.split('#')[0] || a.hash.length < 2) return null;
    try { return document.getElementById(decodeURIComponent(a.hash.slice(1))); } catch (e) { return null; }
  };
  const headed = (target) => sections.find((h) => h.contains(target) || target.nextElementSibling === h) ?? sections.find((h) => target.contains(h));
  const isContents = (holder) => {
    const linked = new Set([...holder.querySelectorAll('a[href*="#"]')].map(targetOf).filter(Boolean).map(headed).filter(Boolean));
    return linked.size >= 2 && linked.size * 2 > sections.length;
  };
  if ([...document.querySelectorAll(`${NAV}, ul, ol`)].some(isContents)) set(root, 'contents', 1);

  const HOLDER = 'li, dd, td, th, figure, blockquote, details, aside';
  const beside = (el) => {
    const a = box(el);
    return [...el.parentElement.children].some((o) => {
      if (o === el || !drawn(o)) return false;
      const b = box(o);
      return Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > EDGE && (a.right <= b.left + EDGE || b.right <= a.left + EDGE);
    });
  };
  const evenlyInset = (inner, el) => {
    const around = contentEdges(el.parentElement);
    const before = inner.left - around.left, after = around.right - inner.right;
    return before > EDGE && Math.abs(before - after) <= EDGE;
  };
  const columnOf = (heading) => {
    let at = heading.parentElement;
    while (at !== document.body && at !== main) {
      const cs = css(at);
      if (at.matches(HOLDER) || (cs.display !== 'contents'
        && (boxed(at) || /absolute|fixed/.test(cs.position) || cs.float !== 'none' || evenlyInset(contentEdges(at), at) || beside(at)))) break;
      at = at.parentElement;
    }
    return at;
  };
  const centred = (el) => /center/.test(css(el).textAlign) || evenlyInset(box(el), el);
  const startOf = (el) => {
    const { left, right } = contentEdges(beside(el) ? el.parentElement : el), indent = px(css(el).textIndent);
    return isRtl(el) ? -(right - indent) : left + indent;
  };
  const columns = new Map();
  for (const h of headings) {
    if (!drawn(h.el) || !inMain(h.el)) continue;
    const column = columnOf(h.el);
    if (!columns.has(column)) columns.set(column, []);
    columns.get(column).push(h);
  }
  for (const [column, all] of columns) {
    const held = all.filter((h) => !centred(h.el));
    if (new Set(held.map((h) => h.level)).size < 2) continue;
    const texts = [...column.querySelectorAll('p')].filter((p) => drawn(p) && columnOf(p) === column && !centred(p));
    const lengths = new Map();
    const near = (edges, at) => edges.find((e) => Math.abs(e - at) <= EDGE);
    for (const p of texts) {
      const at = startOf(p) - px(css(p).textIndent);
      const key = near([...lengths.keys()], at) ?? at;
      lengths.set(key, (lengths.get(key) || 0) + p.textContent.trim().length);
    }
    const starts = held.map((h) => startOf(h.el));
    const text = lengths.size ? most(lengths) : Math.min(...starts);
    const others = [];
    for (const at of starts) if (Math.abs(at - text) > EDGE && near(others, at) === undefined) others.push(at);
    set(column, 'heading-indents', others.length);
  }
}
"""
)

LISTS_JS = (
    PAGE_JS
    + r"""
({ greys, sameRow, indents, dotMost, lineLong, ...options }) => {
  const EDGE = options.edge;
  const { round, EM_PLACES, root, css, box, px, set, drawn, isRtl, textNodes, rectsOf, lettersBy, most, inMain, transparent, filled, boxed, contentEdges } = pageHelpers(options);
  const BULLET = /^[\s\u2022\u00b7\u25cf\u25e6\u25cb\u25aa\u25ab\u25a0\u25a1\u2023\u2043\u2013\u2014*-]+$/;
  const NAMED_BULLET = /^(disc|circle|square|disclosure-(open|closed))$/;
  const quoted = /"((?:[^"\\]|\\.)*)"/g;
  const seen = (text) => text.replace(/[\u200b-\u200d\u2060\ufeff]/g, '');
  const stringOf = (content) => seen([...content.matchAll(quoted)].map((m) => m[1]).join(''));
  const unspoken = (content) => content.replace(/\s\/\s*"(?:[^"\\]|\\.)*"\s*$/, '');
  const ordinals = new Map();
  const itemsOf = (list) => [...list.children].filter((c) => c.tagName === 'LI');
  const ordinalOf = (li) => {
    const list = li.parentElement;
    if (!ordinals.has(list)) {
      const items = itemsOf(list), back = list.tagName === 'OL' && list.reversed;
      let n = list.tagName === 'OL' ? (list.hasAttribute('start') ? list.start : back ? items.length : 1) : 1;
      const found = new Map();
      for (const item of items) {
        if (item.hasAttribute('value')) n = item.value;
        found.set(item, n);
        n += back ? -1 : 1;
      }
      ordinals.set(list, found);
    }
    return ordinals.get(list).get(li) ?? 1;
  };
  const numbered = (content, li) => {
    if (/counters?\([^)]*,\s*(?!decimal\s*\))[a-z-]+\s*\)/.test(content)) return null;
    return content.replace(/counters\([\w-]+,\s*"([^"]*)"[^)]*\)|counter\([^)]*\)|"((?:[^"\\]|\\.)*)"/g, (whole, between, said) => {
      if (said !== undefined) return said;
      if (between === undefined) return String(ordinalOf(li));
      const chain = [];
      for (let at = li; at; at = at.parentElement.closest('li')) chain.unshift(ordinalOf(at));
      return chain.join(between);
    }).replace(/\s+/g, '');
  };
  const markerIn = (content, li) => {
    const shown = unspoken(content);
    if (/url\(|gradient\(|image-set\(/.test(shown)) return { kind: 'icon' };
    if (/counters?\(/.test(shown)) return { kind: 'number', text: numbered(shown, li) };
    const said = stringOf(shown);
    if (!said.trim()) return null;
    if (/^\s*\d[\d.]*\)?\s*$/.test(said)) return { kind: 'number', text: said.trim() };
    if (/[\p{L}\p{N}]/u.test(said)) return null;
    return { kind: BULLET.test(said) ? 'bullet' : 'icon' };
  };
  const nativeMarker = (li) => {
    const cs = css(li), content = css(li, '::marker').content;
    if (cs.display !== 'list-item' || content === 'none') return null;
    const drawnBy = (found) => found && { ...found, style: css(li, '::marker'), place: cs.listStylePosition };
    if (content !== 'normal') return drawnBy(markerIn(content, li));
    if (cs.listStyleImage !== 'none') return drawnBy({ kind: 'icon' });
    const type = cs.listStyleType;
    if (type === 'none') return null;
    if (NAMED_BULLET.test(type)) return drawnBy({ kind: 'bullet' });
    if (/^"/.test(type)) return drawnBy(markerIn(type, li));
    const n = String(ordinalOf(li));
    if (type === 'decimal') return drawnBy({ kind: 'number', text: `${n}.` });
    if (type === 'decimal-leading-zero') return drawnBy({ kind: 'number', text: `${n.padStart(2, '0')}.` });
    return drawnBy({ kind: 'number', text: null });
  };
  const shows = (cs) => !/^(none|normal)$/.test(cs.content) && cs.display !== 'none' && cs.visibility === 'visible' && cs.opacity !== '0';
  const madeMarker = (holder, cs) => {
    const badge = !transparent(cs.backgroundColor) || cs.backgroundImage !== 'none' || px(cs.borderTopWidth) > 0 || cs.maskImage !== 'none';
    const start = isRtl(holder) ? 'Right' : 'Left';
    const hung = /absolute|fixed/.test(cs.position) || cs.float !== 'none' || px(cs[`margin${start}`]) < 0 || px(css(holder).textIndent) < 0;
    const apart = /flex|grid/.test(css(holder).display);
    return { kind: badge ? 'icon' : 'bullet', style: cs, place: hung || apart || linesIn(holder) < 2 ? 'outside' : 'inside', indentByText: apart && !hung };
  };
  const typedMarker = (li) => {
    const cs = css(li, '::before');
    if (!shows(cs)) return null;
    const found = markerIn(cs.content, li);
    if (!found) return null;
    const made = madeMarker(li, cs);
    return { ...found, ...made, kind: made.kind === 'icon' ? 'icon' : found.kind };
  };

  const isClear = (li, lines, { left, right }) => lines.every((r) => (isRtl(li) ? r.right <= left + EDGE : r.left >= right - EDGE));
  const spanBullet = (li) => {
    const [first, ...rest] = textNodes(li, 'ul, ol'), el = first?.parentElement;
    return rest.length && el !== li && BULLET.test(first.data) && !/\*/.test(first.data) && el.textContent.trim() === first.data.trim() ? first : null;
  };

  const pseudoBox = (el, side) => {
    const cs = css(el, side);
    if (!shows(cs)) return null;
    const outer = (length, ...sides) => px(cs[length]) + (cs.boxSizing === 'border-box' ? 0 : sides.reduce((sum, s) => sum + px(cs[`border${s}Width`]) + px(cs[`padding${s}`]), 0));
    const width = outer('width', 'Left', 'Right'), height = outer('height', 'Top', 'Bottom');
    const moved = new DOMMatrix(cs.transform);
    if (/absolute|fixed/.test(cs.position)) {
      let holder = el;
      while (holder !== root && css(holder).position === 'static' && css(holder).transform === 'none') holder = holder.parentElement;
      const r = box(holder);
      const left = r.left + holder.clientLeft + px(cs.left) + px(cs.marginLeft) + moved.m41;
      const top = r.top + holder.clientTop + px(cs.top) + px(cs.marginTop) + moved.m42;
      return { cs, width, height, left, right: left + width, top, bottom: top + height, lifted: true };
    }
    const edges = contentEdges(el), rtl = isRtl(el), indent = px(css(el).textIndent);
    const atRight = cs.float === 'none' ? rtl : cs.float === 'right';
    const left = (atRight ? edges.right - px(cs.marginRight) - indent - width : edges.left + px(cs.marginLeft) + indent) + (cs.position === 'relative' ? px(cs.left) : 0) + moved.m41;
    const inset = (way) => px(css(el)[`border${way}Width`]) + px(css(el)[`padding${way}`]);
    const top = side === '::before' ? box(el).top + inset('Top') : box(el).bottom - inset('Bottom') - height;
    return { cs, width, height, left, right: left + width, top, bottom: top + height, lifted: false };
  };
  const elementBox = (el) => {
    const { width, height, left, right, top, bottom } = box(el);
    return { cs: css(el), width, height, left, right, top, bottom, lifted: true };
  };
  const isHollow = (el) => el instanceof HTMLElement && !el.tagName.includes('-') && !el.childElementCount && !seen(el.textContent).trim() && drawn(el);
  const partsOf = (li) => [li, ...[...li.querySelectorAll('*')].filter((el) => el.closest('ul, ol') === li.parentElement
    && el.checkVisibility({ opacityProperty: true, visibilityProperty: true }))];
  const saidBy = (cs) => (/^"/.test(cs.content) ? stringOf(unspoken(cs.content)).trim() : null);
  const isPainted = ({ cs }) => {
    const { m11, m22 } = new DOMMatrix(cs.transform);
    return m11 !== 0 && m22 !== 0 && (filled(cs) || cs.backgroundImage !== 'none' || cs.maskImage !== 'none' || (!/^(none|normal)$/.test(cs.content) && saidBy(cs) !== ''));
  };
  const marksIn = (li) => partsOf(li).flatMap((el) => [
    { el, side: '::before', at: pseudoBox(el, '::before') },
    { el, side: '::after', at: pseudoBox(el, '::after') },
    ...(isHollow(el) ? [{ el, side: null, at: elementBox(el) }] : []),
  ]).filter((mark) => mark.at);
  const isRinged = (cs) => px(cs.borderTopWidth) > 0 && !transparent(cs.borderTopColor);
  const dotColour = (cs) => (isRinged(cs) ? cs.borderTopColor : cs.backgroundColor);
  const isPlainDot = ({ el, side, at: { cs, width, height } }, size) => {
    if (side === '::after' || (side && saidBy(cs) !== '')) return false;
    const corner = cs.borderTopLeftRadius;
    const round = /%/.test(corner) ? px(corner) >= 50 : px(corner) >= width / 2 - EDGE;
    if (transparent(dotColour(cs)) || (isRinged(cs) && !round)) return false;
    if ([cs.backgroundImage, cs.maskImage, cs.clipPath].some((v) => v !== 'none')) return false;
    return width > 0 && Math.abs(width - height) <= EDGE && width <= size * dotMost
      && (side || ['::before', '::after'].every((s) => { const own = pseudoBox(el, s); return !own || (saidBy(own.cs) === '' && !(own.width && own.height)); }));
  };
  const hasGround = (el) => boxed(el) || css(el).backgroundImage !== 'none';
  const isInBox = (li, { el, side }) => {
    for (let around = side ? el : el.parentElement; around !== li; around = around.parentElement) if (hasGround(around)) return true;
    return false;
  };
  const linesOf = (li, nodes) => {
    const { left, right } = box(li);
    return rectsOf(nodes).filter((r) => r.right > left && r.left < right);
  };
  const drawnDot = (li) => {
    const texts = textNodes(li, 'ul, ol').filter((t) => seen(t.data).trim()), words = texts[0], lines = linesOf(li, texts), line = words && rectsOf([words])[0];
    if (!line) return null;
    const size = sizeOf(words), marks = marksIn(li);
    const middleOf = (at) => (at.lifted ? (at.top + at.bottom) / 2 : (line.top + line.bottom) / 2);
    const isBeforeLine = ({ el, at }) => {
      const leads = !!(el.compareDocumentPosition(words) & Node.DOCUMENT_POSITION_FOLLOWING);
      if (!leads && !/absolute|fixed/.test(at.cs.position)) return false;
      if (isRtl(li) ? at.left < line.right - EDGE : at.right > line.left + EDGE) return false;
      const foot = leads ? Math.max(...lines.map((l) => l.bottom)) : line.bottom;
      return middleOf(at) >= line.top && middleOf(at) <= foot;
    };
    const isCovered = (dot) => marks.some((other) => other !== dot && other.at.lifted && isPainted(other.at)
      && other.at.left < dot.at.right && other.at.right > dot.at.left && other.at.top < middleOf(dot.at) && other.at.bottom > middleOf(dot.at));
    const dot = marks.find((mark) => isPlainDot(mark, size) && isBeforeLine(mark) && !isInBox(li, mark) && !isCovered(mark));
    if (!dot) return null;
    const { cs, width, left, right } = dot.at, colour = dotColour(cs);
    const made = madeMarker(dot.el, cs), place = isClear(li, lines, dot.at) ? made.place : 'inside';
    return { li, words, size, colour, width, left, right, marker: { ...made, place, kind: 'bullet', indentByText: true, colour, width } };
  };
  const typedBullet = (li) => {
    const node = spanBullet(li);
    if (!node) return null;
    const [, ...rest] = textNodes(li, 'ul, ol'), cs = css(node.parentElement), at = rectsOf([node])[0];
    if (!at) return null;
    const { left, right, width } = at;
    return { li, words: rest[0], size: sizeOf(rest[0]), colour: cs.color, width, left, right,
      marker: { ...madeMarker(li, cs), place: isClear(li, rectsOf(rest), at) ? 'outside' : 'inside', indentByText: true, node } };
  };
  const inCard = ({ li, words }) => {
    for (let at = words.parentElement; ; at = at.parentElement) {
      const cs = css(at);
      if (isBlock(at) && (hasGround(at) || (cs.outlineStyle !== 'none' && px(cs.outlineWidth) > 0))) return true;
      if (at === li) return false;
    }
  };
  const isEntry = ({ li, words }) => li.matches(NOT_TEXT) || li.querySelector(NOT_TEXT) || words.parentElement.closest('time');
  const onLine = (list, marks) => {
    const [mark] = marks;
    const around = [list], held = box(list);
    for (let at = list.parentElement; at && at !== root; at = at.parentElement) around.push(at);
    const crosses = (line) => line.left < mark.right + EDGE && line.right > mark.left - EDGE && line.top < held.bottom - EDGE && line.bottom > held.top + EDGE;
    const thin = (cs, width, height) => (filled(cs) || cs.backgroundImage !== 'none') && width <= mark.width && height >= width * lineLong;
    const side = isRtl(list) ? 'Right' : 'Left';
    const edged = (el) => {
      const cs = css(el), wide = px(cs[`border${side}Width`]), { left, right, top, bottom } = box(el);
      return wide > 0 && !transparent(cs[`border${side}Color`]) && crosses(side === 'Left' ? { left, right: left + wide, top, bottom } : { left: right - wide, right, top, bottom });
    };
    const striped = (el) => {
      const { backgroundImage, backgroundSize } = css(el);
      return /gradient\(/.test(backgroundImage) && (/rgba\(0, 0, 0, 0\)/.test(backgroundImage) || (/^[\d.]+px/.test(backgroundSize) && px(backgroundSize) <= mark.width));
    };
    const pseudos = (el, sides) => sides.map((s) => pseudoBox(el, s)).filter((b) => b && thin(b.cs, b.width, b.height));
    return around.some((el) => edged(el) || pseudos(el, ['::before', '::after']).some(crosses))
      || [list, list.parentElement].some(striped)
      || marks.some(({ li }) => partsOf(li).some((el) => pseudos(el, ['::before', '::after']).some((line) => el === li || crosses(line))))
      || [...list.parentElement.querySelectorAll('*')].some((el) => !el.textContent.trim() && drawn(el) && thin(css(el), box(el).width, box(el).height) && crosses(box(el)));
  };
  const madeBullets = (list, items, read) => {
    const marks = items.map(read);
    if (!marks.length || marks.includes(null)) return [];
    const colours = new Set(marks.map((m) => (m.colour === colourOf(m.words) ? 'text' : m.colour)));
    if (colours.size > 1 || marks.every(isEntry) || marks.some(inCard) || onLine(list, marks)) return [];
    return marks.map((m) => m.marker);
  };

  const STATUS = '[role=alert], [role=status], [aria-live]:not([aria-live=off])';
  const linkColours = new Set(), statusColours = new Set(), plain = [];
  const spanBullets = new Set([...document.querySelectorAll('li')].map(spanBullet));
  for (const t of textNodes(document.body)) {
    if (spanBullets.has(t)) continue;
    const at = t.parentElement, colour = css(at).color;
    if (at.closest('a[href], button, [role=button], [role=link]')) linkColours.add(colour);
    else if (at.closest(STATUS)) statusColours.add(colour);
    else if (!at.closest('h1, h2, h3, h4, h5, h6, [role=heading], em, strong, b, i, mark, code')) plain.push(t);
  }
  const sizeOf = (t) => {
    let at = t.parentElement;
    while (at.tagName !== 'LI' && !isBlock(at)) at = at.parentElement;
    return px(css(at).fontSize);
  };
  const colourOf = (t) => css(t.parentElement).color;
  const plainColours = new Set(plain.map(colourOf));
  const mainColours = new Set(plain.filter((t) => inMain(t.parentElement) && !t.parentElement.closest('blockquote')).map(colourOf));
  const colourKind = (marker, own) => {
    const colour = marker.colour ?? marker.style.color, grey = greys.includes(colour);
    if (colour === own || (grey && plainColours.has(colour))) return 'text';
    if (linkColours.has(colour)) return 'link';
    if (statusColours.has(colour)) return 'status';
    if (grey) return mainColours.size > 1 ? 'grey' : 'text';
    return marker.kind === 'number' ? 'number-accent' : 'accent';
  };

  const widthOf = (marker) => {
    if (marker.kind === 'bullet') return indents.bullet;
    if (marker.text === null || !/^[\d.):(-]+$/.test(marker.text)) return null;
    const digits = marker.text.replace(/\D/g, '').length;
    return digits * indents.digit + (marker.text.length - digits) * indents.point;
  };
  const roomBy = (list, start) => {
    const rtl = isRtl(list);
    for (let at = list.parentElement; at && at !== document.body; at = at.parentElement) {
      const cs = css(at);
      if (!boxed(at) && !/hidden|clip|auto|scroll/.test(cs.overflowX)) continue;
      const r = box(at);
      return rtl ? r.right - start : start - r.left;
    }
    return rtl ? root.clientWidth - start : start;
  };
  const indentOf = (list, li, marker) => {
    const rtl = isRtl(list), side = rtl ? 'Right' : 'Left', other = rtl ? 'Left' : 'Right';
    const cs = css(list), own = css(li);
    const near = px(cs[`margin${side}`]), far = px(cs[`margin${other}`]);
    const margin = near > 0 && Math.abs(near - far) <= EDGE ? 0 : near;
    const outer = margin + px(cs[`border${side}Width`]) + px(cs[`padding${side}`]) + px(own[`margin${side}`]);
    const inner = px(own[`border${side}Width`]) + px(own[`padding${side}`]);
    if (!marker.indentByText || own.textAlign === 'center') return outer + inner;
    const lines = linesOf(li, textNodes(li, 'ul, ol').filter((t) => t !== marker.node));
    if (!lines.length) return outer + inner;
    const r = box(li);
    return outer + (rtl ? r.right - Math.max(...lines.map((l) => l.right)) : Math.min(...lines.map((l) => l.left)) - r.left);
  };

  const isBlock = (el) => !/^(inline|contents|ruby|none)/.test(css(el).display);
  const inFlow = (n) => (n.nodeType === Node.TEXT_NODE ? /\S/.test(n.data)
    : n.nodeType === Node.ELEMENT_NODE && drawn(n) && !/absolute|fixed/.test(css(n).position));
  const edgeOf = (el, way) => {
    const held = [...el.childNodes].filter(inFlow), at = way === 'Top' ? held[0] : held[held.length - 1];
    if (at && at.nodeType === Node.ELEMENT_NODE && isBlock(at) && !/flex|grid/.test(css(el).display)) return edgeOf(at, way);
    const cs = css(el), inset = px(cs[`border${way}Width`]) + px(cs[`padding${way}`]);
    return way === 'Top' ? box(el).top + inset : box(el).bottom - inset;
  };
  const gapBetween = (a, b) => edgeOf(b, 'Top') - edgeOf(a, 'Bottom');
  const linesIn = (el) => {
    const rows = [];
    for (const r of rectsOf(textNodes(el, 'ul, ol')).sort((x, y) => x.top - y.top)) {
      const last = rows[rows.length - 1];
      if (last && r.top < last.bottom - Math.min(r.height, last.bottom - last.top) * sameRow) last.bottom = Math.max(last.bottom, r.bottom);
      else rows.push({ top: r.top, bottom: r.bottom });
    }
    return rows.length;
  };
  const paragraphs = [...document.querySelectorAll('p + p')].filter((p) => inMain(p) && !p.closest('li, td, th') && drawn(p) && drawn(p.previousElementSibling)
    && box(p).top >= box(p.previousElementSibling).bottom - EDGE);
  const paragraphGap = (list) => {
    const near = paragraphs.filter((p) => p.parentElement === list.parentElement);
    const gaps = (near.length ? near : paragraphs).map((p) => gapBetween(p.previousElementSibling, p)).sort((a, b) => a - b);
    return gaps.length ? gaps[Math.floor(gaps.length / 2)] : 0;
  };
  const NOT_TEXT = 'h1, h2, h3, h4, h5, h6, img, picture, video, table, button, input, select, textarea, [role=button], [role=radio], [role=checkbox], [role=switch], [role=option], [role=menuitemradio], [role=menuitemcheckbox]';

  for (const list of document.querySelectorAll('ul, ol')) {
    const shown = itemsOf(list).filter(drawn);
    const stacked = shown.every((item, i) => !i || box(item).top >= box(shown[i - 1]).bottom - EDGE);
    const [dots, spans] = [drawnDot, typedBullet].map((read) => (stacked ? madeBullets(list, shown, read) : []));
    const marked = shown.map((li, i) => {
      const marker = nativeMarker(li) || (stacked && typedMarker(li)) || dots[i] || spans[i];
      if (!marker) return null;
      const texts = textNodes(li, 'ul, ol, button, [role=button]').filter((t) => t !== marker.node);
      const size = texts.length ? most(lettersBy(texts, sizeOf)) : px(css(li).fontSize);
      const own = most(lettersBy(texts.filter((t) => !t.parentElement.closest('a[href]')), colourOf)) ?? css(li).color;
      return { li, marker, size, own };
    }).filter(Boolean);
    if (!marked.length) continue;
    for (const { li, marker, size, own } of marked) {
      set(li, 'marker-place', marker.place);
      if (marker.kind === 'icon') continue;
      if (marker.width) set(li, 'dot-size', round(marker.width / size, EM_PLACES));
      else set(li, 'marker-size', round(px(marker.style.fontSize) / size));
      set(li, 'marker-colour', colourKind(marker, own));
    }

    const plainMarked = marked.filter((m) => m.marker.kind !== 'icon');
    if (!plainMarked.length) continue;
    const { li, marker, size } = plainMarked[0];
    if (plainMarked.every((m) => m.marker.place === 'outside')) {
      const widths = plainMarked.map((m) => widthOf(m.marker));
      const known = !widths.includes(null), widest = known ? Math.max(...widths) : 0;
      const indent = indentOf(list, li, marker);
      if (Math.abs(indent) <= EDGE) {
        const edges = contentEdges(li);
        set(list, 'marker-width', known ? round(widest, EM_PLACES) : 'letters');
        set(list, 'marker-room', round(roomBy(list, isRtl(list) ? edges.right : edges.left) / size, EM_PLACES));
      } else {
        set(list, 'indent', round(indent / size, EM_PLACES));
        set(list, 'indent-least', known ? round(Math.max(indents.least, widest), EM_PLACES) : 'letters');
        set(list, 'indent-most', known ? round(Math.max(indents.most, widest + indents.spare), EM_PLACES) : 'letters');
      }
    }

    if (shown.length < 2 || !stacked || !inMain(list) || list.closest('aside, footer, header, table') || list.querySelector(NOT_TEXT)
      || textNodes(list).every((t) => t.parentElement.closest('a[href]'))) continue;
    const gaps = shown.slice(1).map((item, i) => round(gapBetween(shown[i], item) / size, EM_PLACES));
    set(list, 'items-wrap', shown.some((item) => linesIn(item) > 1) ? 1 : 0);
    set(list, 'item-gap-least', Math.min(...gaps));
    set(list, 'item-gap-most', Math.max(...gaps));
    const between = round(paragraphGap(list) / size, EM_PLACES);
    if (between > 0) set(list, 'paragraph-gap', between);
  }
}
"""
)

ICON_FACTS_JS = (
    probe.RGBA_JS
    + page_reading.LUM_JS
    + PAGE_JS
    + page_icons.ICONS_JS
    + r"""
({ iconMeasures, iconSizes, leadMost, tileDeep, rowDeep, weights, lightInk, darkGround, cornerTurn, strokes, strokeSlack, ...options }) => {
  const EDGE = options.edge;
  const { round, EM_PLACES, root, css, box, px, set, drawn, textNodes, transparent, boxed } = pageHelpers(options);
  const { logo } = iconMeasures;
  const icons = iconHelpers(iconMeasures);
  const { words, isSvg, sizeOf, shapesOf, strokesOf, setter, attribute, labelOf, scaleOf, CONTROL } = icons;
  const squarish = (el) => { const r = box(el); return Math.max(r.width, r.height) <= iconMeasures.aspectMost * Math.min(r.width, r.height); };
  const leadSized = (el) => { const r = box(el); return Math.max(r.width, r.height) <= leadMost && squarish(el); };

  const filled = (el) => { const cs = css(el); return boxed(el) || cs.backgroundImage !== 'none'; };
  const tileOf = (icon) => {
    for (let at = icon, up = 0; at && up <= tileDeep; at = at.parentElement, up += 1) {
      if (at.matches(CONTROL) || textNodes(at).some((t) => !icon.contains(t)) || !leadSized(at)) return null;
      if (filled(at) && Math.min(box(at).width, box(at).height) > sizeOf(icon) + EDGE) return at;
    }
    return null;
  };

  const MESSAGE = /(^|[\s_-])(banner|alert|notice|toast)($|[\s_-])/i;
  const messageBox = ({ holder, near }) => {
    let at = holder;
    while (at && !(at.matches('[role=alert], [role=status]') || MESSAGE.test(at.getAttribute('class') || ''))) at = at.parentElement;
    const item = near.el.closest('li');
    if (!at || (item && at.contains(item))) return false;
    return textNodes(at).every((t) => holder.contains(t) || t.parentElement.closest(CONTROL));
  };
  const middle = (l) => (l.top + l.bottom) / 2;
  const isItemText = (lead, { near }) => {
    const item = near.el.closest('li, p'), control = lead.parentElement.closest(CONTROL);
    return !!item && !(control && item.contains(control.parentElement));
  };
  const offLine = (lead, label, tile) => {
    const at = middle(box(lead)), whole = middle(label);
    let targets = [middle(label.near), whole];
    if (tile || messageBox(label)) targets = [whole];
    else if (label.leads && isItemText(lead, label)) targets = [middle(label.first)];
    return Math.min(...targets.map((y) => Math.abs(at - y))) / px(css(label.near.el).fontSize);
  };

  const rows = new Map();
  const leadGap = (lead, label) => {
    set(lead, 'lead-gap', round(label.gap, EM_PLACES));
    rows.set(lead, { holder: label.holder, gap: Math.round(label.gap) });
  };
  const judge = (lead, tile) => {
    const label = labelOf(lead);
    if (label) set(lead, 'label-off', round(offLine(lead, label, tile), EM_PLACES));
    return label;
  };

  const strokeRange = (size) => {
    const at = strokes.findIndex(([px]) => px >= size);
    if (at <= 0) return strokes[at < 0 ? strokes.length - 1 : 0].slice(1);
    const [[a, ...low], [b, ...high]] = [strokes[at - 1], strokes[at]];
    return low.map((v, i) => v + ((high[i] - v) * (size - a)) / (b - a));
  };
  const light = (colour) => {
    const of = rgba(colour);
    if (!of) return false;
    return lum(of) > lightInk;
  };
  const onDark = (icon, ink) => {
    for (let at = icon; at; at = at.parentElement) {
      const { backgroundImage, backgroundColor } = css(at);
      if (backgroundImage !== 'none') return light(ink);
      if (!transparent(backgroundColor)) return lum(rgba(backgroundColor)) < darkGround;
    }
    return light(ink);
  };
  const cornered = (path) => {
    const steps = 400, step = path.getTotalLength() / steps;
    const at = Array.from({ length: steps + 1 }, (_, i) => path.getPointAtLength(i * step));
    const chords = at.slice(1).map((p, i) => ({ way: Math.atan2(p.y - at[i].y, p.x - at[i].x), far: Math.hypot(p.x - at[i].x, p.y - at[i].y) }));
    return chords.slice(2).some((b, i) => {
      const [a, mid] = [chords[i], chords[i + 1]];
      if ([a, mid, b].some(({ far }) => far > step * 1.5 || far < step / 100)) return false;
      const turned = Math.abs(a.way - b.way) * 180 / Math.PI;
      return Math.min(turned, 360 - turned) > cornerTurn;
    });
  };
  const strokeFacts = (icon, label) => {
    const drawnAs = strokesOf(icon).filter(({ el, use, get }) => el !== use && get('fill') !== get('stroke'));
    if (!drawnAs.length) return;
    const by = scaleOf(icon), size = sizeOf(icon);
    const widths = drawnAs.map(({ get, scale }) => px(get('strokeWidth')) * scale * by).sort((x, y) => x - y);
    set(icon, 'stroke-thinnest', round(widths[0], EM_PLACES));
    const weight = label ? px(css(label.near.el).fontWeight) : weights.regular;
    if (size <= strokes.at(-1)[0] && Math.abs(weight - weights.regular) <= weights.slack && !onDark(icon, drawnAs[0].get('stroke'))) {
      const [least, most] = strokeRange(size);
      set(icon, 'stroke', round(widths[Math.floor(widths.length / 2)], EM_PLACES));
      set(icon, 'stroke-least', round(least - strokeSlack, EM_PLACES));
      set(icon, 'stroke-most', round(most + strokeSlack, EM_PLACES));
    }
    const caps = new Set(), joins = new Set();
    for (const { el, get } of drawnAs) {
      const parts = (el.getAttribute('d') || '').split(/(?=m)/i).filter((d) => d.trim());
      const capped = el.matches('line, polyline') || parts.some((d) => !/z\s*$/i.test(d));
      const joined = el.matches('polyline, polygon') || (el.localName === 'rect' && !el.rx.baseVal.value) || (el.localName === 'path' && cornered(el));
      if (capped) caps.add(get('strokeLinecap') === 'round' ? 'round' : 'square');
      if (joined) joins.add(/^(round|bevel)$/.test(get('strokeLinejoin')) ? get('strokeLinejoin') : 'mitre');
    }
    if (caps.size) set(icon, 'caps', [...caps].sort().join(' '));
    if (joins.size) set(icon, 'joins', [...joins].sort().join(' '));
  };

  const BRAND = /\b(airbnb|discord|expedia|fa brands|github|gitlab|hostelworld|messenger|reddit|skype|snapchat|spotify|strava|telegram|trustpilot|twitch|tumblr|viber|vimeo|wechat|amex|apple pay|booking com|facebook|google|instagram|klarna|linkedin|mastercard|paypal|pinterest|tiktok|tripadvisor|twitter|visa|whatsapp|youtube)\b/;
  const FILE_TYPE = /\b(csv|docx?|file type|jpe?g|mp3|mp4|pdf|png|pptx?|xlsx?|zip)\b/;
  const ownColours = (icon) => {
    const control = icon.closest(CONTROL);
    const said = control ? words(control.textContent, control.getAttribute('aria-label')) : '';
    const name = icons.nameOf(icon);
    return FILE_TYPE.test(name) || BRAND.test(`${name} ${said}`);
  };
  const paints = (get, el, kind) => {
    const value = get(kind);
    return value !== 'none' && !/^(url\(|context-)/.test(value) && !transparent(value) && parseFloat(get(`${kind}Opacity`)) > 0
      && !(kind === 'fill' && el.localName === 'line') && !(kind === 'stroke' && px(get('strokeWidth')) === 0);
  };
  const takesColour = (value) => /currentcolor|var\(/i.test(value || '');
  const fixedPaints = (icon) => {
    const was = [icon.style.getPropertyValue('color'), icon.style.getPropertyPriority('color')];
    const seen = [];
    const shapes = shapesOf(icon).filter(({ el, use }) => el !== use);
    const painted = shapes.flatMap((shape) => ['fill', 'stroke'].filter((kind) => paints(shape.get, shape.el, kind)).map((kind) => ({ ...shape, kind, before: shape.get(kind) })));
    const probed = painted.some(({ before }) => before === 'rgb(1, 2, 3)') ? 'rgb(3, 2, 1)' : 'rgb(1, 2, 3)';
    icon.style.setProperty('color', probed, 'important');
    for (const { el, use, target, kind, before, get } of painted) {
      if (get(kind) !== before) continue;
      const inside = use && setter(el, kind, target.parentElement);
      let from = inside || setter(use || el, kind, null);
      if (from === root && css(root)[kind] === 'rgb(0, 0, 0)') from = icon;
      if (!takesColour(from.getAttribute(attribute(kind)))) seen.push([from, kind, before]);
    }
    if (was[0]) icon.style.setProperty('color', ...was); else icon.style.removeProperty('color');
    return seen;
  };

  const onlyNearest = (size, text, tall) => {  // ruling:R977-1
    const short = (s) => Math.max(text - s, 0) + Math.max(s - tall, 0);
    const ordinary = iconSizes.filter((s) => s !== 12);
    const least = Math.min(...ordinary.map(short));
    return !iconSizes.some((s) => short(s) === 0) && ordinary.some((s) => short(s) === least && Math.abs(size - s) < EDGE);
  };

  const still = document.createElement('style');
  still.textContent = '*, ::before, ::after { transition: none !important }';
  document.head.append(still);
  for (const icon of icons.interfaceIcons()) {
    const size = sizeOf(icon);
    set(icon, 'icon-size', round(size, EM_PLACES));
    const tile = tileOf(icon), lead = tile || icon;
    const label = judge(lead, tile);
    if (label && tile) set(tile, 'tile-off', round(Math.abs(box(tile).height - (label.bottom - label.top)), EM_PLACES));
    const nearest = label && !tile && onlyNearest(size, px(css(label.near.el).fontSize), label.near.tall);
    if (label && !tile && !nearest) {
      set(icon, 'label-share', round(size / px(css(label.near.el).fontSize), EM_PLACES));
      set(icon, 'line-share', round(size / label.near.tall, EM_PLACES));
    }
    if (label && !nearest && label.leads && box(lead).height > label.near.tall + EDGE) leadGap(lead, label);
    if (isSvg(icon)) strokeFacts(icon, label);
    if (ownColours(icon)) continue;
    if (icon.tagName === 'IMG') set(icon, 'icon-file', 1);
    if (isSvg(icon)) for (const [from, kind, colour] of fixedPaints(icon)) set(from, `fixed-${kind}`, colour);
  }
  still.remove();

  const avatars = [...document.querySelectorAll('img, [class*=avatar i]')].filter((el) => {
    if (!drawn(el) || !leadSized(el) || (logo && el.closest(logo))) return false;
    if (/avatar(\s|$)/i.test(el.getAttribute('class') || '')) return true;
    if (el.tagName !== 'IMG') return false;
    const radius = css(el).borderTopLeftRadius, half = Math.min(box(el).width, box(el).height) / 2;
    return radius.endsWith('%') ? parseFloat(radius) >= 50 : px(radius) >= half;
  });
  const led = avatars.filter((el) => !avatars.some((other) => other !== el && other.contains(el)))
    .map((avatar) => ({ avatar, label: labelOf(avatar) })).filter(({ label }) => label && label.leads);
  const sameLine = (a, b) => a.near.el === b.near.el && a.near.top === b.near.top && a.near.left === b.near.left;
  for (const { avatar, label } of led) {
    if (!led.some((other) => sameLine(other.label, label) && other.label.gap < label.gap)) leadGap(avatar, label);
  }

  const kindOf = (el) => `${el.localName}.${[...el.classList].sort().join('.')}`;
  const likeRows = new Map();
  for (const [lead, { holder, gap }] of rows) {
    for (let row = holder, up = 0; row.parentElement && up <= rowDeep; row = row.parentElement, up += 1) {
      const like = [...row.parentElement.children].filter((el) => kindOf(el) === kindOf(row));
      if (!like.some((el) => el !== row && [...rows.keys()].some((other) => el.contains(other)))) continue;
      const list = likeRows.get(row.parentElement) || new Map();
      list.set(kindOf(row), (list.get(kindOf(row)) || new Set()).add(gap));
      likeRows.set(row.parentElement, list);
      break;
    }
  }
  for (const [list, kinds] of likeRows) set(list, 'lead-gaps', Math.max(...[...kinds.values()].map((gaps) => gaps.size)));
}
"""
)

LINKS_JS = (
    PAGE_JS
    + page_icons.ICONS_JS
    + NAMES_JS
    + r"""
({ iconMeasures, tail, cueReach, leadWords, sameDigits, leastDigits, leastAbroad, leastTrunk, mostTrunk, bareTrunk, mostDigits, ...options }) => {
  const { css, box, px, set, drawn, boxed, NAV } = pageHelpers(options);
  const { squash, accessible, isRead, boxed: boxOf } = nameHelpers();
  const { all: icons, words, nameOf, isSvg } = iconHelpers(iconMeasures);
  const { logo, iconMost } = iconMeasures;
  const decoded = (text) => {
    try { return decodeURIComponent(text); } catch { return text; }
  };
  const announced = (a) => isRead(a) && !a.closest('[aria-hidden=true], [inert]');
  const links = [...document.querySelectorAll('a[href]')].filter((a) => a instanceof HTMLAnchorElement);
  const generated = (el, side) => (/"((?:[^"\\]|\\.)*)"$/.exec(css(el, side).content) || ['', ''])[1];
  const nameOfLink = (a) => {
    if (a.hasAttribute('aria-label') || a.hasAttribute('aria-labelledby')) return accessible(a);
    return squash([generated(a, '::before'), accessible(a), generated(a, '::after')].join(' ')) || squash(a.title);
  };

  const announcedLinks = links.filter((a) => announced(a) && !/^javascript:/i.test(a.href));
  const address = (a) => a.href.replace(/^https?:\/\/(www\.)?/i, 'https://').replace(/\/(index\.html?)?(?=$|[?#])/i, '').replace(/#$/, '');
  const leadsTo = new Map();
  const named = announcedLinks.filter((a) => !a.matches('[role]:not([role=link])'));
  for (const a of named) {
    const name = nameOfLink(a).toLowerCase();
    if (name) leadsTo.set(name, (leadsTo.get(name) || new Set()).add(address(a)));
  }
  if (named.length > 1) for (const a of named) {
    const to = leadsTo.get(nameOfLink(a).toLowerCase());
    if (to) set(a, 'name-leads-to', [...to].join(' '));
  }

  const base = document.querySelector('base[target]')?.target || '';
  for (const a of announcedLinks) {
    const target = a.target || base;
    if (!target || /^_(self|parent|top|unfencedtop)$/i.test(target) || document.querySelector(`iframe[name="${CSS.escape(target)}"]`)) continue;
    set(a, 'new-tab', nameOfLink(a));
    set(a, 'new-tab-lang', (a.closest('[lang]')?.lang || 'en').toLowerCase().split('-')[0]);
  }

  const NOT_PROSE = 'pre, code, kbd, samp, script, style, noscript, textarea, svg, label, legend';
  const blockOf = (n) => {
    let at = n.parentElement;
    while (at !== document.body && /^(inline|contents|ruby)/.test(css(at).display)) at = at.parentElement;
    return at;
  };
  const passages = new Map();
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT);
  let last = null;
  while (walk.nextNode()) {
    const n = walk.currentNode, isBreak = n.nodeName === 'BR';
    if (!isBreak && (n.nodeType !== Node.TEXT_NODE || n.parentElement.closest(NOT_PROSE) || !drawn(boxOf(n.parentElement)))) continue;
    if (!isBreak && !/\S/.test(n.data) && !passages.has(blockOf(n))) continue;
    const block = blockOf(n);
    if (!passages.has(block)) passages.set(block, { block, text: '', nodes: [] });
    const passage = passages.get(block);
    if (last !== block && passage.text) passage.text += '\n';
    last = block;
    const start = passage.text.length;
    passage.text += isBreak ? '\n' : n.data.replace(/\s/g, ' ');
    if (!isBreak) passage.nodes.push({ node: n, start, end: passage.text.length, link: n.parentElement.closest('a[href]'), holder: n.parentElement });
  }
  const inOrder = [...passages.values()];
  const linkOf = new Map();
  for (const passage of inOrder) {
    passage.links = [];
    for (const { link, start, end } of passage.nodes) {
      if (!link) continue;
      let held = passage.links.find(({ a }) => a === link);
      if (!held) passage.links.push(held = { a: link, start, end });
      held.end = end;
      if (!linkOf.has(link)) linkOf.set(link, { passage, held });
    }
  }

  const letters = (text) => (text.match(/\p{L}/gu) || []).length;
  const REFERENCE = 'sup, cite, dfn, [role=doc-noteref], [role=doc-biblioref], [role=doc-glossref]';
  const isReference = ({ a }) => {
    if (a.closest(REFERENCE) || a.querySelector(REFERENCE) || /^[[(]?(\d+|\p{L}|[*\u2020\u2021\u00a7])[\])]?$/u.test(squash(a.textContent))) return true;
    const id = a.hash.length > 1 && a.href.split('#')[0] === location.href.split('#')[0] && decoded(a.hash.slice(1));
    const target = id && document.getElementById(id);
    return !!target && (target.matches('dfn, dt, dd, [role=term]') || !!target.querySelector(':scope > dfn, :scope > dt'));
  };
  const SENTENCE_END = /[.!?\u2026\u3002]["'\u201d\u2019)\]]*\s*$/;
  const TITLE_END = /\b(dr|mr|mrs|ms|prof|st|vs|e\.g|i\.e)\.\s*$/i;
  const LIST_GAP = /^\s*([|\u00b7\u2022/]\s*)?$/;
  for (const { block, text, links: held } of inOrder) {
    if (!held.length || block.closest(NAV)) continue;
    const linked = held.reduce((n, { start, end }) => n + letters(text.slice(start, end)), 0);
    const around = letters(text) - linked;
    const lead = text.slice(0, held[0].start);
    const led = (lead.match(/\p{L}+/gu) || []).length >= leadWords && !/:\s*$/.test(lead);
    if (!around || (linked > around && !led && !SENTENCE_END.test(text))) continue;
    const listed = (at) => held[at] && held[at + 1] && LIST_GAP.test(text.slice(held[at].end, held[at + 1].start));
    const counted = held.filter((link, at) => !isReference(link) && !listed(at) && !listed(at - 1));
    const sentences = [];
    for (const { index, segment } of new Intl.Segmenter('en', { granularity: 'sentence' }).segment(text)) {
      const last = sentences.at(-1);
      if (last && TITLE_END.test(last.segment)) last.segment += segment;
      else sentences.push({ index, segment });
    }
    set(block, 'paragraph-links', counted.length);
    set(block, 'sentence-links', Math.max(...sentences.map(({ index, segment }) => counted.filter(({ start }) => start >= index && start < index + segment.length).length)));
  }

  const host = (name) => name.toLowerCase().replace(/^www\./, '');
  const here = host(location.hostname);
  const leaves = (a) => {
    if (!/^https?:$/.test(a.protocol)) return false;
    const there = host(a.hostname);
    return !here || !(there === here || there.endsWith(`.${here}`) || here.endsWith(`.${there}`));
  };
  const saysText = (a) => linkOf.has(a) && letters(a.textContent) > 0;
  const isTextLink = (a) => saysText(a) && !boxed(a) && !(logo && (a.closest(logo) || a.querySelector(logo)))
    && !a.querySelector('h1, h2, h3, h4, h5, h6, p, div, ul') && ![...a.querySelectorAll('img, picture, video')].some((el) => Math.max(box(el).width, box(el).height) > iconMost);
  const EXTERNAL = /\b(external|outbound|offsite|new (tab|window)|open in new|launch|arrow (up right|square out|ne)|square arrow|box arrow|north east)\b/;
  const ONWARD = /\b(arrow|chevron|caret|angle)\b|[\u2192\u203a\u00bb\u27f6\u279c]/;
  const GLYPH = /[\u2197\u29c9\u279a\u{1f855}\u{1f517}]/u;
  const GEOMETRY = ['d', 'points', 'cx', 'cy', 'r', 'rx', 'ry', 'x', 'y', 'x1', 'y1', 'x2', 'y2', 'width', 'height', 'href'];
  const keyOf = (el) => {
    if (el.tagName === 'IMG') return el.currentSrc || el.src;
    if (!isSvg(el)) return ['::before', '::after'].map((side) => css(el, side).content).join(' ') + squash(el.textContent) + css(el).maskImage + css(el).backgroundImage;
    return [...el.querySelectorAll('use, path, circle, ellipse, rect, line, polyline, polygon')]
      .map((shape) => shape.localName + GEOMETRY.map((name) => shape.getAttribute(name) ?? '').join(',')).join(';');
  };
  const drawingsOf = (a) => {
    const { passage, held } = linkOf.get(a);
    const lastWords = passage.nodes.filter(({ link, start, end }) => link === a && /[\p{L}\p{N}]/u.test(passage.text.slice(start, end))).at(-1)?.node ?? a;
    const after = a.nextSibling?.nodeType === Node.TEXT_NODE && !/\S/.test(a.nextSibling.data) ? a.nextSibling.nextSibling : a.nextSibling;
    const fonts = [...a.querySelectorAll('i, span')].filter((el) => !icons.includes(el) && !el.childNodes.length && drawn(el));
    const found = [...icons.filter((el) => a.contains(el) || el === after), ...fonts].map((el) => {
      const name = nameOf(el);
      return { key: keyOf(el), external: EXTERNAL.test(name), onward: ONWARD.test(name), trails: !!(lastWords.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING) };
    });
    for (const el of [a, ...a.querySelectorAll('span')]) {
      const { backgroundImage, paddingLeft, paddingRight } = css(el);
      if (/url\(/.test(backgroundImage) && el.childNodes.length) found.push({ key: backgroundImage, external: EXTERNAL.test(words(el.className, backgroundImage)), trails: px(paddingRight) > px(paddingLeft) });
    }
    const glyph = GLYPH.exec(passage.text.slice(held.start, held.end));
    if (glyph) found.push({ key: glyph[0], external: true });
    for (const el of [a, ...a.querySelectorAll('span')]) for (const side of ['::before', '::after']) {
      const cs = css(el, side), text = generated(el, side);
      const art = [cs.content, cs.backgroundImage, cs.maskImage].join(' ');
      if (/^(none|normal)$/.test(cs.content) || cs.display === 'none' || /[\p{L}\p{N}]/u.test(text) || !(/url\(/.test(art) || /\S/.test(text))) continue;
      found.push({ key: art, external: GLYPH.test(text) || EXTERNAL.test(words(art)), onward: ONWARD.test(text), trails: side === '::after' });
    }
    return found;
  };
  const shownLinks = links.filter((a) => saysText(a) && drawn(a));
  const outbound = shownLinks.filter((a) => leaves(a) && isTextLink(a)).map((a) => ({ a, drawings: drawingsOf(a) }));
  const inside = new Set(shownLinks.filter((a) => !leaves(a)).flatMap(drawingsOf).map(({ key }) => key));
  const unnamed = new Map();
  for (const { drawings } of outbound) for (const { key, external, onward, trails } of drawings) {
    if (!external && !onward && trails && !inside.has(key)) unnamed.set(key, (unnamed.get(key) || 0) + 1);
  }
  const isMark = ({ key, external }) => external || (unnamed.has(key) && (unnamed.size === 1 || unnamed.get(key) > 1));
  const marks = [...new Set(outbound.flatMap(({ drawings }) => drawings.filter(isMark).map(({ key }) => key)))];
  if (marks.length) for (const { a, drawings } of outbound) {
    const mark = drawings.find(isMark);
    set(a, 'external-mark', mark ? `drawing ${marks.indexOf(mark.key) + 1}` : 'none');
  }

  const FORMATS = [
    [/^pdf$/, /pdf/],
    [/^(docx?|odt|rtf|pages)$/, /docx?|odt|rtf|word|pages document/],
    [/^(xlsx?|xlsm|ods|numbers|csv|tsv)$/, /xlsx?|xlsm|ods|csv|tsv|excel|spreadsheet/],
    [/^(pptx?|odp|key)$/, /pptx?|odp|keynote|powerpoint|slides/],
    [/^(zip|rar|7z|tar|gz|tgz|bz2)$/, /zip|rar|7z|tar|gz|tgz|bz2|archive/],
    [/^(epub|mobi)$/, /epub|mobi|e-?book/],
    [/^(mp3|m4a|wav|ogg|oga|flac|aac)$/, /mp3|m4a|wav|ogg|flac|aac|audio/],
    [/^(mp4|m4v|mov|webm|avi|mkv|ogv)$/, /mp4|m4v|mov|webm|avi|mkv|video/],
    [/^(ics|gpx|kml|kmz|exe|msi|dmg|pkg|apk|deb|rpm|iso)$/, null],
  ];
  const extension = (path) => (/\.([a-z0-9]{2,5})$/i.exec(path) || ['', ''])[1].toLowerCase();
  for (const a of announcedLinks) {
    const saves = a.hasAttribute('download');
    const ext = (saves && extension(a.download)) || (/^(https?|file):$/.test(a.protocol) ? extension(a.pathname) : '');
    const format = FORMATS.find(([exts]) => exts.test(ext));
    if (!format && !saves) continue;
    const { passage, held } = linkOf.get(a) || {};
    let after = '';
    if (passage) {
      const next = passage.links.find(({ start }) => start >= held.end);
      after = passage.text.slice(held.end, next ? next.start : undefined);
      const below = inOrder[inOrder.indexOf(passage) + 1];
      if (!/\S/.test(after) && below && !below.links.length && below.block.parentElement.contains(a)) after = below.text;
    }
    const said = `${nameOfLink(a).slice(-tail)} ${after.slice(0, tail)}`;
    const words = format?.[1]?.source || ext || FORMATS.map(([, any]) => any?.source).filter(Boolean).join('|');
    set(a, 'file-said', squash(said));
    set(a, 'file-format', new RegExp(`(?<![\\p{L}\\d])(${words})(?![\\p{L}\\d])`, 'iu').test(said) ? 1 : 0);
  }

  const cue = (words, until = '') => new RegExp(`(?<!\\p{L})(${words})(?!\\p{L})[^\\d\\n${until}]*$`, 'iu');
  const CALL = cue('t|tel|telephone|phone|call|ring|mobile|mob|cell|hotline|helpline|reception|tel\u00e9fono|tfno|m\u00f3vil|ll\u00e1m\\p{L}*|t\u00e9l|t\u00e9l\u00e9phone|appel\\p{L}*|telefon|telefono|chiama\\p{L}*|telefone|ligue|bel');
  const NOT_CALL = cue('f|fax|telefax|whatsapp|sms|text|isbn|issn|vat|iban|swift|sort code|account|card|ref|reference|order|invoice|registration|registered|company|charity|licen[cs]e|(booking|serial|part|model) (no|number|code|ref)|e\\.?g|example|such as|like|sku|id', '?!');
  const CANDIDATE = /(?:\+\d[\d ]{1,6}|0\d{1,4}) ?\/ ?\d[\d -]{3,12}\d|(?:\(?\+)?\(?\d[\d ().\u00a0\u2009\u202f\u2011\u2013-]{4,24}\d/g;
  const NORTH_AMERICAN = /^(1[ .-]?)?(\([2-9]\d\d\) ?|[2-9]\d\d[ .-])\d{3}[ .-]\d{4}$/;
  const DATE = /^\d{1,2}([./-])\d{1,2}\1(19|20)\d\d(?!\d)/;
  const isNumber = (said, before, tel) => {
    const digits = said.replace(/\D/g, '');
    if (digits.length < leastDigits || digits.length > mostDigits || DATE.test(said)) return false;
    if (tel) return true;
    if (NOT_CALL.test(before) && !CALL.test(NOT_CALL.exec(before)[0])) return false;
    if (/^\(?\+/.test(said) || (/^\(?00/.test(said) && digits.length - 2 >= leastAbroad)) return digits.length >= leastAbroad;
    const trunk = /\D/.test(said) ? digits.length >= leastTrunk && digits.length <= mostTrunk : bareTrunk.includes(digits.length);
    return (/^\(?0[1-9]/.test(said) && trunk) || NORTH_AMERICAN.test(said) || CALL.test(before);
  };
  const phones = new Map();
  for (const { block, text, nodes } of inOrder) {
    for (const found of text.matchAll(CANDIDATE)) {
      const said = found[0], at = found.index, end = at + said.length;
      if (/[\p{L}\p{N}\p{Sc}#.,/_=-]$/u.test(text.slice(0, at)) || /^([\p{L}\p{N}%/]|[.,:]\d)/u.test(text.slice(end))) continue;
      const { link, holder } = nodes.find((n) => n.end > at + said.search(/\d/));
      const href = link ? link.getAttribute('href').trim() : '';
      if (/^(sms|whatsapp):|wa\.me|whatsapp\.com/i.test(href)) continue;
      const line = text.slice(0, at).split('\n').at(-1);
      const before = /\p{L}/u.test(line) ? line : squash(block.previousElementSibling?.textContent || '');
      const tel = /^tel:/i.test(href);
      if (!isNumber(said, before.slice(-cueReach), tel)) continue;
      const to = tel ? `tel:${decoded(href.slice(4)).split(/[;,]/)[0].replace(/\((?!0\))|(?<!\(0)\)|[\s.-]/g, '')}` : 'no phone link';
      const where = link || holder;
      phones.set(where, [...(phones.get(where) || []), { said: `${squash(said)} \u2192 ${to}`, same: !tel || to.endsWith(said.replace(/\D/g, '').slice(-sameDigits)) }]);
    }
  }
  for (const [el, numbers] of phones) {
    set(el, 'phone', numbers.map(({ said }) => said).join(' / '));
    set(el, 'phone-same', numbers.every(({ same }) => same) ? 1 : 0);
  }
}
"""
)

STATUS_JS = "() => performance.getEntriesByType('navigation')[0]?.responseStatus ?? 0"


def stamp(page, parts, sizes=()):
    page.evaluate(
        STAMP_JS,
        {
            "parts": list(parts.values()),
            "logo": parts.get("logo"),
            "places": probe.PLACES,
            "iconMeasures": page_icons.measures(parts),
        },
    )
    measures = {"edge": EDGE, "places": probe.PLACES}
    page.evaluate(HEADINGS_JS, measures)
    page.evaluate(
        LISTS_JS,
        {
            **measures,
            "greys": greys(page.evaluate(MARKER_COLOURS_JS)),
            "sameRow": SAME_ROW,
            "indents": LIST_INDENT,
            "dotMost": DOT_MOST,
            "lineLong": LINE_LONG,
        },
    )
    page.evaluate(
        ICON_FACTS_JS,
        {
            **measures,
            **ICON_FACTS,
            "strokes": ICON_STROKES,
            "strokeSlack": STROKE_SLACK,
            "iconSizes": sizes,
            "iconMeasures": page_icons.measures(parts),
        },
    )
    page.evaluate(
        LINKS_JS,
        {
            **measures,
            **LINK_FACTS,
            "iconMeasures": page_icons.measures(parts),
        },
    )
    page.evaluate(IMAGES_JS, IMAGE_WAIT_MS)
    shots = page.locator("[data-vault-ink-want]")
    for i in range(shots.count()):
        icon = shots.nth(i)
        icon.evaluate(
            "(el, ink) => el.setAttribute('data-vault-ink', ink)",
            ink(icon.screenshot(animations="disabled")),
        )
    page.evaluate(INK_LEAD_JS, probe.PLACES)


def icon_sizes(blocks):
    return [
        float(v)
        for block in blocks
        for r in block.rules
        if r.id == "vault.icon-size" and r.must.op == "in"
        for v in r.must.values
    ]


def greys(colours):
    return [
        css
        for css, rgba in colours.items()
        if rgba
        and probe.colour_space.oklch("#{:02x}{:02x}{:02x}".format(*rgba[:3]))[1]
        < GREY_CHROMA
    ]


def ink(png):
    rgb = np.asarray(Image.open(io.BytesIO(png)).convert("RGB"), dtype=float)
    flat = rgb.reshape(-1, 3)
    colours, counts = np.unique(flat, axis=0, return_counts=True)
    distance = np.linalg.norm(flat - colours[counts.argmax()], axis=1)
    top = distance.max()
    return round(float(distance.mean() / top), probe.PLACES) if top else 0


def served_head(browser, url, *, timeout):
    with conditions.open_page(
        browser, "about:blank", scripts_off=True, timeout=timeout
    ) as page:
        sent = []

        def first_document_only(route):
            if route.request.is_navigation_request():
                if sent and route.request.frame == page.main_frame:
                    return route.abort("aborted")
                sent.append(route.request.url)
            route.continue_()

        page.route("**/*", first_document_only)
        page.goto(url, wait_until="load")
        return page.evaluate(HEAD_FACTS_JS)


def stamp_head(page, served):
    live = page.evaluate(HEAD_FACTS_JS)
    page.evaluate(HEAD_JS, {"served": served, "live": live})


def missing_url(url):
    parsed = urllib.parse.urlsplit(url)
    if parsed.scheme not in ("http", "https"):
        return None
    return urllib.parse.urlunsplit(
        (parsed.scheme, parsed.netloc, f"/vault-missing-{secrets.token_hex(8)}", "", "")
    )


def run(browser, url, blocks, *, parts, timeout, jobs=1):
    named = {n for b in blocks for r in _rules(b) for n in part_names(r)}
    given = {**dict.fromkeys(named), **parts}
    loads = {PAGE: url, RTL: url, ORIENTED: url, MISSING: missing_url(url)}
    read = collections.defaultdict(dict)
    tick = progress.Progress("dom").tick
    to_load = [
        load
        for load in dict.fromkeys(b.load for b in blocks)
        if loads[load] is not None
    ]
    served = None
    if PAGE in to_load:
        served = served_head(browser, url, timeout=timeout)
        tick(served=(1, 1))

    def read_load(browser, k, load):
        target, got, unread = loads[load], {}, []
        with reveal.open_watched(
            browser,
            target,
            direction="rtl" if load == RTL else None,
            init_scripts=(LISTEN_JS,),
            timeout=timeout,
        ) as page:
            widths = tuple(ORIENTATIONS) if load == ORIENTED else WIDTHS
            for n, width in enumerate(widths, 1):
                if load == ORIENTED:
                    revealed = load_turned(page, target, (width, ORIENTATIONS[width]))
                elif load == MISSING:
                    conditions.load(page, target, width, conditions.HEIGHTS)
                    if failed := conditions.failed_faces(page):
                        why = f"the error page: {'; '.join(failed)}"
                        got[width] = {
                            i: [
                                probe.Result(r, [_unjudged(r, why)])
                                for r in block.rules
                            ]
                            for i, block in enumerate(blocks)
                            if block.load == load
                        }
                        tick(load=(k, len(to_load)), width=(n, len(widths)))
                        continue
                    revealed = reveal.through(page)
                else:
                    revealed = reveal.load_revealed(
                        page, target, width, conditions.HEIGHTS
                    )
                unread += [(load, *t, width) for t in revealed.unread]
                stamp(page, parts, icon_sizes(blocks))
                if load == PAGE:
                    stamp_head(page, served)
                if load == MISSING:
                    page.evaluate(
                        "(s) => document.documentElement.setAttribute('data-vault-status', s)",
                        page.evaluate(STATUS_JS),
                    )
                got[width] = {
                    i: _block(page, block, given)
                    for i, block in enumerate(blocks)
                    if block.load == load
                }
                tick(load=(k, len(to_load)), width=(n, len(widths)))
        return got, unread

    def share(browser, mine, step):
        return [read_load(browser, k, load) for k, load in mine]

    unread = collections.defaultdict(set)
    for got, missed in runner.spread_records(
        browser, list(enumerate(to_load, 1)), share, jobs=jobs
    ):
        for width, held in got.items():
            read[width].update(held)
        for load, subject, why, width in missed:
            unread[load, subject, why].add(width)
    swept = []
    for width in dict.fromkeys((*WIDTHS, *read)):
        results = []
        for i, block in enumerate(blocks):
            got = read[width].get(i)
            if got is None and loads[block.load] is not None:
                got = [probe.Result(r, []) for r in block.rules]
            elif got is None:
                got = [
                    probe.Result(
                        r,
                        [
                            _unjudged(
                                r,
                                "a local file has no site to ask for a missing address",
                            )
                        ],
                    )
                    for r in block.rules
                ]
            results += [
                probe.Result(block_line(block, r.rule), r.subjects) for r in got
            ]
        swept.append((width, results))
    return swept, reveal.listed(unread, ("load", "subject", "why"))


def downgrade(found, blocks, unread):
    missed = {u["load"] for u in unread}
    for f in found:
        loads = {b.load for b in blocks if f["id"] in {r.id for r in b.rules}}
        f["answer"] = reveal.held_back(f["answer"], loads & missed)


def load_turned(page, url, view):
    width, height = view
    square = width - 1 if height > width else width + 1
    reveal.load_revealed(page, url, width, None, view=(width, square))
    other = page.evaluate(TURN_JS)
    revealed = reveal.load_revealed(page, url, width, None, view=view)
    page.evaluate(STAMP_ROOT_JS, turned_facts(page.evaluate(TURN_JS), other))
    return revealed


def turned_facts(here, other):
    ways = [_most(got["letters"]) for got in (here, other)]
    turn = (ways[0] - ways[1]) % 360 if None not in ways else 0
    shown, elsewhere = (sum(got["letters"].values()) for got in (here, other))
    return {
        "turned": f"{ways[0]} degrees" if ways[0] and turn in QUARTER_TURNS else None,
        "shown-share": str(round(shown / elsewhere, probe.PLACES))
        if elsewhere
        else None,
        "turn-asked": next(
            (
                text
                for text in here["said"]
                if len(text) <= MESSAGE_CHARS
                and (
                    SIDEWAYS.search(text)
                    or (
                        text not in other["said"]
                        and (TURN_IT.search(text) or ONE_WAY.search(text))
                    )
                )
            ),
            None,
        ),
    }


def _most(letters):
    way = max(letters, key=letters.get, default=None)
    if way in (None, "askew") or letters[way] * 2 <= sum(letters.values()):
        return None
    return int(way)


def _rules(block):
    return [block.when, *block.rules] if block.when else block.rules


def _block(page, block, parts):
    if block.when is not None:
        (held,) = probe.read(page, [block.when], parts)[0].subjects
        if held.verdict != "pass":
            return [probe.Result(r, []) for r in block.rules]
    return probe.read(page, block.rules, parts)


def _unjudged(rule, why):
    return probe.Subject(rule.select.text, None, "unjudged", why)


def block_line(block, rule):
    where = (
        block.load
        if block.when is None
        else f"{block.load}, when {block.when.select.text}"
    )
    return rule._replace(line=f"[{where}] {rule.line}")


def report(url, found, unread):
    lines = [f"check-dom: {url}"]
    for f in found:
        lines.append(f"{f['id']}: {f['answer']}")
        if f["answer"] == "not judged" and not f["unjudged"]:
            lines.append("  not judged: text on its load went unread, listed below")
        for bucket, title in (("misses", "miss"), ("unjudged", "not judged")):
            for held in f[bucket]:
                lines.append(
                    f"  {title}, {_widths(held)}: {held['line']}: {held['subject']} {probe.shown(held['value'])}: {held['why']}"
                )
    lines += reveal.listed_lines(unread)
    return "\n".join(lines)


def _widths(held):
    if held["from"] == held["to"]:
        return f"{held['from']} px"
    if (held["from"], held["to"]) == WIDTHS:
        return " and ".join(str(w) for w in WIDTHS) + " px"
    return f"{held['from']}–{held['to']} px"


def parse_args(argv):
    p = argparse.ArgumentParser(
        prog="check-dom.py",
        description="Answer the DOM records in check-dom.table: counts, attributes, presence and head tags.",
    )
    p.add_argument("url", help="an http(s) URL, or a local HTML file")
    p.add_argument("--out", required=True, metavar="DIR", help="where dom.json goes")
    probe.part_arguments(p)
    p.add_argument("--table", default=TABLE, metavar="FILE", help="the rule table")
    p.add_argument(
        "--timeout",
        type=int,
        default=runner.LOAD_TIMEOUT_MS,
        metavar="MS",
        help="for each load",
    )
    runner.jobs_argument(p, "make the loads")
    conditions.add_date(p)
    at = p.parse_args(argv)
    at.parts, _ = probe.part_options(p, at)
    try:
        with open(at.table, encoding="utf8") as fh:
            at.blocks = parse(fh.read())
    except OSError as exc:
        p.error(f"cannot read --table {at.table}: {exc.strerror}")
    except TableError as exc:
        p.error(f"--table {at.table}: {exc}")
    at.url = runner.page_url(p, at.url)
    return p, at


def main(argv):
    p, at = parse_args(argv)
    when, json_path = answers_file.start(at.out, "dom.json")

    def go():
        with conditions.chromium(at) as browser:
            return run(
                browser,
                at.url,
                at.blocks,
                parts=at.parts,
                timeout=at.timeout,
                jobs=at.jobs,
            )

    try:
        got, code = runner.run_browser(
            go, at.timeout, at.url, conditions.cannot_check(at.url)
        )
    except probe.ProbeError as exc:
        p.print_usage(sys.stderr)
        print(f"check-dom.py: error: --table: {exc}", file=sys.stderr)
        return 2
    if code:
        return code
    swept, unread = got
    rules = [r for _, results in swept[:1] for r in (x.rule for x in results)]
    found = probe.findings(rules, swept)
    downgrade(found, at.blocks, unread)
    answers_file.write(
        json_path,
        at.url,
        when,
        parts=at.parts,
        answers={f["id"]: f["answer"] for f in found},
        findings=found,
        text_not_judged=unread,
    )
    print(report(at.url, found, unread))
    print(conditions.shown_line(at))
    print(f"every finding: {json_path}")
    return 1 if any(f["answer"] == "fail" for f in found) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
