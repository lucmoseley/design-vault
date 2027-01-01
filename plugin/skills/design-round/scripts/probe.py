#!/usr/bin/env python3
"""USAGE
  python3 probe.py <url or file> --table FILE --out DIR [--parts FILE]
        [--part NAME=SELECTOR]… [--step PX] [--devices LOW-HIGH]
        [--widths LOW-HIGH] [--heights PHONE,TABLET,DESKTOP] [--jobs N]
        [--date YYYY-MM-DD] [--timeout MS]

A table line is four fields split by " | ", the record id first; blank lines
and lines starting with # are skipped. Several lines may share an id.

    TYS-61 | css:.caps | style:letter-spacing | >= 0.05em

SELECTS, the elements a line reads, only those the page draws unless it
starts "all ": not hidden by display, visibility or opacity, not clipped to
nothing as visually-hidden text is, by its own clip or an ancestor's that it
does not escape, and not placed wholly before the page's top or left edge as a
parked skip link is:
  css:<selector>   a CSS selector, reaching into shadow roots
  role:<role>      an ARIA role, explicit or implicit
  part:<name>      a part the round declares, by its name: the selector the
                   building session's parts declaration gives it (--parts,
                   design-round §1c), or --part's, which wins. A part declared
                   null is one the page has none of: it selects nothing
  fonts            the page's font faces, document.fonts
  sheet            the page's own style rules and @font-face rules, each
                   with the @media, @container and @supports conditions it
                   sits in, its style sheet's own media attribute the first
Any of them may end in filters, `where <read> <must>` each, which keep the
elements whose value meets it: css:p where lines >= 3.

READS, one value per element:
  style:<property>     the computed value, var() resolved; a custom property too.
                       style:a+b reads several, joined " / "; `of ::marker`
                       reads a pseudo-element's
                       text-align's -webkit-left, -right and -center, which
                       the align attribute computes to, read without the prefix
  authored:<property>  what the page's own CSS sets it to on the element, as
                       written (var(--gap), clamp(…)): the winning
                       declaration, inline style included and the browser's
                       defaults not; empty where the element only inherits or
                       takes the initial value. !important in a cascade layer
                       is not ranked against other layers
  resolved:<property>  the authored: text with each var() replaced by what the
                       custom property was given or by its fallback, units as
                       written; not judged where @property gives a type such
                       as <length>, which keeps only the computed value
  written:<property>   a border-<side>-width as the page writes it, in px: the
                       resolved: text's width, thin, medium and thick as 1, 3
                       and 5px, a logical property's where the side's own is
                       unset; where there is none, or it is over
                       1px from the computed width, the computed width
  attr:<name>          an attribute, absent where unset; a number where it is one
  xheight              the font's x-height over its size, by the ex unit
  face:<descriptor>    with fonts: a FontFace descriptor by its CSS name,
                       display, size-adjust, ascent-override and the rest
  decl:<property>, media, selector  with sheet: a rule's declaration, its
                       conditions, and its selector
  image-only           with sheet: 1 where every element the rule's selector
                       finds holds an image and no letter, else 0, and 0
                       where it finds none
  text, tag, lang      the element's text, its tag name, the nearest lang
  letters              how many letters its drawn text holds, in any script,
                       text at opacity 0 counted
  drawn-text           the text of it that is drawn: none of what a hidden,
                       clipped-away or closed element holds, nothing set at no
                       size or, in left-to-right text, off the page's left, and no character that
                       draws nothing, such as a zero-width space or soft hyphen
  text-edge            where its text-align puts its lines: left or right for
                       start and end, by the direction of the table it sits in
                       where its text has a letter, else its own; any other
                       value as it is
  text-side            text-edge as that table's start or end
  column-share:REGEX   of the other one-column td cells in its table column
                       that draw a letter or a digit, the share whose
                       drawn-text matches REGEX, the least over the columns it
                       spans; 0 where there is none
  lines, hyphen-run    the line boxes of all the text under it: how many, and
                       the longest run of them ending in a word broken across
                       two
  own-lines, measure   the line boxes of its own text: how many, and the
                       characters on the median full one, a line whose text
                       runs on to the next; absent where none does. Own text
                       sits in no p, li, dt, dd, blockquote, figcaption,
                       caption, td, th, pre or h1-h6 nested in it and is not
                       clipped to nothing; text in a nested div or inline
                       element is its own
  passage-lines, passage-measure, passage-text  the most lines that run on
                       from one to the next in text it sets itself, straight
                       in it or in inline elements, with their measure and
                       their text, each piece of code in it read as U+FFFC;
                       a br or a block ends them, and a word on
                       the line of a larger one is on that line; absent on an
                       inline element, where it sets none, and where the
                       text is vertical or turned
  height, screens      its drawn height in px, and in screen heights
  over-image           1 where an image is painted under its centre, else 0
  image-plate          the highest alpha any one box lays over that image and
                       under its text, its fill and covering gradients
                       compounded, each at its opacity and a gradient at its
                       most see-through stop: its own, its ancestors', its
                       siblings', their positioned ::before and ::after
                       covering it, and the gradients listed above the image's
                       url(); plate-contrast is its text's WCAG contrast on
                       all of them, the lowest over every gradient stop and an
                       image all black or all white under them
  ground, backdrop     the colour painted behind its text, every ancestor's
                       fill blended down to the white canvas; backdrop is its
                       parent's. ground-set is 1 where any of them is filled
  contrast             WCAG contrast of its text over its ground
  theme-dark           1 where the ground of the theme it lies in is dark, else
                       0. That ground is the body's, or, in a dark page footer on a light
                       page, the footer's own fill, or, where it has none, its
                       outermost fill covering most of it. The page's footer
                       here is the last one shown outside main and any dialog
  page-contrast, fill-contrast, fill-distance  its ground against its
                       theme's ground in WCAG contrast, against its parent's in
                       WCAG contrast, and against its parent's in CIEDE2000
  page-tint            how far its ground is tinted off its theme's ground: the
                       lesser of its OKLCH chroma and its distance from that
                       ground in OKLab a and b, lightness left out
  row-distance         its ground against the commonest ground of its rows, in
                       CIEDE2000. Its rows are the list items, table or ARIA
                       rows, or like blocks below it in its section, before the
                       next element the line selects. A p, buttons or links in
                       a line, and a footer, nav or aside hold none; not judged
                       where no row follows
  edge-contrast        the higher contrast of its fill or its top border
                       against its backdrop
  accent-contrast      its accent-color over its backdrop, in WCAG contrast
  own-text             1 where it holds text of its own outside a drawing, not
                       only a child's, else 0
  bare-div             1 where it is a div with no text of its own, else 0
  centred-lines        its own lines where its text is centred, else 0
  wrap-set             1 where it or an ancestor has a text-wrap of pretty or
                       balance, else 0
  wide-shadow          1 where an outer box-shadow layer of alpha 0.12 or more
                       blurs 32 px or more, less any negative spread, else 0
  shadow-stray         1 where an outer box-shadow layer with an offset or a
                       blur is not offset further down than to a side, else 0
  link-in-text         1 where it is in a link that runs on in a line with other
                       words, outside a nav, else 0
  underline:drawn      1 where a line runs under at least half its letters: an
                       underline of its own or of an element in it, or a bottom
                       border on an inline element with no other, else 0. Not
                       judged where a gradient, a hard shadow or a ::before
                       or ::after draws a line
  underline:weight, underline:offset  that line's thickness, and the gap from the
                       baseline to it, in px; from-font where the font sets it.
                       "auto" is read as Chromium draws it
  underline:line       that line's style: solid, dotted, wavy and the rest
  underline:contrast   that line's colour over its ground, faded by its own
                       and the link's opacity, in WCAG contrast
  around-contrast      its text's colour over that of the words beside it in the
                       same line, or with none, of the body's, in WCAG contrast
  selection-set        which colours ::selection rules set on its own text: both,
                       fill or text, else none
  selection-contrast, selection-distance  its selected text over the
                       selection's fill in WCAG contrast, and that fill against
                       its ground in CIEDE2000
  paint:fill, paint:edge, paint:icon, paint:strongest  a colour it is drawn in:
                       its background; its most colourful border, outline or
                       ring; the most colourful paint of the icons in it, drawn
                       as an SVG, a mask, a glyph or a narrow filled shape, a
                       nested link's or button's aside, and not judged where
                       only an image draws them; and the most colourful of the
                       three
  image-mark           1 where an image in it may be the only colour it shows,
                       its other paints pale, grey or none, else 0
  shade:least, shade:most, shade:chroma, shade:saturation  over every colour its
                       fill shows, its gradient's stops, its ::before and ::after,
                       their endless animations' keyframes and its own and its parents'
                       opacity included, a hidden one's 0 aside: the least and the most WCAG contrast
                       with its backdrop, the highest OKLCH chroma, and the
                       highest chroma over what its lightness leaves to white
  switch-own           1 where it is a switch in use that the page draws itself,
                       else 0: role=switch, input[switch], or a checkbox drawn
                       as an empty pill
  switch-track         1 where it is the track of a switch or lies in one, else 0
  colour-set           1 where its own style, or a rule of a readable style sheet
                       matching it or an ancestor, sets a text colour, else 0
  on-background-image  1 where it or an ancestor has a url() background image
                       with no opaque fill between them, else 0
  midpoint-gap         the greatest CIEDE2000, over each two neighbouring
                       colour stops of each of its background's gradients,
                       between their gamma-sRGB midpoint and their Oklab one;
                       a pair with a fully transparent stop, or meeting
                       at one position, is left out
  in-part:<name>       1 where it is in that declared part, or is a wrapper whose
                       text is all the part's, else 0, as where none is declared
  footer-ground:<name> the ground behind most of the content outside that part
                       in the footer that holds or comes before the element;
                       a footer in a sectioning element, list or quotation is
                       not the page's
  switch:on, switch:off, switch-contrast  the colour of a switch's track in each
                       state, and the on track over its ground in WCAG contrast.
                       The state the page does not show is set for the read and
                       put back; where that changes nothing, another switch on
                       the page showing it stands in, else it is not judged
  webfont, synthesised 1 where its first family is a loaded web face, and
                       where that face lacks its weight or style
  family               the first family of its font stack, unquoted, lower case
  swap-face            1 where its first family is a face declared with
                       font-display swap or fallback, else 0
  fallback-matched     1 where its fallback takes that face's metrics: it sets
                       font-size-adjust, or a later family of its stack is a
                       local() @font-face with size-adjust, else 0; not judged
                       where none is found and a style sheet cannot be read
  state-step           the weight of a selected, current or pressed element
                       less the commonest weight of its peers without the
                       state, those of its tag or role in its nearest ancestor
                       holding any, at most three up; absent with no peer
  space-ratio          the space between it and what is drawn above it over
                       the space between it and what is drawn below it, its
                       siblings' boxes and its own padding counted; 100 where
                       only the space below is none; absent with nothing above
                       or nothing below in its container
  pixels:chroma-share C the share of its drawn pixels of OKLCH chroma C or more.
                       A page framed in it, and whatever shows through that
                       page, counts in the total and never as colour, since
                       that page answers to its own brief
  count                one value for the whole selection: how many it holds
  place                its place among those the line selects, from 1; unlike
                       count, a selection of none is no finding
  distinct <read> [except V or V…] [within parent|column|ground|css:<sel>]
                       how many different values <read> gives across the
                       selection, exactly, or in each group `within` names:
                       grouping near values, as designlang buckets shadows,
                       is the calling rule's. A miss lists the values, and
                       the width each later one first shows at. A column is
                       the table's grid column, colspan and rowspan counted; a
                       cell across several is in the first of them whose
                       one-column cells give its value, else the first
A read may start parent, prev, next, body or root to read that element
instead, prev and next the element siblings either side, and two
reads may be joined by per, minus or times: style:line-height per
style:font-size. Two decl: colours may be joined by on, the first's WCAG
contrast over the second; a translucent second is composited onto both black
and white, and the lower ratio kept: decl:color on decl:background-color. A
style, ground, backdrop, decl, paint, switch:on or switch:off read may end "as
oklch-l", "as oklch-c", "as oklch-h", "as alpha" or "as luminance", read off the
colour by colour_space.py, or "as hex", which writes it one way whatever colour
space it was set in.

MUST, what each value must meet:
  = V, != V                 equal as text, or as numbers where V is one
  in V or V…, not in V or V…
  matches REGEX, not matches REGEX   Python's re.search
  >= N, <= N, > N, < N, between N and M
                            N in px, em (the element's font size), rem, ms, s,
                            % or no unit; computed letter- and word-spacing
                            "normal" is 0
  multiple of N             a whole number of N
  present, absent
A comparison may take a read in place of V or N: parent style:font-size, or
`all of (<SELECTS>) <read>`, which must hold against every element of that
selection but the one judged, or `one of (<SELECTS>) <read>`, against any. `within N% of <read>` holds where the value is
that close to it.

A value the rule cannot compare, a length against a unitless number or
"normal" line-height against px, is not judged, and listed as such.

It loads the page afresh at check-layout.py's widths, every --step px (5)
from 320 to 1920 and once at 2560, at check-layout.py's screen heights, and
settles it as check-layout.py does: fonts loaded, entrance animations
finished. Where the page watches its scrolling, by a scroll listener, an
IntersectionObserver, a scroll-driven animation or a poll of a second or less, it
is first scrolled through once, each panel that scrolls included, then read from
its top once what the scroll set off has finished. Text, or an element that holds
it, that the scroll drew but the read finds gone, that an observed block still
hides, or that still moves is listed as not judged under every line that selects
it, whatever the line's filters say; so is text still hidden in its place on a
page whose scroll drew other hidden text. Neither judged nor listed: text the page
adds more than a second after a scroll asks for it or below a panel's first 20
screens, and hidden text laid over the page, as a closed menu is.

Each record id's finding is fail where any line misses at any width, else not
judged where any value could not be compared, else pass, or no match where no
line found anything. Each miss is reported as the range of widths it holds
over. DIR/probe.json holds every width's values; an earlier run's is deleted.
--devices and --widths narrow the sweep as check-layout.py's
do: a sweep short of the device range, or one with a step over 5 px, prints
NOT A GATING SWEEP and writes "gating": false.

A family script loads it by path and calls the library:

    rules = probe.parse(TABLE)
    swept, looping = probe.sweep(browser, url, rules, scheme="dark")
    answers = probe.findings(rules, swept)

or reads a page it has already driven (an overlay open, a field hovered):

    results = probe.read(page, rules, parts={"hero": ".hero"})

EXITS 0 no miss / 1 a miss (each printed) / 2 the arguments or the table are
wrong, a selector or part included / 3 Playwright or its browser is missing / 4
the page did not render in time / 5 the browser refused the page / 6 a web face
the page uses never loaded, or the page never ends as it is scrolled / 7 a call
hung that would never return. Exits 0, 1 and 6 print on stdout; the rest print
on stderr.
"""

import argparse
import collections
import concurrent.futures
import contextlib
import functools
import itertools
import json
import os
import re
import sys
import threading

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402
import numpy as np  # noqa: E402
from fail_open import expected, fail_open  # noqa: E402


page_reading = siblings.load(HERE, "page-reading.py")
runner = siblings.load(HERE, "runner.py")
answers_file = siblings.load(HERE, "answers-file.py")
conditions = siblings.load(HERE, "conditions.py")
page_shot = siblings.load(HERE, "page-shot.py")
rule_table = siblings.load(HERE, "rule-table.py")
progress = siblings.load(HERE, "progress.py")
sheets = siblings.load(HERE, "sheets.py")
reveal = siblings.load(HERE, "scroll-reveal.py")
colour_space = siblings.load(
    HERE, os.path.join("..", "..", "design-project", "scripts", "colour_space.py")
)

SEP = " | "
SOURCES = ("css", "role", "part")
NAMED_READS = (
    "style",
    "authored",
    "resolved",
    "written",
    "attr",
    "face",
    "decl",
    "pixels",
    "paint",
    "shade",
    "switch",
    "underline",
    "column-share",
    "in-part",
    "footer-ground",
)
CASCADE_READS = ("authored", "resolved", "written")
LOGICAL_SIDES = {
    "border-top-width": ("border-block-start-width",),
    "border-right-width": ("border-inline-end-width", "border-inline-start-width"),
    "border-bottom-width": ("border-block-end-width",),
    "border-left-width": ("border-inline-start-width", "border-inline-end-width"),
}
WIDTH_KEYWORDS = {"thin": 1, "medium": 3, "thick": 5}
# CSS Values 4's absolute lengths in px: https://www.w3.org/TR/css-values-4/#absolute-lengths
ABSOLUTE_PX = {
    "px": 1,
    "pt": 4 / 3,
    "pc": 16,
    "in": 96,
    "cm": 96 / 2.54,
    "mm": 96 / 25.4,
    "q": 96 / 101.6,
}
WIDTH_TOKEN = re.compile(r"(\d+\.?\d*|\.\d+)(px|pt|pc|in|cm|mm|q|em|rem)", re.I)
KEYWORD_READS = (
    "count",
    "xheight",
    "text",
    "drawn-text",
    "text-edge",
    "text-side",
    "letters",
    "tag",
    "lang",
    "lines",
    "own-lines",
    "measure",
    "passage-lines",
    "passage-measure",
    "passage-text",
    "hyphen-run",
    "screens",
    "height",
    "over-image",
    "image-plate",
    "plate-contrast",
    "on-background-image",
    "colour-set",
    "place",
    "midpoint-gap",
    "ground",
    "backdrop",
    "ground-set",
    "contrast",
    "fill-contrast",
    "fill-distance",
    "row-distance",
    "page-contrast",
    "page-tint",
    "theme-dark",
    "edge-contrast",
    "accent-contrast",
    "own-text",
    "bare-div",
    "centred-lines",
    "wrap-set",
    "shadow-stray",
    "wide-shadow",
    "link-in-text",
    "around-contrast",
    "selection-set",
    "selection-contrast",
    "selection-distance",
    "image-mark",
    "switch-own",
    "switch-track",
    "switch-contrast",
    "webfont",
    "synthesised",
    "family",
    "swap-face",
    "fallback-matched",
    "state-step",
    "space-ratio",
    "media",
    "selector",
    "image-only",
)
READ_FORMS = (
    ", ".join(f"{kind}:" for kind in NAMED_READS)
    + " or one of "
    + ", ".join(KEYWORD_READS)
)
COLOUR_READS = (
    "style",
    "ground",
    "backdrop",
    "decl",
    "paint",
    "switch",
    "footer-ground",
)
NAMES_OF = {
    "paint": ("fill", "edge", "icon", "strongest"),
    "shade": ("least", "most", "chroma", "saturation"),
    "switch": ("on", "off"),
    "underline": ("drawn", "weight", "offset", "line", "contrast"),
}
TEXT_READS = (
    "authored",
    "resolved",
    "selection-set",
    "face",
    "text",
    "drawn-text",
    "passage-text",
    "text-edge",
    "text-side",
    "tag",
    "lang",
    "media",
    "selector",
    "decl",
)
SHEET_READS = {"decl", "media", "selector", "image-only"}
SCOPES = ("self", "parent", "prev", "next", "body", "root")
COMBINE = ("per", "minus", "times", "on")
WITHIN = ("parent", "column", "ground")
PIXEL_STATS = ("chroma-share",)
MUST_FORMS = "=, !=, in, not in, matches, not matches, >=, <=, >, <, between, within N% of, multiple of, present or absent"
CONTRASTS = (
    "contrast",
    "fill-contrast",
    "page-contrast",
    "accent-contrast",
    "selection-contrast",
    "switch-contrast",
    "around-contrast",
)
PART_CONTRASTS = (("underline", "contrast"),)
EPS = 1e-6  # guess, #501
PLACES = 4  # guess, #501
LINE_SHARE = 0.5  # guess, #960
LINE_EM = 0.25  # guess, #960: a taller strip is a highlight, not an underline
SNAPPED_PX = 1  # guess, #1101
BASE_UNIT = {"length": "px", "time": "ms", "percent": "%"}
# FontFace's attributes by their CSS descriptor names:
# https://www.w3.org/TR/css-font-loading-3/#fontface-interface
FACE_DESCRIPTORS = (
    "display",
    "status",
    "family",
    "weight",
    "style",
    "stretch",
    "unicode-range",
    "size-adjust",
    "ascent-override",
    "descent-override",
    "line-gap-override",
)
LENSES = ("oklch-l", "oklch-c", "oklch-h", "alpha", "luminance", "hex")
COMPARE = (">=", "<=", "!=", ">", "<", "=")
NUMERIC = (">=", "<=", ">", "<", "between")
# Computed "normal" letter- and word-spacing is no added space:
# https://www.w3.org/TR/css-text-3/#letter-spacing-property
NORMAL_IS_ZERO = ("letter-spacing", "word-spacing")
NUMBER = re.compile(r"(-?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?)(px|em|rem|ms|s|%)?", re.I)
UNITS = {
    "px": ("length", 1),
    "em": ("length", None),
    "rem": ("length", None),
    "ms": ("time", 1),
    "s": ("time", 1000),
    "%": ("percent", 1),
    "": ("number", 1),
}
STASH = "__vaultProbe"
EXPOSED = "__vaultExposed"

Select = collections.namedtuple("Select", "source value all text where")
Read = collections.namedtuple(
    "Read", "kind name lens distinct excepts text scope pseudo op other within arg"
)
Must = collections.namedtuple("Must", "op values text ref")
Ref = collections.namedtuple("Ref", "select read text any")
Rule = collections.namedtuple("Rule", "id select read must line")
Subject = collections.namedtuple(
    "Subject", "subject value verdict why values", defaults=((),)
)
Found = collections.namedtuple(
    "Found", "subject group value why unread", defaults=(False,)
)
Result = collections.namedtuple("Result", "rule subjects")
Sweep = collections.namedtuple("Sweep", "widths given answer")
Wanted = collections.namedtuple("Wanted", "select specs groups")


TableError = rule_table.TableError


class DeclarationError(Exception):
    pass


class ProbeError(Exception):
    pass


def parse(text):
    rules = []
    for n, line in rule_table.lines(text):
        try:
            rules.append(_rule(line))
        except TableError as exc:
            raise TableError(f"line {n}: {exc}: {line}") from None
    if not rules:
        raise TableError("the table holds no rule")
    return rules


def _rule(line):
    fields = [f.strip() for f in line.split(SEP)]
    if len(fields) != 4 or not all(fields):
        raise TableError("a line wants ID | SELECTS | READS | MUST")
    rid, select, read, must = fields
    select, read, must = _select(select), _read(read), _must(must)
    _fits(select, read)
    if must.op in NUMERIC and not read.distinct and _textual(read):
        raise TableError(f"{must.op} compares numbers, which {read.text} never gives")
    return Rule(rid, select, read, must, line)


def _fits(select, read):
    kinds = {r.kind for r in _simple_reads(read)}
    if (select.source == "fonts") != ("face" in kinds):
        raise TableError("face: reads go with fonts, and fonts takes only face:")
    if select.source == "sheet" and not kinds <= SHEET_READS:
        raise TableError(f"sheet takes only {', '.join(sorted(SHEET_READS))}")
    if select.source != "sheet" and kinds & SHEET_READS:
        raise TableError(
            "decl:, media and selector read the sheet's rules: select sheet"
        )
    if read.op == "on" and kinds != {"decl"}:
        raise TableError(
            "on sets one decl: colour on another: decl:color on decl:background-color"
        )


def _textual(read):
    if read.op or read.lens:
        return read.lens == "hex"
    return read.kind in TEXT_READS or (read.kind == "style" and "+" in read.name)


def _select(text):
    body, *filters = text.split(" where ")
    every = body.startswith("all ")
    body = body[4:].strip() if every else body.strip()
    where = tuple(_filter(f) for f in filters)
    if body in ("fonts", "sheet"):
        if every:
            raise TableError(f"{body} is read whether drawn or not; drop all")
        return Select(body, None, True, text, where)
    source, _, value = body.partition(":")
    if source not in SOURCES or not value.strip():
        raise TableError("SELECTS wants css:, role:, part:, fonts or sheet")
    if source == "role" and not re.fullmatch(r"[a-z]+", value.strip()):
        raise TableError(f"{value.strip()!r} is not an ARIA role")
    return Select(source, value.strip(), every, text, where)


def _filter(text):
    words = text.split()
    for k in range(1, len(words)):
        try:
            read = _read(" ".join(words[:k]))
            must = _must(" ".join(words[k:]))
        except TableError as exc:
            expected(exc, "the next split is tried")
            continue
        if read.distinct or read.kind in ("count", "place"):
            raise TableError("a where reads each element, not distinct or count")
        if must.ref and must.ref.select:
            raise TableError("a where compares within its element, not all of")
        return read, must
    raise TableError(f"where wants a read and a MUST: {text!r}")


def _read(text):
    body, distinct, excepts, within = text, False, (), None
    if body.startswith("distinct "):
        distinct = True
        body, _, within = body[len("distinct ") :].partition(" within ")
        within = within.strip() or None
        if within and within not in WITHIN and not within.startswith("css:"):
            raise TableError("within wants parent, column, ground or css:<selector>")
        body, _, rest = body.partition(" except ")
        excepts = tuple(v.strip() for v in rest.split(" or ")) if rest else ()
    for op in COMBINE:
        left, sep, right = body.partition(f" {op} ")
        if sep:
            first, second = _simple(left), _simple(right)
            if "face" in (first.kind, second.kind) or "count" in (
                first.kind,
                second.kind,
            ):
                raise TableError(f"{op} combines two reads of an element")
            return first._replace(
                distinct=distinct,
                excepts=excepts,
                text=text,
                op=op,
                other=second,
                within=within,
            )
    read = _simple(body)
    if read.kind == "count" and distinct:
        raise TableError("distinct wants a read of each element, not count")
    return read._replace(distinct=distinct, excepts=excepts, text=text, within=within)


def _scope_led(text):
    first, _, rest = text.partition(" ")
    return first in SCOPES and bool(rest)


def _simple(text):
    body, scope = text.strip(), "self"
    if _scope_led(body):
        scope, _, body = body.partition(" ")
    body, _, lens = body.partition(" as ")
    lens = lens.strip() or None
    body, _, pseudo = body.partition(" of ")
    pseudo = pseudo.strip() or None
    kind, colon, name = body.strip().partition(":")
    name, arg = name.strip(), None
    if not colon:
        kind, name = body.strip(), None
        if kind not in KEYWORD_READS:
            raise TableError(f"READS wants {READ_FORMS}")
    elif kind == "pixels":
        name, _, given = name.partition(" ")
        if name not in PIXEL_STATS:
            raise TableError(f"pixels: reads {', '.join(PIXEL_STATS)}")
        try:
            arg = float(given)
        except ValueError:
            raise TableError(f"pixels:{name} wants a number, e.g. 0.05") from None
    elif kind not in NAMED_READS or not name:
        raise TableError(f"READS wants {READ_FORMS}")
    if kind == "written" and name not in LOGICAL_SIDES:
        raise TableError(f"written: reads {', '.join(LOGICAL_SIDES)}")
    if name not in NAMES_OF.get(kind, (name,)):
        raise TableError(f"{kind}: reads {', '.join(NAMES_OF[kind])}")
    if kind == "face" and name not in FACE_DESCRIPTORS:
        raise TableError(f"face: reads {', '.join(FACE_DESCRIPTORS)}")
    if lens is not None and (kind not in COLOUR_READS or lens not in LENSES):
        raise TableError(f"only {', '.join(COLOUR_READS)} take as {' / '.join(LENSES)}")
    if pseudo is not None and (
        kind != "style" or not re.fullmatch(r"::[a-z-]+", pseudo)
    ):
        raise TableError("of ::<pseudo-element> goes with a style: read")
    if scope != "self" and kind in (*CASCADE_READS, "count", "face", "pixels"):
        raise TableError(f"{scope} reads another element, which {kind} cannot")
    return Read(
        kind, name, lens, False, (), text.strip(), scope, pseudo, None, None, None, arg
    )


def _simple_reads(read):
    return [read, read.other] if read.op else [read]


def _must(text):
    for word in ("present", "absent"):
        if text == word:
            return Must(word, (), text, None)
    m = re.fullmatch(r"multiple of\s+(\S+)", text)
    if m:
        return Must("multiple", (_quantity(m[1]),), text, None)
    m = re.fullmatch(r"within\s+(\S+)%\s+of\s+(.+)", text)
    if m:
        try:
            share = float(m[1]) / 100
        except ValueError:
            raise TableError(f"within wants a share in %, not {m[1]!r}") from None
        return Must("within", (share,), text, _ref(m[2], required=True))
    m = re.fullmatch(r"between\s+(\S+)\s+and\s+(\S+)", text)
    if m:
        return Must("between", (_quantity(m[1]), _quantity(m[2])), text, None)
    for word in ("not in", "in"):
        if text.startswith(word + " "):
            values = tuple(v.strip() for v in text[len(word) :].split(" or "))
            return Must(word, values, text, None)
    for word in ("not matches", "matches"):
        if text.startswith(word + " "):
            pattern = text[len(word) :].strip()
            try:
                re.compile(pattern)
            except re.error as exc:
                raise TableError(
                    f"{pattern!r} is not a regular expression: {exc}"
                ) from None
            return Must(word, (pattern,), text, None)
    for op in COMPARE:
        if text.startswith(op):
            value = text[len(op) :].strip()
            if not value:
                break
            ref = _ref(value)
            if ref:
                return Must(op, (), text, ref)
            if op in NUMERIC:
                return Must(op, (_quantity(value),), text, None)
            return Must(op, (value,), text, None)
    raise TableError(f"MUST wants {MUST_FORMS}")


def _ref(text, required=False):
    if text.startswith(("all of (", "one of (")):
        which, start = text[: len("all of")], len("all of ")
        depth = 0
        for i, ch in enumerate(text[start:], start):
            depth += {"(": 1, ")": -1}.get(ch, 0)
            if depth == 0:
                select = _select(text[start + 1 : i])
                read = _read(text[i + 1 :].strip())
                _fits(select, read)
                if read.distinct or read.kind == "count":
                    raise TableError(
                        f"{which} reads each element, not distinct or count"
                    )
                return Ref(select, read, text, which == "one of")
        raise TableError(f"{which} ( wants its closing )")
    if _scope_led(text):
        read = _read(text)
        if read.distinct or read.kind == "count":
            raise TableError("a compared read is one element's, not distinct or count")
        return Ref(None, read, text, False)
    if required:
        raise TableError(
            "within N% of wants a read: self, parent, prev, next, body, root, all of (…) or one of (…)"
        )
    return None


def _quantity(text):
    m = NUMBER.fullmatch(text)
    if not m:
        raise TableError(f"{text!r} is not a number with px, em, rem, ms, s or %")
    return float(m[1]), (m[2] or "").lower()


RGBA_JS = r"""
const rgba = (() => {
  let paint = null;
  const parsed = new Map();
  const parse = (v) => {
    if (!v || !CSS.supports('color', v)) return null;
    paint ??= document.createElement('canvas').getContext('2d', { willReadFrequently: true });
    // Setting fillStyle to a value the canvas cannot parse leaves it as it was:
    // https://html.spec.whatwg.org/multipage/canvas.html#dom-context-2d-fillstyle
    paint.fillStyle = '#000';
    paint.fillStyle = v;
    const onBlack = paint.fillStyle;
    paint.fillStyle = '#fff';
    paint.fillStyle = v;
    if (paint.fillStyle !== onBlack) return null;
    paint.clearRect(0, 0, 1, 1);
    paint.fillRect(0, 0, 1, 1);
    return [...paint.getImageData(0, 0, 1, 1).data];
  };
  return (v) => {
    if (!parsed.has(v)) parsed.set(v, parse(v));
    return parsed.get(v);
  };
})();
"""

FLOW_OF_JS = r"""
const flowOf = (el, cs) => {
  if (cs.display === 'none' || cs.display === 'contents') return 'inline';
  if (cs.float !== 'none' || cs.position === 'absolute' || cs.position === 'fixed') return 'apart';
  return el.localName === 'br' || !/^(inline|ruby)/.test(cs.display) ? 'block' : 'inline';
};
"""

DRAWN_TEXT_JS = r"""
const drawnTextTest = (drawn) => {
  const texts = new Map();
  const onPage = (node) => {
    const range = document.createRange();
    range.selectNodeContents(node);
    const r = range.getBoundingClientRect();
    const reachable = r.right + scrollX > 0 || getComputedStyle(node.parentElement).direction === 'rtl';
    return r.width > 0 && r.height > 0 && reachable;
  };
  return (el) => {
    if (texts.has(el)) return texts.get(el);
    let out = '';
    const walk = (parent) => {
      let box = parent;
      while (box !== el && getComputedStyle(box).display === 'contents') box = box.parentElement;
      const shown = drawn(box);
      if (parent.localName === 'select' || parent.localName === 'textarea') {
        const picked = parent.multiple || parent.size > 1 ? parent.options : parent.selectedOptions;
        if (shown) out += picked ? [...picked].map((o) => o.label).join(' ') : parent.value;
        return;
      }
      const shut = parent.localName === 'details' && !parent.open;
      for (const node of parent.childNodes) {
        if (shut && node.localName !== 'summary') continue;
        if (node.nodeType === Node.TEXT_NODE && shown && (!/\S/.test(node.data) || onPage(node))) out += node.data;
        if (node.nodeType !== Node.ELEMENT_NODE) continue;
        const apart = flowOf(node, getComputedStyle(node)) !== 'inline';
        if (apart) out += ' ';
        walk(node);
        if (apart) out += ' ';
      }
    };
    walk(el);
    texts.set(el, out.replace(/\p{Default_Ignorable_Code_Point}/gu, '').replace(/\s+/g, ' ').trim());
    return texts.get(el);
  };
};
const lettersTest = () => {
  const placed = placedTest();
  const text = drawnTextTest((el) => el.checkVisibility({ visibilityProperty: true }) && placed(el));
  return (el) => (text(el).match(/\p{L}/gu) ?? []).length;
};
"""

ROWS_JS = (
    page_reading.LABEL_JS
    + reveal.DRAWN_JS
    + reveal.UNREAD_OF_JS
    + RGBA_JS
    + FLOW_OF_JS
    + DRAWN_TEXT_JS
    + page_reading.LUM_JS
    + r"""
const keptOf = (els, { all, exposed }, drawn = drawnTest()) =>
  (all ? els : els.filter((el) => unreadOf(el) || ((!exposed || window[exposed].has(el)) && drawn(el))));
const overImages = new Map(), subjects = new Map();
const rowsOf = (els, kept, { all, reads, groups, parts, places, lineEm, lineShare }, pooled) => {
  const drawn = drawnTest();
  const uid = (el) => {
    if (!el) return null;
    if (!el.__vaultUid) el.__vaultUid = window.__vaultUids = (window.__vaultUids || 0) + 1;
    return el.__vaultUid;
  };
  const rootSize = parseFloat(getComputedStyle(document.documentElement).fontSize);
  let ruler = null;
  const fixed = (n) => Math.round(n * 10 ** places) / 10 ** places;
  const xheight = (cs) => {
    if (!ruler) {
      ruler = document.createElement('vault-ruler');
      ruler.style.cssText = 'position:absolute;visibility:hidden;height:0;padding:0;border:0;width:100ex;font-size:100px';
      document.body.append(ruler);
    }
    for (const p of ['font-family', 'font-weight', 'font-style', 'font-stretch', 'font-size-adjust', 'font-variation-settings', 'font-optical-sizing'])
      ruler.style.setProperty(p, cs.getPropertyValue(p));
    return Math.round(ruler.getBoundingClientRect().width) / 10000;
  };
  const over = (top, under) => {
    const a = top[3] / 255;
    return [0, 1, 2].map((i) => Math.round(top[i] * a + under[i] * (1 - a))).concat(255);
  };
  const layers = new Map();
  const layered = (el) => {
    if (!el) return { colour: [255, 255, 255, 255], set: false };
    if (!layers.has(el)) {
      const c = rgba(getComputedStyle(el).backgroundColor);
      const filled = c !== null && c[3] > 0;
      const under = filled && c[3] === 255 ? null : layered(el.parentElement);
      layers.set(el, under === null ? { colour: over(c, [255, 255, 255, 255]), set: true }
        : filled ? { colour: over(c, under.colour), set: true } : under);
    }
    return layers.get(el);
  };
  const ground = (el) => (el ? layered(el).colour : [255, 255, 255, 255]);
  const bare = (node) => node.textContent.replace(/\s+/g, '');
  const inPart = (el, part) => {
    if (!part) return false;
    if (el.closest(part)) return true;
    const held = [...el.querySelectorAll(part)].filter((p) => !p.parentElement.closest(part));
    return held.length > 0 && bare(el) === held.map(bare).join('');
  };
  const FOOTERS = 'footer:not(:is(article, aside, section, nav, blockquote, figure, li, dialog) footer), [role=contentinfo]';
  const opaque = (e) => rgba(getComputedStyle(e).backgroundColor)?.[3] === 255;
  const footerCovers = (footer, part) => {
    const area = (e) => { const r = e.getBoundingClientRect(); return r.width * r.height; };
    // guess, #1037
    return [...footer.querySelectorAll('*')].filter((e) => !(part && e.closest(part))
      && opaque(e) && area(e) > area(footer) / 2);
  };
  const footerGround = (el, part) => {
    const footers = [...document.querySelectorAll(FOOTERS)];
    const footer = footers.find((f) => f !== el && f.contains(el))
      ?? footers.filter((f) => f.compareDocumentPosition(el) & Node.DOCUMENT_POSITION_FOLLOWING).pop();
    return footer ? ground(footerCovers(footer, part).at(-1) ?? footer) : null;
  };
  const TEXT_TIE_LUMINANCE = 0.179;
  const dark = (colour) => lum(colour) < TEXT_TIE_LUMINANCE;
  const themeGround = (el) => {
    const page = ground(document.body);
    const footer = [...document.querySelectorAll(FOOTERS)]
      .filter((f) => !f.closest('main, [role=dialog]') && f.getClientRects().length).at(-1);
    if (dark(page) || !footer?.contains(el)) return page;
    const theme = ground(opaque(footer) ? footer : footerCovers(footer)[0] ?? footer);
    return dark(theme) ? theme : page;
  };
  const ROW = 'li, tr, dt, dd, [role=row], [role=listitem], [role=option], [role=treeitem], [role=menuitem]';
  const rectOf = (el) => el.getBoundingClientRect();
  const beside = (a, b) => rectOf(a).top < rectOf(b).bottom && rectOf(b).top < rectOf(a).bottom;
  const siblingsAlike = (el) => [el.previousElementSibling, el.nextElementSibling].filter((s) => s && s.localName === el.localName && s.classList[0] === el.classList[0]);
  const letters = (el) => el.textContent.replace(/\s+/g, '');
  const CONTROL = 'button, [role=button], a:not(:has(div, p, h1, h2, h3, h4, h5, h6, ul, img))';
  const PHRASE = 'span, b, strong, em, i, small, a, button';
  const ELSEWHERE = 'footer, nav, aside, [role=contentinfo], [role=navigation], [role=complementary]';
  const onlyControls = (el) => letters(el) === (el.matches(CONTROL) ? [el] : [...el.querySelectorAll(CONTROL)]).map(letters).join('');
  const isTextBlock = (el) => el.localName !== 'p' && letters(el) !== '' && !getComputedStyle(el).display.startsWith('inline');
  const isRow = (el) => {
    const inLine = siblingsAlike(el).some((s) => beside(el, s));
    if (inLine && onlyControls(el)) return false;
    return el.matches(ROW) || (siblingsAlike(el).length > 0 && isTextBlock(el) && !(inLine && el.matches(PHRASE)));
  };
  const headers = new Set(els);
  const holdsHeader = (el) => els.some((h) => el.contains(h));
  const following = function* (el, within) {
    for (let at = el; at && at !== within; at = at.parentElement)
      for (let next = at.nextElementSibling; next; next = next.nextElementSibling)
        for (const one of [next, ...next.querySelectorAll('*')])
          if (one.closest(ELSEWHERE)?.contains(el) ?? true) yield one;
  };
  const rowsUnder = (el) => {
    const middle = (rectOf(el).top + rectOf(el).bottom) / 2;
    const below = (one) => drawn(one) && rectOf(one).top >= middle;
    const firstOf = (all) => {
      const found = all.filter((one) => !holdsHeader(one) && !els.some((h) => h.contains(one)));
      return found.find((one) => below(one) && isRow(one)) ?? found.find((one) => below(one) && isTextBlock(one) && !onlyControls(one))
        ?? found.find((one) => one.matches(ROW)) ?? found.find((one) => below(one) && isTextBlock(one));
    };
    const group = [];
    for (const one of following(el, el.parentElement?.closest('section, article, details'))) {
      if (headers.has(one)) break;
      group.push(one);
    }
    const first = firstOf(group) ?? firstOf([...following(el)]);
    const rows = first ? [first] : [];
    for (let next = first?.nextElementSibling; next && !holdsHeader(next); next = next.nextElementSibling)
      if (next.localName === first.localName) rows.push(next);
    return rows;
  };
  const commonest = (all) => {
    const counts = new Map();
    for (const c of all) counts.set(String(c), (counts.get(String(c)) ?? 0) + 1);
    return all.find((c) => counts.get(String(c)) === Math.max(...counts.values()));
  };
  const surfaceOf = (el) => {
    const r = rectOf(el);
    if (!r.width && !r.height) return el;
    const covers = (kid) => {
      const k = rectOf(kid);
      return k.left <= r.left && k.top <= r.top && k.right >= r.right && k.bottom >= r.bottom;
    };
    const kid = el.matches('tr, [role=row]') ? el.querySelector(':scope > td, :scope > [role=cell], :scope > [role=gridcell]') ?? el.firstElementChild : [...el.children].find(covers);
    return kid ? surfaceOf(kid) : el;
  };
  const shown = (c) => `rgb(${c[0]}, ${c[1]}, ${c[2]})`;
  const IMAGE_TAGS = new Set(['IMG', 'PICTURE', 'VIDEO', 'CANVAS', 'svg']);
  const centreOf = (el) => {
    const r = el.getBoundingClientRect();
    return [r.left + r.width / 2, r.top + r.height / 2];
  };
  // elementsFromPoint finds nothing at a point off screen: https://drafts.csswg.org/cssom-view/#dom-document-elementsfrompoint
  const imageUnderCentre = (el) => {
    const stack = document.elementsFromPoint(...centreOf(el));
    const below = stack.slice(stack.indexOf(el) + 1).filter((u) => !u.contains(el) || u !== el);
    return below.some((u) => IMAGE_TAGS.has(u.tagName) || (!u.contains(el) && /url\(/.test(getComputedStyle(u).backgroundImage))
      || (u !== el && u.contains(el) && /url\(/.test(getComputedStyle(u).backgroundImage))) ? 1 : 0;
  };
  const listed = (value) => {
    const parts = [];
    let depth = 0, from = 0;
    for (let i = 0; i < value.length; i++) {
      if (value[i] === '(') depth++;
      else if (value[i] === ')') depth--;
      else if (value[i] === ',' && depth === 0) {
        parts.push(value.slice(from, i).trim());
        from = i + 1;
      }
    }
    return [...parts, value.slice(from).trim()];
  };
  const shadowsOf = (value) => (value === 'none' ? [] : listed(value).map((layer) => {
    const colour = layer.match(new RegExp(COLOUR))?.[0];
    return { inset: /\binset\b/.test(layer), colour, lengths: (layer.replace(colour ?? '', '').match(/-?[\d.e+-]+px/g) ?? []).map(parseFloat) };
  }));
  const gradientsOf = (layers) => layers.filter((layer) => /^[a-z-]*gradient\(/.test(layer)).map((layer) => stopsOf(layer).map(rgba).filter(Boolean));
  const blendsOf = (layer) => {
    const stops = listed(layer.slice(layer.indexOf('(') + 1, -1)).flatMap((part) => {
      const colour = part.match(new RegExp(COLOUR))?.[0];
      return colour ? [{ colour: rgba(colour), at: part.replace(colour, '').match(/-?[\d.]+(%|px|deg)?/g) ?? [] }] : [];
    });
    return stops.slice(1).flatMap((next, i) => {
      const from = stops[i].at.at(-1), to = next.at[0];
      const hard = from && to && (parseFloat(to) === 0 || (from.replace(/[-\d.]/g, '') === to.replace(/[-\d.]/g, '') && parseFloat(to) <= parseFloat(from)));
      return hard || !stops[i].colour || !next.colour ? [] : [[stops[i].colour, next.colour]];
    });
  };
  const paintsBox = (s, i) => {
    const at = (name) => { const all = listed(s[name]); return all[i % all.length]; };
    const size = at('backgroundSize');
    return at('backgroundClip') !== 'text' && (/^(auto|100%|cover|contain)( (auto|100%))?$/.test(size)
      || (at('backgroundRepeat') === 'repeat' && !/(^| )0(px|%)?( |$)/.test(size)));
  };
  const coatsOf = (u, image, pseudo = null) => {
    const s = getComputedStyle(u, pseudo), layers = listed(s.backgroundImage);
    const isImage = u === image && !pseudo;
    const fill = isImage || listed(s.backgroundClip).at(-1) === 'text' ? null : rgba(s.backgroundColor);
    const painted = layers.map((layer, i) => (paintsBox(s, i) ? layer : 'none'));
    const layersAbove = isImage ? painted.slice(0, Math.max(0, layers.findIndex((layer) => layer.startsWith('url(')))) : painted;
    let opacity = pseudo ? parseFloat(s.opacity) : 1;
    for (let at = u; at && !at.contains(image); at = at.parentElement) opacity *= parseFloat(getComputedStyle(at).opacity);
    return [...(fill && fill[3] > 0 ? [[fill]] : []), ...gradientsOf(layersAbove).reverse().filter((stops) => stops.length)]
      .map((coat) => coat.map(([r, g, b, a]) => [r, g, b, a * opacity]));
  };
  const pseudoOver = (u, pseudo, box) => {
    const s = getComputedStyle(u, pseudo);
    if (s.content === 'none' || s.display === 'none' || s.visibility === 'hidden' || !/^(absolute|fixed)$/.test(s.position)) return false;
    const holder = s.position === 'fixed' ? null : getComputedStyle(u).position === 'static' ? u.offsetParent : u;
    const from = holder?.getBoundingClientRect() ?? { left: 0, top: 0 };
    const extra = (a, b) => (s.boxSizing === 'content-box' ? parseFloat(s[`padding${a}`]) + parseFloat(s[`padding${b}`]) : 0);
    const left = from.left + (holder?.clientLeft ?? 0) + parseFloat(s.left) + parseFloat(s.marginLeft);
    const top = from.top + (holder?.clientTop ?? 0) + parseFloat(s.top) + parseFloat(s.marginTop);
    return left <= box.left + 1 && top <= box.top + 1 && left + parseFloat(s.width) + extra('Left', 'Right') >= box.right - 1
      && top + parseFloat(s.height) + extra('Top', 'Bottom') >= box.bottom - 1;
  };
  const stackAtCentre = (el) => {
    const hit = new CSSStyleSheet();
    hit.replaceSync('*, *::before, *::after { pointer-events: auto !important }');
    document.adoptedStyleSheets = [...document.adoptedStyleSheets, hit];
    const stack = document.elementsFromPoint(...centreOf(el));
    document.adoptedStyleSheets = document.adoptedStyleSheets.filter((sheet) => sheet !== hit);
    return stack;
  };
  const plateUnderCentre = (el) => {
    const stack = stackAtCentre(el), own = stack.indexOf(el);
    const at = stack.findIndex((u, n) => n > own && (IMAGE_TAGS.has(u.tagName) || /url\(/.test(getComputedStyle(u).backgroundImage)));
    const image = at < 0 ? null : stack[at];
    const between = own < 0 || !image ? [] : stack.slice(own, at).filter((u) => !u.contains(image) && u.checkVisibility({ opacityProperty: true }));
    for (let up = el; up && !up.contains(image); up = up.parentElement) if (!between.includes(up)) between.push(up);
    const box = el.getBoundingClientRect();
    const pseudos = (u, counts = () => true) => ['::before', '::after']
      .filter((pseudo) => pseudoOver(u, pseudo, box) && counts(pseudo, parseInt(getComputedStyle(u, pseudo).zIndex, 10) || 0))
      .map((pseudo) => coatsOf(u, image, pseudo));
    const paints = [...(image ? [image] : []), ...between.reverse()].flatMap((u) => [coatsOf(u, image), ...pseudos(u)]);
    for (let up = image?.parentElement; up && up !== document.body; up = up.parentElement)
      paints.push(...pseudos(up, (pseudo, z) => (pseudo === '::after' ? z >= 0 : z > 0)));
    return paints.filter((coats) => coats.length);
  };
  const overImage = (el, read = imageUnderCentre) => {
    const [x, y] = centreOf(el);
    if (x >= 0 && y >= 0 && x <= innerWidth && y <= innerHeight) return read(el);
    const were = [];
    for (let up = el; (up = up.assignedSlot ?? up.parentNode ?? up.host); ) if (up.scrollTo) were.push([up, up.scrollLeft, up.scrollTop]);
    el.scrollIntoView({ block: 'center', inline: 'center', behavior: 'instant' });
    try { return read(el); } finally {
      for (const [up, left, top] of were) up.scrollTo({ left, top, behavior: 'instant' });
    }
  };
  const ownText = (el) => !el.closest('svg') && [...el.childNodes].some((n) => n.nodeType === Node.TEXT_NODE && /\S/.test(n.data));
  const inkOn = (colour, under, faded = 1) => {
    const [r, g, b, a] = rgba(colour) ?? [0, 0, 0, 255];
    return over([r, g, b, a * faded], under);
  };
  const wordsAround = (el) => {
    const link = el.closest('a[href]');
    if (!link || !getComputedStyle(link).display.startsWith('inline')) return [];
    const found = [];
    for (let at = link; ; at = at.parentElement) {
      for (const way of ['previousSibling', 'nextSibling']) {
        for (let n = at[way]; n && (n.nodeType !== Node.ELEMENT_NODE || getComputedStyle(n).display === 'inline'); n = n[way]) {
          const words = document.createTreeWalker(n, NodeFilter.SHOW_TEXT);
          for (let t = n.nodeType === Node.TEXT_NODE ? n : words.nextNode(); t; t = words.nextNode()) if (/\p{L}/u.test(t.data) && !t.parentElement.closest('a[href]')) found.push(t);
        }
      }
      if (!at.parentElement || getComputedStyle(at.parentElement).display !== 'inline') return found;
    }
  };
  const linkInText = (el) => !el.closest('nav, [role=navigation]') && wordsAround(el).length > 0;
  const inkAround = (el) => {
    const near = wordsAround(el).map((t) => t.parentElement).find(drawn) ?? document.body;
    return inkOn(getComputedStyle(near).color, ground(near));
  };
  const LINE_SIDES = ['Top', 'Left', 'Right'];
  const drawsLine = (el, side) => {
    const cs = getComputedStyle(el, side), sized = (length) => parseFloat(length) > 0;
    if (side) {
      if (/^(none|normal)$/.test(cs.content) || cs.display === 'none' || cs.position !== 'absolute' || !sized(cs.width) || Number(cs.opacity) === 0) return false;
      const m = new DOMMatrix(cs.transform === 'none' ? '' : cs.transform);
      const tall = parseFloat(cs.height) + parseFloat(cs.borderBottomWidth);
      return tall > 0 && tall <= lineEm * parseFloat(cs.fontSize) && m.a * m.d !== 0 && !/^0(\D|$)/.test(cs.scale);
    }
    return (/gradient/.test(cs.backgroundImage) && !/^0(px|%)/.test(cs.backgroundSize)) || /\) 0px -?[1-9][\d.]*px 0px/.test(cs.boxShadow);
  };
  const lineUnder = (text, top) => {
    let within = true;
    for (let at = text.parentElement; ; at = at.parentElement) {
      const cs = getComputedStyle(at);
      if (within && /underline/.test(cs.textDecorationLine) && visible(rgba(cs.textDecorationColor))) return { at, text, by: 'decoration' };
      const alone = LINE_SIDES.every((side) => !(parseFloat(cs[`border${side}Width`]) > 0));
      if (alone && cs.display.startsWith('inline') && parseFloat(cs.borderBottomWidth) > 0 && visible(rgba(cs.borderBottomColor))) return { at, text, by: 'border' };
      if (at === top) return null;
      // An underline skips a floated, absolutely positioned or inline-block child: https://drafts.csswg.org/css-text-decor-4/#line-decoration
      if (flowOf(at, cs) === 'apart' || cs.display.startsWith('inline-')) within = false;
    }
  };
  const underlineOf = (el) => {
    const texts = [], walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    while (walk.nextNode()) if (/[\p{L}\p{N}]/u.test(walk.currentNode.data) && !walk.currentNode.parentElement.closest('svg') && drawn(walk.currentNode.parentElement)) texts.push(walk.currentNode);
    const count = (all) => all.reduce((n, t) => n + t.data.trim().length, 0);
    const lines = texts.map((t) => lineUnder(t, el)).filter(Boolean);
    if (texts.length && count(lines.map((l) => l.text)) >= lineShare * count(texts)) return lines.reduce((a, b) => (b.text.data.trim().length > a.text.data.trim().length ? b : a));
    const other = [el, ...el.querySelectorAll('*')].some((e) => [null, '::before', '::after'].some((side) => drawsLine(e, side)));
    return texts.length && other ? { why: 'a gradient, a shadow or a pseudo-element may draw its line' } : null;
  };
  const fadeOf = (from, to) => {
    let faded = 1;
    for (let at = from; ; at = at.parentElement) {
      faded *= parseFloat(getComputedStyle(at).opacity);
      if (at === to) return faded;
    }
  };
  const descentOf = (cs) => {
    const pen = document.createElement('canvas').getContext('2d');
    pen.font = `${cs.fontStyle} ${cs.fontWeight} ${cs.fontSize} ${cs.fontFamily}`;
    return pen.measureText('x').fontBoundingBoxDescent;
  };
  const underlineRead = (el, name) => {
    const line = underlineOf(el);
    if (line?.why) return { value: null, why: line.why };
    if (name === 'drawn') return { value: line ? 1 : 0 };
    if (!line) return { value: null, why: 'no line runs under it' };
    const cs = getComputedStyle(line.at), size = parseFloat(cs.fontSize), border = line.by === 'border';
    if (name === 'line') return { value: border ? cs.borderBottomStyle : cs.textDecorationStyle };
    if (name === 'contrast') {
      const under = ground(line.at);
      return { pair: [inkOn(border ? cs.borderBottomColor : cs.textDecorationColor, under, fadeOf(line.at, el)), under] };
    }
    const lengthOf = (value) => (value.endsWith('%') ? (parseFloat(value) / 100) * size : parseFloat(value));
    // Chromium's auto line is a tenth of the text's size, and clears the baseline by half its thickness: measured, #960
    const auto = Math.max(1, size / 10);
    const thick = cs.textDecorationThickness;
    if (name === 'weight') {
      if (border) return { value: cs.borderBottomWidth };
      if (thick === 'from-font') return { value: thick };
      return { value: `${fixed(thick === 'auto' ? auto : lengthOf(thick))}px` };
    }
    if (border) {
      const range = document.createRange();
      range.selectNodeContents(line.text);
      const last = (rects) => [...rects].at(-1).bottom;
      const gap = last(line.at.getClientRects()) - parseFloat(cs.borderBottomWidth) - last(range.getClientRects());
      return { value: `${fixed(gap + descentOf(getComputedStyle(line.text.parentElement)))}px` };
    }
    const given = cs.textUnderlineOffset === 'auto' ? null : lengthOf(cs.textUnderlineOffset);
    if (/from-font/.test(cs.textUnderlinePosition)) return given ? { value: null, why: "it adds an offset to the font's own, which no read gives" } : { value: 'from-font' };
    if (/under/.test(cs.textUnderlinePosition)) return { value: `${fixed(descentOf(cs) + (given ?? 0))}px` };
    return { value: `${fixed(given ?? Math.max(1, Math.ceil((/^[\d.]/.test(thick) ? lengthOf(thick) : auto) / 2)))}px` };
  };
  const withSheet = (css, draw) => {
    const sheet = new CSSStyleSheet();
    sheet.replaceSync(css);
    document.adoptedStyleSheets.push(sheet);
    try { return draw(); } finally { document.adoptedStyleSheets = document.adoptedStyleSheets.filter((s) => s !== sheet); }
  };
  const STILL = '*, ::before, ::after { transition: none !important; }';
  const MARKER = 'rgb(1, 2, 3)';
  let inked = null;
  const selectionInked = (el) => {
    inked ??= withSheet(`${STILL} * { color: ${MARKER} !important; } ::selection { text-shadow: none; }`, () => {
      const all = [...document.querySelectorAll('body, body *')];
      const unset = new Set(all.map((e) => getComputedStyle(e).color));
      return new Set(all.filter((e) => ownText(e) && !unset.has(getComputedStyle(e, '::selection').color)));
    });
    return inked.has(el);
  };
  const selectionOf = (el) => {
    if (!ownText(el)) return null;
    const s = getComputedStyle(el, '::selection'), fill = rgba(s.backgroundColor);
    return fill?.[3] ? { ink: rgba(s.color) ?? [0, 0, 0, 255], fill: over(fill, ground(el)) } : null;
  };
  const selectionSet = (el) => {
    const fill = selectionOf(el), ink = ownText(el) && selectionInked(el);
    return fill && ink ? 'both' : fill ? 'fill' : ink ? 'text' : 'none';
  };
  const BESIDE = ['::before', '::after'];
  const generated = (s) => !/^(none|normal)$/.test(s.content) && s.display !== 'none';
  const pseudosOf = (el) => BESIDE.map((p) => getComputedStyle(el, p)).filter(generated);
  const visible = (c) => c !== null && c[3] > 0;
  const faded = (c, opacity, below) => over([...c.slice(0, 3), c[3] * opacity], below);
  const SHAPES = 'path, circle, ellipse, rect, line, polyline, polygon, use, text';
  const ICON_FONT = /icon|symbol|awesome|glyph/i;
  const MARK = { width: 48, pale: 200, grey: 30 }; // guess, #948
  const COLOUR = String.raw`(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color)\([^()]*\)`;
  const RING = new RegExp(`(${COLOUR}) (-?[\\d.]+)px (-?[\\d.]+)px 0px (-?[\\d.]+)px`, 'g');
  const isGlyph = (text, s) => /\S/.test(text) && !text.includes('\uFE0F') && (ICON_FONT.test(s.fontFamily.split(',')[0]) || (/[\p{Co}\p{So}]/u.test(text) && !/[\p{L}\p{N}\p{Emoji_Presentation}]/u.test(text)));
  const inMark = (el) => [el, ...el.querySelectorAll('*')].filter((e) => {
    const control = e.closest('a, button, [role=button]');
    return (!control || control.contains(el)) && !e.closest('defs, clipPath, mask, symbol') && (e === el || drawn(e));
  });
  const imagesIn = (el) => inMark(el).some((e) => e.localName === 'img' || [getComputedStyle(e), ...pseudosOf(e)].some((s) => /url\(/.test(s.backgroundImage + s.content)));
  const imageMark = (el) => imagesIn(el) && paintsOf(el, 'strongest').map((c) => c.slice(0, 3))
    .every((c) => Math.min(...c) >= MARK.pale || Math.max(...c) - Math.min(...c) <= MARK.grey);
  const paintsOf = (el, name) => {
    const cs = getComputedStyle(el), masked = (s) => s.maskImage !== 'none';
    const fill = () => (masked(cs) || el.closest('svg') ? [] : [rgba(cs.backgroundColor)]).filter(visible).map((c) => over(c, ground(el.parentElement)));
    const line = (width, style) => parseFloat(width) > 0 && !/^(none|hidden)$/.test(style);
    const edge = () => [
      ...['Top', 'Right', 'Bottom', 'Left'].filter((side) => line(cs[`border${side}Width`], cs[`border${side}Style`])).map((side) => cs[`border${side}Color`]),
      ...(line(cs.outlineWidth, cs.outlineStyle) ? [cs.outlineColor] : []),
      ...[...cs.boxShadow.matchAll(RING)].filter(([, , x, y, spread]) => [x, y, spread].some(Number)).map(([, c]) => c),
    ].map(rgba).filter(visible).map((c) => over(c, ground(el.parentElement)));
    const icon = () => {
      const inside = inMark(el), html = inside.filter((e) => !e.closest('svg'));
      const shapes = inside.filter((e) => e.closest('svg') && e.matches(SHAPES)).flatMap((e) => { const s = getComputedStyle(e); return [s.fill, s.stroke]; });
      const masks = html.map((e) => getComputedStyle(e)).filter(masked).map((s) => s.backgroundColor);
      const dots = html.filter((e) => e !== el && !letters(e) && rectOf(e).width <= MARK.width).map((e) => getComputedStyle(e).backgroundColor);
      const glyphs = html.filter((e) => !e.children.length && isGlyph(e.textContent, getComputedStyle(e))).map((e) => getComputedStyle(e).color);
      const drawnBeside = html.flatMap(pseudosOf).flatMap((s) => [s.backgroundColor, ...(isGlyph(s.content.replace(/^"|"$/g, ''), s) ? [s.color] : [])]);
      return [...shapes, ...masks, ...dots, ...glyphs, ...drawnBeside].map(rgba).filter(visible).map((c) => over(c, ground(el)));
    };
    return { fill, edge, icon, strongest: () => [...fill(), ...edge(), ...icon()] }[name]();
  };
  // Computed colours serialise as functions, never as names: https://www.w3.org/TR/css-color-4/#serializing-color-values
  const stopsOf = (image) => (/gradient\(/.test(image) ? image.match(new RegExp(COLOUR, 'g')) ?? [] : []);
  const framesOf = (el, pseudo) => el.getAnimations({ subtree: true }).filter((a) => a.effect?.target === el && (a.effect.pseudoElement ?? null) === pseudo && a.effect.getTiming().iterations === Infinity)
    .flatMap((a) => a.effect.getKeyframes());
  const opacitiesOf = (el, pseudo = null) => {
    const moving = framesOf(el, pseudo).map((f) => parseFloat(f.opacity)).filter((o) => !Number.isNaN(o));
    return moving.length ? moving : [parseFloat(getComputedStyle(el, pseudo).opacity) || 1];
  };
  const holdsGround = (el) => visible(rgba(getComputedStyle(el).backgroundColor) ?? [0, 0, 0, 0]);
  const opacitiesOver = (el) => {
    let all = opacitiesOf(el);
    for (let up = el.parentElement; up && !holdsGround(up); up = up.parentElement) all = opacitiesOf(up).flatMap((o) => all.map((was) => was * o));
    return [...new Set(all)];
  };
  const layersOf = (el, pseudo, below) => {
    const s = getComputedStyle(el, pseudo);
    const layer = (colours, under) => colours.map(rgba).filter(visible).flatMap((c) => under.map((b) => over(c, b)));
    const fills = layer([s.backgroundColor, ...framesOf(el, pseudo).map((f) => f.backgroundColor)], below);
    const stops = stopsOf(s.backgroundImage), solid = stops.length > 0 && stops.every((c) => rgba(c)?.[3] === 255);
    return [...(solid ? [] : fills), ...layer(stops, fills.length ? fills : below)];
  };
  const shadesOf = (el) => {
    const under = ground(el.parentElement), own = layersOf(el, null, [under]), below = own.length ? own : [under];
    const above = BESIDE.filter((p) => generated(getComputedStyle(el, p)))
      .flatMap((p) => below.flatMap((b) => layersOf(el, p, [b]).flatMap((c) => opacitiesOf(el, p).map((o) => faded(c, o, b)))));
    return [...own, ...above].flatMap((c) => opacitiesOver(el).map((o) => faded(c, o, under)));
  };
  const SWITCHES = '[role=switch], input[type=checkbox]';
  const TRACK = { shape: [1.2, 3.5], named: [1.2, 6], tall: [8, 60], round: 0.4, climb: 3, letters: 3 }; // guess, #948
  const between = (n, [low, high]) => n >= low && n <= high;
  const switches = new Map();
  const isOn = (el) => (el.matches('input') ? el.checked : el.getAttribute('aria-checked') === 'true');
  const drawnInState = (el, on, draw) => {
    const undo = [];
    if (el.matches('input')) {
      const was = el.checked;
      el.checked = on;
      undo.push(() => { el.checked = was; });
    }
    const put = (e, name, value) => {
      const was = e.getAttribute(name);
      if (value === null) e.removeAttribute(name); else e.setAttribute(name, value);
      undo.push(() => { if (was === null) e.removeAttribute(name); else e.setAttribute(name, was); });
    };
    if (el.hasAttribute('aria-checked')) put(el, 'aria-checked', String(on));
    for (const e of [el, ...el.querySelectorAll('*')]) {
      if (/^(un)?checked$/.test(e.getAttribute('data-state') ?? '')) put(e, 'data-state', on ? 'checked' : 'unchecked');
      if (e.hasAttribute('data-checked') || e.hasAttribute('data-unchecked')) { put(e, 'data-checked', on ? '' : null); put(e, 'data-unchecked', on ? null : ''); }
    }
    try { return draw(); } finally {
      undo.reverse().forEach((back) => back());
      getComputedStyle(el).color;
    }
  };
  const rootOf = (el) => {
    let root = el;
    if (el.matches('input')) for (let n = 0; n < TRACK.climb && root.parentElement && root.parentElement !== document.body
      && root.parentElement.querySelectorAll('input, button, select, textarea, a, [role=switch]').length === 1; n++) root = root.parentElement;
    return root;
  };
  const isNamed = (el) => el.matches('[role=switch], [switch]');
  const byBrowser = (el) => el.matches('input') && drawn(el) && getComputedStyle(el).appearance !== 'none';
  const trackOf = (el) => {
    const root = rootOf(el), named = isNamed(el);
    const pills = [];
    for (const host of new Set([root, ...el.labels ?? []].flatMap((e) => [e, ...e.querySelectorAll('*')]))) {
      if (host.closest('svg') || !drawn(host)) continue;
      const box = host.getBoundingClientRect();
      for (const pseudo of [null, '::before', '::after']) {
        const s = getComputedStyle(host, pseudo);
        if (pseudo && !generated(s)) continue;
        const [w, h] = pseudo ? [parseFloat(s.width), parseFloat(s.height)] : [box.width, box.height];
        const radius = parseFloat(s.borderTopLeftRadius) * (s.borderTopLeftRadius.endsWith('%') ? h / 100 : 1);
        if (!visible(rgba(s.backgroundColor)) || !between(h, TRACK.tall) || !between(w / h, named ? TRACK.named : TRACK.shape)) continue;
        if ((!pseudo && letters(host).length > (named ? TRACK.letters : 0)) || (!named && !(radius >= TRACK.round * h))) continue;
        pills.push({ host, pseudo, area: w * h });
      }
    }
    return pills.sort((a, b) => b.area - a.area)[0] ?? null;
  };
  let tracks = null;
  const inTrack = (el) => {
    tracks ??= [...document.querySelectorAll(SWITCHES)].filter((s) => !byBrowser(s)).map(trackOf).filter((t) => t && !t.pseudo).map((t) => t.host);
    return tracks.some((t) => t.contains(el));
  };
  const switchOf = (el) => {
    if (!switches.has(el)) switches.set(el, readSwitch(el));
    return switches.get(el);
  };
  const readSwitch = (el) => {
    const none = { own: 0 };
    if (!el.matches(SWITCHES) || el.matches(':disabled') || el.closest('[aria-disabled=true]')) return none;
    if (byBrowser(el)) return none;
    return withSheet(STILL, () => {
      const track = drawnInState(el, true, () => trackOf(el)) ?? drawnInState(el, false, () => trackOf(el));
      if (!track) return { own: isNamed(el) && drawn(rootOf(el)) ? 1 : 0 };
      const { host, pseudo } = track, under = ground(pseudo ? host : host.parentElement);
      const fill = () => {
        const s = getComputedStyle(host, pseudo);
        return faded(rgba(s.backgroundColor) ?? [0, 0, 0, 0], opacitiesOver(host)[0] * (pseudo ? parseFloat(s.opacity) : 1), under);
      };
      const imaged = drawnInState(el, true, () => { const s = getComputedStyle(host, pseudo); return s.backgroundImage !== 'none' && !visible(rgba(s.backgroundColor) ?? [0, 0, 0, 0]); });
      if (imaged) return { own: 1, why: 'an image or a gradient fills its on track' };
      const on = drawnInState(el, true, fill), off = drawnInState(el, false, fill);
      return { own: 1, under, on, off, now: isOn(el), fixed: String(on) === String(off) };
    });
  };
  const switchShowing = (el, state) => {
    const s = switchOf(el);
    if (!s.on) return { why: s.why ?? 'no filled track was found' };
    const shows = (one) => one.on && (!one.fixed || one.now === (state === 'on'));
    const from = [el, ...document.querySelectorAll(SWITCHES)].map(switchOf).find(shows);
    return from ? { colour: from[state], under: s.under } : { why: `its ${state} look is set by a script, and no switch on the page shows it` };
  };
  const switchColour = (el, state) => {
    const { colour, why } = switchShowing(el, state);
    return why ? { value: null, why } : { value: shown(colour), rgba: colour };
  };
  const switchContrast = (el) => {
    const { colour, under, why } = switchShowing(el, 'on');
    return why ? { value: null, why } : { pair: [colour, under] };
  };
  const HOLDS_OWN_TEXT = 'p, li, dt, dd, blockquote, figcaption, caption, td, th, pre, h1, h2, h3, h4, h5, h6';
  const unreadAsOwn = (node, cs) => node.matches(HOLDS_OWN_TEXT) || clipRectGone(cs, node.getBoundingClientRect()) || insetGone(node, cs);
  const textRuns = (el, unreadIn) => {
    const runs = [];
    const open = () => runs[runs.push([]) - 1];
    const walk = (parent, into) => {
      let run = into;
      const shut = parent.localName === 'details' && !parent.open;
      for (const node of parent.childNodes) {
        if (shut && node.localName !== 'summary') continue;
        if (node.nodeType === Node.TEXT_NODE) run.push(node);
        if (node.nodeType !== Node.ELEMENT_NODE) continue;
        const cs = getComputedStyle(node);
        const flow = flowOf(node, cs);
        const end = unreadIn(node, cs) ? run : walk(node, flow === 'inline' ? run : open());
        if (flow === 'inline') run = end;
        if (flow === 'block') run = open();
      }
      return run;
    };
    walk(el, open());
    return runs;
  };
  const linesIn = (runs, half, joins = () => false) => {
    const lines = new Map();
    const boxAt = new Map();
    const breaks = new Set();
    const topsOf = runs.map(() => new Set());
    const range = document.createRange();
    for (const [n, nodes] of runs.entries()) for (const node of nodes) {
      const words = node.data.matchAll(/\S+\s*/g);
      for (const w of words) {
        range.setStart(node, w.index);
        range.setEnd(node, w.index + w[0].length);
        const boxes = [...range.getClientRects()].filter((b) => b.width > 0);
        if (!boxes.length) continue;
        const tops = [...new Set(boxes.map((b) => Math.round(b.top)))];
        for (const b of boxes) {
          const t = Math.round(b.top), at = boxAt.get(t) ?? { top: t, low: b.bottom, end: b.bottom };
          boxAt.set(t, { top: t, low: Math.min(at.low, b.bottom), end: Math.max(at.end, b.bottom) });
        }
        for (const t of tops) {
          topsOf[n].add(t);
          if (!lines.has(t)) lines.set(t, 0);
        }
        if (tops.length === 1) lines.set(tops[0], lines.get(tops[0]) + w[0].length);
        else for (let i = 0, t = tops[0]; i < w[0].length; i++) {
          range.setStart(node, w.index + i);
          range.setEnd(node, w.index + i + 1);
          const box = [...range.getClientRects()].find((b) => b.width > 0);
          if (box) t = Math.round(box.top);
          lines.set(t, (lines.get(t) ?? 0) + 1);
        }
        for (const t of tops.slice(0, -1)) breaks.add(t);
      }
    }
    const merged = [];
    const lineAt = new Map();
    for (const t of [...lines.keys()].sort((a, b) => a - b)) {
      const last = merged[merged.length - 1];
      const box = boxAt.get(t);
      if (last && (t - last.top < half || joins(box, last))) {
        last.chars += lines.get(t);
        last.broken ||= breaks.has(t);
        last.low = Math.min(last.low, box.low);
        last.end = Math.max(last.end, box.end);
      } else merged.push({ ...box, chars: lines.get(t), broken: breaks.has(t) });
      lineAt.set(t, merged.length - 1);
    }
    const full = new Set(topsOf.flatMap((tops) => {
      const at = [...tops].map((t) => lineAt.get(t));
      return at.filter((n) => n < Math.max(...at));
    }));
    const counts = [...full].map((n) => merged[n].chars).sort((a, b) => a - b);
    let run = 0, best = 0;
    for (const l of merged) { run = l.broken ? run + 1 : 0; best = Math.max(best, run); }
    return { lines: merged.length, measure: counts.length ? counts[Math.floor(counts.length / 2)] : null, run: best };
  };
  const halfEm = (el) => parseFloat(getComputedStyle(el).fontSize) / 2;
  const lineInfo = (el, own) => linesIn(textRuns(el, own ? unreadAsOwn : () => false), halfEm(el));
  const INLINE = /^(inline|ruby|ruby-base|contents|none)$/;
  const besideLarger = (box, line) => (box.top + box.low) / 2 < line.low && box.end <= line.end;
  const turns = new Map();
  const turned = (el) => {
    if (!el) return false;
    if (!turns.has(el)) {
      const { transform, rotate } = getComputedStyle(el);
      const { b, c } = new DOMMatrixReadOnly(transform === 'none' ? '' : transform);
      turns.set(el, Math.abs(b) > 0.001 || Math.abs(c) > 0.001 || !/^(none|0deg)$/.test(rotate) || turned(el.parentElement));
    }
    return turns.get(el);
  };
  const passageOf = (el) => {
    const { display, writingMode } = getComputedStyle(el);
    if (INLINE.test(display) || writingMode !== 'horizontal-tb' || turned(el)) return null;
    const setElsewhere = (node, cs) => !INLINE.test(cs.display) || unreadAsOwn(node, cs);
    let longest = null;
    for (const run of textRuns(el, setElsewhere)) {
      const { lines, measure } = linesIn([run], halfEm(el), besideLarger);
      if (lines > (longest?.lines ?? 0)) longest = { lines, measure, text: run.map((node) => (node.parentElement.closest('code, kbd, samp') ? '\ufffc' : node.data)).join('').replace(/\s+/g, ' ').trim() };
    }
    return longest;
  };
  const loadedFaces = () => [...document.fonts].filter((f) => f.status === 'loaded');
  const unquoted = (name) => name.trim().replace(/^["']|["']$/g, '');
  const family = (cs) => unquoted(cs.fontFamily.split(',')[0]);
  const covers = (range, want) => {
    const [lo, hi = lo] = String(range).replace(/\bnormal\b/g, '400').replace(/\bbold\b/g, '700').split(/\s+/).map(parseFloat);
    return want >= lo && want <= hi;
  };
  let adjusted = null;
  const adjustedFaces = () => {
    if (adjusted) return adjusted;
    adjusted = { names: new Set(), unread: false };
    const walk = (rules) => {
      for (const rule of rules) {
        if (rule instanceof CSSFontFaceRule && /local\(/i.test(rule.style.getPropertyValue('src')) && rule.style.getPropertyValue('size-adjust')) adjusted.names.add(unquoted(rule.style.getPropertyValue('font-family')));
        if (rule.styleSheet) read(rule.styleSheet);
        else if (rule.cssRules) walk(rule.cssRules);
      }
    };
    const read = (sheet) => { try { walk(sheet.cssRules); } catch { adjusted.unread = true; } };
    for (const sheet of document.styleSheets) read(sheet);
    return adjusted;
  };
  const fallbackMatched = (cs) => {
    if (cs.fontSizeAdjust !== 'none') return { value: 1 };
    const { names, unread } = adjustedFaces();
    if (cs.fontFamily.split(',').slice(1).some((name) => names.has(unquoted(name)))) return { value: 1 };
    return unread ? { value: null, why: 'a style sheet that may declare the fallback face cannot be read' } : { value: 0 };
  };
  const SELECTED = '[aria-selected=true], [aria-current]:not([aria-current=false]), [aria-pressed=true]';
  const stateStep = (el, cs) => {
    const role = el.getAttribute('role');
    const kind = role ? `[role="${CSS.escape(role)}"]` : CSS.escape(el.localName);
    // guess, #1037
    for (let at = el.parentElement, up = 0; at && up < 3; at = at.parentElement, up++) {
      const tally = new Map();
      for (const peer of at.querySelectorAll(kind)) {
        if (peer.matches(SELECTED) || peer.contains(el) || el.contains(peer)) continue;
        const weight = parseFloat(getComputedStyle(peer).fontWeight);
        tally.set(weight, (tally.get(weight) ?? 0) + 1);
      }
      if (tally.size) return { value: parseFloat(cs.fontWeight) - [...tally].sort((a, b) => b[1] - a[1])[0][0] };
    }
    return { value: null };
  };
  const boxBeside = (el, way) => {
    for (let node = el[way]; node; node = node[way]) {
      if (node.nodeType === Node.ELEMENT_NODE) {
        const cs = getComputedStyle(node);
        if (cs.position === 'absolute' || cs.position === 'fixed' || cs.float !== 'none' || cs.visibility === 'hidden') continue;
      } else if (node.nodeType !== Node.TEXT_NODE || !/\S/.test(node.data)) continue;
      const range = document.createRange();
      range.selectNode(node);
      const box = range.getBoundingClientRect();
      if (box.width > 0 && box.height > 0) return box;
    }
    return null;
  };
  const spaceRatio = (el, cs) => {
    const own = el.getBoundingClientRect();
    const before = boxBeside(el, 'previousSibling'), after = boxBeside(el, 'nextSibling');
    const top = own.top + parseFloat(cs.paddingTop), bottom = own.bottom - parseFloat(cs.paddingBottom);
    if (!before || !after || before.bottom > own.top + 1 || after.top < own.bottom - 1) return { value: null };
    const above = top - before.bottom, below = after.top - bottom;
    // guess, #1037
    if (below < 0.5) return { value: above < 0.5 ? 0 : 100 };
    return { value: Math.round((above / below) * 1000) / 1000 };
  };
  const tallies = new Map();
  const drawnText = drawnTextTest(drawn), countLetters = lettersTest();
  const plainAlign = (value) => value.replace(/^-webkit-(?=(left|right|center)$)/, '');
  const sidesOf = (direction) => (direction === 'rtl' ? ['right', 'left'] : ['left', 'right']);
  const tableSides = (el, cs) => {
    const table = el.closest('table');
    return sidesOf((table ? getComputedStyle(table) : cs).direction);
  };
  const textEdge = (el, cs) => {
    const value = plainAlign(cs.textAlign);
    const [start, end] = /\p{L}/u.test(drawnText(el)) ? tableSides(el, cs) : sidesOf(cs.direction);
    return { start, end }[value] ?? value;
  };
  const textSide = (el, cs) => {
    const edge = textEdge(el, cs);
    const [start, end] = tableSides(el, cs);
    return { [start]: 'start', [end]: 'end' }[edge] ?? edge;
  };
  const tallyOf = (table, pattern) => {
    const kept = tallies.get(table) ?? tallies.set(table, new Map()).get(table);
    if (kept.has(pattern)) return kept.get(pattern);
    const matches = new RegExp(pattern, 'u');
    const columns = new Map(), cells = new Map();
    for (const cell of [...table.rows].flatMap((row) => [...row.cells])) {
      if (cell.localName !== 'td' || cell.colSpan !== 1 || !/[\p{L}\p{N}]/u.test(drawnText(cell))) continue;
      const matched = matches.test(drawnText(cell)) ? 1 : 0;
      cells.set(cell, matched);
      for (const [id] of columnsOf(cell)) {
        const [m, n] = columns.get(id) ?? [0, 0];
        columns.set(id, [m + matched, n + 1]);
      }
    }
    kept.set(pattern, { columns, cells });
    return kept.get(pattern);
  };
  const columnShare = (el, pattern) => {
    const cell = el.closest('td, th');
    if (!cell) return 0;
    const { columns, cells } = tallyOf(cell.closest('table'), pattern);
    const own = cells.get(cell);
    const shares = columnsOf(cell).map(([id]) => {
      const [matched, count] = columns.get(id) ?? [0, 0];
      const others = count - (own === undefined ? 0 : 1);
      return others ? (matched - (own ?? 0)) / others : 0;
    });
    return shares.length ? fixed(Math.min(...shares)) : 0;
  };
  const one = (el, read, cs, info) => {
    const target = { parent: el.parentElement, prev: el.previousElementSibling, next: el.nextElementSibling, body: document.body, root: document.documentElement }[read.scope] ?? (read.scope === 'self' ? el : null);
    if (!target) return { value: null };
    const tcs = target === el ? cs : getComputedStyle(target);
    const lines = () => (info[`${read.scope} lines`] ??= lineInfo(target, false));
    const passage = () => {
      const key = `${read.scope} passage`;
      if (!(key in info)) info[key] = passageOf(target);
      return info[key];
    };
    const ownLines = () => (info[`${read.scope} own-lines`] ??= lineInfo(target, true));
    switch (read.kind) {
      case 'style': {
        const s = read.pseudo ? getComputedStyle(target, read.pseudo) : tcs;
        const value = read.name.split('+').map((p) => {
          const v = s.getPropertyValue(p).trim();
          return p === 'text-align' ? plainAlign(v) : v;
        }).join(' / ');
        return { value, rgba: read.lens ? rgba(value) : null };
      }
      case 'written': return {
        value: tcs.getPropertyValue(read.name),
        across: tcs.writingMode === 'horizontal-tb', ltr: tcs.direction === 'ltr',
      };
      case 'attr': return { value: target.getAttribute(read.name) };
      case 'xheight': return { value: xheight(tcs) };
      case 'text': return { value: (target.innerText ?? target.textContent ?? '').replace(/\s+/g, ' ').trim() };
      case 'drawn-text': return { value: drawnText(target) };
      case 'text-edge': return { value: textEdge(target, tcs) };
      case 'text-side': return { value: textSide(target, tcs) };
      case 'column-share': return { value: columnShare(target, read.name) };
      case 'letters': return { value: countLetters(target) };
      case 'tag': return { value: target.tagName.toLowerCase() };
      case 'lang': return { value: target.closest('[lang]')?.getAttribute('lang') ?? null };
      case 'lines': return { value: lines().lines };
      case 'own-lines': return { value: ownLines().lines };
      case 'measure': return { value: ownLines().measure };
      case 'passage-lines': return { value: passage()?.lines ?? null };
      case 'passage-measure': return { value: passage()?.measure ?? null };
      case 'passage-text': return { value: passage()?.text ?? null };
      case 'hyphen-run': return { value: lines().run };
      case 'screens': return { value: fixed(target.getBoundingClientRect().height / innerHeight) };
      case 'height': return { value: `${fixed(target.getBoundingClientRect().height)}px` };
      case 'over-image':
        if (!overImages.has(target)) overImages.set(target, overImage(target));
        return { value: overImages.get(target) };
      case 'image-plate': {
        const alphaOf = (coats) => 1 - coats.reduce((through, coat) => through * (1 - Math.min(...coat.map((c) => c[3])) / 255), 1);
        return { value: fixed(Math.max(0, ...overImage(target, plateUnderCentre).map(alphaOf))) };
      }
      case 'plate-contrast': {
        const coats = overImage(target, plateUnderCentre).flat();
        const plates = [[0, 0, 0, 255], [255, 255, 255, 255]].flatMap((under) => coats.reduce(
          (shown, coat) => [...new Map(shown.flatMap((back) => coat.map((c) => over(c, back))).map((c) => [String(c), c])).values()], [under]));
        return { pairs: plates.map((plate) => [inkOn(tcs.color, plate), plate]) };
      }
      case 'place': return { value: 0 };
      case 'colour-set': {
        const sets = (style) => !['', 'inherit', 'unset', 'currentcolor'].includes(style.color.toLowerCase());
        const ruled = (node, rules) => [...rules].some((r) => {
          if (r.media && !matchMedia(r.media.mediaText).matches) return false;
          if (r.selectorText && sets(r.style) && node.matches(r.selectorText)) return true;
          return ruled(node, r.styleSheet?.cssRules ?? r.cssRules ?? []);
        });
        let unread = false;
        const readable = (sheet) => { try { return sheet.cssRules; } catch { unread = true; return []; } };
        for (let node = target; node; node = node.parentElement) {
          const root = node.getRootNode();
          const sheets_ = [...(root.styleSheets ?? []), ...(root.adoptedStyleSheets ?? [])];
          if (sets(node.style) || sheets_.some((s) => !s.disabled && ruled(node, readable(s)))) return { value: 1 };
        }
        return unread ? { value: null, why: 'a style sheet cannot be read' } : { value: 0 };
      }
      case 'on-background-image': {
        for (let at = target; at; at = at.parentElement) {
          const fill = getComputedStyle(at);
          if (/url\(/.test(fill.backgroundImage)) return { value: 1 };
          if (rgba(fill.backgroundColor)?.[3] === 255) break;
        }
        return { value: 0 };
      }
      case 'midpoint-gap': return { blends: listed(tcs.backgroundImage).filter((layer) => /^[a-z-]*gradient\(/.test(layer)).flatMap(blendsOf) };
      case 'ground': { const c = ground(target); return { value: shown(c), rgba: c }; }
      case 'backdrop': { const c = ground(target.parentElement); return { value: shown(c), rgba: c }; }
      case 'ground-set': return { value: layered(target).set ? 1 : 0 };
      case 'contrast': { const g = ground(target); return { pair: [inkOn(tcs.color, g), g] }; }
      case 'fill-contrast':
      case 'fill-distance': return { pair: [ground(target), ground(target.parentElement)] };
      case 'row-distance': {
        const rows = rowsUnder(target).map((row) => ground(surfaceOf(row)));
        return rows.length ? { pair: [ground(surfaceOf(target)), commonest(rows)] } : { value: null, why: 'no row follows it' };
      }
      case 'page-contrast':
      case 'page-tint': return { pair: [ground(target), themeGround(target)] };
      case 'theme-dark': return { value: dark(themeGround(target)) ? 1 : 0 };
      case 'edge-contrast': {
        const back = ground(target.parentElement);
        const pairs = [[ground(target), back]];
        const edge = rgba(tcs.borderTopColor);
        if (edge && parseFloat(tcs.borderTopWidth) > 0 && tcs.borderTopStyle !== 'none') pairs.push([over(edge, back), back]);
        return { pairs };
      }
      case 'accent-contrast': {
        const accent = rgba(tcs.accentColor), back = ground(target.parentElement);
        return accent ? { pair: [over(accent, back), back] } : { value: null, why: `not a colour: '${tcs.accentColor}'` };
      }
      case 'own-text': return { value: ownText(target) ? 1 : 0 };
      case 'bare-div': return { value: target.localName === 'div' && !ownText(target) ? 1 : 0 };
      case 'centred-lines': return { value: /center$/.test(tcs.textAlign) ? ownLines().lines : 0 };
      case 'wrap-set': {
        let at = target;
        while (at && !/^(pretty|balance)$/.test(getComputedStyle(at).textWrapStyle)) at = at.parentElement;
        return { value: at ? 1 : 0 };
      }
      case 'wide-shadow': {
        const wide = shadowsOf(tcs.boxShadow).some(({ inset, colour, lengths: [, , blur = 0, spread = 0] }) =>
          !inset && colour && blur + Math.min(spread, 0) >= 32 && (rgba(colour)?.[3] ?? 0) / 255 >= 0.12); // ruling:R1059-1
        return { value: wide ? 1 : 0 };
      }
      case 'shadow-stray': {
        const stray = shadowsOf(tcs.boxShadow).some(({ inset, lengths: [x = 0, y = 0, blur = 0] }) => !inset && (x || y || blur) && y <= Math.abs(x));
        return { value: stray ? 1 : 0 };
      }
      case 'link-in-text': return { value: linkInText(target) ? 1 : 0 };
      case 'underline': return underlineRead(target, read.name);
      case 'around-contrast': return { pair: [inkOn(tcs.color, ground(target)), inkAround(target)] };
      case 'selection-set': return { value: selectionSet(target) };
      case 'selection-contrast': {
        const s = selectionOf(target);
        return s ? { pair: [over(s.ink, s.fill), s.fill] } : { value: null, why: 'no ::selection rule fills it' };
      }
      case 'selection-distance': {
        const s = selectionOf(target);
        return s ? { pair: [s.fill, ground(target)] } : { value: null, why: 'no ::selection rule fills it' };
      }
      case 'image-mark': return { value: imageMark(target) ? 1 : 0 };
      case 'paint': {
        const paints = paintsOf(target, read.name);
        return read.name === 'icon' && !paints.length && imagesIn(target) ? { value: null, why: 'an image draws its icon' } : { paints };
      }
      case 'shade': return { shades: shadesOf(target), under: ground(target.parentElement) };
      case 'switch': return switchColour(target, read.name);
      case 'switch-contrast': return switchContrast(target);
      case 'switch-own': return { value: switchOf(target).own };
      case 'switch-track': return { value: inTrack(target) ? 1 : 0 };
      case 'in-part': return { value: inPart(target, parts[read.name]) ? 1 : 0 };
      case 'footer-ground': {
        const c = footerGround(target, parts[read.name]);
        return c ? { value: shown(c), rgba: c } : { value: null, why: 'no footer holds or comes before it' };
      }
      case 'webfont': return { value: loadedFaces().some((f) => unquoted(f.family) === family(tcs)) ? 1 : 0 };
      case 'family': return { value: family(tcs).toLowerCase() };
      case 'swap-face': return { value: [...document.fonts].some((f) => unquoted(f.family) === family(tcs) && /^(swap|fallback)$/.test(f.display)) ? 1 : 0 };
      case 'fallback-matched': return fallbackMatched(tcs);
      case 'state-step': return stateStep(target, tcs);
      case 'space-ratio': return spaceRatio(target, tcs);
      case 'synthesised': {
        if (tcs.fontSynthesisWeight === 'none' && tcs.fontSynthesisStyle === 'none') return { value: 0 };
        const faces = loadedFaces().filter((f) => unquoted(f.family) === family(tcs));
        if (!faces.length) return { value: 0 };
        const italic = tcs.fontStyle !== 'normal';
        const met = faces.some((f) => covers(f.weight, parseFloat(tcs.fontWeight)) && (f.style !== 'normal') === italic);
        return { value: met ? 0 : 1 };
      }
      case 'pixels': {
        const r = target.getBoundingClientRect();
        return { rect: [r.left + scrollX, r.top + scrollY, r.width, r.height] };
      }
    }
    return { value: null };
  };
  const grids = new Map();
  // The HTML table model forms slots so:
  // https://html.spec.whatwg.org/multipage/tables.html#forming-a-table
  const gridOf = (table) => {
    const laidOut = (part) => getComputedStyle(part).display !== 'none';
    const columns = new Map();
    let section = null, rowsLeft = [];
    for (const row of [...table.rows].filter(laidOut)) {
      if (row.parentElement !== section) { section = row.parentElement; rowsLeft = []; }
      let at = 0;
      for (const cell of [...row.cells].filter(laidOut)) {
        while (rowsLeft[at] > 0) at++;
        const first = at;
        for (; at < first + cell.colSpan; at++) rowsLeft[at] = Math.max(rowsLeft[at] ?? 0, cell.rowSpan || Infinity);
        columns.set(cell, [first, at]);
      }
      rowsLeft = rowsLeft.map((n) => n - 1);
    }
    return columns;
  };
  const columnsOf = (cell) => {
    const table = cell?.closest('table');
    if (!table) return [];
    if (!grids.has(table)) grids.set(table, gridOf(table));
    const [first, end] = grids.get(table).get(cell) ?? [0, 0];
    return Array.from({ length: end - first }, (_, n) => [`${uid(table)}:${first + n}`, `${label(table)} column ${first + n + 1}`]);
  };
  const groupsOf = (el, within) => {
    if (within !== 'column') return [groupOf(el, within)];
    const columns = columnsOf(el.closest('td, th'));
    return columns.length ? columns : [[null, '(none)']];
  };
  const groupOf = (el, within) => {
    if (within === 'parent') return el.parentElement ? [uid(el.parentElement), label(el.parentElement)] : [null, '(none)'];
    if (within === 'ground') { const c = ground(el); return [shown(c), `ground ${shown(c)}`]; }
    const at = el.closest(within.slice(4));
    return at ? [uid(at), label(at)] : [null, '(none)'];
  };
  const got = {
    rows: kept.map((el) => {
      if (!subjects.has(el)) subjects.set(el, pooled({ subject: label(el), uid: uid(el), fontSize: parseFloat(getComputedStyle(el).fontSize), rootSize }));
      return [subjects.get(el), all ? null : unreadOf(el) ?? null, ...groups.map((g) => pooled(groupsOf(el, g)))];
    }),
    values: kept.map((el) => {
      const cs = getComputedStyle(el), info = {};
      return reads.map((read) => pooled(one(el, read, cs, info)));
    }),
  };
  ruler?.remove();
  return got;
};
const pool = () => {
  const at = new Map();
  return { cells: at, pooled: (cell) => {
    const text = JSON.stringify(cell);
    if (!at.has(text)) at.set(text, at.size);
    return at.get(text);
  } };
};
const answered = (cells, rest) => `{"cells":[${[...cells.keys()].join(',')}],${JSON.stringify(rest).slice(1)}`;
"""
)

SELECTIONS_JS = (
    ROWS_JS
    + r"""
(wants) => {
  if ([...document.querySelectorAll('*')].some((el) => el.shadowRoot)) return null;
  const found = wants.map((want) => [...document.querySelectorAll(want.selector)]);
  const drawn = drawnTest();
  const kept = wants.map((want, n) => keptOf(found[n], want, drawn));
  const { cells, pooled } = pool();
  return answered(cells, { got: wants.map((want, n) => rowsOf(found[n], kept[n], want, pooled)) });
}
"""
)

FONTS_JS = r"""
(names) => JSON.stringify([...document.fonts].map((f) => ({
  subject: [f.family, f.weight, f.style].join(' '), uid: null, groups: [],
  values: names.map((name) => ({ value: f[name.replace(/-(.)/g, (_, c) => c.toUpperCase())] ?? null })),
  fontSize: 0, rootSize: 0,
})))
"""

SHEET_RULES_JS = r"""
  const wanted = [];
  const rulesOf = (sheet) => {
    let rules;
    try { rules = sheet.cssRules; } catch { rules = null; }
    if (rules) return { rules, base: null };
    if (!sheet.href?.startsWith('file:')) return null;
    const text = texts[sheet.href];
    if (text === undefined) wanted.push(sheet.href);
    if (typeof text !== 'string') return null;
    const doctype = document.compatMode === 'BackCompat' ? '' : '<!doctype html>';
    try {
      const doc = new DOMParser().parseFromString(`${doctype}<style></style>`, 'text/html');
      const style = doc.querySelector('style');
      style.textContent = text;
      if (style.sheet) return { rules: style.sheet.cssRules, base: sheet.href };
      // #939
      const made = new CSSStyleSheet();
      made.replaceSync(text);
      return { rules: made.cssRules, base: sheet.href, importsDropped: /@import/i.test(text) };
    } catch { return null; }
  };
  const entered = new Set();
  const walkSheet = (sheet, under, take) => {
    if (sheet.href && entered.has(sheet.href)) return;
    const got = rulesOf(sheet);
    const inside = take.sheet(sheet, got, under);
    if (inside === null) return;
    const walk = (rules, around) => {
      for (const rule of rules) {
        const here = take.rule(rule, around);
        if (rule instanceof CSSImportRule) {
          const imported = got.base
            ? { href: URL.parse(rule.href, got.base)?.href ?? rule.href, media: rule.media, disabled: false }
            : rule.styleSheet;
          if (imported) walkSheet(imported, here, take);
        } else if (rule.cssRules) walk(rule.cssRules, here);
      }
    };
    entered.add(sheet.href);
    walk(got.rules, inside);
    entered.delete(sheet.href);
  };
"""

SHEET_JS = (
    RGBA_JS
    + r"""
({ reads, texts }) => {
"""
    + SHEET_RULES_JS
    + r"""
  const out = [];
  const unread = [];
  const imageOnly = (selector) => {
    let found;
    try { found = [...document.querySelectorAll(selector)]; } catch { return 0; }
    const IMAGE = 'img, picture, video, canvas, svg';
    return found.length && found.every((el) => (el.matches(IMAGE) || el.querySelector(IMAGE)) && !/\p{L}/u.test(el.textContent)) ? 1 : 0;
  };
  const take = {
    sheet: (sheet, got, under) => {
      if (!got) { unread.push(sheet.href); return null; }
      if (got.importsDropped) unread.push(`an @import of ${sheet.href}`);
      return sheet.media.mediaText ? [...under, sheet.media.mediaText] : under;
    },
    rule: (rule, conditions) => {
      const here = rule.conditionText ? [...conditions, rule.conditionText] : conditions;
      if (rule.style && (rule.selectorText || rule.constructor.name === 'CSSFontFaceRule')) {
        const subject = rule.selectorText ?? `@font-face ${rule.style.getPropertyValue('font-family')}`;
        out.push({
          subject: here.length ? `${subject} @ ${here.join(' and ')}` : subject, uid: null, groups: [],
          values: reads.map((r) => {
            if (r.kind === 'media') return { value: here.join(' and ') || null };
            if (r.kind === 'selector') return { value: rule.selectorText ?? null };
            if (r.kind === 'image-only') return { value: rule.selectorText ? imageOnly(rule.selectorText) : 0 };
            const value = rule.style.getPropertyValue(r.name).trim() || null;
            return { value, rgba: rgba(value) };
          }),
          fontSize: 0, rootSize: 0,
        });
      }
      return here;
    },
  };
  for (const sheet of document.styleSheets) walkSheet(sheet, [], take);
  if (wanted.length) return { wanted };
  return { rows: JSON.stringify(out), unread };
}
"""
)

SELECTOR_ERROR_JS = r"""
(s) => {
  try { document.querySelector(s); } catch (e) { return e.message; }
  try { document.querySelector(`:not(${s})`); return null; } catch (e) {
    return 'it names a pseudo-element, which a style: read takes as `of ::before`';
  }
}
"""


CASCADE_JS = (
    r"""
({ stash, names, texts }) => {
"""
    + SHEET_RULES_JS
    + r"""
  let at = 0;
  const order = new Map();
  const text = [];
  let unsure = false;
  const visit = (root) => {
    for (const el of root.querySelectorAll('*')) {
      order.set(el, at++);
      if (el.shadowRoot) { unsure = true; text.push(el.shadowRoot.innerHTML); visit(el.shadowRoot); }
    }
  };
  visit(document);
  const named = new Set(['class', 'id', 'style', 'lang', 'xml:lang', 'dir', 'type', 'part', 'slot', 'contenteditable']);
  const FORM = new Set(['INPUT', 'SELECT', 'TEXTAREA', 'OPTION', 'BUTTON', 'FIELDSET', 'FORM', 'OUTPUT']);
  const STATES = /(?<!:):(checked|indeterminate|placeholder-shown|valid|invalid|user-valid|user-invalid|in-range|out-of-range|required|optional|default|disabled|enabled|read-only|read-write|autofill|focus|focus-within|focus-visible|target|target-within|hover|active|visited|link|any-link|popover-open|open|closed|modal|fullscreen|picture-in-picture|playing|paused|seeking|buffering|stalled|muted|volume-locked|defined|blank)(?![-\w])/g;
  const states = new Set();
  const media = new Set();
  const selectors = new Set();
  const declaring = [];
  let keyless = false;
  let coarse = false;
  const queries = new Map();
  const trial = document.createElement('p').style;
  for (const n of names) trial.setProperty(n, 'inherit');
  const longhands = new Set([...names, ...trial]);
  const setsAny = (style) => [...style].some((n) => longhands.has(n));
  const take = {
    rule: (rule, under) => {
      if (rule.constructor.name === 'CSSScopeRule' || rule.constructor.name === 'CSSNestedDeclarations') unsure = true;
      if (rule instanceof CSSStyleRule) {
        if (rule.cssRules?.length) unsure = true;
        for (const m of rule.selectorText.matchAll(STATES)) states.add(m[1]);
        if (rule.selectorText.includes(":state(")) unsure = true;
        if (setsAny(rule.style)) {
          selectors.add(rule.selectorText);
          if (/:host|:part|:slotted/.test(rule.selectorText)) coarse = true;
          declaring.push({ rule: declaring.length, selector: rule.selectorText, under });
        }
      }
      const query = rule instanceof CSSContainerRule ? rule.conditionText : null;
      if (query !== null && !queries.has(query)) queries.set(query, `--vault-query-${queries.size}`);
      const within = rule.media?.mediaText ? [...under, { media: rule.media.mediaText }]
        : query !== null ? [...under, { query }] : under;
      if (rule.media?.mediaText) media.add(rule.media.mediaText);
      return within;
    },
    sheet: (s, got, under) => {
      if (!got || got.importsDropped) { keyless = unsure = true; return null; }
      const css = [...got.rules].map((r) => r.cssText);
      for (const t of css) for (const m of t.matchAll(/\[\s*(?:[-\w*]*\|)?([^\s~|^$*=\]]+)/g)) named.add(m[1].replaceAll('\\', '').toLowerCase());
      text.push(String(s.disabled), s.media.mediaText, ...css);
      if (!s.media.mediaText) return under;
      media.add(s.media.mediaText);
      return [...under, { media: s.media.mediaText }];
    },
  };
  const roots = [document, ...[...order.keys()].filter((el) => el.shadowRoot).map((el) => el.shadowRoot)];
  for (const root of roots) for (const s of [...root.styleSheets, ...(root.adoptedStyleSheets ?? [])]) walkSheet(s, [], take);
  if (wanted.length) return { wanted };
  const selected = new Set();
  for (const selector of selectors) {
    try { for (const el of document.querySelectorAll(selector)) selected.add(el); } catch { unsure = true; }
  }
  const kept = window[stash];
  const asks = kept.map((el) => unsure || selected.has(el) || setsAny(el.style ?? []));
  const matches = new Map();
  const holds = (m) => { if (!matches.has(m)) matches.set(m, matchMedia(m).matches); return matches.get(m); };
  const live = declaring.filter((d) => d.under.every((u) => !u.media || holds(u.media)))
    .map((d) => ({ ...d, queries: d.under.filter((u) => u.query !== undefined).map((u) => queries.get(u.query)) }));
  // #924
  const marks = new CSSStyleSheet();
  const marked = [...queries].map(([query, name]) =>
    `@property ${name} { syntax: "*"; inherits: false; } @container ${query} { * { ${name}: 1 !important; } }`);
  const inQueries = (el, d) => {
    if (!d.queries.length) return true;
    const cs = getComputedStyle(el);
    return d.queries.every((name) => cs.getPropertyValue(name) === '1');
  };
  const applied = (el) => live.filter((d) => el.matches(d.selector) && inQueries(el, d)).map((d) => d.rule).join(',');
  let set = null;
  if (!unsure && !coarse) {
    try {
      marks.replaceSync(marked.join(''));
      if (marks.cssRules.length !== 2 * marked.length) throw new SyntaxError('a container query was dropped');
      if (marked.length) document.adoptedStyleSheets.push(marks);
      set = kept.map((el, n) => (asks[n] ? `${names.join(',')}|${applied(el)}|${el.getAttribute('style') ?? ''}` : order.get(el)));
    } catch { set = null; } finally {
      if (marked.length) document.adoptedStyleSheets = document.adoptedStyleSheets.filter((s) => s !== marks);
    }
  }
  const fine = set !== null;
  const keys = set ?? kept.map((el) => order.get(el));
  if (keyless || (!fine && queries.size)) return { key: null, keys, asks };
  if (!fine) for (const [el, n] of order) {
    const whole = FORM.has(el.tagName) || el.hasAttribute('contenteditable');
    const attrs = [...el.attributes].map((a) => (whole || named.has(a.name.toLowerCase()) ? `${a.name}=${a.value}` : a.name));
    const filled = [...el.childNodes].some((c) => c.nodeType === 3 && c.data.length);
    const words = el.tagName === 'TEXTAREA' || el.tagName === 'OPTION' ? el.textContent : '';
    const held = [...states].filter((state) => { try { return el.matches(`:${state}`); } catch { return false; } });
    text.push(`${n}<${order.get(el.parentElement) ?? -1}${el.namespaceURI}:${el.localName} ${attrs.join(' ')}${filled ? ' +' : ''}${words}:${held.join(':')}`);
  }
  let h1 = 0xdeadbeef, h2 = 0x41c6ce57;
  for (const part of text) for (let i = 0; i < part.length; i++) {
    const c = part.charCodeAt(i);
    h1 = Math.imul(h1 ^ c, 2654435761);
    h2 = Math.imul(h2 ^ c, 1597334677);
  }
  const matched = fine ? [] : [...media].sort().map((m) => `${holds(m) ? 1 : 0}${m}`);
  return { key: `${h1 >>> 0}:${h2 >>> 0}:${text.reduce((n, p) => n + p.length, 0)}|${matched.join('|')}`, keys, asks };
}
"""
)
ELEMENTS_JS = (
    ROWS_JS
    + f"const cascadeOf = {CASCADE_JS};"
    + r"""
(els, want) => {
  const kept = keptOf(els, want);
  let cascade = null;
  if (want.stash) {
    window[want.stash] = kept;
    cascade = cascadeOf(want);
    if (cascade.wanted) return JSON.stringify(cascade);
  }
  const { cells, pooled } = pool();
  return answered(cells, { cascade, ...rowsOf(els, kept, want, pooled) });
}
"""
)
RESOLVE_JS = r"""
({ stash, texts }) => {
  const typed = new Map();
  const isTyped = (name) => {
    if (!typed.has(name)) {
      const trial = document.createElement('vault-ruler');
      trial.style.setProperty(name, 'vault', 'important');
      document.body.append(trial);
      typed.set(name, getComputedStyle(trial).getPropertyValue(name).trim() !== 'vault');
      trial.remove();
    }
    return typed.get(name);
  };
  const resolve = (text, cs, lost) => {
    const at = /(?<![-\w])var\(/i.exec(text);
    if (!at) return text;
    const from = at.index + at[0].length;
    let end = from, comma = -1;
    for (let depth = 1; depth && end < text.length; end++) {
      if (text[end] === '(') depth++;
      else if (text[end] === ')') depth--;
      else if (text[end] === ',' && depth === 1 && comma < 0) comma = end;
    }
    const name = text.slice(from, comma < 0 ? end - 1 : comma).trim();
    const held = cs.getPropertyValue(name).trim();
    if (held && isTyped(name)) lost.add(name);
    const given = held || (comma < 0 ? null : resolve(text.slice(comma + 1, end - 1).trim(), cs, lost));
    const rest = resolve(text.slice(end), cs, lost);
    return given === null || rest === null ? null : text.slice(0, at.index) + given + rest;
  };
  return window[stash].map((el, n) => {
    const lost = new Set();
    const value = resolve(texts[n], getComputedStyle(el), lost) ?? '';
    return lost.size ? { value: texts[n], why: `${[...lost].join(', ')} is registered with a type, which keeps only its computed value` } : { value };
  });
}
"""
CASCADES_KEPT = (
    32  # guess above the 4 keys block 1 met over 640-700 px on the Suspects page, #833
)
MATCHED_AT_ONCE = (
    8  # measured: 0 of 40 reads of a churning page failed, 30 at 64, #1051
)
_cascades = collections.OrderedDict()
_accepted = set()  # #847
_unread = set()
_caching = threading.Lock()


def read(page, rules, parts=None):
    return Rows(page, rules, parts or {}).results(rules)


def values(page, rules, parts=None):
    return Rows(page, rules, parts or {}).values(rules)


def meet(rule, subject, value):
    if rule.must.ref:
        raise ProbeError(f"{rule.must.text!r} compares with a read on the page")
    return _meet(
        rule.must, subject, value, {}, read=None if rule.read.distinct else rule.read
    )


def meet_distinct(rule, subject, found):
    s = _meet(rule.must, subject, len(found), {})
    if s.verdict != "miss":
        return s
    listed = tuple(
        shown(value) + (f" on {found[value]}" if found[value] else "")
        for value in sorted(found, key=_by_size)
    )
    return s._replace(why=f"{s.why}: {'; '.join(listed)}", values=listed)


def _by_size(value):
    m = NUMBER.match(str(value))
    return (0, float(m[1]), str(value)) if m else (1, 0, str(value))


class Rows:
    def __init__(self, page, rules, parts):
        self.page, self.parts, self.plan, self.got = page, parts, {}, {}
        self.filtered, self.tried_together, self.any_lost = {}, False, None
        for rule in rules:
            self._want(rule.select, _own_reads(rule.read, rule.must))
            if rule.read.within:
                self.plan[_key(rule.select)].groups[rule.read.within] = None
            ref = rule.must.ref
            if ref and ref.select:
                self._want(ref.select, _simple_reads(ref.read))

    def _want(self, select, reads):
        wanted = self.plan.setdefault(_key(select), Wanted(select, {}, {}))
        for asked in (*itertools.starmap(_own_reads, select.where), reads):
            wanted.specs.update(dict.fromkeys(map(_spec, asked)))

    def get(self, select):
        key = _key(select)
        if not self.tried_together:
            self.tried_together = True
            self._get_together()
        if key not in self.got:
            self.got[key] = _fetch(self.page, self.plan[key], self.parts) + self.lost(
                select
            )
        return self.got[key]

    def _get_together(self):
        # #924
        asked = {
            key: wanted
            for key, wanted in self.plan.items()
            if wanted.select.source in ("css", "part")
            and not {*CASCADE_READS, "pixels"} & {spec[0] for spec in wanted.specs}
        }
        if len(asked) < 2:
            return
        got = self.page.evaluate(
            SELECTIONS_JS,
            [
                {
                    "selector": _selector(self.page, wanted.select, self.parts),
                    **_read_args(wanted, self.parts),
                }
                for wanted in asked.values()
            ],
        )
        if got is None:
            return
        got = json.loads(got)
        for (key, wanted), one in zip(asked.items(), got["got"], strict=True):
            rows = _keyed(one, got["cells"], wanted)
            self.got[key] = rows + self.lost(wanted.select)

    def lost(self, select):
        if self.any_lost is None:
            self.any_lost = bool(reveal.lost(self.page, "*"))
        if not self.any_lost or select.source in ("fonts", "sheet"):
            return []
        found = (
            reveal.lost_with_role(self.page, select.value)
            if select.source == "role"
            else reveal.lost(self.page, _selector(self.page, select, self.parts))
        )
        return [{"subject": subject, "unread": why} for subject, why in found]

    def kept(self, select):
        return _kept(select, self.get(select), self.memo(select))

    def memo(self, select):
        return self.filtered.setdefault(_key(select), {})

    def results(self, rules):
        return [Result(rule, _judge(self, rule)) for rule in rules]

    def values(self, rules):
        out = []
        for rule in rules:
            rows, unread = _parted(self.kept(rule.select))
            got = [
                Found(row["subject"], group, *_value(rule.read, row))
                for row, (_, group) in _grouped(rule, rows)
            ]
            got += [Found(s.subject, None, None, s.why, unread=True) for s in unread]
            out.append(got)
        return out


def _key(select):
    return select.source, select.value, select.all


NOTHING = ":not(*)"


def _locator(page, select, parts, *, unread=False):
    if select.source == "role":
        return page.get_by_role(select.value, include_hidden=select.all or unread)
    return page.locator(f"css={_selector(page, select, parts)}")


def _selector(page, select, parts):
    selector = select.value
    if select.source == "part":
        if select.value not in parts:
            raise ProbeError(f"no part named {select.value!r} was declared")
        selector = parts[select.value]
        if selector is None:
            selector = NOTHING
    if selector not in _accepted:
        problem = page.evaluate(SELECTOR_ERROR_JS, selector)
        if problem:
            raise ProbeError(
                f"{selector!r} is not a selector the browser accepts: {problem}"
            )
        _accepted.add(selector)
    return selector


def _own_reads(read, must):
    beside = must is not None and must.ref and must.ref.select is None
    return _simple_reads(read) + (_simple_reads(must.ref.read) if beside else [])


def _spec(read):
    return (read.kind, read.name, read.scope, read.pseudo, read.lens)


def _read_args(wanted, parts, *, exposed=None):
    return {
        "reads": [
            dict(zip(("kind", "name", "scope", "pseudo", "lens"), s, strict=True))
            for s in wanted.specs
        ],
        "groups": list(wanted.groups),
        "all": wanted.select.all,
        "exposed": exposed,
        "parts": parts,
        "places": PLACES,
        "lineEm": LINE_EM,
        "lineShare": LINE_SHARE,
    }


def _keyed(got, cells, wanted):
    return [
        {
            **cells[subject],
            "unread": unread,
            "by": dict(zip(wanted.specs, (cells[n] for n in own), strict=True)),
            "groups": dict(zip(wanted.groups, (cells[n] for n in groups), strict=True)),
        }
        for (subject, unread, *groups), own in zip(
            got["rows"], got["values"], strict=True
        )
    ]


def _fetch(page, wanted, parts):
    from playwright.sync_api import Error as PlaywrightError

    select, specs = wanted.select, list(wanted.specs)
    if select.source in ("fonts", "sheet"):
        if select.source == "fonts":
            rows = json.loads(page.evaluate(FONTS_JS, [s[1] for s in specs]))
        else:
            reads = [{"kind": s[0], "name": s[1]} for s in specs]
            got = _with_sheets(
                page,
                lambda texts: page.evaluate(SHEET_JS, {"reads": reads, "texts": texts}),
            )
            _report_unread(got["unread"])
            rows = json.loads(got["rows"])
        return [
            {**row, "by": dict(zip(specs, row["values"], strict=True))} for row in rows
        ]
    try:
        rows, settled = _read_elements(page, wanted, parts)
    except PlaywrightError as exc:
        if "Could not find node" not in str(exc):
            raise
        settled = False
    if not settled:
        rows, _ = _read_elements(page, wanted, parts)
    for spec in specs:
        if spec[0] == "pixels":
            _cover_framed_pages(page)
            for row in rows:
                row["by"][spec] = {"histogram": _shot(page, row["by"][spec]["rect"])}
    return rows


def _read_elements(page, wanted, parts):
    select = wanted.select
    unread = select.source == "role" and not select.all and reveal.any_unread(page)
    located = _locator(page, select, parts, unread=unread)
    args = _read_args(wanted, parts, exposed=EXPOSED if unread else None)

    def read(**asked):
        if unread:
            _locator(page, select, parts).evaluate_all(
                f"(els) => {{ window.{EXPOSED} = new Set(els); }}"
            )
        return json.loads(located.evaluate_all(ELEMENTS_JS, {**args, **asked}))

    cascaded = [s for s in wanted.specs if s[0] in CASCADE_READS]
    if not cascaded:
        got = read()
        return _keyed(got, got["cells"], wanted), True
    names = [s[1] for s in cascaded]
    names += [n for s in cascaded if s[0] == "written" for n in LOGICAL_SIDES[s[1]]]
    names = list(dict.fromkeys(names))
    try:
        got = _with_sheets(
            page, lambda texts: read(stash=STASH, names=names, texts=texts)
        )
        rows = _keyed(got, got["cells"], wanted)
        authored, settled = _authored(page, names, got["cascade"])
        for spec in cascaded:
            texts = [values[spec[1]] for values in authored]
            if spec[0] == "written":
                cells = _written(page, spec, rows, authored)
            elif spec[0] == "resolved":
                cells = _resolved(page, texts)
            else:
                cells = _texts(texts)
            for row, cell in zip(rows, cells, strict=True):
                row["by"][spec] = cell
        return rows, settled
    finally:
        page.evaluate(f"delete window.{STASH}")


def _kept(select, rows, memo):
    # #847
    for n, (f_read, f_must) in enumerate(select.where, 1):
        at = select.where[:n]
        if at not in memo:
            passes = _alike(
                _own_reads(f_read, f_must),
                functools.partial(_passes, f_read, f_must),
            )
            memo[at] = [r for r in rows if r.get("unread") or passes(r)]
        rows = memo[at]
    return rows


def _alike(reads, answer):
    specs, known = list(map(_spec, reads)), {}

    def of(row):
        by = row["by"]
        key = (row["fontSize"], row["rootSize"], *[id(by.get(s)) for s in specs])
        if key not in known:
            known[key] = answer(row)
        return known[key]

    return of


def _passes(read, must, row):
    value, why = _value(read, row)
    return not why and _meet(must, "", value, row, read=read).verdict == "pass"


COVER_JS = r"""(el) => {
  if (!el.matches('iframe')) return;
  const half = Math.ceil(Math.min(el.offsetWidth, el.offsetHeight) / 2);
  const { width, height } = getComputedStyle(el);
  const cover = {
    transition: 'none', outline: `${half}px solid #808080`, 'outline-offset': `-${half}px`,
    'min-width': width, 'max-width': width, 'min-height': height, 'max-height': height,
  };
  for (const [name, value] of Object.entries(cover)) el.style.setProperty(name, value, 'important');
}"""


def _cover_framed_pages(page):  # ruling:R894-1
    from playwright.sync_api import Error as PlaywrightError

    for frame in page.main_frame.child_frames:
        try:
            frame.frame_element().evaluate(COVER_JS)
        except PlaywrightError:
            if not frame.is_detached():
                raise


def _shot(page, rect):
    x, y, w, h = rect
    if w < 1 or h < 1:
        return None
    clip = {"x": x, "y": y, "width": w, "height": h}
    with concurrent.futures.ThreadPoolExecutor(1) as pool:
        counted = [
            pool.submit(lambda png: _counted(page_shot.tile_rgb(png)), png)
            for png in page_shot.tiles(page, clip)
        ]
    return _histogram(each.result() for each in counted)


def _histogram(counted):
    return _summed(*map(np.concatenate, zip(*counted, strict=True)))


def _counted(rows):
    return _summed(*_runs(rows))


def _runs(rows):
    pixels = np.zeros((rows.shape[0] * rows.shape[1], 4), np.uint8)
    pixels[:, 1:] = rows.reshape(-1, 3)
    packed = pixels.view(">u4").ravel()
    starts = np.concatenate([[0], np.flatnonzero(packed[1:] != packed[:-1]) + 1])
    return packed[starts], np.diff(starts, append=len(packed))


def _summed(colours, counts):
    paired = np.sort(colours.astype(np.int64) << 32 | counts)
    colours = paired >> 32
    starts = np.concatenate([[0], np.flatnonzero(colours[1:] != colours[:-1]) + 1])
    return colours[starts], np.add.reduceat(paired & 0xFFFFFFFF, starts)


def _with_sheets(page, ask):
    # #850
    texts = {}
    while "wanted" in (got := ask(texts)):
        texts.update(sheets.as_loaded(page, got["wanted"]))
    return got


def _report_unread(hrefs):
    for href in hrefs:
        if href not in _unread:
            _unread.add(href)
            fail_open(
                ProbeError("the browser gives no rules for it"),
                f"{href} is left out of the sheet reads",
            )


def _authored(page, names, got):
    known = {}
    if got["key"]:
        with _caching:
            known = _cascades.setdefault(got["key"], {})
            _cascades.move_to_end(got["key"])
            while len(_cascades) > CASCADES_KEPT:
                _cascades.popitem(last=False)
    missing, moved = {}, {}
    for n, (key, ask) in enumerate(zip(got["keys"], got["asks"], strict=True)):
        if set(names) <= known.get(key, {}).keys():
            continue
        if ask:
            missing.setdefault(key, n)
        else:
            known.setdefault(key, {}).update(dict.fromkeys(names, ""))
    if missing:
        devtools = page.context.new_cdp_session(page)
        try:
            devtools.send("DOM.enable")
            devtools.send("CSS.enable")
            devtools.send("DOM.getDocument", {"depth": 0})
            kept = devtools.send("Runtime.evaluate", {"expression": f"window.{STASH}"})
            items = devtools.send(
                "Runtime.getProperties",
                {"objectId": kept["result"]["objectId"], "ownProperties": True},
            )["result"]
            handles = {
                int(p["name"]): p["value"]["objectId"]
                for p in items
                if p["name"].isdigit()
            }
            read = {}
            # `playwright` copies every value of a CDPSession.send reply
            for batch in itertools.batched(missing, MATCHED_AT_ONCE):
                nodes = runner.send_all(
                    devtools,
                    "DOM.requestNode",
                    [{"objectId": handles[missing[key]]} for key in batch],
                )
                for key, matched in zip(
                    batch,
                    runner.send_all(devtools, "CSS.getMatchedStylesForNode", nodes),
                    strict=True,
                ):
                    read[key] = {name: _winning(matched, name) for name in names}
        finally:
            devtools.detach()
        now = _with_sheets(
            page,
            lambda texts: page.evaluate(
                CASCADE_JS, {"stash": STASH, "names": names, "texts": texts}
            ),
        )
        for key, n in missing.items():
            if (now["key"], now["keys"][n]) == (got["key"], key):
                known.setdefault(key, {}).update(read[key])
            else:
                moved[key] = read[key]
    return [moved.get(key) or known[key] for key in got["keys"]], not moved


def _texts(texts):
    cells = {text: {"value": text} for text in texts}
    return [cells[text] for text in texts]


def _resolved(page, texts):
    if not any("var(" in text.lower() for text in texts):
        return _texts(texts)
    return page.evaluate(RESOLVE_JS, {"stash": STASH, "texts": texts})


def _written(page, spec, rows, authored):
    computed = [row["by"][spec] for row in rows]
    own = [values[spec[1]] for values in authored]
    logical = [
        values[LOGICAL_SIDES[spec[1]][0 if got["ltr"] else -1]] if got["across"] else ""
        for values, got in zip(authored, computed, strict=True)
    ]
    texts = [
        [cell["value"] for cell in _resolved(page, names)] for names in (own, logical)
    ]
    return _texts(
        [
            _written_width(found, got["value"], row)
            for *found, got, row in zip(*texts, computed, rows, strict=True)
        ]
    )


def _written_width(texts, computed, row):
    drawn = float(computed.removesuffix("px"))
    # a `var()` in a box shorthand gives every side's width
    named = [
        width
        for text in texts
        for width in _widths(text, row)
        if abs(width - drawn) <= SNAPPED_PX
    ]
    if not drawn or not named:
        return computed
    return f"{round(min(named, key=lambda width: abs(width - drawn)), PLACES):g}px"


def _widths(text, row):
    for token in re.sub(r"calc\(([^()\s]+)\)", r"\1", text.lower()).split():
        if token in WIDTH_KEYWORDS:
            yield WIDTH_KEYWORDS[token]
        elif m := WIDTH_TOKEN.fullmatch(token):
            n, unit = float(m[1]), m[2]
            if unit in ("em", "rem"):
                yield n * row["fontSize" if unit == "em" else "rootSize"]
            else:
                yield n * ABSOLUTE_PX[unit]


def _winning(matched, name):
    declared = []
    for match in matched.get("matchedCSSRules", []):
        if match["rule"].get("origin") == "regular":
            declared += _declarations(match["rule"]["style"], name)
    if matched.get("inlineStyle"):
        declared += _declarations(matched["inlineStyle"], name)
    if not declared:
        return ""
    return sorted(declared, key=lambda d: d[0])[-1][1]


def _declarations(style, name):
    out, shorthand = [], None
    for p in style.get("cssProperties", []):
        if p.get("disabled") or p.get("parsedOk") is False:
            continue
        value = re.sub(r"\s*!\s*important\s*$", "", p.get("value", ""))
        if p["name"] != name:
            covers = {lp["name"] for lp in p.get("longhandProperties", [])}
            if value and (name in covers or name.startswith(p["name"] + "-")):
                shorthand = value
            continue
        if not value and shorthand:
            value = shorthand
        if value:
            out.append((bool(p.get("important")), value))
    return out


def _judge(rows, rule):
    refs, unread = None, []
    ref = rule.must.ref
    if ref and ref.select:
        refs = []
        against, unread = _parted(rows.kept(ref.select))
        for row in against:
            value, why = _value(ref.read, row)
            if not why:
                refs.append((row["uid"], value, row))
    out = judged(rule, rows.get(rule.select), refs, rows.memo(rule.select))
    return [*out, *unread] if out else out


def _parted(rows):
    return [r for r in rows if not r.get("unread")], [
        Subject(r["subject"], None, "unjudged", r["unread"])
        for r in rows
        if r.get("unread")
    ]


def judged(rule, rows, refs, memo):
    rows, unread = _parted(_kept(rule.select, rows, memo))
    if rule.read.kind == "count":
        return unread or [_meet(rule.must, rule.select.text, len(rows), {})]
    if rule.read.kind == "place":
        return unread + [
            _meet(rule.must, row["subject"], n, {}) for n, row in enumerate(rows, 1)
        ]
    if rule.read.distinct:
        groups = collections.defaultdict(list)
        for row, group in _grouped(rule, rows):
            groups[group].append(row)
        out = []
        for (_, label), members in groups.items():
            values = {_value(rule.read, row)[0] for row in members}
            values -= {None, *rule.read.excepts}
            out.append(meet_distinct(rule, label, dict.fromkeys(values)))
        return out + unread
    judge = functools.partial(_judged_row, rule, refs)
    if refs is None:
        judge = _alike(_own_reads(rule.read, rule.must), judge)
    return unread + [judge(row)._replace(subject=row["subject"]) for row in rows]


def _judged_row(rule, refs, row):
    value, why = _value(rule.read, row)
    if why:
        return Subject(row["subject"], value, "unjudged", why)
    return _meet(rule.must, row["subject"], value, row, refs=refs, read=rule.read)


def _grouped(rule, rows):
    if not rule.read.within:
        return [(row, (None, rule.select.text)) for row in rows]
    covered = [[tuple(g) for g in row["groups"][rule.read.within]] for row in rows]
    values = [_value(rule.read, row)[0] for row in rows]
    settled = {
        (groups[0], value)
        for groups, value in zip(covered, values, strict=True)
        if len(groups) == 1
    }
    return [
        (row, next((g for g in groups if (g, value) in settled), groups[0]))
        for row, groups, value in zip(rows, covered, values, strict=True)
    ]


def _value(read, row):
    if read.op == "on":
        return _on(row["by"][_spec(read)], row["by"][_spec(read.other)])
    first, why = _one(read, row)
    if why or not read.op:
        return first, why
    second, why = _one(read.other, row)
    if why:
        return None, why
    a, b = _actual(read, first, row), _actual(read.other, second, row)
    if a is None or b is None:
        bad = first if a is None else second
        return None, f"not one number: {bad!r}"
    if read.op == "per":
        if b[0] == 0:
            return None, f"{read.other.text} is 0"
        if a[1] != b[1] and "number" not in (a[1], b[1]):
            return None, f"units differ: {a[1]} against {b[1]}"
        return round(a[0] / b[0], PLACES), None
    if read.op == "times":
        kinds = {a[1], b[1]} - {"number"}
        if len(kinds) > 1:
            return None, f"units differ: {' against '.join(sorted(kinds))}"
        n = round(a[0] * b[0], PLACES)
        return (f"{n}{BASE_UNIT[kinds.pop()]}" if kinds else n), None
    if a[1] != b[1]:
        return None, f"units differ: {a[1]} against {b[1]}"
    n = round(a[0] - b[0], PLACES)
    return (f"{n}{BASE_UNIT[a[1]]}" if a[1] != "number" else n), None


def _on(text, under):
    for got in (text, under):
        if got.get("rgba") is None:
            return None, f"not a colour: {got['value']!r}"
    worst = None
    for canvas in ((0, 0, 0), (255, 255, 255)):
        box = _over(under["rgba"], canvas)
        ratio = colour_space.contrast(_hex(_over(text["rgba"], box)), _hex(box))
        worst = ratio if worst is None else min(worst, ratio)
    return round(worst, PLACES), None


def _over(top, under):
    a = top[3] / 255
    return tuple(
        round(t * a + u * (1 - a)) for t, u in zip(top[:3], under[:3], strict=True)
    )


def _one(read, row):
    got = row["by"][_spec(read)]
    if got.get("why"):
        return got["value"], got["why"]
    if read.kind in CONTRASTS or (read.kind, read.name) in PART_CONTRASTS:
        a, b = got["pair"]
        return round(colour_space.contrast(_hex(a), _hex(b)), PLACES), None
    if read.kind == "page-tint":
        a, b = got["pair"]
        return round(colour_space.tint(_hex(a), _hex(b)), PLACES), None
    if read.kind in ("fill-distance", "row-distance", "selection-distance"):
        a, b = got["pair"]
        return round(
            colour_space.de2000(colour_space.lab(_hex(a)), colour_space.lab(_hex(b))), 4
        ), None
    if read.kind == "midpoint-gap":
        gaps = (_midpoint_gap(a, b) for a, b in got["blends"] if a[3] and b[3])
        return round(max(gaps, default=0), 4), None
    if read.kind == "plate-contrast":
        return round(
            min(colour_space.contrast(_hex(a), _hex(b)) for a, b in got["pairs"]),
            PLACES,
        ), None
    if read.kind == "edge-contrast":
        return round(
            max(colour_space.contrast(_hex(a), _hex(b)) for a, b in got["pairs"]),
            PLACES,
        ), None
    if read.kind == "shade":
        return _shade(read, got["shades"], got["under"])
    if read.kind == "paint":
        got = _strongest(got["paints"])
    if read.kind == "pixels":
        return _pixels(read, got["histogram"])
    value = got["value"]
    if not read.lens:
        return value, None
    if got.get("rgba") is None:
        return None, f"not a colour: {value!r}"
    r, g, b, a = got["rgba"]
    hex_ = f"#{r:02x}{g:02x}{b:02x}"
    if read.lens == "hex":
        return hex_, None
    if read.lens == "alpha":
        return round(a / 255, PLACES), None
    if read.lens == "luminance":
        return round(colour_space.luminance(hex_), PLACES), None
    lch = colour_space.oklch(hex_)
    return round(lch[LENSES.index(read.lens)], PLACES), None


def _midpoint_gap(a, b):
    gamma = [round((x + y) / 2) for x, y in zip(a[:3], b[:3], strict=True)]
    ends = zip(colour_space.oklab(a[:3]), colour_space.oklab(b[:3]), strict=True)
    mixed = colour_space.oklab_rgb([(x + y) / 2 for x, y in ends])
    return colour_space.de2000(
        colour_space.lab(_hex(gamma)), colour_space.lab(_hex(mixed))
    )


def _hex(rgba):
    return "#{:02x}{:02x}{:02x}".format(*rgba[:3])


def _chroma(rgba):
    return colour_space.oklch(_hex(rgba))[1]


def _saturation(rgba):
    lightness, chroma, _ = colour_space.oklch(_hex(rgba))
    return chroma / max(1 - lightness, EPS)


def _strongest(paints):
    if not paints:
        return {"value": None}
    rgba = max(paints, key=_chroma)
    return {"value": _hex(rgba), "rgba": rgba}


def _shade(read, shades, under):
    if not shades:
        return None, "it paints no fill"
    if read.name == "chroma":
        return round(max(_chroma(c) for c in shades), PLACES), None
    if read.name == "saturation":
        return round(max(_saturation(c) for c in shades), PLACES), None
    pick = min if read.name == "least" else max
    return round(
        pick(colour_space.contrast(_hex(c), _hex(under)) for c in shades), PLACES
    ), None


CHROMAS_KEPT = 1 << 16  # guess, #975


@functools.lru_cache(maxsize=CHROMAS_KEPT)
def _packed_chroma(colour):
    return colour_space.oklch(f"#{colour:06x}")[1]


def _pixels(read, histogram):
    if histogram is None:
        return None, "drawn at no size"
    colours, counts = histogram
    chromatic = sum(
        int(n)
        for c, n in zip(colours, counts, strict=True)
        if _packed_chroma(int(c)) >= read.arg
    )
    return round(chromatic / int(counts.sum()), PLACES), None


def _meet(must, subject, value, row, *, refs=None, read=None):
    def verdict(ok, why=""):
        return Subject(
            subject,
            value,
            "pass" if ok else "miss",
            "" if ok else why or f"not {must.text}",
        )

    if must.op in ("present", "absent"):
        return verdict((value is not None) == (must.op == "present"))
    if value is None:
        return verdict(False, "absent")
    if must.ref:
        if must.ref.select is None:
            other, why = _value(must.ref.read, row)
            if why:
                return Subject(subject, value, "unjudged", f"{must.ref.text}: {why}")
            wanted = [(other, row)]
        else:
            wanted = [
                (v, r) for uid, v, r in refs if uid is None or uid != row.get("uid")
            ]
        failed = []
        for other, at in wanted:
            got = _against(must, value, row, other, at=at, read=read)
            if got is True and must.ref.any:
                return verdict(True)
            if got is not True:
                failed.append(
                    Subject(subject, value, "unjudged", got)
                    if isinstance(got, str)
                    else verdict(False, f"not {must.op} {other!r} ({must.ref.text})")
                )
        if must.ref.any:
            failed.sort(key=lambda s: s.verdict != "unjudged")
        return failed[0] if failed else verdict(True)
    if must.op == "multiple":
        got = _actual(read, value, row)
        step = _base(must.values[0], row)
        if got is None or got[1] != step[1] or step[0] == 0:
            return Subject(subject, value, "unjudged", f"not one {step[1]}: {value!r}")
        q = got[0] / step[0]
        return verdict(abs(q - round(q)) <= EPS * max(1, abs(q)))
    if must.op in NUMERIC or (
        must.op in ("=", "!=") and _numeric(must, value, read, row)
    ):
        return _compare(must, subject, value, row, read=read, verdict=verdict)
    text = plain(value)
    if must.op in ("matches", "not matches"):
        found = re.search(must.values[0], text) is not None
        return verdict(found == (must.op == "matches"))
    if must.op in ("=", "!="):
        return verdict((text == plain(must.values[0])) == (must.op == "="))
    inside = text in {plain(v) for v in must.values}
    return verdict(inside == (must.op == "in"))


def _numeric(must, value, read, row):
    if isinstance(value, (int, float)):
        return True
    try:
        _quantity(must.values[0])
    except TableError as exc:
        expected(exc, "compared as text")
        return False
    return _actual(read, value, row) is not None


def _against(must, value, row, other, *, at, read):
    a, b = _actual(read, value, row), _actual(must.ref.read, other, at)
    if a is None or b is None:
        if must.op not in ("=", "!="):
            return f"not one number: {(value if a is None else other)!r}"
        return (plain(value) == plain(other)) == (must.op == "=")
    if a[1] != b[1]:
        return f"units differ: {a[1]} against {b[1]}"
    n, m = a[0], b[0]
    if must.op == "within":
        return abs(n - m) <= must.values[0] * abs(m) + EPS
    return _holds(must.op, n, [m])


def _holds(op, n, bounds):
    return {
        ">=": lambda: n >= bounds[0] - EPS,
        "<=": lambda: n <= bounds[0] + EPS,
        ">": lambda: n > bounds[0] + EPS,
        "<": lambda: n < bounds[0] - EPS,
        "=": lambda: abs(n - bounds[0]) <= EPS,
        "!=": lambda: abs(n - bounds[0]) > EPS,
        "between": lambda: bounds[0] - EPS <= n <= bounds[1] + EPS,
    }[op]()


def _compare(must, subject, value, row, *, read, verdict):
    got = _actual(read, value, row)
    if got is None:
        return Subject(subject, value, "unjudged", f"not one number: {value!r}")
    wanted = []
    for raw in must.values:
        if isinstance(raw, str):
            try:
                raw = _quantity(raw)
            except TableError as exc:
                expected(exc, "unjudged")
                return Subject(subject, value, "unjudged", f"{raw!r} is not a number")
        wanted.append(_base(raw, row))
    kinds = {got[1], *(w[1] for w in wanted)}
    if len(kinds) > 1:
        return Subject(
            subject,
            value,
            "unjudged",
            f"units differ: {' against '.join(sorted(kinds))}",
        )
    return verdict(_holds(must.op, got[0], [w[0] for w in wanted]))


def _actual(read, value, row):
    if isinstance(value, bool) or value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value), "number"
    text = value.strip()
    name = read.name if read is not None and read.kind == "style" else None
    if text == "normal" and (name in NORMAL_IS_ZERO or read is None):
        return (0.0, "length") if name in NORMAL_IS_ZERO else None
    m = NUMBER.fullmatch(text)
    if not m:
        return None
    return _base((float(m[1]), (m[2] or "").lower()), row)


def _base(quantity, row):
    n, unit = quantity
    kind, factor = UNITS[unit]
    if unit == "em":
        factor = row.get("fontSize")
    elif unit == "rem":
        factor = row.get("rootSize")
    return n * (factor or 0), kind


def plain(value):
    # #847
    return " ".join(str(value).split())


def sweep(
    browser,
    url,
    rules,
    *,
    widths=None,
    heights=conditions.HEIGHTS,
    parts=None,
    timeout=runner.LOAD_TIMEOUT_MS,
    tick=None,
    jobs=1,
    **given,
):
    asked = Sweep(
        widths or conditions.sweep_widths(conditions.GATE_STEP),
        given,
        lambda page, width: read(page, rules, parts),
    )
    (swept,), looping = sweep_all(
        browser,
        url,
        [asked],
        heights=heights,
        timeout=timeout,
        tick=tick and (lambda sweep, width: tick(width=width)),
        jobs=jobs,
    )
    return swept, looping


def sweep_all(browser, url, sweeps, *, heights, timeout, tick=None, jobs=1):
    loads = [(n, width) for n, asked in enumerate(sweeps) for width in asked.widths]
    units = [
        {"sweep": (n, len(sweeps)), "width": (at, len(asked.widths))}
        for n, asked in enumerate(sweeps, 1)
        for at in range(1, len(asked.widths) + 1)
    ]

    def share(own, some, step):
        got = []
        for n, each in itertools.groupby(some, key=lambda load: load[0]):
            for width, page, loops in pages(
                own,
                url,
                widths=[width for _, width in each],
                heights=heights,
                timeout=timeout,
                given=sweeps[n].given,
            ):
                got.append((width, sweeps[n].answer(page, width), loops))
                step()
        return got

    swept = [[] for _ in sweeps]
    looping = 0
    for (n, _), (width, results, loops) in zip(
        loads,
        runner.spread(
            browser,
            loads,
            share,
            jobs=jobs,
            tick=tick and (lambda width: tick(**units[width[0] - 1])),
        ),
        strict=True,
    ):
        swept[n].append((width, results))
        looping = max(looping, loops)
    return swept, looping


def unpassed(results):
    out = []
    for r in results:
        kept = [s for s in r.subjects if s.verdict != "pass"]
        # #847
        out.append(Result(r.rule, kept or r.subjects[:1]))
    return out


def pages(browser, url, *, widths, heights, timeout, given):
    with contextlib.ExitStack() as stack:
        open_ = {}
        for width in widths:
            key = tuple(sorted(conditions.device(width).items()))
            if key not in open_:
                open_[key] = stack.enter_context(
                    reveal.open_watched(
                        browser,
                        url,
                        width=width,
                        timeout=timeout,
                        **given,
                    )
                )
            page = open_[key]
            loops = reveal.load_revealed(page, url, width, heights).looping
            conditions.refuse_failed_faces(page)
            # #833
            page.request_gc()
            yield width, page, loops


def findings(rules, swept):
    ids = list(dict.fromkeys(r.id for r in rules))
    out = {
        i: {"id": i, "answer": "no match", "misses": [], "unjudged": []} for i in ids
    }
    open_ = {}
    for i, (width, results) in enumerate(swept):
        seen = set()
        for n, result in enumerate(results):
            for s in result.subjects:
                key = (n, s.subject, s.verdict)
                if s.verdict == "pass" or key in seen:
                    continue
                seen.add(key)
                held = open_.get(key)
                if held and held["_last"] == i - 1:
                    held["to"], held["_last"] = width, i
                    new = [v for v in s.values if v not in held["_values"]]
                    if new:
                        held["_values"] += new
                        held["why"] += f"; at {width} px also {'; '.join(new)}"
                    continue
                held = {
                    "line": result.rule.line,
                    "read": result.rule.read.text,
                    "subject": s.subject,
                    "value": s.value,
                    "why": s.why,
                    "from": width,
                    "to": width,
                    "_last": i,
                    "_values": list(s.values),
                }
                open_[key] = held
                bucket = "misses" if s.verdict == "miss" else "unjudged"
                out[result.rule.id][bucket].append(held)
    answered = {r.rule.id for _, results in swept for r in results if r.subjects}
    for f in out.values():
        for held in f["misses"] + f["unjudged"]:
            held.pop("_last", None)
            held.pop("_values", None)
        f["answer"] = rule_table.answer(
            misses=f["misses"], unjudged=f["unjudged"], judged=f["id"] in answered
        )
    return list(out.values())


def shown(value):
    if value is None:
        return "(absent)"
    if value == "":
        return "(none)"
    return str(value)


def report(at, widths, found, *, looping, json_path):
    lines = [
        f"probe: {at.url}",
        f"read {len(at.rules)} rule line(s) for {len(found)} record(s) at {len(widths)} widths, {at.span[0]}–{at.span[1]} px every {at.step} px",
    ]
    note = conditions.not_gating(at)
    if note:
        lines.append(note)
    if looping:
        lines.append(
            f"{looping} looping animation(s) never finish, so the page was read mid-loop"
        )
    for f in found:
        lines.append(f"{f['id']}: {f['answer']}")
        for bucket, title in (("misses", "miss"), ("unjudged", "not judged")):
            for held in f[bucket]:
                lines.append(
                    f"  {title}, {conditions.span(held)}: {held['subject']} {held['read']} {shown(held['value'])}: {held['why']} (at {held['from']} px)"
                )
    lines.append(f"every width's values: {json_path}")
    return "\n".join(lines)


DECLARATION = '{"declared": {<part>: <its CSS selector, or null>}}'


def declared_parts(text):
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise DeclarationError(f"is not JSON ({exc}), not {DECLARATION}") from None
    declared = data.get("declared") if isinstance(data, dict) else None
    if not isinstance(declared, dict):
        raise DeclarationError(f'has no "declared" object of part names: {DECLARATION}')
    bad = [
        n
        for n, sel in declared.items()
        if not (sel is None or (isinstance(sel, str) and sel.strip()))
    ]
    if bad:
        raise DeclarationError(
            f"declares {', '.join(bad)} with neither a CSS selector nor null: {DECLARATION}"
        )
    return (
        {n: sel.strip() for n, sel in declared.items() if sel is not None},
        {n: None for n, sel in declared.items() if sel is None},
    )


def merged_parts(text):
    selected, nulls = declared_parts(text)
    return {**nulls, **selected}


def part_arguments(p):
    p.add_argument(
        "--parts",
        dest="declaration",
        metavar="FILE",
        help=f"the building session's parts declaration, {DECLARATION}",
    )
    p.add_argument(
        "--part",
        action="append",
        default=[],
        metavar="NAME=SELECTOR",
        help="a declared part's name and its CSS selector",
    )


def part_options(p, at):
    parts, nulls = {}, {}
    if at.declaration:
        try:
            with open(at.declaration, encoding="utf8") as fh:
                parts, nulls = declared_parts(fh.read())
        except OSError as exc:
            p.error(f"cannot read --parts {at.declaration}: {exc.strerror}")
        except DeclarationError as exc:
            p.error(f"--parts {at.declaration}: {exc}")
    for given in at.part:
        name, eq, selector = given.partition("=")
        if not eq or not name.strip() or not selector.strip():
            p.error(f"--part wants NAME=SELECTOR, got {given!r}")
        parts[name.strip()] = selector.strip()
        nulls.pop(name.strip(), None)
    return parts, nulls


def parse_args(argv):
    p = argparse.ArgumentParser(
        prog="probe.py",
        description="Read a page's DOM and computed style against a rule table, at check-layout.py's widths, one finding per record id.",
    )
    p.add_argument("--table", required=True, metavar="FILE", help="the rule table")
    page_arguments(p, "probe.json")
    p.add_argument(
        "--heights",
        default=",".join(map(str, conditions.HEIGHTS)),
        metavar="PHONE,TABLET,DESKTOP",
        help="the screen's height in each band",
    )
    conditions.add_date(p)
    at = p.parse_args(argv)
    nulls = page_options(p, at)
    at.parts.update(nulls)
    heights_usage = f"--heights wants three heights in px, e.g. {','.join(map(str, conditions.HEIGHTS))}"
    try:
        at.heights = tuple(int(n) for n in at.heights.split(","))
    except ValueError:
        p.error(heights_usage)
    if len(at.heights) != 3 or min(at.heights) < 1:
        p.error(heights_usage)
    try:
        with open(at.table, encoding="utf8") as fh:
            at.rules = parse(fh.read())
    except OSError as exc:
        p.error(f"cannot read --table {at.table}: {exc.strerror}")
    except TableError as exc:
        p.error(f"--table {at.table}: {exc}")
    at.url = runner.page_url(p, at.url)
    return p, at


def page_arguments(p, out_file):
    p.add_argument("url", help="an http(s) URL, or a local HTML file")
    p.add_argument("--out", required=True, metavar="DIR", help=f"where {out_file} goes")
    part_arguments(p)
    p.add_argument("--step", type=int, default=conditions.GATE_STEP, metavar="PX")
    conditions.span_arguments(p, "read")
    p.add_argument(
        "--timeout",
        type=int,
        default=runner.LOAD_TIMEOUT_MS,
        metavar="MS",
        help="for each load",
    )


def page_options(p, at):
    if at.step < 1:
        p.error("--step wants 1 or more")
    at.devices, at.span = conditions.span_options(p, at)
    at.parts, nulls = part_options(p, at)
    return nulls


def main(argv):
    p, at = parse_args(argv)
    when, json_path = answers_file.start(at.out, "probe.json")
    widths = conditions.sweep_widths(at.step, *at.span)
    tick = progress.Progress("probe").tick

    def run():
        with conditions.chromium(at) as browser:
            return sweep(
                browser,
                at.url,
                at.rules,
                widths=widths,
                heights=at.heights,
                parts=at.parts,
                timeout=at.timeout,
                tick=tick,
                jobs=at.jobs,
            )

    try:
        got, code = runner.run_browser(
            run, at.timeout, at.url, conditions.cannot_check(at.url)
        )
    except ProbeError as exc:
        p.print_usage(sys.stderr)
        print(f"probe.py: error: {exc}", file=sys.stderr)
        return 2
    if code:
        return code
    swept, looping = got
    found = findings(at.rules, swept)
    answers_file.write(
        json_path,
        at.url,
        when,
        gating=conditions.gating(at),
        step=at.step,
        devices=at.devices,
        span=at.span,
        heights=dict(zip([b[0] for b in conditions.BANDS], at.heights, strict=True)),
        parts=at.parts,
        looping_animations=looping,
        answers={f["id"]: f["answer"] for f in found},
        findings=found,
        widths=[
            {
                "width": w,
                "lines": [
                    {
                        "id": r.rule.id,
                        "line": r.rule.line,
                        "subjects": [s._asdict() for s in r.subjects],
                    }
                    for r in results
                ],
            }
            for w, results in swept
        ],
    )
    print(report(at, widths, found, looping=looping, json_path=json_path))
    print(conditions.shown_line(at))
    return 1 if any(f["misses"] for f in found) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
