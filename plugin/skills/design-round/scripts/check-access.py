#!/usr/bin/env python3
"""check-access.py — measures a web candidate against the access rule records
in design-critique's rules/ that a script answers:
WCAG 2.2 AA text contrast (1.4.3), control edges (1.4.11), target size
(2.5.8), links told apart by colour alone (1.4.1, by technique G183), reach
by keyboard (2.1.1), focus shown and not hidden (2.4.7, 2.4.11), a pause
for long motion (2.2.2), the contrast questions access-contrast.py reads:
the contrast ladder, controls on a photo, text on a fill, chart marks, edges
under forced colours, and each colour scheme the page ships, and the keyboard
and focus questions access-keys.py reads: a skip link, source order,
scrolling boxes, composite widgets, menus, a declared carousel, and how focus
rings are drawn, coloured and triggered.

USAGE
  python3 check-access.py <url or file> --out DIR [--logotype SELECTOR]… [--parts FILE]
        [--contrast-table FILE] [--date YYYY-MM-DD] [--timeout MS] [--jobs N]
  python3 check-access.py <url or file> --out DIR --pointer [--pointer-table FILE]
        [--date YYYY-MM-DD] [--timeout MS]
  python3 check-access.py <url or file> --out DIR --schemes [--logotype SELECTOR]… [--parts FILE]
        [--contrast-table FILE] [--date YYYY-MM-DD] [--timeout MS] [--jobs N]

It loads the page at conditions.py's desktop and phone widths, the latter
with a touch screen, each in a browser of its own where --jobs and free
memory allow, lets its fonts load and its animations finish as
conditions.py does. scroll-reveal.py scrolls a page that watches its scrolling once through
before it is measured; text it could not judge is listed under cannot
measure. It measures each question at both:

- vault.contrast: every line of text, each ::before and ::after whose content
  holds text, and each form control's value, button label, chosen option or
  placeholder, against what is drawn behind it, read
  from a screenshot taken with the text made invisible, so a photo, gradient
  or overlapping box counts as it is drawn. Only the pixels a glyph covers are
  read, found by drawing the text black and then white and keeping those that
  differ by more than access-pixels.py's PAINT_NOISE, and the worst of them
  is the figure, as WCAG F83 asks of the background behind each letter. Text
  a box over it dims, a veil or wash, shown by shooting it again with the box
  lifted off, is read at the share of its colour that gets through; where none
  of its glyphs show it is listed under cannot measure, naming the box, for a
  critic to look. Text whose box meets another text's is not shot that way:
  where a box over it paints, it is listed under cannot measure, naming the
  box. Otherwise it, text that moves between those shots and text behind a
  shown [aria-modal=true] are read without this, as is text behind an open modal dialog, which no hit test reaches. On a
  page whose size changes between those shots, even when they are taken
  again, each text's whole box is read, and a note says so. A
  line in the text's own colour crossing it, up to 3 px thick, such as a rule
  or an underline drawn under the letters, is left out of that background.
  Text a fixed or sticky box shorter than the window lies over at load, a
  header or booking bar, is read from shots with each such box hidden, as a
  visitor scrolls it clear, and a note names it, where some scroll shows it
  clear of the box; a video or canvas inside such a box does not stop it being
  read. Text no scroll clears, such as a header's first lines or a short page's
  last under a bottom bar, and text inside a fixed or sticky box are read as
  drawn. Text in a Tab stop hidden at rest, as a skip link is, in a box under
  2 px each way or laid off the page until focus brings it on, is read as it
  shows once focused, from window shots with the window scrolled to it; its
  generated text cannot be measured. On a page with an endless animation
  running, every such loop is held still at the same point of its own loop
  for all of a reading's shots, and text, at rest or focused, is read at each
  of access-page.py's PHASES and at each keyframe of a loop that changes
  colour: the worst reading is the figure, and a fault names its point.
  4.5:1 is needed, or 3:1 for large text, 24 px or 18.66 px bold (WCAG's
  18 pt and 14 pt). Text in a disabled control is exempt, and text under a
  --logotype selector, a logotype the project's rules file names, which WCAG
  exempts: it is reported as exempt where it would fail or go unmeasured.
  Text over a video or canvas, text filled with a background image, text whose
  fill the page holds with its own !important rule, SVG text and generated
  text whose box the browser does not give cannot be measured;
- vault.control-edges: each text field, text area and select box, and each
  checkbox, radio or switch the page draws itself (`appearance: none`, or an
  ARIA role), must show its edge at 3:1 against what is behind it, read from a
  shot with the control hidden, so a neighbour's edge flush against it does
  not count as its own. Its edge is read one side at a time, the 2 px outside
  the box and the 3 px inside it, a line at a time, and its fill too; the best
  of these is the figure. Where the control draws no edge or fill, a box drawn
  close around it, holding no other control, is read as its edge. A control
  with no edge drawn at all passes. A disabled
  control is exempt. A control on or beside something a script moves, such
  as a video or canvas, a pixel there changing by more than access-pixels.py's
  PAINT_NOISE between two shots, cannot be measured;
- vault.target-size: every link, button, form control or element with a
  click handler or a tab stop is measured. One under 24x24 px passes only by
  WCAG's spacing exception: no other target within 12 px of its centre, and no
  other undersized one's centre within 24 px. A box holding the part that only
  takes focus, matched by its tabindex alone, is no target beside it; one with
  a click, press or touch handler of its own (React's included) is, body's
  listeners, which delegate, aside. Nor is a tree item beside an item in its
  child group. Exempt are links set in running
  text, a Tab stop hidden at rest in a box under 2 px each way or off the
  page until focus brings it on, and, by WCAG's user-agent exception, a
  form control at the size the browser gives a copy of it in a blank frame;
- vault.colour-script: a link inside a block of text that holds text of its
  own, outside any block nested in it, must differ from that text by more than
  colour (an underline or overline, a bottom border, an outline or shadow in a
  colour that shows, a background other than the one behind it, bold against
  regular, italic against upright) or reach 3:1 against it. No cue on hover or
  focus is asked;
- vault.contrast-ladder: a link or button named by its icon alone, drawing
  no text, must show the icon at the table's icon figure against the colours
  next to it, read up to access-contrast.py's RING_PX px past its antialiased edge in a shot as
  drawn, the icon found by drawing it black and then white; a checkbox, radio
  or switch the page draws itself (or its label, where the input is hidden)
  must change by the state figure between checked and unchecked, the median
  over the pixels that change. Text in a thin face, a weight or a stem
  (face-profile.py) under the table's, that passes vault.contrast but not the
  ladder's aim is noted, not failed, read at the same held points as
  vault.contrast;
- vault.controls-on-photo: a link or button drawn over a photo, an <img> or a
  url() background with no opaque box between, must show its glyph (its text
  and icons) against the colours next to it, or its own fill or border against
  those outside it, at the table's figure, so its own backdrop, halo or shadow
  counts and the image's worst pixel beside it decides. One over a video or
  canvas cannot be measured. In the declared carousel, a row of two or more
  controls drawing no text or icon, its page dots, must hold one that differs
  by more than opacity. With no carousel declared, each such row on the page
  whose names match but for a number ("Slide 1", "Slide 2", or none) cannot
  be measured, and its reason says no carousel was declared;
- vault.fill-text: text and icons on an opaque fill of one colour take a light
  colour on a fill under the table's luminance split and a dark one at or
  above it, and a partner in the fill's own hue (both at the table's OKLCH chroma
  for a hue or more, within its HUE_SAME degrees) sits the table's gap apart in OKLCH
  lightness, its large gap for large text and icons, read at each point
  vault.contrast holds a loop at, the first that fails named;
- vault.chart-contrast: in the declared chart, each SVG shape, one a <use>
  draws included, and each HTML box holding no shown painted box or svg,
  painted with a fill or a stroke, is read in a shot painting each in
  colours of its own: a filled mark against the ground, the stroke round it
  and every filled mark beside it, a line against the ground, or against
  the filled marks beside it where it has no ground beside it, and also,
  where at least a quarter of it has a filled mark of another colour on both
  sides, against those, at the table's figure. A shape whose fill encloses no area is a line. The box
  holding every other mark is the plot's ground, unless it is an open line or
  curve. Ground outside the chart's own box is read only where a mark has none
  inside it. A mark matching the
  declaration's unneeded-mark, or inside an element matching it, is measured
  and, where it falls short, listed as exempt, not faulted; every other mark
  is read in a shot with it hidden, against what is there without it, but
  against an unneeded filled mark at least BAND_PX wide and tall where one lies
  under it. A box holding text that falls short may be a mark or a label, so
  cannot be measured. An
  unneeded-mark matching no mark of the chart, or declared with no chart, is
  a note. Whether a visitor needs each exempt mark is vault.chart-carried's. A
  chart on a canvas or image, a mark painted with a gradient or pattern, or a
  chart whose marks show in none of its shots or are replaced by the page
  between them, cannot be measured; nor can a <use> of a symbol, a whole svg
  or another file, the marks a <use> draws where its shapes alone do not redraw
  the chart alike, or a chart holding no paint to read; nor can markers, an SVG
  image, a painted pseudo-element, a box in a foreignObject or painted only by
  a shadow or outline, a progress, meter, video, iframe, object or embed, or a
  line with neither ground nor filled mark beside it. Each chart and its box keep their size
  while it is shot. A mark outside what a scrolling box shows is
  scrolled into it, shot and read there, as are the text and edges
  vault.contrast and vault.control-edges read and the controls, state marks and
  fills the other contrast readings take; one no scroll shows cannot be
  measured. A text, edge or mark longer than its box is read a boxful at a
  time, an edge or mark judged on its faintest. With no chart declared, each canvas,
  and each outermost SVG holding a polyline or three or more paths, rects, lines, circles,
  ellipses or polygons, longer than an icon and not hidden as decoration,
  cannot be measured, and its reason says no chart was declared;
- vault.forced-colours-edge: a control told from its ground by nothing but a
  shadow, a gradient or a fill, drawing no border on all four sides,
  must draw a border all round or an outline once forced colours are on;
- vault.theme-contrast: the page is loaded again in a dark scheme and under
  prefers-contrast: more, and each one that changes any colour the page draws
  with its endless animations held and its others finished is measured as
  the light page is, for vault.contrast, vault.control-edges and the
  questions above, under more contrast text held to the ladder's aim line and
  every other role to its more line;
  each fault there is this question's, as is each part, by subject and role,
  read in light and dark whose worst ratio sits on a lower rung of the
  ladder in dark, a rung being the highest of its role's floor and top it
  clears, capped at the top. A mark or logotype exempt in either scheme but
  not on the light page is listed here as exempt;
- vault.keyboard: Tab walks the page from its top to its end, then Shift+Tab
  walks it back. Every part a pointer can work must take
  focus: a link, button, form control or ARIA widget, or an element with a
  click, press or touch handler of its own (React's included). A part counts
  as reached when it, a part it holds or the control holding it took focus,
  or one of its radio group or composite widget did, or another link to the
  same address did. A handler a page sets on the document for many parts is
  not seen. A note names each closed <details> holding a part a pointer can
  work that the check could not open;
- vault.focus: at each forward stop, once its transitions end, the region
  judged and STILL_MARGIN px around it are shot focused, then blurred, twice
  over; a pixel that differs between the two shots of one state moves by
  itself and is left out, with every pixel within STILL_MARGIN px of it.
  Pixels on the part and on up to WRAPPERS wrappers holding no other tab stop,
  or FOCUS_REACH px around any of them, that change by 3:1 or more are its
  indicator, which must cover a 1 px line along the part's longer side. A
  control hidden for a screen reader is judged on its label, or else the
  nearest wrapper that shows. A part with something opaque over it at every
  one of nine points, each asked of the part's own root, a shadow root's
  included, is hidden under that, named by its fixed or sticky box, whatever
  its ring shows. Back with Shift+Tab, only that is judged, as a
  sticky header hides a part scrolled to the window's top. A change of colour
  alone counts: whether colour is the only signal is the colour questions'.
  Focus inside a frame whose page this one can read is walked there and judged
  where the frame shows it; inside one it cannot read, another site's, it is
  judged only at the frame, which must show and lie under nothing, as a page
  cannot style a frame that holds focus;
- vault.pause: on a fresh load, each animation running from the start whose
  active span is over 5 s, and each video playing that loops or runs over 5 s
  without its own controls, fails unless a button, switch or checkbox named
  for pausing, stopping or hiding it stops it when clicked. So does a
  declared carousel shown whose box or those inside it, or the images they
  show, change past 5 s from load and within ROTATE_MS of that, or whose
  pixels in the window change between the check's first look past 5 s and the
  end of that span, unless such a control, clicked with the pointer then
  moved off, holds it still for its slide's span as vault.carousel-focus
  timed it, or ROTATE_MS where that timed none, and STILL_SLACK_MS more. One
  that holds still through that watch while the page still runs an interval
  or holds a pending timeout cannot be measured, as it may turn more slowly.
  Where no declared carousel holds still so, nor can a page that still runs
  an interval which did not fire in that ROTATE_MS watch, or holds a pending
  timeout set for longer than ROTATE_MS or ran one after that watch, unless
  such a control, clicked, clears it and sets no other timer of either kind;
  a timeout that fires while the controls are tried was not watched, so is
  not cleared. Outside a
  declared carousel, where in that window a script changes an attribute, past
  the caret style a screenshot writes, adds or removes nodes, changes text or
  scrolls a box, or an animation or transition starts, the changed element's
  parent cannot be measured unless a control holds it still for ROTATE_MS and
  STILL_SLACK_MS. An entrance that ends within 5 s is no such change, and one
  is watched for only where a carousel is declared or the page, at the read,
  still runs an interval, holds a pending timeout or asks for frames; an
  undeclared one slower than ROTATE_MS is seen only by its timer. A long
  animation that ends before the check could try a control, or while it tries
  them, an element a script moves frame by frame, and a canvas, image or SVG
  whose pixels change across WATCH_MS without an animation the browser lists,
  cannot be measured;
- vault.skip-link: where a Tab stop outside the main element comes before it,
  the first stop, past any in a dialog or a fixed or sticky cookie or consent
  banner, must link to the main element or something in it, and show whole in
  the window when focused. A page with navigation and no main element cannot
  be measured;
- vault.visual-order: no tab stop has a positive tabindex, and where a box's
  children are moved by `order`, a reversed flex direction or wrap, grid
  placement, dense grid flow, or a child holding a tab stop positioned
  absolutely, those holding a tab stop or text (only a tab stop for an
  absolute child) must show in rows, read in the page's direction, in their
  source order. A fixed or sticky child, or one off the page, is left out;
- vault.scroller-focus: a box that scrolls and holds nothing the Tab key
  reaches must have tabindex="0", role="region" and a name. Chrome makes such
  a box focusable by itself; other browsers do not, so the markup is read;
- vault.roving-focus: a tab list, radio group, toolbar, listbox, grid, tree
  grid, tree or menu bar takes one Tab stop, entered on its selected, checked
  or pressed item, else its first, unless the widget itself takes focus; on a
  fresh load, its arrow key (Right, or Down for a listbox, radio group, tree
  or tree grid, or as aria-orientation says) must move focus, or
  aria-activedescendant, to another of its items. A chip set or segmented
  control with none of these roles is not found;
- vault.menu-focus: each menu drive-overlay.py finds a button opening, on a
  fresh load: Enter opens it with focus on its first item, Down Arrow moves to
  the next, Escape shuts it and gives focus back to the button, Tab shuts it,
  and Up Arrow, where it opens it, opens it on its last item;
- vault.carousel-focus: for each carousel the --parts declaration names, no
  Tab stop, and no text outside inert or aria-hidden, lies outside the
  carousel's box at load, as on a slide out of view, and its rotation
  control, a button named pause, stop, play, start or resume, is its first
  stop. On a fresh load, a carousel whose pixels change within ROTATE_MS,
  timed from one slide to the next, must hold still for that span and
  STILL_SLACK_MS more while focus is in it and while the pointer is over it,
  and focus must stay on its previous and next buttons when Enter presses
  them. One that never holds still between slides cannot be measured. With no
  carousel declared, each row of page dots vault.controls-on-photo finds
  cannot be measured, and its reason says no carousel was declared;
- vault.ring-outline: at each forward stop, where focus changes how the part,
  its label or a wrapper is drawn, an outline must be among the changes, or a
  transparent outline drawn on focus behind a shadow ring; a change of
  box-shadow, border or background alone fails. The blurred look is read once
  the page's transitions end, as the focused one is;
- vault.focus-colour-kept: every focus ring is drawn in one colour, and no
  link's text, nor any button's or selected, current, pressed or checked
  item's fill or edge, is drawn in it, black, white and greys (channels
  within CHROMA of each other) aside. Its hover and brand colours are
  vault.focus-colour's;
- vault.focus-visible: a stop vault.focus finds showing nothing whose outline
  is none had the browser's ring taken off. At desktop width, on a fresh
  load, a button a rule styles on :focus, one for each set of such rules (one
  for each class list where a style sheet cannot be read), clicked with the
  mouse with its click kept from the page, must draw no outline or shadow it
  did not draw at rest, and a text field, one of each class list, clicked into
  must draw some change, each look read once the page's transitions end.

Each closed <details> whose <summary> a person could click is then opened, on
a load of its own, one nested in another after it, a `name` group one member at
a time, and menus whose panels cross one at a time. Only what it holds is
judged there, so what an open panel covers or pushes down is not failed for
that. vault.pause, vault.menu-focus and what vault.carousel-focus and
vault.focus-visible find by driving read the closed page. One
the page replaces or keeps changing as it opens cannot be measured.

The walked questions read the page's own Tab stops, not those inside a frame,
and a note says where focus entered one.

--pointer answers vault.coarse-target alone, into DIR/pointer.json: each
target's size under a coarse and a fine pointer at both widths, by
access-pointer.py, with its coarse floor read from check-access-pointer.table
beside this script or --pointer-table FILE. It reads neither --parts nor
--contrast-table.

--schemes answers three questions alone, into DIR/schemes.json, from loads of
the page light, dark, each of these under prefers-contrast: more, and under
forced colours with each. Each closed <details> is opened in every one of
those loads, and what it holds is set against the same <details> open in the
others; one read in one and not in another cannot be measured:

- vault.dark-palette, where a dark scheme changes any colour the page draws:
  each link on no fill of its own, and each text or icon up to
  access-contrast.py's STRAY_CHART_PX in a hue, must hold in dark the rung of
  the contrast ladder it holds in light, and a text keep its hue within
  HUE_KEPT degrees; each opaque box holding text or an icon that is lighter
  than the middle of the table's two container tones in light must be darker
  than it in dark, and hold its hue. The declared brand-fill, and a box that
  sets a light color-scheme of its own, are listed as exempt. A
  filter: invert() on the root, the body or a box over INVERT_SHARE of the
  page, in dark alone, fails, and nothing else of the page, or of the
  <details> that holds it, is read;
- vault.more-contrast: in each theme the page ships, each text, icon, edge,
  state and chart mark vault.contrast-ladder reads on its role's lower rung
  must read higher once more contrast is asked for;
- vault.forced-marks: each text, icon, state and chart mark the light page
  draws must still show under forced colours, at the table's icon figure or
  what it had on the page if that is less. An icon is an inline SVG, an SVG
  image, a masked box, or an empty box or ::before or ::after drawn by its
  background, in a control with no text or no longer than STRAY_CHART_PX; one
  drawn behind text or a smaller icon is a ground, and left out. A state is a
  checkbox or radio the page draws, or a part with aria-checked,
  aria-selected, aria-pressed or aria-current, read against its look turned
  off, with the class and data attributes of a neighbour in the other state.
  The marks of the declared chart are read one by one, its unneeded-mark listed
  as exempt. Each part setting forced-color-adjust: none must be the declared
  chart, swatch or colour-picker, or lie in it.

Each question's answer is "pass", "fail" or "cannot measure"; a question
that cannot be measured goes to the look critics. Pure decoration is
exempt from contrast but still reported: say so beside it in the round folder.

It writes DIR/access.json, every question's answer with each finding,
exemption and note and the widths it holds at, deleting any an earlier run left there.

--parts is the building session's parts declaration, {"declared": {<part>:
<its CSS selector, or null>}}, naming the declared chart, its unneeded-mark
(the marks in it a visitor needs no contrast on), the carousel, the swatch
and colour-picker, whose colours are their content, and the brand-fill, each
box filled in a brand colour; null declares the page has none. Its carousel is
also the one vault.carousel-focus judges.
--contrast-table, check-access-contrast.table by default, gives every contrast
figure.

EXITS 0 every question passes / 1 a fault (each printed) / 2 the arguments are
wrong, a --logotype or --parts selector that is no CSS selector, a --parts file
that is not a declaration and a --contrast-table or --pointer-table line it
cannot run included / 3 Playwright, its browser, numpy or Pillow is missing / 4
the page did not render in time / 5 the browser refused the page / 6 no fault,
but a question cannot be measured, or a web face the page uses never loaded, so
none is answered / 7 a call hung that would never return. Exits
0, 1 and 6 print on stdout; the rest print on stderr.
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
import functools  # noqa: E402
import io  # noqa: E402
import itertools  # noqa: E402
import json  # noqa: E402

import siblings  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
from fail_open import expected  # noqa: E402


page_reading = siblings.load(HERE, "page-reading.py")
conditions = siblings.load(HERE, "conditions.py")
runner = siblings.load(HERE, "runner.py")
page_shot = siblings.load(HERE, "page-shot.py")
progress = siblings.load(HERE, "progress.py")
answers_file = siblings.load(HERE, "answers-file.py")
maths = siblings.load(HERE, "access-pixels.py")
prelude = siblings.load(HERE, "access-page.py")
details = siblings.load(HERE, "drive-details.py")
answering = siblings.load(HERE, "access-answers.py")
pseudo_boxes = siblings.load(HERE, "access-boxes.py")
keys = siblings.load(HERE, "access-keys.py")
contrasts = siblings.load(HERE, "access-contrast.py")
offview = siblings.load(HERE, "access-offview.py")
pointing = siblings.load(HERE, "access-pointer.py")
scheming = siblings.load(HERE, "access-schemes.py")
drive_pointer = siblings.load(HERE, "drive-pointer.py")
sheets = siblings.load(HERE, "sheets.py")
reveal = siblings.load(HERE, "scroll-reveal.py")

WATCH_MS = 1000  # guess, #164
PAUSE_WINDOW = (prelude.LONG_MS, prelude.LONG_MS + keys.ROTATE_MS)  # #628
WALK_SLACK = 20  # guess, #501

CLICKS_JS = r"""
const handlesClick = (el) => ACT_EVENTS.some((k) => el['on' + k]) || window.__acts.has(el) ||
  Object.keys(el).some((x) => x.startsWith('__reactProps$') && REACT_PROPS.some((p) => el[x] && el[x][p]));
"""

MEASURE_JS = (
    CLICKS_JS
    + page_reading.LABEL_JS
    + r"""
(LOGOTYPES) => {
  const bad = badSelectors(LOGOTYPES);
  if (bad.length) return { bad };
  const logotype = (el) => LOGOTYPES.find((s) => el.closest(s)) || null;
  const ancestors = (el) => { const out = []; for (let e = el; e; e = e.parentElement) out.push(e); return out; };
  const fillOf = (cs, opacity) => {
    const color = rgba(cs.webkitTextFillColor && rgba(cs.webkitTextFillColor)[3] > 0 ? cs.webkitTextFillColor : cs.color);
    return [...color.slice(0, 3), color[3] * opacity];
  };
  const clipped = (styles) => styles.some((s) => /text/.test(s.backgroundClip || s.webkitBackgroundClip));
  const FIELD = /^(text|email|search|tel|url|password|number|date|datetime-local|month|week|time)$/;

  const resting = (window.__resting = restingStops());
  const restingIn = (el) => resting.some((r) => r.contains(el));

  // #1083
  const aside = (window.__aside = []);
  const textRects = (el) => {
    const all = document.createRange();
    return [...el.childNodes].filter((n) => n.nodeType === Node.TEXT_NODE && /\S/.test(n.data)).flatMap((n) => {
      all.selectNodeContents(n);
      return [...all.getClientRects()].map((r) => box(r));
    });
  };
  const writingBox = (el) => {
    const [l, t, r, b] = contentBox(el);
    if (el.localName !== 'textarea') return [l, t, r, b];
    const x = l - el.scrollLeft, y = t - el.scrollTop;
    return [x, y, x + el.scrollWidth - (el.clientWidth - (r - l)), y + el.scrollHeight - (el.clientHeight - (b - t))];
  };
  // #1090
  const setOff = (entry, node, drawn) => {
    const span = box(spanOf(drawn)), parts = boxfuls(node, span, drawn);
    for (const part of parts.length ? parts : [span]) aside.push({ ...entry, el: riding(node, part), boxful: parts.length > 0 });
  };
  const groupOf = (a) => aside.findIndex((x) => x.of === a.of && x.kind === a.kind && x.generated === a.generated);
  const textsIn = (top, skip, setAside) => {
    const replaced = [...document.querySelectorAll('video, canvas')].filter(shown).map((e) => box(e.getBoundingClientRect()));
    const texts = new Map();
    const walker = document.createTreeWalker(top, NodeFilter.SHOW_TEXT);
    const range = document.createRange();
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      const el = n.parentElement;
      if (!/\S/.test(n.data) || !el || ['SCRIPT', 'STYLE', 'NOSCRIPT', 'TEMPLATE', 'TITLE', 'OPTION', 'TEXTAREA'].includes(el.tagName)) continue;
      if (!shown(n) || disabled(el) || skip(el) || !inScope(el)) continue;
      range.selectNodeContents(n);
      if (setAside?.has(el)) continue;
      const drawn = [...range.getClientRects()].map((r) => box(r));
      if (setAside && drawn.some((r) => needsScroll(el, r))) {
        setAside.set(el, textRects(el));
        texts.delete(el);
        continue;
      }
      const rects = drawn.map((r) => visiblePart(el, r)).filter((r) => !empty(r));
      if (!rects.length) continue;
      if (!texts.has(el)) {
        const cs = css(el);
        const size = parseFloat(cs.fontSize), weight = parseInt(cs.fontWeight, 10);
        let why = null;
        if (el.closest('svg')) why = 'is SVG text';
        else if (clipped(ancestors(el).map(css))) why = 'is filled with a background';
        const link = el.closest('a[href]'), own = link && css(link);
        texts.set(el, { subject: label(el), link: !!link && !painted(own.backgroundColor) && own.backgroundImage === 'none', color: fillOf(cs, opacity(el)), size, weight, why, logotype: logotype(el), rects: [] });
      }
      const t = texts.get(el);
      t.rects.push(...rects);
      if (!t.why && rects.some((r) => replaced.some((v) => !empty(meet(r, v))))) t.why = 'lies over a video or canvas';
    }

    const OWN = 'input:not([type=hidden]), textarea, select';
    for (const el of [top, ...top.querySelectorAll(OWN)].filter((e) => e.matches(OWN))) {
      if (!shown(el) || disabled(el) || skip(el) || !inScope(el)) continue;
      const kind = el.localName === 'input' ? el.type : el.localName;
      if (el.localName === 'input' && !FIELD.test(kind) && !/^(submit|reset|button)$/.test(kind)) continue;
      const value = el.localName === 'select' ? (el.selectedOptions[0] || {}).text || '' : el.value;
      const hint = !/\S/.test(value) && /\S/.test(el.placeholder || '');
      if (!hint && !/\S/.test(value)) continue;
      const cs = css(el), ts = hint ? getComputedStyle(el, '::placeholder') : cs;
      if (setAside && needsScroll(el, writingBox(el))) {
        setAside.set(el, [writingBox(el)]);
        continue;
      }
      const content = visiblePart(el, contentBox(el));
      if (empty(content)) continue;
      const color = rgba(ts.color);
      texts.set(el, { subject: label(el) + (hint ? ' placeholder' : ''), color: [...color.slice(0, 3), color[3] * opacity(el)],
        size: parseFloat(ts.fontSize), weight: parseInt(ts.fontWeight, 10), why: null, logotype: logotype(el), rects: [content] });
    }
    return texts;
  };
  const asideTexts = new Map();
  const texts = textsIn(document.body, restingIn, asideTexts);
  for (const [el, drawn] of asideTexts) setOff({ of: el, kind: 'text' }, el, drawn);
  window.__restingTexts = (i) => [...textsIn(resting[i], () => false).values()];
  const entriesOf = (found) => [...found].map(([el, t]) => ({ el, rects: t.rects }));
  window.__texts = entriesOf(texts);

  const TOKEN = /"(?:[^"\\]|\\.)*"|[\w-]+\((?:[^()"]|"(?:[^"\\]|\\.)*")*\)|\/|[\w-]+/g;
  const holdsText = (content) => {
    for (const [t] of content.matchAll(TOKEN)) {
      if (t === '/') return false;
      if (t[0] === '"' ? /\S/.test(t.slice(1, -1)) : /^(counters?\(|attr\(|open-quote$|close-quote$)/.test(t)) return true;
    }
    return false;
  };
  window.__generated = [];
  window.__setOffGenerated = (i, el, r) => setOff({ of: el, kind: 'generated', generated: i }, el, r);
  const unread = [];
  for (const el of [document.body, ...document.body.querySelectorAll('*')]) {
    if (el.closest('svg') || !shown(el) || disabled(el) || !inScope(el)) continue;
    for (const pseudo of ['::before', '::after']) {
      const cs = getComputedStyle(el, pseudo);
      if (!holdsText(cs.content) || cs.display === 'none' || cs.visibility !== 'visible' || cs.opacity === '0') continue;
      if (restingIn(el)) {
        unread.push(label(el, pseudo));
        continue;
      }
      window.__generated.push({ el, pseudo, text: { subject: label(el, pseudo), pseudo: pseudo.slice(2),
        color: fillOf(cs, parseFloat(cs.opacity) * opacity(el)), size: parseFloat(cs.fontSize), weight: parseInt(cs.fontWeight, 10),
        why: clipped([cs, ...ancestors(el).map(css)]) ? 'is filled with a background' : null, logotype: logotype(el), rects: [] } });
    }
  }

  const ROLES = '[role=checkbox], [role=radio], [role=switch]';
  const CONTROL = `input:not([type=hidden]), select, textarea, button, a[href], ${ROLES}`;
  const boxesOf = (el) => {
    if (!shown(el) || disabled(el) || !inScope(el)) return null;
    const kind = el.localName === 'input' ? el.type : el.localName;
    const own = (kind === 'checkbox' || kind === 'radio') && css(el).appearance === 'none';
    if (el.localName === 'input' && !FIELD.test(kind) && !own) return null;
    const r = box(el.getBoundingClientRect());
    if (empty(r)) return null;
    const boxes = [{ subject: label(el), rect: r }], els = [el];
    for (let w = el.parentElement; w && w !== document.body && boxes.length <= WRAPPERS; w = w.parentElement) {
      const wr = box(w.getBoundingClientRect());
      if (w.querySelectorAll(CONTROL).length > 1 || wr[3] - wr[1] > r[3] - r[1] + 2 * WRAP) break;
      boxes.push({ subject: label(w), rect: wr });
      els.push(w);
    }
    return { el, boxes, els };
  };
  const controlsOf = (found) => {
    window.__boxEls = found.map((c) => c.els);
    return found.map((c) => c.boxes);
  };
  const fields = [...document.querySelectorAll(`input, textarea, select, ${ROLES}`)].map(boxesOf).filter(Boolean);
  const deferred = (c) => outOfView(c.el, c.boxes[0].rect);
  const middleUnderBar = ({ el, boxes: [{ rect: [l, t, r, b] }] }) => {
    const x = (l + r - DRAWN_PX) / 2, y = (t + b - DRAWN_PX) / 2;
    return underBar(el, [x, y, x + DRAWN_PX, y + DRAWN_PX]);
  };
  // #1106
  const shownAtRest = [];
  for (const c of fields) {
    const parts = ridden(holderOf(c.el), c.boxes[0].rect);
    if (parts.length) for (const el of parts) aside.push({ el, of: c.el, kind: 'control', boxful: true });
    else if (deferred(c)) aside.push({ el: c.el, of: c.el, kind: 'control' });
    else shownAtRest.push(c);
  }
  const controls = controlsOf(shownAtRest);
  const controlAt = (k) => {
    const { of, el, boxful } = aside[k], c = boxesOf(of);
    if (!c || !boxful) return c;
    const part = box(el.getBoundingClientRect()), wrapped = [part[0] - WRAP, part[1] - WRAP, part[2] + WRAP, part[3] + WRAP];
    const own = c.boxes[0].rect, sides = ['left', 'top', 'right', 'bottom'].filter((_, i) => Math.abs(part[i] - own[i]) <= ROUNDED_PX);
    const boxes = c.boxes.map((b, i) => ({ ...b, rect: meet(b.rect, i ? wrapped : part), sides }));
    boxes[0].group = groupOf(aside[k]);
    return { ...c, boxes };
  };

  window.__readAside = ([indexes, cutToo]) => {
    const picked = (kind) => indexes.filter((k) => aside[k].kind === kind);
    const wanted = new Set(picked('text').map((k) => aside[k].of));
    const found = textsIn(document.body, (el) => !wanted.has(el));
    for (const [el, t] of found) t.group = groupOf({ of: el, kind: 'text' });
    const inFull = (k) => !aside[k].boxful || wholeInBox(aside[k].el);
    window.__texts = entriesOf(found);
    const whole = picked('control').map((k) => [k, controlAt(k)]).filter(([k, c]) => c && !middleUnderBar(c)
      && (aside[k].boxful ? inFull(k) : cutToo ? !empty(visiblePart(c.el, c.boxes[0].rect)) : !cutByScroll(c.el, c.boxes[0].rect)));
    return {
      texts: [...found.values()],
      controls: controlsOf(whole.map(([, c]) => c)),
      read: [...picked('text').filter((k) => found.has(aside[k].of) && inFull(k)), ...whole.map(([k]) => k)],
      generated: picked('generated').filter(inFull).map((k) => [k, aside[k].generated]),
    };
  };
  window.__asideNamed = () => aside.map((a) => {
    const text = a.kind === 'generated' ? window.__generated[a.generated].text : null;
    return { kind: a.kind, group: groupOf(a), subject: text ? text.subject : label(a.of),
      logotype: text ? text.logotype : a.kind === 'text' ? logotype(a.of) : null };
  });
  // #188
  const blank = document.createElement('iframe');
  blank.style.cssText = 'position: absolute !important; display: block !important; visibility: hidden !important; left: 0 !important; ' +
    `top: 0 !important; width: ${document.documentElement.clientWidth}px !important; height: 0 !important; border: 0 !important`;
  document.documentElement.append(blank);
  const blankDoc = blank.contentDocument;
  blankDoc.open();
  blankDoc.write(document.compatMode === 'CSS1Compat' ? '<!doctype html>' : '');
  blankDoc.close();
  const uaSized = (el, r) => {
    if (!el.matches('button, input, select, textarea')) return false;
    const copy = blankDoc.importNode(el, true);
    for (const e of [copy, ...copy.querySelectorAll('*')]) e.removeAttribute('style');
    for (const a of ['size', 'cols', 'rows', 'width', 'height']) copy.removeAttribute(a);
    blankDoc.body.append(copy);
    const c = copy.getBoundingClientRect();
    copy.remove();
    return Math.abs(c.width - r.width) < PX_SLACK && Math.abs(c.height - r.height) < PX_SLACK;
  };

  const targets = [];
  for (const el of pointerTargets(restingIn)) {
    const r = el.getBoundingClientRect();
    const small = r.width < MIN_TARGET - PX_SLACK || r.height < MIN_TARGET - PX_SLACK;
    targets.push({ el, r, small, exempt: small && (uaSized(el, r) || inText(el)), cx: (r.left + r.right) / 2, cy: (r.top + r.bottom) / 2 });
  }
  blank.remove();
  const reach = (t, r) => Math.hypot(Math.max(r.left - t.cx, 0, t.cx - r.right), Math.max(r.top - t.cy, 0, t.cy - r.bottom));
  const targetFaults = [];
  const under = (o, t) => {
    if (inScope(o.el)) return false;
    const x = Math.min(Math.max(t.cx, o.r.left), o.r.right), y = Math.min(Math.max(t.cy, o.r.top), o.r.bottom);
    return window.__scope.some((d) => panelOf(d).some((r) => r.left <= x && x <= r.right && r.top <= y && y <= r.bottom));
  };
  const focusOnly = (el) => !el.matches(NAMED_TARGET) && (el === document.body || !handlesClick(el));
  for (const t of targets) {
    if (!t.small || t.exempt || !inScope(t.el)) continue;
    const near = targets.find((o) => o !== t && !(o.el.contains(t.el) && (focusOnly(o.el) || inChildGroup(t.el, o.el))) && !under(o, t) && (reach(t, o.r) < MIN_TARGET / 2 || (o.small && Math.hypot(o.cx - t.cx, o.cy - t.cy) < MIN_TARGET)));
    if (near) targetFaults.push({ subject: label(t.el), detail: `is ${Math.round(t.r.width)}x${Math.round(t.r.height)} px, and a ${MIN_TARGET} px circle on it reaches ${label(near.el)}` });
  }

  const linkFaults = [];
  document.querySelectorAll('a[href]').forEach((a) => {
    if (!shown(a) || !inScope(a) || !/\S/.test(a.textContent) || !inText(a) || cued(a)) return;
    const ratio = contrast(rgba(css(a).color), rgba(css(textBesideOf(a)).color));
    if (ratio < LINK_RATIO) {
      linkFaults.push({ subject: label(a), detail: `is told from the text around it by colour alone, at ${ratio.toFixed(2)}:1; ${LINK_RATIO}:1 or an underline is needed` });
    }
  });

  return { texts: [...texts.values()], generated: window.__generated.map((g) => g.text.pseudo), controls, targetFaults, linkFaults,
    hiddenStops: resting.length, unread };
}
"""
)

GENERATED_JS = r"""
([boxes, wanted]) => {
  const replaced = [...document.querySelectorAll('video, canvas')].filter(shown).map((e) => box(e.getBoundingClientRect()));
  return window.__generated.flatMap((g, i) => {
    g.rects = boxes[i] === null ? [] : boxes[i].map((r) => visiblePart(g.el, r)).filter((r) => !empty(r));
    if (wanted && !wanted.includes(i)) return [];
    if (!wanted && boxes[i]?.some((r) => needsScroll(g.el, r))) {
      window.__setOffGenerated(i, g.el, boxes[i]);
      return [];
    }
    if (boxes[i] !== null && !g.rects.length) return [];
    window.__texts.push({ el: g.el, pseudo: g.pseudo, rects: g.rects });
    if (boxes[i] === null) return [{ ...g.text, why: g.text.why || 'is generated text whose box the browser does not give' }];
    const over = g.rects.some((r) => replaced.some((v) => !empty(meet(r, v))));
    return [{ ...g.text, why: g.text.why || (over ? 'lies over a video or canvas' : null), rects: g.rects, generated: i }];
  });
}
"""

HIT_JS = r"""
const BAR = /^(fixed|sticky)$/;
// guess, #200
const ACROSS = [1 / 6, 1 / 2, 5 / 6];
const releasePointers = () => holdCss('*, *::before, *::after { pointer-events: auto !important }');
const barOf = (hit, el, fits = () => true) => {
  for (let e = hit; e && !e.contains(el); e = e.parentElement) if (BAR.test(css(e).position) && fits(e)) return e;
  return null;
};
"""

UNDER_JS = (
    page_reading.LABEL_JS
    + sheets.HOLD_CSS_JS
    + HIT_JS
    + r"""
(whys) => {
  const release = releasePointers();
  const short = (e) => e.getBoundingClientRect().height < innerHeight;
  const sticksAt = (bar) => {
    const s = css(bar), r = bar.getBoundingClientRect();
    if (s.position === 'fixed') return r.top;
    if (s.bottom !== 'auto' && Math.abs(r.bottom - (innerHeight - parseFloat(s.bottom))) < PX_SLACK) return r.top;
    return s.top === 'auto' ? -Infinity : parseFloat(s.top);
  };
  const stuck = [...document.querySelectorAll('*')].filter((e) => BAR.test(css(e).position) && shown(e))
    .map((e) => { const b = box(e.getBoundingClientRect()); return { e, b, foot: sticksAt(e) + b[3] - b[1] }; })
    .filter(({ b }) => b[3] - b[1] < innerHeight);
  const headOf = (bar, r, top) =>
    Math.max(0, ...stuck.filter(({ e, b, foot }) => e !== bar && b[0] < r[2] && r[0] < b[2] && foot <= top + PX_SLACK).map(({ foot }) => foot));
  const clears = (bar, { el, rects }) => {
    const b = box(bar.getBoundingClientRect()), top = sticksAt(bar), maxScroll = maxScrollDown(el);
    return rects.every((r) => empty(meet(r, b)) || r[3] - top <= Math.min(maxScroll, r[1] - headOf(bar, r, top)));
  };
  const found = window.__texts.map(({ el, rects }) => {
    for (const r of rects) for (const fx of ACROSS) {
      for (const hit of document.elementsFromPoint(r[0] + fx * (r[2] - r[0]), (r[1] + r[3]) / 2)) {
        if (hit === el || el.contains(hit) || hit.contains(el)) break;
        const bar = barOf(hit, el, short);
        if (bar) return bar;
      }
    }
    return null;
  });
  release();
  const scrollsWithPage = (el) => {
    for (let e = el; e; e = e.parentElement) if (BAR.test(css(e).position)) return false;
    return true;
  };
  const clearable = found.map((bar, i) => bar && scrollsWithPage(window.__texts[i].el) && clears(bar, window.__texts[i]) ? bar : null);
  const bars = (window.__bars = [...new Set(clearable.filter(Boolean))]);
  const replaced = [...document.querySelectorAll('video, canvas')].filter((v) => shown(v) && !bars.some((b) => b.contains(v)))
    .map((v) => box(v.getBoundingClientRect()));
  return clearable.map((bar, i) => {
    if (!bar) return [null, whys[i]];
    const over = window.__texts[i].rects.some((r) => replaced.some((v) => !empty(meet(r, v))));
    return [label(bar), whys[i] === 'lies over a video or canvas' && !over ? null : whys[i]];
  });
}
"""
)

LIES_OVER_JS = (
    page_reading.LABEL_JS
    + sheets.HOLD_CSS_JS
    + HIT_JS
    + r"""
(cleared) => {
  const release = releasePointers();
  const paint = (s) => painted(s.backgroundColor) || s.backgroundImage !== 'none' || s.backdropFilter !== 'none' || s.boxShadow !== 'none';
  const paints = (e) => paint(css(e)) || /^(img|video|canvas|svg|iframe)$/.test(e.localName);
  const window_ = [0, 0, innerWidth, innerHeight];
  const modal = [...document.querySelectorAll('[aria-modal=true]')]
    .find((e) => shown(e) && !empty(meet(box(e.getBoundingClientRect()), window_)));
  const generated = (el, p) => window.__generated.some((g) => g.el === el && g.pseudo === p);
  const at = [scrollX, scrollY];
  const go = (left, top) => scrollTo({ left, top, behavior: 'instant' });
  window.__over = [];
  const found = window.__texts.map(({ el, rects }, i) => {
    if (modal && !modal.contains(el)) return [null, null, []];
    let first = null, painting = null, over = null;
    const pseudos = [];
    const lift = (mark, name, draws) => {
      mark[0].setAttribute(mark[1], '');
      first = first || name;
      if (draws) painting = painting || name;
    };
    const seen = (hit) => hit.checkVisibility({ opacityProperty: true });
    const holds = (e, x, y) => [...e.getClientRects()].some((c) => c.left <= x && x <= c.right && c.top <= y && y <= c.bottom);
    for (const rect of rects) {
      const now = () => [rect[0] + at[0] - scrollX, rect[1] + at[1] - scrollY, rect[2] + at[0] - scrollX, rect[3] + at[1] - scrollY];
      go(...at);
      let r = now();
      const y = (r[1] + r[3]) / 2;
      if (y < 0 || y >= innerHeight || r[0] >= innerWidth || r[2] <= 0) {
        go(at[0] + r[0] - innerWidth / 2, at[1] + y - innerHeight / 2);
        r = now();
      }
      for (const fx of ACROSS) {
        const hits = document.elementsFromPoint(r[0] + fx * (r[2] - r[0]), (r[1] + r[3]) / 2);
        for (const hit of hits.slice(0, hits.indexOf(el) + 1)) {
          const bar = barOf(hit, el);
          if (bar && cleared[i] && window.__bars.includes(bar)) continue;
          const name = (p) => (bar ? label(bar) : label(hit, p));
          if (!hit.contains(el) && (paints(hit) || !window.__texts.some((t) => hit.contains(t.el)))) {
            lift([hit, 'data-vault-over'], name(), paints(hit));
            if (paints(hit) && seen(hit) && holds(hit, r[0] + fx * (r[2] - r[0]), (r[1] + r[3]) / 2)) over = over || name();
          }
          for (const p of ['::before', '::after']) {
            const s = getComputedStyle(hit, p);
            if (/^(none|normal)$/.test(s.content) || generated(hit, p)) continue;
            lift([hit, `data-vault-${p.slice(2)}`], name(p), paint(s));
            const onTop = /^(absolute|fixed)$/.test(s.position) && !(parseInt(s.zIndex, 10) < 0);
            if (onTop && paint(s) && +s.opacity > 0 && seen(hit)) pseudos.push([window.__over.push(hit) - 1, p.slice(2), name(p)]);
          }
        }
      }
    }
    return [painting || first, over, pseudos];
  });
  go(...at);
  release();
  return found;
}
"""
)

COVER_TEXT_CSS = """
:is([data-vault-over], [data-vault-over] *), :is([data-vault-over], [data-vault-over] *)::before,
:is([data-vault-over], [data-vault-over] *)::after, [data-vault-before]::before, [data-vault-after]::after
{ -webkit-text-fill-color: transparent !important }
"""

LIFT_CSS = (
    "[data-vault-over], [data-vault-before]::before, [data-vault-after]::after "
    "{ opacity: 0 !important; transition: none !important }"
)

LISTEN_JS = r"""
((ACT_EVENTS) => {
  const acts = new WeakSet();
  window.__acts = acts;
  const KINDS = new Set(ACT_EVENTS);
  const add = EventTarget.prototype.addEventListener;
  EventTarget.prototype.addEventListener = function (type, ...rest) {
    if (KINDS.has(type) && this instanceof Element) acts.add(this);
    return add.call(this, type, ...rest);
  };
})(ACT_EVENTS_JSON);
""".replace("ACT_EVENTS_JSON", json.dumps(prelude.ACT_EVENTS))

WANTED_JS = (
    CLICKS_JS
    + page_reading.LABEL_JS
    + r"""
() => {
  const NATIVE = 'a[href], area[href], button, input:not([type=hidden]), select, textarea, summary, iframe, ' +
    'audio[controls], video[controls], [contenteditable=""], [contenteditable=true]';
  const ROLE = /^(button|link|checkbox|radio|switch|tab|menuitem|menuitemcheckbox|menuitemradio|option|slider|spinbutton|combobox|textbox|searchbox|treeitem)$/;
  const NAMES = { a: 'is a link', area: 'is a link', button: 'is a button', summary: 'opens a disclosure', iframe: 'is a frame' };
  const what = (el) => {
    if (el.matches(NATIVE)) return NAMES[el.localName] || (el.isContentEditable ? 'is editable text' : `is a ${el.localName} control`);
    const role = el.getAttribute('role');
    if (role && ROLE.test(role)) return `has role=${role}`;
    if (handlesClick(el)) return 'acts on a click';
    return null;
  };
  const wanted = [], shut = new Set();
  for (const el of document.body.querySelectorAll('*')) {
    const why = what(el);
    if (!why || disabled(el) || el.closest('[inert]') || !inScope(el)) continue;
    const r = el.getBoundingClientRect();
    if (empty(box(r))) continue;
    if (!shown(el)) {
      if (css(el).visibility === 'visible') shut.add(shutBy(el));
      continue;
    }
    if (!drawnOnPage(el)) continue;
    wanted.push({ el, why });
  }
  window.__wanted = wanted;
  window.__shut = [...shut].filter(Boolean).map((el) => label(el));
  window.__walk = { forward: new Set(), back: new Set(), reached: new Set(), els: [], last: null };
  const dated = [...document.querySelectorAll('input')].filter((e) => DATED.test(e.type)).length;
  return document.querySelectorAll(`${TARGET}, ${NATIVE}`).length + (DATE_PARTS - 1) * dated;
}
"""
)

COVER_JS = r"""
const coverOf = (shows, part) => {
  const holds = (a, b) => { for (let e = b; e; e = e.parentNode || e.host) if (e === a) return true; return false; };
  const own = (hit) => shows.contains(hit);
  const opaque = (hit) => {
    for (let e = hit; e && !holds(e, shows); e = e.parentElement) {
      const cs = css(e);
      if (rgba(cs.backgroundColor)[3] >= OPAQUE || cs.backgroundImage !== 'none' || /^(img|video|canvas|svg)$/.test(e.localName)) return true;
    }
    return false;
  };
  let cover = null, covered = true;
  // guess, #164
  for (const fx of [1 / 6, 1 / 2, 5 / 6]) for (const fy of [1 / 6, 1 / 2, 5 / 6]) {
    const hit = shows.getRootNode().elementFromPoint(part[0] + fx * (part[2] - part[0]), part[1] + fy * (part[3] - part[1]));
    if (!hit || own(hit) || !opaque(hit)) { covered = false; continue; }
    cover = cover || hit;
  }
  if (!covered || !cover) return { covered: false, cover: null };
  let bar = cover;
  while (bar && !['fixed', 'sticky'].includes(css(bar).position)) bar = bar.parentElement;
  return { covered: true, cover: label(bar || cover) };
};
"""

STOP_JS = (
    page_reading.LABEL_JS
    + COVER_JS
    + r"""
async (back) => {
  await settled();
  const w = window.__walk;
  const el = focused();
  if (!el || el === document.body || el === document.documentElement) {
    return el && el.matches(':focus') ? { body: true } : { end: true };
  }
  const frame = el.localName === 'iframe';
  const open = frame && !!el.contentDocument;
  if (el === w.last && frame) return open ? { frame: true } : { inside: true };
  if (el === w.last && el.localName === 'input' && DATED.test(el.type)) return { datePart: true };
  w.last = el;
  const seen = back ? w.back : w.forward;
  if (seen.has(el)) return { end: true };
  seen.add(el);
  w.reached.add(el);
  if (open) return { frame: true, outside: !inScope(el) };
  w.els.push(el);
  const stop = { i: w.els.length - 1, outside: !inScope(el), subject: label(el), unreadable: frame, part: null, region: null, cover: null, covered: false, need: 0 };
  const view = [0, 0, document.documentElement.clientWidth, innerHeight];
  const showing = (e) => meet(visiblePart(e, box(e.getBoundingClientRect())), view);
  let shows = el, part = showing(el);
  for (const stand of [...(el.labels || []), ...ancestorsOf(el)]) {
    if (!empty(part)) break;
    shows = stand;
    part = showing(stand);
  }
  if (empty(part)) return stop;
  stop.part = part;
  // guess, #501
  stop.need = Math.round(Math.max(part[2] - part[0], part[3] - part[1]));
  const around = (r) => [r[0] - FOCUS_REACH, r[1] - FOCUS_REACH, r[2] + FOCUS_REACH, r[3] + FOCUS_REACH];
  let region = around(part);
  let n = 0;
  for (let p = shows.parentElement; p && p !== document.body && n < WRAPPERS; p = p.parentElement, n++) {
    if ([...p.querySelectorAll(TARGET)].some((t) => t !== el && !el.contains(t))) break;
    const r = around(box(p.getBoundingClientRect()));
    region = [Math.min(region[0], r[0]), Math.min(region[1], r[1]), Math.max(region[2], r[2]), Math.max(region[3], r[3])];
  }
  stop.region = meet(region, view).map(Math.round);
  return Object.assign(stop, coverOf(shows, part));
}
"""
)

ACTIVE_JS = "() => focused()"

THROUGH_JS = (
    page_reading.LABEL_JS
    + COVER_JS
    + r"""
(stop) => {
  const f = focused();
  const out = { ...stop, subject: `${stop.subject} in ${label(f)}` };
  if (!stop.region || stop.covered) return out;
  const inner = contentBox(f), [x, y] = inner;
  const shows = meet(visiblePart(f, inner), [0, 0, document.documentElement.clientWidth, innerHeight]);
  const moved = (b) => meet([b[0] + x, b[1] + y, b[2] + x, b[3] + y], shows);
  const part = moved(stop.part);
  if (empty(part)) return { ...out, part: null, region: null };
  out.part = part;
  out.region = moved(stop.region).map(Math.round);
  out.need = Math.round(Math.max(part[2] - part[0], part[3] - part[1]));
  return Object.assign(out, coverOf(f, part));
}
"""
)

REFOCUS_JS = "(i) => window.__walk.els[i].focus({ preventScroll: true })"

KEYBOARD_JS = (
    page_reading.LABEL_JS
    + r"""
() => {
  const COMPOSITE = '[role=radiogroup], [role=tablist], [role=menu], [role=menubar], [role=listbox], [role=grid], ' +
    '[role=tree], [role=treegrid], [role=toolbar]';
  const { reached } = window.__walk;
  const got = [...reached];
  const wanted = new Set(window.__wanted.map((w) => w.el));
  const hrefs = new Set(got.map((e) => e.href).filter((h) => typeof h === 'string'));
  const radio = (e) => e.localName === 'input' && e.type === 'radio' && e.name;
  const by = (el) => {
    if (got.some((r) => el.contains(r) || (wanted.has(r) && r.contains(el)))) return true;
    if (el.localName === 'label' && el.control && reached.has(el.control)) return true;
    if (typeof el.href === 'string' && hrefs.has(el.href)) return true;
    if (radio(el) && got.some((r) => radio(r) && r.name === el.name && r.form === el.form)) return true;
    const group = el.closest(COMPOSITE);
    return !!group && got.some((r) => group.contains(r));
  };
  return window.__wanted.filter(({ el }) => !by(el)).map(({ el, why }) => ({ subject: label(el), detail: `${why}, and the Tab key never reaches it` }));
}
"""
)

MOTION_JS = (
    page_reading.LABEL_JS
    + page_reading.LOOP_JS
    + r"""
() => {
  const f = window.__flow;
  f.scan();
  const out = { long: [], ended: [], scripted: [] };
  const motions = [];
  // #368
  for (const [a, rec] of f.seen) {
    const el = a.effect && a.effect.target;
    const running = a.playState === 'running';
    if (a.timeline !== document.timeline || !el || !(running ? onScreen(el) : rec.ended)) continue;
    const span = a.effect.getComputedTiming().activeDuration / Math.abs(a.playbackRate || 1);
    if (!(span > LONG_MS)) continue;
    const name = a.animationName || a.id;
    const motion = { subject: label(el, a.effect.pseudoElement || ''),
      what: `${name ? `"${name}" ` : ''}${span === Infinity ? 'loops forever' : `runs ${(span / 1000).toFixed(1)} s`}` };
    if (!running) { out.ended.push(motion); continue; }
    motions.push({ stopped: () => !rec.ended && (a.playState !== 'running' || !document.getAnimations().includes(a) || !onScreen(el)),
      ended: () => rec.ended });
    out.long.push(motion);
  }
  for (const v of document.querySelectorAll('video')) {
    if (!onScreen(v) || v.controls || (v.paused && !v.autoplay) || (!v.loop && v.duration <= LONG_MS / 1000)) continue;
    motions.push({ stopped: () => !v.ended && (v.paused || !onScreen(v)), ended: () => v.ended });
    out.long.push({ subject: label(v), what: v.loop ? 'plays on a loop' : 'plays a video longer than 5 s' });
  }
  window.__motions = motions;
  for (const [el, log] of f.rewrites) if (el.isConnected && onScreen(el) && loop(log)) out.scripted.push(label(el));
  const name = (el) => [el.getAttribute('aria-label'), el.textContent, el.title, el.value].filter(Boolean).join(' ');
  const PAUSE = /\b(pause|stop|hide|play|resume|freeze|motion|animations?)\b/i;
  window.__pauses = [...document.querySelectorAll('button, input[type=button], input[type=checkbox], [role=button], [role=switch], [role=checkbox], [aria-pressed]')]
    .filter((el) => onScreen(el) && !disabled(el) && PAUSE.test(name(el))).slice(0, PAUSE_TRIES);
  document.addEventListener('submit', (e) => e.preventDefault(), true);
  out.pauses = window.__pauses.length;
  return out;
}
"""
)

# #536
CLICKABLE_JS = r"""
(i) => new Promise((resolve) => {
  const el = window.__pauses[i];
  if (!el.isConnected) return resolve(false);
  el.scrollIntoView({ block: 'center', inline: 'center', behavior: 'instant' });
  const box = () => {
    const r = [...el.getClientRects()].find((r) => r.width && r.height);
    return r ? [r.left, r.top, r.width, r.height] : null;
  };
  let was = box(), left = PAUSE_FRAMES;
  const frame = () => requestAnimationFrame(() => {
    const now = box();
    if (!el.isConnected || disabled(el) || !now) return resolve(false);
    if (!was || now.some((v, k) => v !== was[k])) {
      was = now;
      return --left ? frame() : resolve(false);
    }
    const [x, y, w, h] = now;
    const hit = el.getRootNode().elementFromPoint(x + w / 2, y + h / 2);
    resolve(!!hit && el.contains(hit));
  });
  frame();
})
"""

PAINTED_JS = (
    page_reading.LABEL_JS
    + r"""
() => {
  const animated = document.getAnimations().map((a) => a.effect && a.effect.target).filter(Boolean);
  return [...document.querySelectorAll('canvas, img, svg')].flatMap((el) => {
    if (!onScreen(el) || el.parentElement.closest('svg') || animated.some((t) => t === el || el.contains(t) || t.contains(el))) return [];
    const r = el.getBoundingClientRect();
    return [{ subject: label(el), rect: [r.left + scrollX, r.top + scrollY, r.right + scrollX, r.bottom + scrollY].map(Math.round) }];
  });
}
"""
)

STOPPED_JS = "() => window.__motions.flatMap((m, i) => (m.stopped() ? [i] : []))"
ENDED_JS = "() => window.__motions.flatMap((m, i) => (m.ended() ? [i] : []))"

TIMERS_JS = r"""
(() => {
  const live = new Set(), ran = new Map(), set = window.setInterval, clear = window.clearInterval;
  window.setInterval = function (fn, ...a) {
    const id = set.call(this, function (...b) {
      (ran.get(id) || ran.set(id, []).get(id)).push(performance.now());
      return typeof fn === 'function' ? fn.apply(this, b) : (0, eval)(String(fn));
    }, ...a);
    live.add(id);
    return id;
  };
  window.clearInterval = function (id) { live.delete(id); return clear.call(this, id); };
  const waits = new Map(), cleared = new Set(), setT = window.setTimeout, clearT = window.clearTimeout;
  const fired = new Map();
  window.setTimeout = function (fn, ms, ...a) {
    const id = setT.call(this, function (...b) {
      fired.set(id, performance.now());
      return typeof fn === 'function' ? fn.apply(this, b) : (0, eval)(String(fn));
    }, ms, ...a);
    waits.set(id, Number(ms) || 0);
    return id;
  };
  window.clearTimeout = function (id) { cleared.add(id); return clearT.call(this, id); };
  const changed = new Map();
  const note = (el) => {
    if (!el || el.nodeType !== 1) return;
    const times = changed.get(el) || [];
    times.push(performance.now());
    changed.set(el, times);
  };
  // Playwright's screenshot hides the caret with a caret-color style it adds, then removes:
  // https://playwright.dev/python/docs/api/class-page#page-screenshot-option-caret
  const caret = (v) => (v || '').replace(/caret-color: transparent !important;\s*/g, '');
  const watch = new MutationObserver((records) => {
    for (const m of records) {
      if (m.type === 'attributes' && caret(m.oldValue) === caret(m.target.getAttribute(m.attributeName))) continue;
      note(m.type === 'characterData' ? m.target.parentElement : m.target);
    }
  });
  watch.observe(document, { subtree: true, childList: true, characterData: true, attributes: true, attributeOldValue: true });
  addEventListener('scroll', (e) => note(e.target), true);
  window.__timers = { live, ran, waits, cleared, changed, fired };
})();
"""

TIMED_JS = r"""
(carousels) => {
  const f = window.__flow;
  return carousels > 0 || window.__timers.live.size > 0 || f.pending.size > 0 || f.lastPageFrame >= f.frame - PAGE_LOOP_FRAMES;
}
"""

LIVE_JS = "() => window.__timers.live.size > 0 || window.__flow.pending.size > 0"

UNSEEN_JS = r"""
([since, until]) => {
  const t = window.__timers, watch = until - since;
  // #730
  const pending = [...new Set([...window.__flow.pending.keys(), ...[...t.fired].filter(([, at]) => at > until).map(([id]) => id)])];
  const watched = (at) => at >= since && at <= until;
  return {
    intervals: [...t.live].filter((id) => !(t.ran.get(id) || []).some(watched)),
    timeouts: pending.filter((id) => !(t.waits.get(id) <= watch)),
    known: [...t.live, ...pending],
    watch,
  };
}
"""

UNSEEN_RUNNING_JS = r"""
({ intervals, timeouts, known, watch }) => {
  const t = window.__timers, fresh = (id) => !known.includes(id);
  return intervals.some((id) => t.live.has(id)) || timeouts.some((id) => !t.cleared.has(id))
    || [...t.live].some(fresh)
    || [...window.__flow.pending.keys()].some((id) => fresh(id) && !(t.waits.get(id) <= watch));
}
"""

CHANGED_JS = r"""
const changedSince = (since, until = Infinity) => {
  const f = window.__flow;
  f.scan();
  const out = new Set();
  const watched = (t) => t >= since && t <= until;
  const scripted = (el) => f.rewrites.has(el) && loop(f.rewrites.get(el));
  const keep = (el) => el && el.isConnected && !scripted(el) && !window.__pauses.some((p) => p.contains(el));
  for (const [el, times] of window.__timers.changed) if (keep(el) && times.some(watched)) out.add(el);
  for (const [a, rec] of f.seen) {
    const el = a.effect && a.effect.target;
    if (keep(el) && rec.start !== null && watched(rec.start)) out.add(el);
  }
  return out;
};
"""

ROTATION_JS = (
    page_reading.LABEL_JS
    + page_reading.LOOP_JS
    + CHANGED_JS
    + r"""
([selectors, since, until]) => {
  const carousels = selectors.flatMap((s) => [...document.querySelectorAll(s)]);
  const rest = [...changedSince(since, until)].filter((el) => !carousels.some((c) => c.contains(el))).map((el) => el.parentElement || el);
  const roots = window.__rotations = [];
  for (const root of rest)
    if (onScreen(root) && !rest.some((o) => o !== root && o.contains(root)) && !roots.includes(root)) roots.push(root);
  return roots.map((r) => label(r));
}
"""
)

ROTATED_JS = (
    page_reading.LOOP_JS
    + CHANGED_JS
    + r"""
(since) => {
  const changed = [...changedSince(since)];
  return window.__rotations.flatMap((r, i) => (changed.some((el) => r.contains(el)) ? [i] : []));
}
"""
)

CAROUSEL_JS = (
    page_reading.LABEL_JS
    + r"""
(e) => ({ subject: label(e), on: onScreen(e) })
"""
)


def decoded(png):
    return np.asarray(Image.open(io.BytesIO(png)).convert("RGB"))


HELD_FILL_JS = r"""
({ fill, generated }) => {
  const out = [], range = document.createRange();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    const el = n.parentElement;
    if (!el || !/\S/.test(n.data) || getComputedStyle(el).webkitTextFillColor === fill) continue;
    range.selectNodeContents(n);
    for (const r of range.getClientRects()) out.push([r.left, r.top, r.right, r.bottom]);
  }
  if (generated) for (const g of window.__generated) if (getComputedStyle(g.el, g.pseudo).webkitTextFillColor !== fill) out.push(...(g.rects || []));
  return out;
}
"""


HIDE_JS = r"""
(arg) => {
  if (arg === null) {
    for (const [el, v, p] of window.__hid) v ? el.style.setProperty('visibility', v, p) : el.style.removeProperty('visibility');
    return;
  }
  const els = arg === 'bars' ? window.__bars : arg[1].map((i) => window.__boxEls[i][arg[0]]);
  window.__hid = els.map((el) => [el, el.style.getPropertyValue('visibility'), el.style.getPropertyPriority('visibility')]);
  for (const [el] of window.__hid) el.style.setProperty('visibility', 'hidden', 'important');
}
"""

Shots = collections.namedtuple("Shots", "shot ink held sizes behind again clear")
FILLS = ("rgba(0, 0, 0, 0)", "rgb(0, 0, 0)", "rgb(255, 255, 255)")


def screenshot(page, texts, controls, barred, *, recheck=True):
    drive_pointer.blur(page)
    groups = maths.hide_groups(controls)
    read = [maths.text_region(r) for t in texts for r in t["rects"]]
    under = [maths.text_region(r) for t in texts if t["under"] for r in t["rects"]]
    edges = [maths.edge_region(b["rect"]) for c in controls for b in c]

    def shoot(regions):
        return maths.full_page(page, regions)

    def shoot_hidden(arg, regions):
        page.evaluate(HIDE_JS, arg)
        shot = shoot(regions)
        page.evaluate(HIDE_JS, None)
        return shot

    for _ in range(2):
        shots, clear, hidden = [], [], {}
        for fill in FILLS:
            with sheets.held_css(page, prelude.text_css(fill)):
                shots.append(shoot(read + edges if not shots else read))
                if barred:
                    clear.append(shoot_hidden("bars", under))
                if len(shots) == 1:
                    held = page.evaluate(
                        HELD_FILL_JS, {"fill": fill, "generated": True}
                    )
                    for k, g in sorted(
                        {
                            (k, g)
                            for g, c in zip(groups, controls, strict=True)
                            for k in range(len(c))
                        }
                    ):
                        which = [
                            i
                            for i, c in enumerate(controls)
                            if groups[i] == g and len(c) > k
                        ]
                        hidden[k, g] = shoot_hidden(
                            [k, which],
                            [maths.edge_region(controls[i][k]["rect"]) for i in which],
                        )
                    again = (
                        shoot([maths.edge_region(c[-1]["rect"]) for c in controls])
                        if recheck
                        else None
                    )
        if (
            len(
                {
                    s.shape
                    for s in [*shots, *clear, *hidden.values(), again]
                    if s is not None
                }
            )
            == 1
        ):
            break
    behind = [
        [hidden[k, g] for k in range(len(c))]
        for g, c in zip(groups, controls, strict=True)
    ]
    return Shots(
        shots[0],
        maths.ink_layer(*shots),
        held,
        [s.shape[:2] for s in [*shots, *clear]],
        behind,
        again,
        (clear[0], maths.ink_layer(*clear)) if clear else None,
    )


def viewport_shot(page, clip=None):
    return decoded(page.screenshot(clip=clip, animations="disabled"))


FOCUSED_JS = r"""
async (i) => {
  const el = window.__resting[i];
  el.focus({ preventScroll: true });
  await settled();
  const r = el.getBoundingClientRect();
  if (r.top < 0 || r.bottom > innerHeight) {
    const [left, top] = pageAt();
    scrollPage(left, top + r.top);
    await settled();
  }
  return window.__restingTexts(i);
}
"""

START_BEFORE_FIRST_STOP_JS = r"""
() => {
  const MOVES = ['focus', 'focusin', 'blur', 'focusout'];
  const mute = (e) => e.stopImmediatePropagation();
  const startAt = (el) => {
    const had = el.getAttribute('tabindex');
    window.__tabindexBack = () => (had === null ? el.removeAttribute('tabindex') : el.setAttribute('tabindex', had));
    el.tabIndex = 1;
    el.focus({ preventScroll: true });
    const took = el.matches(':focus');
    el.blur();
    if (!took) window.__tabindexBack();
    return took;
  };
  const modals = (root) => [...root.querySelectorAll('*')].flatMap((el) => [
    ...(el.matches('dialog:modal') ? [el] : []),
    ...(el.shadowRoot ? modals(el.shadowRoot) : []),
  ]);
  for (const type of MOVES) addEventListener(type, mute, true);
  [document.documentElement, ...modals(document)].some(startAt);
  for (const type of MOVES) removeEventListener(type, mute, true);
}
"""


PUT_THERE_BY_SCRIPT_JS = r"""
() => {
  const el = focused();
  return !!el && el !== document.body && el.tabIndex < 0;
}
"""


def drop_focus_at_top(page):
    drive_pointer.blur(page)
    page.evaluate(prelude.page_js("() => scrollPage(0, 0)"))


def tab_to_first_stop(page):
    page.evaluate(START_BEFORE_FIRST_STOP_JS)
    page.keyboard.press("Tab")
    page.evaluate("() => window.__tabindexBack()")
    if page.evaluate(prelude.page_js(PUT_THERE_BY_SCRIPT_JS)):
        page.keyboard.press("Tab")


def focused_texts(page, hidden_stops):
    found = []
    for i in range(hidden_stops):
        texts = page.evaluate(prelude.page_js(FOCUSED_JS), i)
        if not texts:
            continue
        phased = [
            maths.PhaseShot(phase, *focused_shot(page))
            for phase in prelude.phases_or_none(page)
        ]
        found += [(t, phased) for t in texts]
    drop_focus_at_top(page)
    return found


def focused_shot(page):
    shots = []
    for fill in FILLS:
        with sheets.held_css(page, prelude.text_css(fill)):
            shots.append(viewport_shot(page))
            if len(shots) == 1:
                held = page.evaluate(HELD_FILL_JS, {"fill": fill, "generated": False})
    return (shots[0], maths.ink_layer(*shots)), held


def focus_fault(page, stop, key):
    if stop["region"] is None:
        return (
            "takes focus outside the window or its clipping box, where its focus cannot be seen",
            False,
        )
    if stop["covered"]:
        return f"is hidden under {stop['cover']} when {key} brings focus to it", False
    if stop["unreadable"]:
        return None, False
    view = page.viewport_size
    clip, region = maths.still_clip(stop["region"], view["width"], view["height"])
    shots = []
    for _ in range(2):
        shots.append(viewport_shot(page, clip))
        drive_pointer.blur(stop["at"])
        shots.append(viewport_shot(page, clip))
        stop["at"].evaluate(REFOCUS_JS, stop["i"])
    on, off, on_again, off_again = shots
    still = maths.still_pixels(on, off, on_again, off_again)
    changed = maths.focus_changed(on, off, region, still)
    if changed >= stop["need"]:
        return None, False
    return (
        f"shows no focus indicator: {changed} px around it change by {maths.FOCUS_RATIO:g}:1 or more when it takes focus, "
        f"and a 1 px line along its longer side is {stop['need']} px"
    ), True


def stop_at(frame, back, entered):
    stop = frame.evaluate(prelude.page_js(STOP_JS), back)
    if not (stop.get("frame") or stop.get("unreadable")):
        stop["at"] = frame
        return stop
    inner = (
        frame.evaluate_handle(prelude.page_js(ACTIVE_JS)).as_element().content_frame()
    )
    if inner not in entered:
        entered[inner] = inner.evaluate(prelude.page_js(WANTED_JS))
    if stop.get("unreadable"):
        stop["at"] = frame
        return stop
    outside = stop.get("outside")
    got = stop_at(inner, back, entered)
    if "subject" not in got:
        return {"inside": True} if got.get("end") else got
    at = got.pop("at")
    stop = frame.evaluate(prelude.page_js(THROUGH_JS), got)
    stop["at"] = at
    stop["outside"] = outside
    return stop


SHUT_NOTE = " is closed and holds a part a pointer can work, and the check could not open it: nothing in it was judged, for any question"


def tab_walk(page, carousels, rings):
    sheets.add_css(page, "*, html { scroll-behavior: auto !important }")
    focusable = page.evaluate(prelude.page_js(WANTED_JS))
    keys.mark(page, carousels)
    drop_focus_at_top(page)
    faults, notes, cut, entered, unseen = {}, [], [], {}, set()
    for key in ("Tab", "Shift+Tab"):
        n = 0
        while n < 2 * (focusable + sum(entered.values())) + WALK_SLACK:
            n += 1
            if key == "Tab" and n == 1:
                tab_to_first_stop(page)
            else:
                page.keyboard.press(key)
            stop = stop_at(page.main_frame, key != "Tab", entered)
            if stop.get("end"):
                break
            if any(stop.get(k) for k in ("inside", "datePart", "body", "outside")):
                continue
            if stop["unreadable"] and key == "Tab":
                note = (
                    f"focus inside {stop['subject']}, whose page this one cannot read, was judged at the frame alone: "
                    "whether it shows and what lies over it, not the indicator that page draws"
                )
                if note not in notes:
                    notes.append(note)
            if key == "Tab" and not stop["unreadable"]:
                reading = keys.ring(stop["at"], stop["i"])
                reading.update(i=stop["i"], main=stop["at"] == page.main_frame)
                rings.append(reading)
            if stop["subject"] in faults or (key != "Tab" and not stop["covered"]):
                continue
            fault, undrawn = focus_fault(page, stop, key)
            if fault:
                faults[stop["subject"]] = {"subject": stop["subject"], "detail": fault}
            if undrawn:
                unseen.add(stop["subject"])
        else:
            cut.append(
                f"the {key} walk stopped after {n} stops, short of the page's end"
            )
    unreached = page.evaluate(prelude.page_js(KEYBOARD_JS))
    shut_notes = [
        f"{subject}{SHUT_NOTE}" for subject in page.evaluate("() => window.__shut")
    ]
    walked = keys.walked(page, rings, unseen)
    for judged in walked.values():
        judged.unmeasured.extend(cut)
    return {
        "vault.keyboard": answering.Judged(unreached, cut, [], shut_notes),
        "vault.focus": answering.Judged(list(faults.values()), cut, [], notes),
        **walked,
    }


def hold_ms(span):
    return (
        span if isinstance(span, (int, float)) else keys.ROTATE_MS
    ) + keys.STILL_SLACK_MS


def motion_answers(context, url, carousels, *, mouse):
    prelude.CLOCK.install(context)
    driven = keys.driven(context, url, carousels, mouse=mouse)
    return driven.answers, answering.Judged(
        *pause_answer(context, url, carousels, driven.spans), [], []
    )


Carousel = collections.namedtuple("Carousel", "subject el span")


def span_of(spans, n, subject):
    if n < len(spans) and spans[n].subject == subject:
        return spans[n].span
    return None


def move_pointer_off(page):
    page.mouse.move(0, 0)


def load(page, url):
    page.goto(url, wait_until="load")
    page.evaluate("() => document.fonts.ready")


def loaded_page(context, url, *scripts):
    page = context.new_page()
    for script in scripts:
        page.add_init_script(script)
    load(page, url)
    return page


def wait_until(page, due):
    clock = prelude.clock(page.context)
    clock.wait(page, due - clock.now(page))


def watched_from_now(page, watch_ms):
    return prelude.clock(page.context).now(page) + watch_ms


def full_shot(page):
    return list(page_shot.tiles(page))


class DrawnWatch:
    def __init__(self, page, url, watch_ms=WATCH_MS):
        self.page, self.url, self.watch_ms, self.after = page, url, watch_ms, None

    def start(self):
        load(self.page, self.url)
        self.before = full_shot(self.page)
        self.due = watched_from_now(self.page, self.watch_ms)

    def beside(self, page, read):
        clock = prelude.clock(page.context)
        due = clock.now(page) + self.watch_ms
        if clock.now(self.page) <= self.due:
            self.shoot_after()
        wait_until(page, due)
        got = read()
        if self.after is None:
            self.start()
            self.shoot_after()
        return got

    def shoot_after(self):
        wait_until(self.page, self.due)
        self.after = full_shot(self.page)

    def unmeasured(self):
        painted = self.page.evaluate(prelude.page_js(PAINTED_JS))
        return drawn_unmeasured(painted, self.before, self.after)


def drawn_unmeasured(painted, before, after):
    regions = [p["rect"] for p in painted]
    a, b = (maths.Frame.tiled(pngs, regions) for pngs in (before, after))
    drawn = []
    for p in painted:
        x, y = maths.pixels(a, p["rect"]), maths.pixels(b, p["rect"])
        if len(x) and len(x) == len(y) and maths.changed(x, y).any():
            drawn.append(
                f"{p['subject']} changes as it is drawn, which this check cannot time"
            )
    return drawn


def pause_answer(context, url, carousels, spans, *, watch_ms=WATCH_MS):
    from playwright.sync_api import Error as PlaywrightError

    since, until = PAUSE_WINDOW
    clock = prelude.clock(context)
    drawn = DrawnWatch(context.new_page(), url, watch_ms)  # #646, #694
    try:
        drawn.start()
        page = loaded_page(
            context,
            url,
            *clock.page_scripts,
            keys.turns_js(carousels, since, until, clock.origin_js),
            page_reading.COLLECTOR_JS,
            TIMERS_JS,
        )
        got = drawn.beside(page, lambda: page.evaluate(prelude.page_js(MOTION_JS)))
        origin = clock.origin(page)
        unmeasured = drawn.unmeasured()
    finally:
        drawn.page.close()
    unmeasured += [
        f"{m['subject']} {m['what']} from the page's load and ended before a control could be tried on it"
        for m in got["ended"]
    ] + [
        f"{s} is moved frame by frame by a script, which this check cannot time"
        for s in got["scripted"]
    ]
    declared = []
    for n, el in enumerate(
        el for sel in carousels for el in page.query_selector_all(sel)
    ):
        c = el.evaluate(prelude.page_js(CAROUSEL_JS))
        if c["on"]:
            declared.append(Carousel(c["subject"], el, span_of(spans, n, c["subject"])))
    turning, stilled, others, unseen, read = [], [], [], None, since
    if page.evaluate(prelude.page_js(TIMED_JS), len(carousels)):
        opens, closes = origin + since, origin + until
        clock.wait(page, opens - prelude.page_now(page))
        turns, read = keys.turned(page, [c.el for c in declared], closes)  # #642
        read -= origin
        for c, m in zip(declared, turns, strict=True):
            if m:
                turning.append(c)
            else:
                stilled.append((c.subject, m is False))
        clock.wait(page, closes - prelude.page_now(page))
        others = page.evaluate(
            prelude.page_js(ROTATION_JS),
            [list(carousels), opens, closes],  # #628
        )
        if not page.evaluate(LIVE_JS):
            stilled = []
        if not stilled:
            timers = page.evaluate(UNSEEN_JS, [opens, closes])
            if timers["intervals"] or timers["timeouts"]:
                unseen = timers
    stopped, held, held_others, unclickable = set(), set(), set(), 0
    for i in range(got["pauses"]):
        if (
            len(stopped) == len(got["long"])
            and len(held) == len(turning)
            and len(held_others) == len(others)
            and unseen is None
        ):
            break
        if not page.evaluate(prelude.page_js(CLICKABLE_JS), i):
            unclickable += 1
            continue
        try:
            page.evaluate_handle("(i) => window.__pauses[i]", i).as_element().click(
                force=True  # #536
            )
        except PlaywrightError as exc:
            expected(exc, "counted unclickable")
            unclickable += 1
            continue
        move_pointer_off(page)
        page.evaluate(
            "() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))"
        )
        stopped.update(page.evaluate(STOPPED_JS))
        for k, c in enumerate(turning):
            if (
                k not in held
                and keys.change(page, c.el, hold_ms(c.span), in_window=True) is None
            ):
                held.add(k)
        if len(held_others) < len(others):
            clicked = prelude.page_now(page)
            clock.wait(page, hold_ms(None))
            moved = page.evaluate(prelude.page_js(ROTATED_JS), clicked)
            held_others.update(set(range(len(others))) - set(moved))
        if unseen is not None and not page.evaluate(UNSEEN_RUNNING_JS, unseen):
            unseen = None
    ended = set(page.evaluate(ENDED_JS)) - stopped
    page.close()
    tried = (
        f"none of the {got['pauses']} control(s) named for pausing it stops it, clicked"
        + (f" ({unclickable} could not be clicked)" if unclickable else "")
        if got["pauses"]
        else "no control on the page is named for pausing, stopping or hiding it"
    )
    faults = {}
    for i, m in enumerate(got["long"]):
        if i in ended:
            unmeasured.append(
                f"{m['subject']} {m['what']} from the page's load and ended while the controls named for pausing it were tried"
            )
        elif i not in stopped:
            held_on = faults.setdefault(
                m["subject"], {"subject": m["subject"], "what": []}
            )
            held_on["what"].append(m["what"])
    found = [
        {
            "subject": s,
            "detail": f"{' and '.join(f['what'])} from the page's load, and {tried}",
        }
        for s, f in faults.items()
    ]
    changing = f"changes what it shows more than {prelude.LONG_MS / 1000:g} s after the page's load, and {tried}"
    found += [
        {"subject": c.subject, "detail": changing}
        for k, c in enumerate(turning)
        if k not in held
    ]
    unmeasured += [
        f"{subject} {changing}; no carousel was declared, so whether the change shows cannot be told"
        for k, subject in enumerate(others)
        if k not in held_others
    ] + [
        (
            f"{subject} held still from {since / 1000:.1f} s to {until / 1000:.1f} s after the page's load, "
            f"its pixels watched from {read / 1000:.1f} s,"
            if boxed
            else f"{subject} was not on the page {since / 1000:.1f} s after its load, and its pixels "
            f"held still from {read / 1000:.1f} s to {until / 1000:.1f} s"
        )
        + " while the page still ran a timer, so a slower rotation cannot be ruled out"
        for subject, boxed in stilled
    ]
    if unseen is not None:
        unmeasured.append(
            f"the page still ran a timer that did not run in the {keys.ROTATE_MS / 1000:g} s watched "
            f"past {prelude.LONG_MS / 1000:g} s from its load, and {tried}, so a slower change cannot be ruled out"
        )
    # #603
    return found, sorted(unmeasured)


def judge(got, shots, measured, table):
    readings = []
    out = {qid: answering.unjudged() for qid, _ in answering.QUESTIONS}
    views = [(got, shots), *got["aside"]]
    placed = maths.phased_texts(got, got["phased"] or [(None, shots)])
    # #290
    changed = [
        s.sizes
        for view, still in views
        for _, s in [(None, still), *(view["phased"] or [])]
        if len(set(s.sizes)) > 1
    ]
    if changed:
        shown = ", ".join(f"{w}x{h}" for h, w in changed[0])
        out["vault.contrast"].notes.append(
            f"the page changed size between its contrast shots, taken twice ({shown} px the second time), "
            "so each text's whole box was read, not only the pixels under its letters: "
            "a fault may be a line beside the text, not behind it"
        )
    under = {}
    for text in [t for t, _ in placed] + [t for t, _ in got["focused"]]:
        if text.get("under"):
            under.setdefault(text["under"], {})[text["subject"]] = None
    for text, fault, why, worst in maths.element_readings(placed, table.floors) + [
        (text, *maths.phase_reading(text, phased_focus, table.floors))
        for text, phased_focus in got["focused"]
    ]:
        if text["logotype"]:
            if fault or why:
                out["vault.contrast"].exempt.append(
                    {
                        "subject": text["subject"],
                        "detail": f"is exempt as a logotype by --logotype {text['logotype']!r}, and "
                        + (fault or why.removeprefix(text["subject"]).strip()),
                    }
                )
            continue
        if fault:
            out["vault.contrast"].faults.append(
                {"subject": text["subject"], "detail": fault}
            )
        if why:
            out["vault.contrast"].unmeasured.append(why)
        if worst is not None and not fault:
            big = maths.large(text["size"], text["weight"], table.floors)
            readings.append(
                contrasts.PartReading(
                    text["subject"], "large text" if big else "text", worst
                )
            )
    out["vault.contrast"].unmeasured.extend(
        f"{subject} is generated text in a Tab stop hidden at rest, which is read only "
        "focused, and generated text is not read there"
        for subject in got["unread"]
    )
    for bar, subjects in under.items():
        out["vault.contrast"].notes.append(
            f"{', '.join(subjects)} lay under {bar} at load, so {'was' if len(subjects) == 1 else 'were'} "
            "read with it hidden, as a visitor scrolls clear of it"
        )
    for a in got["unreached"]:
        qid = "vault.control-edges" if a["kind"] == "control" else "vault.contrast"
        if a["logotype"]:
            out[qid].exempt.append(
                {
                    "subject": a["subject"],
                    "detail": f"is exempt as a logotype by --logotype {a['logotype']!r}, and {a['missed']}",
                }
            )
        else:
            out[qid].unmeasured.append(f"{a['subject']} {a['missed']}")
    if any(
        s.shape != still.shot.shape
        for _, still in views
        for s in [still.again, *itertools.chain(*still.behind)]
    ):
        out["vault.control-edges"].notes.append(
            "the page changed size between its edge shots, so each edge was read at the same place in shots of "
            "different sizes"
        )
    # #1106
    unread, faintest, long_edges = {}, {}, {}
    for boxes, behind, still in [
        (found, under_each, view_shots)
        for view, view_shots in views
        for found, under_each in zip(view["controls"], view_shots.behind, strict=True)
    ]:
        shot = still.shot
        subject = boxes[0]["subject"]
        if maths.moved(shot, still.again, maths.reach(boxes[-1]["rect"])):
            unread[
                f"{subject} lies on or beside something that moves by itself, so what is behind it cannot be read"
            ] = None
            continue
        sides = boxes[0].get("sides")
        if sides == []:
            continue
        edge = maths.control_edge(shot, behind, boxes)
        if edge is None:
            unread[f"{subject} lies off the screenshot"] = None
        elif sides is not None:
            drawn = maths.drawn_sides(shot, behind, boxes)
            faintest.setdefault(boxes[0]["group"], None)
            long_edges.setdefault(boxes[0]["group"], []).append(
                (edge, boxes, behind, shot, drawn)
            )
        elif edge.box is not None:
            faintest[id(boxes)] = edge, boxes
    for key, parts in long_edges.items():
        drawn = set().union(*(part[-1] for part in parts))
        read = []
        for edge, boxes, behind, shot, _ in parts:
            if edge.box is None and drawn & set(boxes[0]["sides"]):
                gone = maths.edge_contrast(
                    shot, behind[0], boxes[0]["rect"], boxes[0]["sides"]
                )
                edge = maths.Edge(boxes[0], gone.ratio, gone.behind)
            if edge.box is not None:
                read.append((edge, boxes))
        if read:
            faintest[key] = min(read, key=lambda r: r[0].ratio)
        else:
            del faintest[key]
    out["vault.control-edges"].unmeasured.extend(unread)
    for edge, boxes in faintest.values():
        subject = boxes[0]["subject"]
        if edge.ratio < table.edge:
            by = (
                "its edge"
                if edge.box is boxes[0]
                else f"the edge of {edge.box['subject']} around it"
            )
            out["vault.control-edges"].faults.append(
                {
                    "subject": subject,
                    "detail": f"shows {by} at {edge.ratio:.2f}:1 at best against {maths.hexed(edge.behind)} behind that; {table.edge:g}:1 needed",
                }
            )
        else:
            readings.append(contrasts.PartReading(subject, "control edge", edge.ratio))
    out["vault.target-size"].faults.extend(got["targetFaults"])
    out["vault.colour-script"].faults.extend(got["linkFaults"])
    for qid, judged in measured.items():
        for mine, theirs in zip(out[qid], judged, strict=True):
            mine.extend(theirs)
    return out, readings


class BadSelectorError(Exception):
    def __init__(self, option, selectors):
        super().__init__(selectors)
        self.option = option
        self.selectors = selectors


def read_texts(page, logotype):
    got = page.evaluate(prelude.page_js(MEASURE_JS), logotype)
    if "bad" in got:
        raise BadSelectorError("--logotype", got["bad"])
    pseudos = got["generated"]
    got["texts"] += page.evaluate(
        prelude.page_js(GENERATED_JS), [generated_boxes(page, pseudos), None]
    )
    _, shots = complete_view(page, got)
    got["focused"] = focused_texts(page, got["hiddenStops"])
    got["aside"], got["unreached"] = read_aside(page, pseudos)
    return got, shots


def generated_boxes(page, pseudos):
    return pseudo_boxes.page_boxes(
        page,
        [(f"window.__generated[{i}].el", pseudo) for i, pseudo in enumerate(pseudos)],
    )


def complete_view(page, got):
    for text, (under, why) in zip(
        got["texts"],
        page.evaluate(prelude.page_js(UNDER_JS), [t["why"] for t in got["texts"]]),
        strict=True,
    ):
        text["under"], text["why"] = under, why
    for text, setting in zip(
        got["texts"],
        page.evaluate(prelude.labelled_js(contrasts.SETTINGS_JS)),
        strict=True,
    ):
        text["setting"] = tuple(setting)
    barred = any(t["under"] for t in got["texts"])
    shots = screenshot(page, got["texts"], got["controls"], barred)
    got["phased"] = phased_shots(page, got["texts"], barred)
    lies_over(page, got["texts"], barred)
    return got, shots


def read_aside(page, pseudos):  # #1083
    named = page.evaluate("() => window.__asideNamed()")
    views, read = [], set()
    every = list(range(len(named)))

    def batches():
        for stop in offview.stops(page, "__aside", [every], read):
            (judge,) = stop.to_read
            yield judge, False
        yield [k for k in every if k not in read], True

    for indexes, cut_too in batches():
        if not indexes:
            continue
        got = page.evaluate("(a) => window.__readAside(a)", [indexes, cut_too])
        if got["generated"]:
            entry_of = {}
            for k, i in got["generated"]:
                entry_of.setdefault(i, []).append(k)
            found = page.evaluate(
                prelude.page_js(GENERATED_JS),
                [generated_boxes(page, pseudos), list(entry_of)],
            )
            got["texts"] += found
            for t in found:
                if "generated" in t:
                    read.update(entry_of[t["generated"]])
        read.update(got["read"])
        if got["texts"] or got["controls"]:
            views.append(complete_view(page, got))
    missed = offview.unreached({k: a["group"] for k, a in enumerate(named)}, read)
    last = {a["group"]: a for k, a in enumerate(named) if k not in read}
    return views, [{**a, "missed": missed[g]} for g, a in last.items()]


def pseudo_over(page, text, pseudos):
    if not pseudos:
        return None
    boxes = pseudo_boxes.page_boxes(
        page, [(f"window.__over[{i}]", pseudo) for i, pseudo, _ in pseudos]
    )
    for (_, _, name), rects in zip(pseudos, boxes, strict=True):
        if rects and maths.overlapped(text, [{"rects": rects}]):
            return name
    return None


def lies_over(page, texts, barred):
    covers = page.evaluate(
        prelude.page_js(LIES_OVER_JS), [bool(t["under"]) for t in texts]
    )
    for text, (cover, painted_by, pseudos) in zip(texts, covers, strict=True):
        text["cover"] = cover
        if text["why"] or not maths.overlapped(text, texts):
            continue
        painted_by = painted_by or pseudo_over(page, text, pseudos)
        if painted_by:
            text["why"] = f"lies under {painted_by}, and its box meets another text's"
    over = [
        t
        for t in texts
        if t["cover"] and not t["why"] and not maths.overlapped(t, texts)
    ]
    if not over:
        return

    def shoot():
        return screenshot(page, over, [], barred, recheck=False)

    def trio():
        drawn = shoot()
        with sheets.held_css(page, LIFT_CSS):
            lifted = shoot()
        return drawn, lifted, shoot()

    with sheets.held_css(page, COVER_TEXT_CSS):
        trios = [(p, trio()) for p in prelude.held_phases(page)] or [(None, trio())]
    for text in over:
        pair_up(text, trios)


def pair_up(text, trios):
    if any(len({size for s in shots for size in s.sizes}) > 1 for _, shots in trios):
        text["resized"] = True
        return
    read = [
        (phase, [s.clear if text["under"] else (s.shot, s.ink) for s in shots])
        for phase, shots in trios
    ]
    if all(maths.same_ink(text, drawn, again) for _, (drawn, _, again) in read):
        text["over"] = [(phase, drawn, lifted) for phase, (drawn, lifted, _) in read]


def phased_shots(page, texts, barred):
    return [
        (phase, screenshot(page, texts, [], barred, recheck=False))
        for phase in prelude.held_phases(page)
    ]


def contrast_answers(page, at, texts, table):
    def fresh():
        again = page.context.new_page()
        again.goto(at.url, wait_until="load")
        conditions.settle(again)
        return again

    found, readings = contrasts.measure(
        page,
        table,
        parts=at.parts,
        absent=at.absent,
        texts=texts,
        fresh=fresh,
    )
    if "bad" in found:
        raise BadSelectorError("--parts", found["bad"])
    return found, readings


NAME_AT_LOAD_JS = "() => document.querySelectorAll('details').forEach((d) => { d.__label = label(d); })"


def opened_states(browser, at, width, read, **options):
    with reveal.open_revealed(
        browser,
        at.url,
        width=width,
        timeout=at.timeout,
        init_scripts=(LISTEN_JS,),
        **options,
    ) as (page, _):
        page.evaluate(prelude.labelled_js(NAME_AT_LOAD_JS))

        return reveal.read_each_scoped(page, read)


def read_opened(page, at, rings):  # ruling:R927-3
    got, shots = read_texts(page, at.logotype)
    measured, contrast_readings = contrast_answers(page, at, (got, shots), at.table)
    merge(measured, tab_walk(page, at.carousels, rings))
    answered, readings = judge(got, shots, measured, at.table)
    opened = page.evaluate(
        prelude.labelled_js("() => window.__scope.map((d) => d.__label ?? label(d))")
    )
    return answered, readings + contrast_readings, opened


def read_scheme(page, at, table):
    got, shots = read_texts(page, at.logotype)
    judged, readings = judge(got, shots, {}, table)
    measured, contrast_readings = contrast_answers(page, at, None, table)
    return judged, measured, readings + contrast_readings


def theme_answer(browser, at, width, *, light, answered, readings):
    out, shipped = answering.unjudged(), []
    for name, options in contrasts.SCHEMES:
        with reveal.open_revealed(
            browser,
            at.url,
            width=width,
            timeout=at.timeout,
            init_scripts=(LISTEN_JS,),
            **options,
        ) as (page, revealed):
            if contrasts.signature(page) == light:
                continue
            shipped.append(name)
            table = contrasts.scheme_table(name, at.table)
            judged, measured, dark = read_scheme(page, at, table)
            found = [contrasts.scheme(name, judged, measured, answered)]
            out.unmeasured.extend(revealed.reasons)
            if details.has_shut(page):
                opened, unread = opened_states(
                    browser,
                    at,
                    width,
                    functools.partial(read_scheme, at=at, table=table),
                    **options,
                )
                out.unmeasured.extend(unread)
                for more_judged, more_measured, more_readings in opened:
                    found.append(
                        contrasts.scheme(name, more_judged, more_measured, answered)
                    )
                    dark += more_readings
            if name == "dark":
                found[0].faults.extend(contrasts.rung_drops(readings, dark, at.table))
            for one in found:
                for mine, theirs in zip(out, one, strict=True):
                    mine.extend(theirs)
    if not shipped:
        out.notes.append(
            "the page draws the same colours in a dark scheme and under more contrast, so it ships its light one alone"
        )
    return out


def merge(into, more):
    for qid, judged in more.items():
        for mine, theirs in zip(
            into.setdefault(qid, answering.unjudged()), judged, strict=True
        ):
            mine.extend(theirs)


def every_reading(page, at):
    table = contrasts.reading_table(at.table)
    bad = page.evaluate(
        prelude.page_js("(selectors) => badSelectors(selectors)"),
        list(at.parts.values()),
    )
    if bad:
        raise BadSelectorError("--parts", bad)
    got, shots = read_texts(page, at.logotype)
    _, judged = judge(got, shots, {}, table)
    parts = {p: s for p, s in at.parts.items() if p != "carousel"}
    held = argparse.Namespace(url=at.url, parts=parts, absent={*at.absent, "carousel"})
    _, found = contrast_answers(page, held, None, table)
    return scheming.Read(got, got["phased"] or [(None, shots)], judged + found)


def scheme_answers(browser, at, name, width):
    found, looping = scheming.Schemes(
        browser,
        at,
        width,
        read=lambda page: every_reading(page, at),
        scripts=(LISTEN_JS,),
    ).answer()
    return (name, found), looping


def viewport_answers(browser, at, name, width):
    with reveal.open_revealed(
        browser,
        at.url,
        width=width,
        timeout=at.timeout,
        init_scripts=(LISTEN_JS,),
    ) as (page, revealed):
        looping, unread = revealed.looping, revealed.reasons
        got, shots = read_texts(page, at.logotype)
        measured, contrast_readings = contrast_answers(page, at, (got, shots), at.table)
        light = contrasts.signature(page)
        shut = details.has_shut(page)
        rings = []
        merge(measured, tab_walk(page, at.carousels, rings))
        standing = set(measured)
        driven, measured["vault.pause"] = motion_answers(
            page.context, at.url, at.carousels, mouse=name == "desktop"
        )
        merge(measured, driven)
    answered, judge_readings = judge(got, shots, measured, at.table)
    readings = judge_readings + contrast_readings
    for judged in answered.values():
        judged.unmeasured.extend(unread)
    if shut:
        opened, unopened = opened_states(
            browser, at, width, functools.partial(read_opened, at=at, rings=rings)
        )
        shown = set()
        for more, more_readings, labels in opened:
            merge(answered, more)
            readings += more_readings
            shown.update(labels)
        notes = answered["vault.keyboard"].notes
        notes[:] = [n for n in notes if n.removesuffix(SHUT_NOTE) not in shown]
        for qid, judged in answered.items():
            closed_only = {*driven, "vault.pause"} - standing | {"vault.skip-link"}
            if qid not in closed_only:
                judged.unmeasured.extend(unopened)
    answered["vault.theme-contrast"] = theme_answer(
        browser,
        at,
        width,
        light=light,
        answered=answered,
        readings=readings,
    )
    return (name, answered), looping


def run(at, answer=viewport_answers):
    def share(browser, viewports, step):
        got = []
        for name, width, _ in viewports:
            got.append(answer(browser, at, name, width))
            step()
        return got

    with conditions.chromium(at) as browser:
        got = runner.spread(
            browser,
            list(conditions.VIEWPORTS),
            share,
            jobs=at.jobs,
            tick=progress.Progress("access").tick,
        )
    return [found for found, _ in got], max(looping for _, looping in got)


def report(url, result, *, looping, json_path, questions):
    sizes = " and ".join(f"{w}x{h} ({name})" for name, w, h in conditions.VIEWPORTS)
    lines = [f"check-access: {url}", f"measured at {sizes}"]
    if looping:
        lines.append(
            f"{looping} looping animation(s) never finish, so the page was measured mid-loop"
        )
    for qid, title in questions:
        r = result[qid]
        lines.append(f"{qid}, {title}: {r['answer'].upper()}")
        for f in r["faults"]:
            lines.append(f"  {', '.join(f['at'])}: {f['subject']} {f['detail']}")
        for f in r["exempt"]:
            lines.append(
                f"  exempt, {', '.join(f['at'])}: {f['subject']} {f['detail']}"
            )
        for u in r["unmeasured"]:
            lines.append(f"  cannot measure, {', '.join(u['at'])}: {u['reason']}")
        for n in r["notes"]:
            lines.append(f"  note, {', '.join(n['at'])}: {n['note']}")
    lines.append(f"every finding: {json_path}")
    return "\n".join(lines)


def parse(argv):
    p = argparse.ArgumentParser(
        prog="check-access.py",
        description="Measure a page's text contrast, control edges, target sizes, colour-only links, keyboard reach, focus, long motion and keyboard and focus behaviour at desktop and phone width.",
    )
    p.add_argument("url", help="an http(s) URL, or a local HTML file")
    p.add_argument("--out", required=True, metavar="DIR", help="where access.json goes")
    p.add_argument(
        "--logotype",
        action="append",
        default=[],
        metavar="SELECTOR",
        help="a CSS selector for a logotype, whose text is exempt from contrast; repeatable",
    )
    mode = p.add_mutually_exclusive_group()
    mode.add_argument(
        "--pointer",
        dest="mode",
        action="store_const",
        const="pointer",
        default="access",
        help="answer only vault.coarse-target, under a coarse and a fine pointer, into pointer.json",
    )
    mode.add_argument(
        "--schemes",
        dest="mode",
        action="store_const",
        const="schemes",
        help="answer only vault.dark-palette, vault.more-contrast and vault.forced-marks, into schemes.json",
    )
    p.add_argument(
        "--pointer-table",
        default=pointing.TABLE,
        metavar="FILE",
        help="the --pointer coarse floor, as a project's rules file sets it",
    )
    p.add_argument(
        "--timeout",
        type=int,
        default=runner.LOAD_TIMEOUT_MS,
        metavar="MS",
        help="for each load",
    )
    runner.jobs_argument(p, "measure the widths")
    p.add_argument(
        "--parts",
        dest="parts_file",
        metavar="FILE",
        help="the building session's parts declaration, naming the chart, its unneeded-mark, the carousel, the swatch, the colour-picker and the brand-fill, or null where the page has none; its carousel is also the one vault.carousel-focus judges",
    )
    p.add_argument(
        "--contrast-table",
        default=contrasts.TABLE,
        metavar="FILE",
        help="the contrast figures, one line per record value",
    )
    conditions.add_date(p)
    at = p.parse_args(argv)
    at.url = runner.page_url(p, at.url)
    if at.mode == "pointer":
        try:
            with open(at.pointer_table, encoding="utf8") as fh:
                at.pointer_floor = pointing.parse_table(fh.read(), prelude.MIN_TARGET)
        except OSError as exc:
            p.error(f"cannot read --pointer-table {at.pointer_table}: {exc.strerror}")
        except pointing.TableError as exc:
            p.error(f"--pointer-table {at.pointer_table}: {exc}")
        return at
    try:
        with open(at.contrast_table, encoding="utf8") as fh:
            at.table = contrasts.parse_table(fh.read())
    except OSError as exc:
        p.error(f"cannot read --contrast-table {at.contrast_table}: {exc.strerror}")
    except contrasts.TableError as exc:
        p.error(f"--contrast-table {at.contrast_table}: {exc}")
    at.parts, at.absent = {}, {}
    if at.parts_file:
        probe = siblings.load(HERE, "probe.py")
        try:
            with open(at.parts_file, encoding="utf8") as fh:
                at.parts, at.absent = probe.declared_parts(fh.read())
        except OSError as exc:
            p.error(f"cannot read --parts {at.parts_file}: {exc.strerror}")
        except probe.DeclarationError as exc:
            p.error(f"--parts {at.parts_file}: {exc}")
    at.carousels = [at.parts["carousel"]] if "carousel" in at.parts else []
    return at


def pointer_run(at):
    # #317
    with conditions.chromium(at, ("--allow-file-access-from-files",)) as browser:
        return pointing.run(browser, at)


Mode = collections.namedtuple("Mode", "report run questions")
MODES = {
    "access": Mode("access.json", run, answering.QUESTIONS),
    "pointer": Mode("pointer.json", pointer_run, (pointing.QUESTION,)),
    "schemes": Mode(  # ruling:R938-1
        "schemes.json",
        functools.partial(run, answer=scheme_answers),
        scheming.QUESTIONS,
    ),
}


def main(argv):
    at = parse(argv)
    mode = MODES[at.mode]
    when, json_path = answers_file.start(at.out, mode.report)
    try:
        got, code = runner.run_browser(
            lambda: mode.run(at), at.timeout, at.url, conditions.cannot_check(at.url)
        )
    except BadSelectorError as exc:
        print(
            f"check-access.py: {exc.option} is not a CSS selector: {', '.join(exc.selectors)}",
            file=sys.stderr,
        )
        return 2
    if code:
        return code
    found, looping = got
    result = answering.answers(found, mode.questions)
    answers_file.write(
        json_path,
        at.url,
        when,
        looping_animations=looping,
        viewports={name: [w, h] for name, w, h in conditions.VIEWPORTS},
        answers=result,
    )
    print(
        report(
            at.url,
            result,
            looping=looping,
            json_path=json_path,
            questions=mode.questions,
        )
    )
    print(conditions.shown_line(at))

    verdicts = {r["answer"] for r in result.values()}
    return 1 if "fail" in verdicts else 6 if "cannot measure" in verdicts else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
