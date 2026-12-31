#!/usr/bin/env python3
"""Reads a rendered page's words, characters, case, number and date formats
against the rule records its table names.

USAGE
  python3 check-text.py <page> --out DIR [--parts FILE] [--part NAME=SELECTOR]…
        [--words FILE]… [--own-case] [--table FILE] [--date YYYY-MM-DD]
        [--timeout MS]

The page loads at conditions.py's phone and desktop widths, and
every text check runs at both. It loads again at desktop width right to
left (conditions.py's direction) for vault.rtl-digit-order, and under each
browser locale vault.locale-numbers and vault.week-hour name. Each text's
locale is its nearest lang attribute's, else the browser's; vault.week-hour
also takes the browser's as the visitor's choice. The checks themselves are
text-checks.py's. scroll-reveal.py scrolls a page that watches its scrolling once through
before each read; text it could not judge is listed as unjudged under every
check.

Text inside code, pre, kbd and samp is code: only vault.code-quotes reads it.
Text in script, style, svg, hidden elements and elements with no size of their
own is read by none; a note, which changes no verdict, names each hidden or
sizeless element whose text went unread at both widths, such as a row the page
shows only on some days: run again with a --date that shows it. Alt, title,
aria-label and placeholder text, and an input button's value, are read as text
of their element; a title as a tooltip. The labels of the page's headings and
controls, those not drawn included, are what vault.label-case reads as names
where a text names one.

THE TABLE, by default check-text.table beside this script, gives each line
as `<record id> | <key> | <value>`; blank lines and lines starting with #
are skipped. Each record id is one check the script holds, and its lines
give every key that check reads: a missing key, an unknown record or key,
or a repeated key is refused before any page loads.

THE WORD LISTS, by default check-text.words beside this script, give a
`[list]` header and one entry a line.

--parts is the building session's parts declaration (design-round §1c); --part
gives one part's selector and wins. vault.offer-end-date reads the part its
table line names. A part declared null, or not named, is one the page has none
of, so the record has no match. --own-case says the project's rules file names
a case other than sentence case: vault.label-case is then not judged.

Each record id's finding is fail where any check misses under any load,
else not judged where it could not be read, else pass where it found
anything to judge, else no match. DIR/text.json holds every finding; an
earlier run's is deleted.

EXITS 0 no miss / 1 a miss / 2 the arguments, the table or the word lists are
wrong / 3 Playwright, its browser, numpy or Pillow is missing / 4 the page did not render in
time / 5 the browser refused the page / 6 a web face the page uses never loaded /
7 a call hung that would never return. Exits 0, 1 and 6 print on stdout; the
rest print on stderr.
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
import textwrap  # noqa: E402

import siblings  # noqa: E402


runner = siblings.load(HERE, "runner.py")
progress = siblings.load(HERE, "progress.py")
answers_file = siblings.load(HERE, "answers-file.py")
probe = siblings.load(HERE, "probe.py")
conditions = siblings.load(HERE, "conditions.py")

checks = siblings.load(HERE, "text-checks.py")
reveal = siblings.load(HERE, "scroll-reveal.py")

TABLE = os.path.join(HERE, "check-text.table")
WORDS = os.path.join(HERE, "check-text.words")
WIDTHS = (conditions.PHONE_WIDTH, conditions.DESKTOP_WIDTH)
HIDDEN_TEXT_MAX = 80  # guess, #928
PAGE, RTL, Load = checks.PAGE, checks.RTL, checks.Load


PRELUDE = r"""
const SKIP = 'script, style, noscript, template, svg, math, textarea, select';
const CODE = 'code, pre, kbd, samp';
const CONTROL = 'button, [role=button], input[type=submit], input[type=button], input[type=reset]';
const HEADING = 'h1, h2, h3, h4, h5, h6, [role=heading]';
const MENU_ITEM = '[role=menuitem], [role=menuitemradio], [role=menuitemcheckbox]';
const LABELLED = `${HEADING}, ${CONTROL}, ${MENU_ITEM}, a[href], [role=link], [role=tab], [role=switch], [role=checkbox],
  [role=radio], input[type=checkbox], input[type=radio], summary, label, legend`;
const boxOf = (el) => {
  while (getComputedStyle(el).display === 'contents') el = el.parentElement;
  return el;
};
const skipsContents = (box) => box.matches('details:not([open])') || getComputedStyle(box).contentVisibility === 'hidden';
const shown = (el) => {
  const box = boxOf(el);
  return box.checkVisibility({ opacityProperty: true }) && getComputedStyle(el).visibility === 'visible'
    && !skipsContents(box);
};
const drawn = (el) => {
  if (!shown(el)) return false;
  const r = boxOf(el).getBoundingClientRect();
  return r.width > 0 && r.height > 0;
};
const place = (el) => {
  const parts = [];
  for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
    if (e.id) { parts.unshift('#' + e.id); break; }
    if (e === document.body) { parts.unshift('body'); break; }
    const tag = e.tagName.toLowerCase();
    const same = [...e.parentElement.children].filter((c) => c.tagName === e.tagName);
    parts.unshift(same.length > 1 ? `${tag}:nth-of-type(${same.indexOf(e) + 1})` : tag);
  }
  return parts.join(' > ');
};
const langOf = (el) => (el.closest('[lang]') || {}).lang || '';
const letterRects = (n) => {
  const range = document.createRange();
  range.setStart(n, n.data.search(/\p{L}/u));
  range.setEnd(n, n.data.search(/\P{L}*$/u));
  return [...range.getClientRects()].filter((r) => r.width > 0 && r.height > 0);
};
const lines = (nodes) => {
  const rows = [];
  const rects = nodes.flatMap(letterRects);
  for (const r of rects.sort((a, b) => a.top - b.top)) {
    const mid = (r.top + r.bottom) / 2;
    if (!rows.some((row) => mid >= row.top && mid <= row.bottom)) rows.push({ top: r.top, bottom: r.bottom });
  }
  return rows.length;
};
const pageText = function* () {
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n; (n = walk.nextNode()); ) {
    const p = n.parentElement;
    if (p && !p.closest(SKIP)) yield [n, p, drawn(p)];
  }
};
"""

READ_JS = (
    "({ fraction, feature, digits }) => {"
    + PRELUDE
    + r"""
  const isCaps = (cs) => cs.textTransform === 'uppercase'
    || ['small-caps', 'all-small-caps', 'petite-caps', 'all-petite-caps', 'unicase'].includes(cs.fontVariantCaps);
  const typedCaps = (text, cs) => cs.textTransform !== 'lowercase' && /\p{Lu}/u.test(text) && !/\p{Ll}/u.test(text);
  const collapseOf = (cs) => cs.whiteSpaceCollapse
    || ({ pre: 'preserve', 'pre-wrap': 'preserve', 'break-spaces': 'break-spaces' }[cs.whiteSpace] ?? 'collapse');
  const blockOf = (el) => {
    for (let e = el; e && e !== document.body; e = e.parentElement) {
      const d = getComputedStyle(e).display;
      if (!['inline', 'contents', 'none'].includes(d)) return e;
    }
    return document.body;
  };
  const kindsOf = (el, text) => {
    const kinds = [];
    if (el.matches(HEADING)) kinds.push('heading');
    const holds = (sel) => !!el.closest(sel)
      || [...el.querySelectorAll(sel)].some((e) => e.textContent.trim() === text);
    if (holds(CONTROL)) kinds.push('button');
    if (holds('a[href]')) kinds.push('link');
    if (el.matches('li')) kinds.push('list-item');
    if (holds(MENU_ITEM)) kinds.push('menu-item');
    if (el.closest('[role=tooltip]')) kinds.push('tooltip');
    return kinds;
  };
  const run = (text, p, cs) => ({
    text, transform: cs.textTransform, caps: isCaps(cs), weight: parseFloat(cs.fontWeight),
    italic: cs.fontStyle !== 'normal', code: !!p.closest(CODE), cite: !!p.closest('cite, q'),
    plain: !!p.closest('time, a[href^="tel:"]'), link: !!p.closest('a[href]'),
  });
  const hiddenRoot = (el) => {
    let root = el;
    while (root.parentElement && root.parentElement !== document.body && !shown(root.parentElement)) root = root.parentElement;
    return root;
  };
  const byBlock = new Map();
  const capsUnits = new Set();
  const fractions = [], rtl = [];
  const fractionRe = feature && new RegExp(fraction, 'g');
  const digitRe = digits && new RegExp(`\\p{Nd}{${digits},}`, 'gu');
  const read = new Set(), hidden = [];
  for (const [n, p, isDrawn] of pageText()) {
    if (n.data.trim()) {
      if (isDrawn) read.add(place(p));
      else hidden.push({ place: place(p), under: place(hiddenRoot(p)), text: n.data.trim().replace(/\s+/g, ' ') });
    }
    if (!isDrawn) continue;
    const block = blockOf(p);
    if (!byBlock.has(block)) byBlock.set(block, []);
    const cs = getComputedStyle(p);
    byBlock.get(block).push(run(n.data, p, cs));
    if (!n.data.trim() || p.closest(CODE)) continue;
    if (/\p{L}/u.test(n.data) && (isCaps(cs) || (typedCaps(n.data, cs) && /\p{Lu}.*\p{Lu}/u.test(n.data)))) capsUnits.add(p);
    for (const m of fractionRe ? n.data.matchAll(fractionRe) : []) {
      const ruler = document.createElement('span');
      ruler.textContent = m[0];
      ruler.style.cssText = 'position:absolute;visibility:hidden;white-space:nowrap;font-variant-numeric:normal';
      p.appendChild(ruler);
      const plain = ruler.getBoundingClientRect().width;
      ruler.style.fontVariantNumeric = feature;
      const set = ruler.getBoundingClientRect().width;
      ruler.remove();
      fractions.push({
        place: place(p), text: m[0], before: n.data.slice(0, m.index), numeric: cs.fontVariantNumeric,
        alone: p.textContent.trim() === m[0], drawsFeature: plain !== set,
      });
    }
    if (digitRe && cs.direction === 'rtl') {
      for (const m of n.data.matchAll(digitRe)) {
        const xs = [...m[0]].map((_, i) => {
          const r = document.createRange();
          r.setStart(n, m.index + i);
          r.setEnd(n, m.index + i + 1);
          return r.getBoundingClientRect().left;
        });
        rtl.push({ place: place(p), text: m[0], reversed: xs.some((x, i) => i && x < xs[i - 1]) });
      }
    }
  }
  const blocks = [];
  for (const [el, runs] of byBlock) {
    const text = runs.map((r) => r.text).join('');
    if (!text.trim()) continue;
    const cs = getComputedStyle(el);
    blocks.push({
      place: place(el), tag: el.tagName.toLowerCase(), kinds: kindsOf(el, text.trim()), lang: langOf(el),
      collapse: collapseOf(cs), weight: parseFloat(cs.fontWeight), italic: cs.fontStyle !== 'normal', runs,
    });
  }
  const ATTRS = [['title', 'tooltip'], ['alt', null], ['aria-label', null], ['placeholder', null], ['value', 'button']];
  for (const el of document.body.querySelectorAll('[title], img[alt], [aria-label], [placeholder], input[value]')) {
    if (el.closest(SKIP + ', ' + CODE) || !drawn(el)) continue;
    const cs = getComputedStyle(el);
    for (const [name, kind] of ATTRS) {
      if (name === 'value' && !el.matches(CONTROL)) continue;
      const v = el.getAttribute(name);
      if (!v || !v.trim()) continue;
      const r = run(v, el, cs);
      if (name !== 'value') Object.assign(r, { transform: 'none', caps: false });
      blocks.push({
        place: `${place(el)} [${name}]`, tag: el.tagName.toLowerCase(), kinds: kind ? [kind] : [], lang: langOf(el),
        collapse: 'collapse', weight: r.weight, italic: r.italic, runs: [r], attr: name,
      });
    }
  }
  const textOf = (el) => {
    const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT);
    let text = '', last = null;
    for (let n; (n = walk.nextNode()); ) {
      if (n.nodeName === 'BR') text += ' ';
      if (n.nodeType !== Node.TEXT_NODE || n.parentElement.closest(SKIP)) continue;
      const block = blockOf(n.parentElement);
      if (last && block !== last) text += ' ';
      text += n.data;
      last = block;
    }
    return text;
  };
  const labels = [];
  for (const el of document.body.querySelectorAll(LABELLED)) {
    if (el.closest(SKIP)) continue;
    const value = el.matches('input') && el.matches(CONTROL) ? el.getAttribute('value') : null;
    const transform = getComputedStyle(el).textTransform;
    for (const [text, drawnAs] of [[textOf(el), transform], [el.getAttribute('aria-label'), 'none'], [value, transform]]) {
      if (text && text.trim()) labels.push({ text, transform: drawnAs, place: place(blockOf(el)) });
    }
  }
  const languageOf = (el) => (langOf(el).match(/^[a-z]{2,3}(?=-|$)/i) || ['en'])[0];
  const capsStretches = (unit) => {
    const stretches = [];
    let open = null, between = '';
    const end = () => { open = null; };
    const read = (n, cs) => {
      if (!/\p{L}/u.test(n.data)) { between += n.data; return; }
      if (n.parentElement.matches('details:not([open])') || !letterRects(n).length) return;
      const styled = isCaps(cs);
      if (!styled && !typedCaps(n.data, cs)) { end(); return; }
      if (!open) {
        open = { text: '', styled: false, nodes: [] };
        between = '';
        stretches.push(open);
      }
      open.text += between + (cs.textTransform === 'uppercase' ? n.data.toLocaleUpperCase(languageOf(n.parentElement)) : n.data);
      open.styled ||= styled;
      open.nodes.push(n);
      between = '';
    };
    const visit = (el) => {
      const cs = getComputedStyle(el);
      if (cs.display !== 'contents' && !el.checkVisibility({ opacityProperty: true })) return;
      if (el.tagName === 'BR') { between += ' '; return; }
      const block = !/inline|ruby|contents/.test(cs.display);
      if (block) end();
      for (const n of el.matches(SKIP) ? [] : el.childNodes) {
        if (n.nodeType === Node.ELEMENT_NODE) visit(n);
        else if (n.nodeType === Node.TEXT_NODE && cs.visibility === 'visible') read(n, cs);
      }
      if (block) end();
    };
    visit(unit);
    return stretches;
  };
  const caps = [...capsUnits]
    .filter((el) => { for (let e = el.parentElement; e; e = e.parentElement) if (capsUnits.has(e)) return false; return true; })
    .flatMap((el) => capsStretches(el).map(({ text, styled, nodes }) => ({ place: place(el), text, styled, lines: lines(nodes) })));
  const calendars = [];
  const weekdays = new Map();
  const daysOf = (lang) => {
    if (!weekdays.has(lang)) {
      const names = new Map();
      for (const style of ['long', 'short']) {
        const f = new Intl.DateTimeFormat(lang || undefined, { weekday: style, timeZone: 'UTC' });
        for (let d = 1; d <= 7; d++) names.set(f.format(new Date(Date.UTC(2024, 0, d))).toLocaleLowerCase().replace(/\.$/, ''), d);
      }
      weekdays.set(lang, names);
    }
    return weekdays.get(lang);
  };
  for (const el of document.body.querySelectorAll('*')) {
    if (el.children.length < 7 || el.closest(SKIP) || !drawn(el)) continue;
    const lang = langOf(el);
    const names = daysOf(lang);
    const days = [...el.children].slice(0, 7).map((c) => names.get(c.textContent.trim().toLocaleLowerCase().replace(/\.$/, '')));
    if (days.some((d) => !d) || days.some((d, i) => i && d !== (days[i - 1] % 7) + 1)) continue;
    calendars.push({ place: place(el), lang, first: days[0] });
  }
  const info = (tag) => {
    const loc = new Intl.Locale(tag);
    const week = loc.getWeekInfo ? loc.getWeekInfo() : loc.weekInfo;
    const cycles = loc.getHourCycles ? loc.getHourCycles() : loc.hourCycles;
    const parts = new Intl.NumberFormat(loc.toString()).formatToParts(1234567.5);
    return {
      tag: loc.toString(),
      region: loc.region || null,
      firstDay: week ? week.firstDay : null,
      hourCycle: (cycles && cycles[0]) || new Intl.DateTimeFormat(loc.toString(), { hour: 'numeric' }).resolvedOptions().hourCycle || null,
      group: (parts.find((x) => x.type === 'group') || {}).value ?? null,
      decimal: (parts.find((x) => x.type === 'decimal') || {}).value ?? null,
    };
  };
  const safe = (tag) => { try { return info(tag); } catch { return null; } };
  const browser = safe(navigator.language.split('@')[0]);
  const locales = {};
  for (const lang of new Set([...blocks.map((b) => b.lang), ...calendars.map((c) => c.lang)])) {
    locales[lang] = lang ? safe(lang) : browser;
  }
  return { blocks, labels, caps, fractions, rtl, calendars, locales, browser, read: [...read], hidden };
}
"""
)

FORMAT_JS = """(asks) => asks.map(([tag, digits]) => new Intl.NumberFormat(tag).format(BigInt(digits)))"""

PART_JS = (
    "(selector) => {"
    + PRELUDE
    + r"""
  return [...document.querySelectorAll(selector)].filter(drawn).map((el) => {
    const lang = langOf(el) || undefined;
    const months = [];
    for (const style of ['long', 'short']) {
      const f = new Intl.DateTimeFormat(lang, { month: style, timeZone: 'UTC' });
      for (let m = 0; m < 12; m++) months.push(f.format(new Date(Date.UTC(2024, m, 15))).replace(/\.$/, ''));
    }
    return { place: place(el), text: el.innerText, months };
  });
}
"""
)


def read_page(page, values):
    return page.evaluate(
        READ_JS,
        {
            "fraction": checks.FRACTION,
            "feature": values.get("vault.fractions", {}).get("feature"),
            "digits": int(values.get("vault.rtl-digit-order", {}).get("digits", 0)),
        },
    )


def sweep(browser, url, *, values, words, parts, timeout):
    loads = []

    def one(condition, width, **given):
        with conditions.open_page(
            browser,
            url,
            width=width,
            timeout=timeout,
            init_scripts=(reveal.WATCH_JS,),
            **given,
        ) as page:
            reveal.settle_revealed(page)
            data = read_page(page, values)
            data["unread"] = reveal.unread_texts(page)
            if condition.startswith("locale="):
                asks = sorted(
                    {
                        (loc["tag"], "".join(shape[0]))
                        for _, _, _, shape, loc in checks.number_tokens(
                            Load(condition, width, data)
                        )
                    }
                )
                data["formatted"] = (
                    dict(
                        zip(
                            asks,
                            page.evaluate(FORMAT_JS, [list(a) for a in asks]),
                            strict=True,
                        )
                    )
                    if asks
                    else {}
                )
            if (
                condition == PAGE
                and width == conditions.DESKTOP_WIDTH
                and "vault.offer-end-date" in values
            ):
                data["offer"] = read_offer(page, values["vault.offer-end-date"], parts)
            loads.append(Load(condition, width, data))

    plan = [(PAGE, width, {}) for width in WIDTHS]
    if "vault.rtl-digit-order" in values:
        plan.append((RTL, conditions.DESKTOP_WIDTH, {"direction": "rtl"}))
    locales = []
    for rid in ("vault.locale-numbers", "vault.week-hour"):
        for tag in values.get(rid, {}).get("locales", "").split():
            if tag not in locales:
                locales.append(tag)
    plan += [
        (f"locale={tag}", conditions.DESKTOP_WIDTH, {"locale": tag}) for tag in locales
    ]
    tick = progress.Progress("text").tick
    for n, (condition, width, given) in enumerate(plan, 1):
        one(condition, width, **given)
        tick(load=(n, len(plan)))
    return loads


def read_offer(page, v, parts):
    name = v["part"]
    if name not in parts:
        return None
    first = page.evaluate(PART_JS, parts[name])
    if not first:
        return f"the part {name}'s selector {parts[name]} selects nothing drawn"
    page.wait_for_timeout(int(v["watch"][:-2]))
    later = page.evaluate(PART_JS, parts[name])
    for x, y in zip(first, later, strict=True):
        x["later"] = y["text"]
    return first


def never_read(loads):
    pages = [load.data for load in loads if load.condition == PAGE]
    read = {place for data in pages for place in data["read"]}
    left_out = {}
    for data in pages:
        for h in data["hidden"]:
            if h["place"] not in read:
                texts = left_out.setdefault(h["under"], [])
                if h["text"] not in texts:
                    texts.append(h["text"])
    return [{"place": at, "text": " ".join(texts)} for at, texts in left_out.items()]


def hidden_note(hidden):
    if not hidden:
        return []
    return [
        "note: hidden or without a size of its own at every width, so its text went unread:",
        *(
            f"  {h['place']} “{textwrap.shorten(h['text'], HIDDEN_TEXT_MAX, placeholder=' …')}”"
            for h in hidden
        ),
    ]


def report(url, found):
    lines = [f"check-text: {url}"]
    for f in found:
        lines.append(f"{f['id']}: {f['answer']}")
        for m in f["misses"]:
            text = f" “{m['text']}”" if m["text"] else ""
            lines.append(f"  - {', '.join(m['under'])} {m['place']}: {m['what']}{text}")
        for m in f["unjudged"]:
            lines.append(f"  ? {m['place']} {m['what']}".replace("  ?  ", "  ? "))
    return "\n".join(lines)


def parse_args(argv):
    p = argparse.ArgumentParser(
        prog="check-text.py",
        description="Read a page's words, characters, case and number formats against the text records.",
    )
    p.add_argument("url", help="an http(s) URL, or a local HTML file")
    p.add_argument("--out", required=True, metavar="DIR", help="where text.json goes")
    probe.part_arguments(p)
    p.add_argument(
        "--words",
        action="append",
        default=[],
        metavar="FILE",
        help="a project's word lists, added to the vault's",
    )
    p.add_argument(
        "--own-case",
        action="store_true",
        help="the project's rules file names a case other than sentence case",
    )
    p.add_argument("--table", default=TABLE, metavar="FILE", help="the rule table")
    p.add_argument(
        "--timeout",
        type=int,
        default=runner.LOAD_TIMEOUT_MS,
        metavar="MS",
        help="for each load",
    )
    conditions.add_date(p)
    at = p.parse_args(argv)
    at.parts, _ = probe.part_options(p, at)
    try:
        with open(at.table, encoding="utf8") as fh:
            at.values = checks.parse_table(fh.read())
        with open(WORDS, encoding="utf8") as fh:
            at.lists = checks.parse_words(fh.read())
        for path in at.words:
            with open(path, encoding="utf8") as fh:
                checks.parse_words(fh.read(), at.lists, path)
    except OSError as exc:
        p.error(f"cannot read {exc.filename}: {exc.strerror}")
    except (checks.TableError, checks.WordsError) as exc:
        p.error(str(exc))
    at.url = runner.page_url(p, at.url)
    return p, at


def main(argv):
    _, at = parse_args(argv)
    when, json_path = answers_file.start(at.out, "text.json")

    def run():
        with conditions.chromium(at) as browser:
            return sweep(
                browser,
                at.url,
                values=at.values,
                words=at.lists,
                parts=at.parts,
                timeout=at.timeout,
            )

    loads, code_ = runner.run_browser(
        run, at.timeout, at.url, conditions.cannot_check(at.url)
    )
    if code_:
        return code_
    unjudged = (
        {"vault.label-case": "the project's rules file names its own case"}
        if at.own_case
        else {}
    )
    found = checks.findings(
        at.values, loads, at.lists, conditions.DESKTOP_WIDTH, unjudged=unjudged
    )
    hidden = never_read(loads)
    answers_file.write(
        json_path,
        at.url,
        when,
        parts=at.parts,
        answers={f["id"]: f["answer"] for f in found},
        findings=found,
        hidden=hidden,
    )
    print("\n".join([report(at.url, found), *hidden_note(hidden)]))
    print(conditions.shown_line(at))
    return 1 if any(f["misses"] for f in found) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
