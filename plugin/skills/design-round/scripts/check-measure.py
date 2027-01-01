#!/usr/bin/env python3
"""USAGE
  python3 check-measure.py <url or file> [--min N] [--max N] [--widths W,W,…]
        [--height PX] [--date YYYY-MM-DD] [--wait SEL] [--timeout MS]

It reads the width breakpoints in the page's media queries, splits 320–2560 px
at them, and renders both ends of each range. --widths names the
widths instead. At each width it counts the characters on every full line of
running text, spaces included: real characters as the browser set them, never
a CSS width.
Phone widths, 320–767 px, render with a touch screen, as check-layout.py's do,
so text a page sets for `(pointer: coarse)` or `(hover: none)` is counted there
at the size a phone sets it. Where its media rules test the pointer or
hover, the touch screen's end is a breakpoint too, so 767 and 768 px are
rendered.
A paragraph's last line, a line a <br> ends and a block of one line are not
full, so only --max binds them. Headings, navigation, buttons, forms, tables,
preformatted text and hidden text, a screen reader's clipped text included, are
not running text. A line outside the range, 45–75 as the record vault.line-length
sets for one column of body text, is printed with its block and its first words.

Each closed <details> a person could open at a width is then opened, nested ones
and every member of a `name` group included, and the lines it holds are counted
too; one out of range is marked. A script that leaves one unchanged for 0.25 s
after it opens is not waited for.

scroll-reveal.py scrolls a page that watches its scrolling once through at each
width, and inside each <details> opened. Running text it could neither count nor
judge is listed as text not judged.

The page is shown at the machine's own time, or with --date at noon on that day,
and its clock runs on from there. The report prints the day: give it as --date
to a second run on the same page, or a page that reads today's date may count
different text.

A stylesheet the browser will not let a page script read, from another origin,
is fetched from its address and its @media rules read; one that cannot be
fetched is named, since its breakpoints are unknown: pass its widths by hand.

EXITS 0 every line in range / 1 a line out of range (each printed) / 2 the
arguments are wrong / 3 Playwright or its browser is missing / 4 the page did
not render in time / 5 the browser refused the page / 6 cannot measure: a
stylesheet went unread and no --widths were given, or no running text sets a
full line at any width and no line runs over --max, or a web face the page asks
for never loaded (named), or a <details> could not be read open (named), or
text went unjudged (named), or a page that watches its scrolling never ends / 7
a call hung that would never return. Exits 0, 1 and 6 are results and print on
stdout; the rest print on stderr.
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
import contextlib  # noqa: E402
import math  # noqa: E402
import re  # noqa: E402

import siblings  # noqa: E402

conditions = siblings.load(HERE, "conditions.py")
details = siblings.load(HERE, "drive-details.py")
reveal = siblings.load(HERE, "scroll-reveal.py")
page_reading = siblings.load(HERE, "page-reading.py")
runner = siblings.load(HERE, "runner.py")
progress = siblings.load(HERE, "progress.py")
sheets = siblings.load(HERE, "sheets.py")
records = siblings.load(HERE, "layout-records.py")

NARROWEST, WIDEST = conditions.LOW, conditions.HIGH
SHOWN = 3  # guess, #501

MEDIA_WALK_JS = r"""
(rules) => {
  const media = [];
  const unread = [];
  const walk = (sheet) => {
    if (sheet.media && sheet.media.mediaText) media.push(sheet.media.mediaText);
    let list;
    try { list = sheet.cssRules; } catch (e) { unread.push(sheet.href); return; }
    each(list);
  };
  const each = (list) => {
    for (const r of list) {
      if (r.media && r.media.mediaText) media.push(r.media.mediaText);
      if (r.styleSheet) walk(r.styleSheet);
      else if (r.cssRules) each(r.cssRules);
    }
  };
  each(rules);
  return { media, unread };
}
"""

MEDIA_JS = (
    "() => ("
    + MEDIA_WALK_JS
    + ")([...document.styleSheets].map((styleSheet) => ({ styleSheet })))"
)

LINES_JS = (
    r"""
async (opened) => {
  """
    + page_reading.LABEL_JS
    + details.HOLDS_JS
    + r"""
  const NOT_RUNNING = 'h1, h2, h3, h4, h5, h6, [role="heading"], nav, button, label, select, textarea, input, table, pre';
  const NOT_SET = 'script, style, noscript, template, svg, math, [aria-hidden="true"]';
  const INLINE = new Set(['inline', 'contents', 'ruby']);
  const blockOf = (node) => {
    let e = node.parentElement;
    while (e && INLINE.has(getComputedStyle(e).display)) e = e.parentElement;
    return e;
  };
  const clipped = new Map();
  const isClipped = (e) => {
    if (!e || e === document.body) return false;
    if (clipped.has(e)) return clipped.get(e);
    const s = getComputedStyle(e);
    let own = /^(absolute|fixed)$/.test(s.position) && (s.clip !== 'auto' || s.clipPath !== 'none');
    if (!own && (s.overflowX !== 'visible' || s.overflowY !== 'visible')) {
      const r = e.getBoundingClientRect();
      own = r.width <= 1 || r.height <= 1;
    }
    const v = own || isClipped(e.parentElement);
    clipped.set(e, v);
    return v;
  };
  const elsewhere = (node) => inShut(node) || (opened && !opened.some((d) => holds(d, node)));
  const blocks = new Map();
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT);
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    const el = n.nodeType === 1 ? n : n.parentElement;
    if ((n.nodeType === 1 && n.localName !== 'br') || el.closest(NOT_SET) || isClipped(el) || elsewhere(n)) continue;
    const b = blockOf(n);
    if (!b || b.closest(NOT_RUNNING) || !b.checkVisibility({ visibilityProperty: true, opacityProperty: false })) continue;
    if (/^(pre|nowrap)/.test(getComputedStyle(b).whiteSpace)) continue;
    if (!blocks.has(b)) blocks.set(b, []);
    blocks.get(b).push(n);
  }
  const range = document.createRange();
  const rects = (node, from, to) => {
    range.setStart(node, from);
    range.setEnd(node, to);
    return range.getClientRects();
  };
  const OWN_WIDTH_EACH = /(?![\u{10000}-\u{10ffff}])[\p{Script=Latin}\p{Script=Greek}\p{Script=Cyrillic}\p{N}\p{P}\p{Sm}\p{Sc}]/u;
  const LETTERS = new RegExp(`(?:${OWN_WIDTH_EACH.source})+(?: (?:${OWN_WIDTH_EACH.source})+)*`, 'uy');
  const lettersFrom = (text, from) => {
    LETTERS.lastIndex = from;
    return LETTERS.test(text) ? LETTERS.lastIndex : from;
  };
  const out = [];
  const order = new Map([...document.body.querySelectorAll('*')].map((e, i) => [e, i]));
  for (const [b, nodes] of blocks) {
    const lines = [];
    let line = null;
    let prev = null;
    for (const n of nodes) {
      if (n.nodeType === 1) {
        if (line) line.ended = true;
        line = null;
        continue;
      }
      const after = (i) => i + (n.data.codePointAt(i) > 0xffff ? 2 : 1);
      const add = (text, first, last) => {
        if (!line || first.top >= prev.bottom - 1 || (first.left < prev.left - 1 && first.top > prev.top + 1)) {
          line = { text: '', ended: false };
          lines.push(line);
        }
        line.text += text;
        prev = last;
      };
      const read = (from, to) => {
        const boxes = rects(n, from, to);
        const text = n.data.slice(from, to);
        const [first, last] = boxes.length === 1 && boxes[0].width > 0 ? [rects(n, from, from + 1)[0], rects(n, to - 1, to)[0]] : [];
        if (first && first.top === last.top) add(text, first, last);
        else if (text.includes(' ')) {
          const half = text.indexOf(' ', text.length / 2);
          const at = from + (half < 0 ? text.lastIndexOf(' ') : half);
          read(from, at);
          each(at, at + 1);
          read(at + 1, to);
        } else each(from, to);
      };
      const each = (from, to) => {
        for (let i = from; i < to; ) {
          const end = after(i);
          const boxes = rects(n, i, end);
          const r = boxes[boxes.length - 1];
          const ch = n.data.slice(i, end);
          i = end;
          if (r && r.width !== 0) add(/\s/.test(ch) ? ' ' : ch === '­' ? '-' : ch, r, r);
        }
      };
      for (let i = 0; i < n.data.length; ) {
        const run = lettersFrom(n.data, i);
        if (run > i) read(i, run);
        else each(i, after(i));
        i = run > i ? run : after(i);
      }
    }
    const set = lines.map((l, k) => ({ text: l.text.replace(/\s+/g, ' ').trim(), full: k < lines.length - 1 && !l.ended }))
      .filter((l) => l.text);
    if (set.length) out.push({ block: label(b), at: order.get(b), size: parseFloat(getComputedStyle(b).fontSize), lines: set, opened: Boolean(opened) });
  }
  const counted = new Set([...blocks.values()].flat());
  const uncounted = (n) => n.nodeType === Node.TEXT_NODE && /\S/.test(n.data) && !counted.has(n) && !elsewhere(n);
  window.__unjudged = [...(window.__vaultUnread ?? [])]
    .filter(([el]) => [...el.childNodes].some(uncounted) && !el.closest(NOT_SET) && !el.closest(NOT_RUNNING) &&
      !/^(pre|nowrap)/.test(getComputedStyle(el).whiteSpace))
    .map(([el, why]) => [label(el), why]);
  return out;
}
"""
)


# A media query's em is the initial font size, whatever the page sets:
# https://www.w3.org/TR/mediaqueries-4/#units
LENGTH = r"([\d.]+)(px|r?em)\b"
NAMED = re.compile(r"(min|max)-(?:device-)?width\s*:\s*" + LENGTH)
AFTER = re.compile(r"\bwidth\s*(>=|<=|>|<)\s*" + LENGTH)
BEFORE = re.compile(LENGTH + r"\s*(>=|<=|>|<)\s*width\b")
INPUT = re.compile(r"\b(?:any-)?(?:pointer|hover)\b")


def px(n, unit):
    return float(n) * (1 if unit == "px" else 16)


def range_starts(media):
    out = set()
    for text in media:
        for kind, n, unit in NAMED.findall(text):
            v = px(n, unit)
            out.add(math.ceil(v) if kind == "min" else math.floor(v) + 1)
        for op, n, unit in AFTER.findall(text):
            v = px(n, unit)
            out.add(math.ceil(v) if op in (">=", "<") else math.floor(v) + 1)
        for n, unit, op in BEFORE.findall(text):
            v = px(n, unit)
            out.add(math.ceil(v) if op in ("<=", ">") else math.floor(v) + 1)
    return out


def edges(starts):
    return sorted({s for s in starts if NARROWEST < s <= WIDEST})


def widths(starts):
    inner = edges(starts)
    lows = [NARROWEST, *inner]
    highs = [e - 1 for e in inner] + [WIDEST]
    return sorted({w for pair in zip(lows, highs, strict=True) for w in pair})


def judge(blocks, lo, hi):
    counts = [len(line["text"]) for b in blocks for line in b["lines"] if line["full"]]
    out = []
    for b in blocks:
        bad = [
            line["text"]
            for line in b["lines"]
            if len(line["text"]) > hi or (line["full"] and len(line["text"]) < lo)
        ]
        if bad:
            out.append(
                {key: b[key] for key in ("block", "size", "opened")} | {"bad": bad}
            )
    return {
        "lines": len(counts),
        "blocks": sum(any(line["full"] for line in b["lines"]) for b in blocks),
        "range": (min(counts), max(counts)) if counts else None,
        "out": out,
    }


def span(lo, hi):
    return f"{lo}" if lo == hi else f"{lo}–{hi}"


def words(text, n=8):  # guess, #501
    head = " ".join(text.split(" ")[:n])
    return head if head == text else head + " …"


def report(at, breaks, results):
    lines = [
        f"check-measure: {at.url}",
        f"  {conditions.shown_line(at)}",
        f"  range {at.min}–{at.max} characters a line, spaces included",
    ]
    if at.widths:
        lines.append(f"  widths given: {', '.join(str(w) for w in at.widths)}")
    else:
        lines.append(
            f"  breakpoints: {', '.join(f'{e}px' for e in edges(breaks['starts'])) or 'none'}"
        )
        for sheet in breaks["unread"]:
            lines.append(f"  UNREAD stylesheet {sheet}: its breakpoints are unknown")
    for w, r in results:
        state = f"{len(r['out'])} block(s) out of range" if r["out"] else "all in range"
        if r["range"] is None:
            lines.append(
                f"{w}px: no full line of running text"
                + (f" — {state}" if r["out"] else "")
            )
        else:
            lines.append(
                f"{w}px: {span(*r['range'])} characters, {r['lines']} full lines in {r['blocks']} block(s) — {state}"
            )
        for b in r["out"]:
            counts = sorted(len(t) for t in b["bad"])
            lines.append(
                f"  {b['block']} ({b['size']:g}px): {len(b['bad'])} line(s) at {span(counts[0], counts[-1])} characters"
                + (", in a <details> the check opened" if b["opened"] else "")
            )
            for t in b["bad"][:SHOWN]:
                lines.append(f"    {len(t)}: “{words(t)}”")
            if len(b["bad"]) > SHOWN:
                lines.append(f"    and {len(b['bad']) - SHOWN} more")
        lines += [f"  UNREAD {why}" for why in r["unread"]]
    lines += reveal.listed_lines(not_judged_text(results))
    return "\n".join(lines)


def not_judged_text(results):
    unread = {}
    for width, r in results:
        reveal.tally(unread, r["not_judged"], width)
    return reveal.listed(unread)


def body_range():
    with open(os.path.join(HERE, "check-layout.table"), encoding="utf-8") as f:
        [row] = [line for line in f if line.startswith("vault.line-length ")]
    value = records.parse_value("line-length", row.split("|")[2].strip())
    return int(value["body_lo"]), int(value["body_hi"])


def parse(argv):
    low, high = body_range()
    p = argparse.ArgumentParser(
        prog="check-measure.py",
        description="Count the characters on each line of a page's running text, at every breakpoint.",
    )
    p.add_argument("url", help="an http(s) URL, or a local HTML file")
    p.add_argument(
        "--min",
        type=int,
        default=low,
        metavar="N",
        help="the fewest characters a full line may hold; %(default)s, as vault.line-length sets for one column of body text",
    )
    p.add_argument(
        "--max",
        type=int,
        default=high,
        metavar="N",
        help="the most characters a line may hold; %(default)s, as vault.line-length sets for one column of body text",
    )
    p.add_argument(
        "--widths",
        metavar="W,W,…",
        help="the viewport widths in px, in place of the page's breakpoints",
    )
    p.add_argument(
        "--height",
        type=int,
        default=900,
        metavar="PX",
        help="the viewport height; the default is a guess",
    )
    conditions.add_date(p)
    p.add_argument("--wait", metavar="SELECTOR")
    p.add_argument("--timeout", type=int, default=runner.PLAY_TIMEOUT_MS, metavar="MS")
    at = p.parse_args(argv)
    if not 0 < at.min <= at.max:
        p.error(f"--min {at.min} and --max {at.max} make no range")
    if at.widths:
        try:
            at.widths = sorted({int(w) for w in at.widths.split(",")})
        except ValueError:
            p.error(f"--widths wants whole px, e.g. 390,1440 — got {at.widths!r}")
        if at.widths[0] <= 0:
            p.error("--widths wants widths above 0")
    at.url = runner.page_url(p, at.url)
    return at


def read_blocks(page, opened=None):
    blocks = page.evaluate(LINES_JS, opened)
    return blocks, page.evaluate("() => window.__unjudged") + reveal.lost(page, None)


def count(page, lo, hi):
    reveal.through(page)
    conditions.refuse_failed_faces(page)
    blocks, unjudged = read_blocks(page)
    readings, unopened, _ = reveal.read_each_opened(page, read_blocks)
    for more, missed in readings:
        blocks += more
        unjudged += missed
    return judge(blocks, lo, hi) | {"unread": unopened, "not_judged": unjudged}


def run(at):
    with conditions.chromium(at) as browser, contextlib.ExitStack() as opened:
        page_if_phone = {}

        def page_at(width):
            phone = conditions.is_phone(width)
            viewport = {"width": width, "height": at.height}
            if phone not in page_if_phone:
                page = opened.enter_context(
                    reveal.open_watched(
                        browser,
                        at.url,
                        width=width,
                        timeout=at.timeout,
                        viewport=viewport,
                        user_agent=conditions.PLAIN_UA,
                    )
                )
                if at.wait:
                    page.wait_for_selector(at.wait, timeout=at.timeout)
                page_if_phone[phone] = page
            page = page_if_phone[phone]
            page.set_viewport_size(viewport)
            return page

        page = page_at(WIDEST)
        found = page.evaluate(MEDIA_JS)
        media, unread = found["media"], []
        for href in found["unread"]:
            got, missing = sheets.read(page, href, MEDIA_WALK_JS)
            media += [m for each in got for m in each["media"]]
            unread += [m or "an inline sheet" for m in missing]
        breaks = {"starts": range_starts(media), "unread": unread}
        if any(INPUT.search(m) for m in media):
            breaks["starts"].add(conditions.PHONE_MAX + 1)
        results = []
        sweeping = at.widths or widths(breaks["starts"])
        tick = progress.Progress("measure").tick
        for n, w in enumerate(sweeping, 1):
            page = page_at(w)
            page.evaluate(
                "() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(done)))"
            )
            results.append((w, count(page, at.min, at.max)))
            tick(width=(n, len(sweeping)))
        return breaks, results


def main(argv):
    at = parse(argv)
    got, code = runner.run_browser(
        lambda: run(at),
        at.timeout,
        at.url,
        (
            f"cannot measure {at.url}, because this page:",
            "The Measure lens is unjudged.",
        ),
    )
    if code:
        return code
    breaks, results = got
    print(report(at, breaks, results))
    code, why = verdict(at, breaks, results)
    if why:
        print(why)
    return code


def verdict(at, breaks, results):
    if any(r["out"] for _, r in results):
        return 1, None
    if breaks["unread"] and not at.widths:
        return 6, (
            f"The Measure lens is unjudged: {', '.join(breaks['unread'])} went unread, so the widths"
            " between its breakpoints were never rendered; run again with --widths set to both sides"
            " of each of its breakpoints."
        )
    if any(r["unread"] for _, r in results):
        return 6, (
            "The Measure lens is unjudged: a <details> named above could not be read open;"
            " count its lines by hand."
        )
    if not_judged_text(results):
        return 6, (
            "The Measure lens is unjudged: text named above as not judged;"
            " count its lines by hand."
        )
    if all(r["range"] is None for _, r in results):
        return 6, (
            "No running text sets a full line at any width, and none runs over --max: skip the Measure lens, and say so."
        )
    return 0, None


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
