#!/usr/bin/env python3
"""Answers the rule records whose answer is a computed style, an authored
declaration or a font face's descriptor, one table line or more per record,
through probe.py.

USAGE
  python3 check-style.py <page> --out DIR [--table FILE] [--parts FILE]
        [--part NAME=SELECTOR]… [--brief KEY=VALUE]… [--step PX]
        [--devices LOW-HIGH] [--widths LOW-HIGH] [--one-page] [--jobs N]
        [--date YYYY-MM-DD] [--timeout MS]

THE TABLE, by default check-style.table beside this script, holds probe.py's
lines in blocks. A block runs from its
header to the next header or `end`; lines before any header run on the
page as it loads:

  under COND…        under conditions.py's conditions: scheme=light or
                     scheme=dark, forced_colours, print, rtl, locale=TAG,
                     pointer=coarse or pointer=fine, block=image, script or
                     font
  under each scheme  as the page loads, then under scheme=dark
  at LOW-HIGH        only at the sweep's widths from LOW to HIGH px
  across pages       on every page the page's links reach on its site
                     (check-cross.py's crawl), each read once at
                     ACROSS_WIDTH; a distinct read counts its values across
                     every page together, and a miss names a page for each.
                     --one-page reads only the page given, for a round that
                     judges one page; style.json's "across_pages" says which,
                     "site" or "page"
  compare A B        each line's MUST is `same`: every element's value
                     under condition A equals its value under B, at each
                     width
  type sizes         lines of record id | check | value, read off the text
                     the page draws at PHONE_WIDTH and DESKTOP_WIDTH, or the
                     nearest --devices holds, logos and text inside images
                     aside:
                       site-sizes <= N       distinct text sizes at one width
                                             on every page the links reach,
                                             or on the page with --one-page
                       screen-sizes <= N     distinct text sizes in any one
                                             screen of the page
                       heading-order         each heading is larger than the
                                             ones under it, or as large and
                                             heavier, and no smaller than the
                                             text it heads; a hero's or
                                             banner's largest heading aside
                       largest <= Npx        no text of more than one word is
                                             over N px
                       span <= N             the largest size is N times the
                                             smallest at most, single words
                                             and numerals aside
                       body-growth between A and B
                                             desktop body size over phone's
                       heading-shrink > N x body
                                             each heading over N times the
                                             body at desktop width is smaller
                                             on a phone, the largest reduced
                                             most and none passing a larger
                                             one. Where every such heading
                                             keeps one size, --brief kind=app
                                             leaves the record out, and with
                                             no kind= it is not judged
  when KEY=VALUE     only where --brief gives KEY that value; where --brief
                     gives KEY none, the block's records are not judged

`define $NAME = TEXT` lines name text the lines below use as $NAME.

Text a page reveals on scroll is judged, listed as not judged or left out, in
every block, as probe.py says. A linked page that never ends as it is scrolled is
listed as not read.

Each record id's finding is fail where any line misses in any block, else
not judged where any could not be compared, else pass, else no match. DIR/style.json
holds every finding; an earlier run's is deleted. --devices and --widths narrow
the sweep as check-layout.py's do: a sweep with a step over 5 px, or not over
the whole device range, prints NOT A GATING SWEEP.

EXITS 0 no miss / 1 a miss (each printed) / 2 the arguments, the table or a
selector is wrong / 3 Playwright, its browser, numpy or Pillow is missing / 4 the page did not
render in time / 5 the browser refused the page / 6 a web face the page uses never
loaded, or the page never ends as it is scrolled / 7 a call hung that would never return. Exits 0, 1 and 6 print on stdout;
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
import contextlib  # noqa: E402
import functools  # noqa: E402
import re  # noqa: E402

import siblings  # noqa: E402


probe = siblings.load(HERE, "probe.py")
reveal = siblings.load(HERE, "scroll-reveal.py")
cross = siblings.load(HERE, "check-cross.py")
type_sizes = siblings.load(HERE, "type-sizes.py")
conditions = siblings.load(HERE, "conditions.py")
rule_table = siblings.load(HERE, "rule-table.py")
layout = probe.layout
runner = siblings.load(HERE, "runner.py")
answers_file = siblings.load(HERE, "answers-file.py")
progress = siblings.load(HERE, "progress.py")

TABLE = os.path.join(HERE, "check-style.table")
ACROSS_WIDTH = conditions.DESKTOP_WIDTH
SAME = "same"
TYPE_SIZES = "type sizes"
EACH_SCHEME = "under each scheme"
DEFAULT = "page as it loads"

Block = collections.namedtuple("Block", "kind header given span brief compare rules")
Reader = collections.namedtuple("Reader", "block given side span")


TableError = rule_table.TableError


def parse(text):
    names, blocks = {}, []
    current = [_block("plain", DEFAULT)]
    pending = []

    def close():
        nonlocal pending
        if pending:
            blocks.extend(b._replace(rules=_rules(pending, b)) for b in current)
        pending = []

    for n, line in rule_table.lines(text):
        try:
            m = re.fullmatch(r"define\s+\$([\w-]+)\s*=\s*(.+)", line)
            headers = None if m else _headers(line)
            if m:
                names[m[1]] = _expand(m[2].strip(), names)
            elif headers is None:
                pending.append((n, _expand(line, names)))
        except TableError as exc:
            raise TableError(f"line {n}: {exc}: {line}") from None
        if headers is not None:
            close()
            current = headers
    close()
    if not blocks:
        raise TableError("the table holds no rule")
    return blocks


def _block(kind, header, **fields):
    base = {"given": {}, "span": None, "brief": None, "compare": None, "rules": []}
    return Block(kind, header, **{**base, **fields})


def _headers(line):
    if line == EACH_SCHEME:
        return [_header("end"), _header("under scheme=dark")]
    header = _header(line)
    return None if header is None else [header]


def _header(line):
    if line == "end":
        return _block("plain", DEFAULT)
    if line == "across pages":
        return _block("across", line)
    if line == TYPE_SIZES:
        return _block("sizes", line)
    word, _, rest = line.partition(" ")
    if word == "under" and rest:
        return _block("plain", line, given=_conditions(rest))
    if word == "at":
        m = re.fullmatch(r"(\d+)-(\d+)", rest)
        if not m or int(m[1]) > int(m[2]):
            raise TableError("at wants LOW-HIGH in px")
        return _block("plain", line, span=(int(m[1]), int(m[2])))
    if word == "compare":
        sides = rest.split()
        if len(sides) != 2:
            raise TableError(
                "compare wants two conditions, e.g. scheme=light scheme=dark"
            )
        return _block("compare", line, compare=tuple(_conditions(s) for s in sides))
    if word == "when":
        key, eq, value = rest.partition("=")
        if not eq or not key.strip() or not value.strip():
            raise TableError("when wants KEY=VALUE")
        return _block("plain", line, brief=(key.strip(), value.strip()))
    return None


FLAGGED = {
    "forced_colours": {"forced_colours": True},
    "print": {"print_media": True},
    "rtl": {"direction": "rtl"},
}


def _conditions(text):
    given = {}
    for word in text.split():
        key, eq, value = word.partition("=")
        if word in FLAGGED:
            given |= FLAGGED[word]
        elif key in ("scheme", "locale", "pointer") and value:
            given[key] = value
        elif key == "block" and value in conditions.BLOCKABLE:
            given["block"] = (value,)
        else:
            raise TableError(
                f"{word!r} is no condition: scheme=, forced_colours, print, rtl, locale=, pointer=, block="
            )
    with contextlib.suppress(KeyError):
        conditions.one_of("scheme", given["scheme"], conditions.SCHEMES)
    with contextlib.suppress(KeyError):
        conditions.one_of("pointer", given["pointer"], conditions.POINTERS)
    return given


def _expand(line, names):
    for name in sorted(names, key=len, reverse=True):
        line = line.replace(f"${name}", names[name])
    left = re.search(r"\$[\w-]+", line)
    if left:
        raise TableError(f"{left[0]} is not defined above")
    return line


def _rules(pending, block):
    if block.kind == "sizes":
        return [_size_line(n, line) for n, line in pending]
    out = []
    for n, line in pending:
        if block.kind == "compare":
            head, sep, must = line.rpartition(probe.SEP)
            if not sep or must.strip() != SAME:
                raise TableError(f"line {n}: a compare line's MUST is {SAME}: {line}")
            line = f"{head}{probe.SEP}present"
        try:
            rule = probe.parse(line)[0]
        except probe.TableError as exc:
            raise TableError(f"line {n}: {str(exc).removeprefix('line 1: ')}") from None
        if block.kind in ("across", "compare") and rule.must.ref:
            raise TableError(
                f"line {n}: {block.header} pools values, so its MUST cannot compare with a read: {line}"
            )
        out.append(
            rule._replace(
                line=line if block.kind != "compare" else f"{head}{probe.SEP}{SAME}"
            )
        )
    return out


def _size_line(n, line):
    try:
        return rule_table.parse(line, type_sizes.CHECKS, type_sizes.value_of)[0]
    except TableError as exc:
        raise TableError(f"line {n}: {str(exc).removeprefix('line 1: ')}") from None


def plan(blocks, *, widths, brief):
    out, groups, across = {}, {}, []
    for block in blocks:
        if block.brief:
            key, value = block.brief
            if key not in brief:
                out[id(block)] = _unbriefed(block, key)
                continue
            if brief[key] != value:
                continue
        if block.kind in ("across", "sizes"):
            across.append(block)
            continue
        span = [w for w in widths if _within(block, w)]
        if not span:
            continue
        for side, given in enumerate(block.compare or (block.given,)):
            key = tuple(sorted({"scheme": conditions.SCHEME_UNSET, **given}.items()))
            groups.setdefault(key, []).append(Reader(block, given, side, span))
    return out, list(groups.values()), across


def run(
    browser,
    url,
    blocks,
    *,
    widths,
    heights,
    parts,
    brief,
    timeout,
    jobs=1,
    one_page=False,
    devices=(conditions.LOW, conditions.HIGH),
):
    out, groups, across = plan(blocks, widths=widths, brief=brief)
    tick = progress.Progress("style").tick
    total = len(groups) + len(across)
    sweeps = [
        probe.Sweep(
            [w for w in widths if any(w in r.span for r in readers)],
            readers[0].given,
            functools.partial(_read, readers, parts),
        )
        for readers in groups
    ]
    swept_all, looping = probe.sweep_all(
        browser,
        url,
        sweeps,
        heights=heights,
        timeout=timeout,
        tick=lambda sweep, width: tick(block=(sweep[0], total), width=width),
        jobs=jobs,
    )
    sides = collections.defaultdict(dict)
    for readers, swept in zip(groups, swept_all, strict=True):
        for n, reader in enumerate(readers):
            sides[id(reader.block)][reader.side] = [
                (width, got[n]) for width, got in swept if n in got
            ]
    for done, block in enumerate(across, len(groups) + 1):
        if block.kind == "sizes":
            out[id(block)] = _sizes(
                browser,
                url,
                block,
                parts=parts,
                brief=brief,
                timeout=timeout,
                one_page=one_page,
                devices=devices,
            )
        else:
            out[id(block)] = _across(
                browser, url, block, parts=parts, timeout=timeout, one_page=one_page
            )
        tick(block=(done, total))
    for block in blocks:
        if id(block) in sides:
            got = sides[id(block)]
            out[id(block)] = (
                _compared(block, got[0], got[1])
                if block.compare
                else probe.findings(block.rules, got[0])
            )
    return [(b, out[id(b)]) for b in blocks if id(b) in out], looping


def _within(block, width):
    return not block.span or block.span[0] <= width <= block.span[1]


def _read(readers, parts, page, width):
    here = {n: r.block for n, r in enumerate(readers) if width in r.span}
    rows = probe.Rows(page, [rule for b in here.values() for rule in b.rules], parts)
    return {
        n: rows.values(b.rules) if b.compare else probe.unpassed(rows.results(b.rules))
        for n, b in here.items()
    }


def _finding(rid):
    return {"id": rid, "answer": "no match", "misses": [], "unjudged": []}


def _unbriefed(block, key):
    out = {}
    for rule in block.rules:
        f = out.setdefault(rule.id, _finding(rule.id))
        f["answer"] = "not judged"
        f["unjudged"].append(
            {
                "line": rule.line,
                "read": rule.read.text,
                "subject": "the brief",
                "value": None,
                "why": f"--brief gives no {key}",
                "from": None,
                "to": None,
            }
        )
    return list(out.values())


def _held(rule, subject, value, why, *, at):
    return _entry(subject, value, why, line=rule.line, read=rule.read.text, at=at)


def _sized(line, subject, value, why, *, at):
    return _entry(subject, value, why, line=line.text, read=line.check, at=at)


def _entry(subject, value, why, *, line, read, at):
    return {
        "line": line,
        "read": read,
        "subject": subject,
        "value": value,
        "why": why,
        "from": at,
        "to": at,
    }


def _across(browser, url, block, *, parts, timeout, one_page):

    def read(page):
        reveal.through(page)
        return probe.values(page, block.rules, parts)

    pages, unread = cross.crawl(
        browser,
        url,
        read=read,
        timeout=timeout,
        follow=not one_page,
        init_scripts=(reveal.WATCH_JS,),
        viewport={"width": ACROSS_WIDTH, "height": conditions.HEIGHTS[-1]},
    )
    out = {}
    for n, rule in enumerate(block.rules):
        f = out.setdefault(rule.id, _finding(rule.id))
        pooled = collections.defaultdict(dict)
        judged = False
        for page_url, got in cross.readings(pages, next(iter(pages))).items():
            for subject, group, value, why, withheld in got[n]:
                judged = True
                where = f"{subject} on {page_url}"
                if rule.read.distinct and not withheld:
                    if not why and value is not None and value not in rule.read.excepts:
                        pooled[group].setdefault(value, page_url)
                    continue
                if why:
                    f["unjudged"].append(
                        _held(rule, where, value, why, at=ACROSS_WIDTH)
                    )
                    continue
                s = probe.meet(rule, where, value)
                if s.verdict != "pass":
                    f["misses" if s.verdict == "miss" else "unjudged"].append(
                        _held(rule, where, value, s.why, at=ACROSS_WIDTH)
                    )
        for group, found in pooled.items():
            over = f"{len(pages)} page{'' if len(pages) == 1 else 's'}"
            s = probe.meet_distinct(rule, f"{group} across {over}", found)
            if s.verdict != "pass":
                f["misses"].append(
                    _held(rule, s.subject, len(found), s.why, at=ACROSS_WIDTH)
                )
        f["unjudged"] += [
            _held(rule, page, None, f"not read: {why}", at=ACROSS_WIDTH)
            for page, why in unread
        ]
        if judged:
            f["_judged"] = True
    return _answered(out)


def _sizes(browser, url, block, *, parts, brief, timeout, one_page, devices):
    low, high = devices
    reads, homes = {}, {}

    def read(page):
        reveal.through(page)
        got = type_sizes.read(page, hero=parts.get("hero"), logo=parts.get("logo"))
        return {**got, "unread": reveal.unread_texts(page)}

    out = {line.id: _finding(line.id) for line in block.rules}
    for want in (conditions.PHONE_WIDTH, conditions.DESKTOP_WIDTH):
        width = min(max(want, low), high)
        if width in reads:
            continue
        pages, unread = cross.crawl(
            browser,
            url,
            read=read,
            timeout=timeout,
            follow=not one_page,
            init_scripts=(reveal.WATCH_JS,),
            viewport={
                "width": width,
                "height": conditions.height_at(width, conditions.HEIGHTS),
            },
            **conditions.device(width),
        )
        homes[width] = next(iter(pages))
        reads[width] = cross.readings(pages, homes[width])
        for line in block.rules:
            if line.check == "site-sizes":
                out[line.id]["unjudged"] += [
                    _sized(line, page, None, f"not read: {why}", at=width)
                    for page, why in unread
                ]
            for page, got in reads[width].items():
                if page == homes[width] or line.check == "site-sizes":
                    out[line.id]["unjudged"] += [
                        _sized(line, f"{subject} on {page}", None, why, at=width)
                        for subject, why in got["unread"]
                    ]
    for got in type_sizes.judge(block.rules, reads, homes=homes, brief=brief):
        f = out[got.line.id]
        if got.verdict != "unjudged":
            f["_judged"] = True
        if got.verdict != "pass":
            f["misses" if got.verdict == "miss" else "unjudged"].append(
                _sized(got.line, got.subject, got.value, got.why, at=got.width)
            )
    return _answered(out)


def _compared(block, one, other):
    out = {}
    names = [" ".join(f"{k}={v}" for k, v in g.items()) for g in block.compare]
    for (width, first), (_, second) in zip(one, other, strict=True):
        for n, rule in enumerate(block.rules):
            f = out.setdefault(rule.id, _finding(rule.id))
            under = collections.defaultdict(list)
            for b in second[n]:
                under[b.subject].append(b)
            for a in first[n]:
                f["_judged"] = True
                b = under[a.subject].pop(0) if under[a.subject] else None
                if b is None and not a.unread:
                    why = f"{a.value} under {names[0]}, absent under {names[1]}"
                    f["misses"].append(_held(rule, a.subject, a.value, why, at=width))
                elif b is None or a.why or b.why:
                    f["unjudged"].append(
                        _held(rule, a.subject, a.value, a.why or b.why, at=width)
                    )
                elif probe.plain(a.value) != probe.plain(b.value):
                    why = f"{a.value} under {names[0]}, {b.value} under {names[1]}"
                    f["misses"].append(_held(rule, a.subject, a.value, why, at=width))
            for rest in under.values():
                for b in rest:
                    f["_judged"] = True
                    why = (
                        b.why
                        if b.unread
                        else f"absent under {names[0]}, {b.value} under {names[1]}"
                    )
                    f["unjudged" if b.unread else "misses"].append(
                        _held(rule, b.subject, b.value, why, at=width)
                    )
    return _answered(out)


def _answered(out):
    for f in out.values():
        judged = f.pop("_judged", False)
        f["answer"] = rule_table.answer(
            misses=f["misses"], unjudged=f["unjudged"], judged=judged
        )
    return list(out.values())


def merged(ran):
    out = {}
    for block, found in ran:
        for f in found:
            m = out.setdefault(f["id"], _finding(f["id"]))
            for bucket in ("misses", "unjudged"):
                m[bucket] += [{**held, "block": block.header} for held in f[bucket]]
            m["answer"] = max(m["answer"], f["answer"], key=rule_table.ANSWERS.index)
    return list(out.values())


def for_every(ids, found):
    by_id = {f["id"]: f for f in found}
    return [by_id.get(i) or _finding(i) for i in ids]


def report(at, widths, found, *, looping, json_path):
    lines = [
        f"check-style: {at.url}",
        f"read {sum(len(b.rules) for b in at.blocks)} rule line(s) for {len(found)} record(s) at {len(widths)} widths, {at.span[0]}–{at.span[1]} px every {at.step} px",
    ]
    if any(b.kind == "across" for b in at.blocks):
        lines.append(
            "across pages: only the page given (--one-page)"
            if at.one_page
            else "across pages: every page the page's links reach"
        )
    note = layout.not_gating(at)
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
                widths_at = (
                    layout.span(held) if held["from"] is not None else "the brief"
                )
                lines.append(
                    f"  {title}, {held['block']}, {widths_at}: {held['subject']} {held['read']} {probe.shown(held['value'])}: {held['why']}"
                )
    lines.append(f"every finding: {json_path}")
    return "\n".join(lines)


def parse_args(argv):
    p = argparse.ArgumentParser(
        prog="check-style.py",
        description="Answer the computed-style rule records on a page, one finding per record id.",
    )
    p.add_argument("--table", default=TABLE, metavar="FILE", help="the rule table")
    probe.page_arguments(p, "style.json")
    p.add_argument(
        "--brief",
        dest="brief_given",
        action="append",
        default=[],
        metavar="KEY=VALUE",
        help="a fact the brief states, for when blocks: energy=calm",
    )
    p.add_argument(
        "--one-page",
        action="store_true",
        help="read only the page given in the across pages blocks, not the pages it links",
    )
    conditions.add_date(p)
    at = p.parse_args(argv)
    probe.page_options(p, at)
    at.heights = conditions.HEIGHTS
    at.brief = {}
    for given in at.brief_given:
        key, eq, value = given.partition("=")
        if not eq or not key.strip() or not value.strip():
            p.error(f"--brief wants KEY=VALUE, got {given!r}")
        at.brief[key.strip()] = value.strip()
    try:
        with open(at.table, encoding="utf8") as fh:
            at.blocks = parse(fh.read())
    except OSError as exc:
        p.error(f"cannot read --table {at.table}: {exc.strerror}")
    except TableError as exc:
        p.error(f"--table {at.table}: {exc}")
    at.rules = [r for b in at.blocks for r in b.rules]
    at.url = runner.page_url(p, at.url)
    return p, at


def main(argv):
    p, at = parse_args(argv)
    when, json_path = answers_file.start(at.out, "style.json")
    widths = layout.sweep_widths(at.step, *at.span)
    blocks = [without(b, at.parts) for b in at.blocks]

    def go():
        with conditions.chromium(at) as browser:
            return run(
                browser,
                at.url,
                [b for b in blocks if b.rules],
                widths=widths,
                heights=at.heights,
                parts=at.parts,
                brief=at.brief,
                timeout=at.timeout,
                jobs=at.jobs,
                one_page=at.one_page,
                devices=at.devices,
            )

    try:
        got, code = runner.run_browser(
            go, at.timeout, at.url, conditions.cannot_check(at.url)
        )
    except probe.ProbeError as exc:
        p.print_usage(sys.stderr)
        print(f"check-style.py: error: {exc}", file=sys.stderr)
        return 2
    if code:
        return code
    ran, looping = got
    found = for_every(list(dict.fromkeys(r.id for r in at.rules)), merged(ran))
    answers_file.write(
        json_path,
        at.url,
        when,
        gating=layout.gating(at),
        step=at.step,
        devices=at.devices,
        span=at.span,
        parts=at.parts,
        brief=at.brief,
        across_pages="page" if at.one_page else "site",
        looping_animations=looping,
        answers={f["id"]: f["answer"] for f in found},
        findings=found,
    )
    print(report(at, widths, found, looping=looping, json_path=json_path))
    print(conditions.shown_line(at))
    return 1 if any(f["misses"] for f in found) else 0


# #274
def without(block, parts):
    if block.kind == "sizes":
        return block

    def reads(rule):
        named = {rule.select.value} if rule.select.source == "part" else set()
        if (
            rule.must.ref
            and rule.must.ref.select
            and rule.must.ref.select.source == "part"
        ):
            named.add(rule.must.ref.select.value)
        return named

    return block._replace(rules=[r for r in block.rules if reads(r) <= set(parts)])


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
