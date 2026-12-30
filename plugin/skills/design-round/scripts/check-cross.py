#!/usr/bin/env python3
"""USAGE
  python3 check-cross.py <home page> --out DIR [--flow URL]… [--form SELECTOR]
        [--table FILE] [--date YYYY-MM-DD] [--timeout MS]

The home page is a URL or a local HTML file. From it the probe follows every
link to a page on the same site, an http(s) page on the same origin or a
local file in the home page's folder or below it, and reads each page it
reaches. A page that will not load is listed and not read; a link to a
download is no page.

Each --flow names a flow's first step. The probe fills that step's form with
valid values (drive-form.py), submits it, and on the step it reaches reads
every field. It then presses the browser's Back button and reads the step it
left, presses Forward, and goes on, until a step has no form, a submit does
not move on, or a step comes round again. A submit that reaches a page with
no form ends the flow, and Back is not pressed after it. That submit is
really sent, so run the probe on a candidate, never a live site. --form
names the form on every step, by a CSS selector; without it each step's
first <form> is driven. A flow's steps are exempt from the multiple-ways
line.

THE TABLE, by default check-cross.table beside this script, gives each line
as fields split by " | ": the record id, the check, and the value it reads,
where it reads one. Blank lines and lines starting with # are skipped.

  phone <device>      each page loaded as Playwright's <device> ends on the
                      same URL as on a desktop, and names no separate mobile
                      page (a link rel=alternate with a media query)
  order               each navigation repeated on another page keeps the
                      items both share in the same relative order there, an
                      item being a link's text and target
  ways >= N           on a site of more than one page, counting a page that
                      would not load and each step of a flow, and counting
                      an app routed by URL fragment as the one page it is,
                      each page outside a flow is reached in N or more
                      ways: navigation (a link to it in the site's own
                      navigation on another page), links (any other link to
                      it on another page, one in a list of related pages or
                      a section's own menu included), search (the site has a
                      search: role=search, <search> or a search field). The
                      site's navigation is each block of links in a nav,
                      header or footer that is on the home page, or repeats
                      on more than half of the other pages, or is on a
                      site with no third page to compare, and every
                      breadcrumb trail there, known by its label or
                      BreadcrumbList data, a JSON-LD list naming each of its
                      links but the home page. A nav or a list is a block of
                      its own. A block is on another page where it pairs with
                      one there: the two share more than half of their
                      combined targets, as they stand or with each page's own
                      address added to its block, and each block pairs once,
                      the two sharing most first
  home-hub pages <= N on a site of N pages or fewer whose home page links
                      every other page, a page that links back to the home
                      page passes the ways line on the home-hub line's own
                      record however many ways it has, and so does the home
                      page once every other page outside a flow, a page that
                      would not load included, links back to it; a home-hub
                      line on a record with no ways line is refused
  body-size           running body text is one size on every page read, by
                      each page's commonest, and on every slide of a carousel
                      (slides marked by aria-roledescription, or the children
                      of a container that snaps sideways), at the crawl's
                      one width; a link answered by an HTTP error is no page
  back                in a flow, Back from a step shows the step before at
                      its own URL with every value typed into it
  repeat              in a flow, a field whose autocomplete token an
                      earlier step's field was given arrives holding that
                      field's value; a bare on, off or detail word is no token

Each record id's finding is fail where any check misses, else not judged
where a check could not run (a flow that pressed Back after no step, or
reached no second step), else
pass, or no match where a check found nothing to compare. DIR/cross.json
holds every finding and what each page read; an earlier run's is deleted.

A family script loads it by path and calls the library:

    phone = cross.device("Pixel 7")
    pages, unread = cross.crawl(
        browser, home, read=cross.body_sizes, timeout=ms
    )  # {url: read}, [(url, why)]
    phones = cross.phone_urls(browser, list(pages), phone, timeout=ms)
    walks = [cross.walk(browser, first_step, timeout=ms)]
    found = cross.findings(
        table, pages, walks, phones=phones, home=next(iter(pages)), unread=unread,
        bodies=cross.readings(pages, next(iter(pages))),
    )

EXITS 0 no miss / 1 a miss (each printed) / 2 the arguments or the table are
wrong / 3 Playwright or its browser is missing / 4 a page did not render in time
/ 5 the browser refused the home page or a flow's first step / 7 a call hung that
would never return. Exits 0 and 1 print on stdout; the rest print on stderr.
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
import difflib  # noqa: E402
import re  # noqa: E402
import urllib.parse  # noqa: E402

import browser_room  # noqa: E402
import siblings  # noqa: E402
from fail_open import expected  # noqa: E402


runner = siblings.load(HERE, "runner.py")
answers_file = siblings.load(HERE, "answers-file.py")
conditions = siblings.load(HERE, "conditions.py")
form = siblings.load(HERE, "drive-form.py")
rule_table = siblings.load(HERE, "rule-table.py")
type_sizes = siblings.load(HERE, "type-sizes.py")

TABLE = os.path.join(HERE, "check-cross.table")
CHECKS = {
    "phone": re.compile(r"\S.*"),
    "order": None,
    "ways": re.compile(r">=\s*(\d+)"),
    "home-hub": re.compile(r"pages\s*<=\s*(\d+)"),
    "body-size": None,
    "back": None,
    "repeat": None,
}
WAYS = ("navigation", "links", "search")

Step = collections.namedtuple("Step", "url typed arrived back")
Walk = collections.namedtuple("Walk", "start steps ended")
Block = collections.namedtuple("Block", "targets with_own_page")
SAME_BLOCK_OVER = 0.5  # guess, #879
LAST_SUBMIT = "the last step's submit, after which Back is not pressed"


TableError = rule_table.TableError


def parse(text):
    lines = rule_table.parse(text, CHECKS, _line_value)
    first_by_check = {}
    for line in lines:
        first = first_by_check.setdefault(line.check, line)
        if first.value != line.value:
            raise TableError(
                f"{line.text!r}: {line.check} is already given a different value by "
                f"{first.text!r}, and the table gives each check one value"
            )
    ways = {line.id for line in lines if line.check == "ways"}
    for line in lines:
        if line.check == "home-hub" and line.id not in ways:
            raise TableError(
                f"{line.text!r}: home-hub relaxes its own record's ways line, and {line.id} has none"
            )
    return lines


def _line_value(n, check, m):
    if m is None:
        return None
    return int(m[1]) if m.groups() else m[0]


PAGE_JS = r"""
() => {
  const NAV = 'nav, [role="navigation"]';
  const CHROME = `${NAV}, header, footer, [role="banner"], [role="contentinfo"]`;
  const BLOCK = `${CHROME}, ul, ol, menu, [role="list"]`;
  const bare = (href) => { const u = new URL(href, location.href); u.hash = ""; return u.href; };
  const drawn = (el) => el.getClientRects().length > 0;
  const text = (el) => (el.innerText ?? el.textContent).replace(/\s+/g, " ").trim();
  const anchors = [...document.querySelectorAll("a[href], area[href]")]
    .filter((a) => drawn(a) && !/^(mailto|tel|javascript):/i.test(a.getAttribute("href")));
  const label = (el) => [el.getAttribute("aria-label"),
    ...(el.getAttribute("aria-labelledby") ?? "").split(/\s+/)
      .map((id) => document.getElementById(id)?.textContent)].join(" ");
  const marksTrail = (el) => /bread-?\s?crumb/i.test(label(el))
    || /BreadcrumbList/.test(`${el.getAttribute("itemtype")} ${el.getAttribute("typeof")}`);
  const nearest = (el, is) => el && (is(el) ? el : nearest(el.parentElement, is));
  const blockOf = (a) => a.closest(CHROME) && nearest(a, (el) => el.matches(BLOCK) || marksTrail(el));
  const holding = new Map(anchors.map((a) => [a, blockOf(a)]));
  const blocks = [...new Set(holding.values())].filter(Boolean);
  const links = anchors.map((a) => {
    const at = blocks.indexOf(holding.get(a));
    return { href: bare(a.href), block: at < 0 ? null : at };
  });
  const path = (href) => URL.canParse(href, location.href) ? new URL(href, location.href).pathname : null;
  const trailPaths = (data) => {
    if (!data || typeof data !== "object") return [];
    if (![data["@type"]].flat().includes("BreadcrumbList"))
      return Object.values(data).flatMap(trailPaths);
    return [data.itemListElement ?? []].flat()
      .map((i) => i?.item?.["@id"] ?? i?.item?.url ?? i?.item)
      .filter((href) => typeof href === "string").map(path).filter(Boolean);
  };
  const parsed = (script) => { try { return JSON.parse(script.textContent); } catch { return null; } };
  const crumbs = [...document.querySelectorAll('script[type="application/ld+json"]')]
    .map((script) => trailPaths(parsed(script))).filter((paths) => paths.length);
  const trails = blocks.flatMap((block, at) => nearest(block, marksTrail) ? [at] : []);
  const navs = [...document.querySelectorAll(NAV)]
    .filter((n) => drawn(n) && !n.parentElement?.closest(NAV))
    .map((n) => [...n.querySelectorAll("a[href]")].filter(drawn)
      .map((a) => `${text(a)} -> ${bare(a.href)}`));
  const search = !!document.querySelector(
    '[role="search"], search, input[type="search"]');
  const mobile = [...document.querySelectorAll('link[rel~="alternate"][media][href]')]
    .map((l) => bare(l.href));
  return { url: bare(location.href), links, trails, crumbs, navs, search, mobile };
}
"""


def _bare(url):
    return urllib.parse.urldefrag(url)[0]


def on_site(home, url):
    h, u = urllib.parse.urlsplit(home), urllib.parse.urlsplit(url)
    if h.scheme == "file":
        folder = h.path.rsplit("/", 1)[0] + "/"
        return u.scheme == "file" and u.path.startswith(folder)
    return u.scheme in ("http", "https") and (u.scheme, u.netloc) == (
        h.scheme,
        h.netloc,
    )


HTTP_ERROR = 400


def _open(page, url):
    answers = []
    form.after(page, lambda: answers.append(page.goto(url)))
    got = page.evaluate(PAGE_JS)
    got["broken"] = any(a and a.status >= HTTP_ERROR for a in answers)
    return got


def readings(pages, home):
    return {
        url: got["read"]
        for url, got in pages.items()
        if url == home or not got["broken"]
    }


def crawl(
    browser, home, read=None, *, timeout, follow=True, init_scripts=(), **context
):
    from playwright.sync_api import Error as PlaywrightError

    pages, unread, queue, seen = {}, [], [_bare(home)], {_bare(home)}
    ctx = runner.new_context(browser, **context)
    try:
        ctx.set_default_timeout(timeout)
        for script in init_scripts:
            ctx.add_init_script(script)
        page = ctx.new_page()
        while queue:
            url = queue.pop(0)
            try:
                got = _open(page, url)
            except PlaywrightError as exc:
                if url == _bare(home):
                    raise
                reason = runner.first_line(exc)
                if "Download is starting" in reason:
                    expected(exc, "a download, which is no page")
                else:
                    unread.append((url, reason))
                continue
            if read is not None:
                try:
                    got["read"] = read(page)
                except runner.UnmeasurableError as exc:
                    if url == _bare(home):
                        raise
                    unread.append((url, "; ".join(exc.args[0])))
                    continue
            pages.setdefault(got["url"], got)
            for link in got["links"] if follow else ():
                if link["href"] not in seen and on_site(home, link["href"]):
                    seen.add(link["href"])
                    queue.append(link["href"])
    finally:
        ctx.close()
    return pages, unread


def body_sizes(page):
    got = type_sizes.read(page)
    return {
        "body": type_sizes.body_size(got),
        "carousels": [
            {"label": c["label"], "slides": type_sizes.slide_sizes(c)}
            for c in got["slides"]
        ],
    }


def phone_urls(browser, urls, device, *, timeout):
    ctx = runner.new_context(browser, **device)
    try:
        ctx.set_default_timeout(timeout)
        page = ctx.new_page()
        out = {}
        for url in urls:
            got = _open(page, url)
            out[url] = (got["url"], got["mobile"])
        return out
    finally:
        ctx.close()


def walk(browser, start, selector=None, *, timeout):
    ctx = runner.new_context(browser)
    try:
        ctx.set_default_timeout(timeout)
        page = ctx.new_page()
        form.after(page, lambda: page.goto(start))
        steps, seen = [], set()
        while True:
            try:
                fields = form.fields(page, selector)
            except form.FormError as exc:
                expected(exc, "the walk ends")
                return Walk(start, steps, "a step with no form")
            url = _bare(page.url)
            if (url, tuple(f.key for f in fields)) in seen:
                return Walk(start, steps, "a step came round again")
            seen.add((url, tuple(f.key for f in fields)))
            arrived = [(f.key, f.token, f.value) for f in fields]
            filled = form.fill(page, selector)
            typed = {f.key: f.value for f in filled if f.value is not None}
            settled = form.submit(page, selector)
            if not settled.navigated and _bare(settled.url) == url:
                steps.append(Step(url, typed, arrived, None))
                return Walk(start, steps, "a submit that did not move on")
            if not _has_form(page, selector):
                steps.append(Step(url, typed, arrived, None))
                return Walk(start, steps, LAST_SUBMIT)
            back = form.after(page, page.go_back)
            steps.append(Step(url, typed, arrived, back))
            ahead = form.after(page, page.go_forward)
            if _bare(ahead["url"]) != _bare(settled.url):
                return Walk(
                    start,
                    steps,
                    f"Forward from {url} did not return to {_bare(settled.url)}",
                )
    finally:
        ctx.close()


def _has_form(page, selector):
    try:
        form.fields(page, selector)
    except form.FormError as exc:
        expected(exc, "no form")
        return False
    return True


def _token(token):
    words = " ".join(token.lower().split())
    return words if form.name_of(words) else None


def findings(table, pages, walks, *, phones, home, unread=(), bodies=None):
    answers = rule_table.Answers(table, "page")
    hubs = {line.id: line for line in table if line.check == "home-hub"}
    for line in {(line.id, line.check): line for line in table}.values():
        if line.check == "phone" and phones is not None:
            _phone(answers, line, phones)
        elif line.check == "order":
            _order(answers, line, pages)
        elif line.check == "ways":
            _ways(
                answers,
                line,
                hubs.get(line.id),
                pages=pages,
                unread={u for u, _ in unread},
                walks=walks,
                home=home,
            )
        elif line.check == "body-size" and bodies is not None:
            _body_size(answers, line, bodies)
        elif line.check == "back":
            for w in walks:
                _back(answers, line, w)
        elif line.check == "repeat":
            for w in walks:
                _repeat(answers, line, w)
    return answers.done()


def _phone(answers, line, phones):
    for url, (ended, mobile) in phones.items():
        answers.met(line)
        if ended != url:
            answers.miss(line, url, f"as {line.value} it ends on {ended}")
        for m in mobile:
            answers.miss(line, url, f"names a separate mobile page, {m}")


def _order(answers, line, pages):
    urls = list(pages)
    for i, b in enumerate(urls):
        for nav in pages[b]["navs"]:
            for a in urls[:i]:
                best = max(
                    pages[a]["navs"],
                    key=lambda other: len(set(nav) & set(other)),
                    default=[],
                )
                shared = set(nav) & set(best)
                if len(shared) < 2:
                    continue
                answers.met(line)
                here = [h for h in dict.fromkeys(best) if h in shared]
                there = [h for h in dict.fromkeys(nav) if h in shared]
                if here != there:
                    answers.miss(
                        line,
                        b,
                        f"its navigation orders {_names(there)}; {a} orders {_names(here)}",
                    )
                break


def _body_size(answers, line, bodies):
    sized = [(url, r["body"]) for url, r in bodies.items() if r["body"] is not None]
    _one_size(answers, line, sized, lambda url: (url, "the page"))
    for url, r in bodies.items():
        for carousel in r["carousels"]:
            _one_size(
                answers,
                line,
                carousel["slides"],
                lambda slide, url=url: (url, f"slide {slide}"),
            )


def _one_size(answers, line, sized, place):
    if len(sized) < 2:
        return
    answers.met(line)
    ranked = collections.Counter(size for _, size in sized).most_common()
    usual = ranked[0][0]
    for name, size in sized:
        if not type_sizes.alike(size, usual):
            url, what = place(name)
            answers.miss(
                line,
                url,
                f"{what} sets its body text at {size:g} px, where the others set {usual:g} px",
            )


def _names(items):
    return ", ".join(i.split(" -> ")[0] for i in items)


def _ways(answers, line, hub, *, pages, unread, walks, home):
    steps = {s.url for w in walks for s in w.steps} | {_bare(w.start) for w in walks}
    if len(set(pages) | unread | steps) < 2:  # ruling:R863-1
        return
    search = any(p["search"] for p in pages.values())
    home = _bare(home)
    others = set(pages) - {home}
    hub_holds = (
        hub is not None
        and len(pages) <= hub.value
        and home in pages
        and others <= {a["href"] for a in pages[home]["links"]}
    )
    linking_home = {
        u for u in pages if any(a["href"] == home for a in pages[u]["links"])
    }
    navigation = _navigation(pages, home)
    for url in pages:
        if url in steps:
            continue
        answers.met(line)
        ways = {"search"} if search else set()
        for other, read in pages.items():
            if other == url:
                continue
            for link in read["links"]:
                if link["href"] == url:
                    in_navigation = link["block"] in navigation[other]
                    ways.add("navigation" if in_navigation else "links")
        if len(ways) >= line.value:
            continue
        must_link_home = (others | unread) - steps if url == home else {url}
        if hub_holds and must_link_home <= linking_home:
            continue
        found = ", ".join(w for w in WAYS if w in ways) or "none"
        answers.miss(
            line, url, f"reached {len(ways)} way(s) ({found}), wants {line.value}"
        )


def _navigation(pages, home):
    blocks = {url: _blocks(url, read) for url, read in pages.items()}
    out = {}
    for url, own in blocks.items():
        others = [blocks[u] for u in pages if u not in (url, home)]
        repeats = collections.Counter(n for o in others for n in _repeated(own, o))
        at_home = _repeated(own, blocks.get(home, {}))
        out[url] = {
            n
            for n in own
            if n in at_home
            or not others
            or repeats[n] * 2 > len(others)  # ruling:R879-1
            or _is_trail(n, pages[url], home)
        }
    return out


def _blocks(url, read):
    targets = collections.defaultdict(set)
    for link in read["links"]:
        if link["block"] is not None:
            targets[link["block"]].add(link["href"])
    return {n: Block(frozenset(t), frozenset(t | {url})) for n, t in targets.items()}


def _is_trail(n, read, home):
    if n in read["trails"]:
        return True
    first, *rest = (a["href"] for a in read["links"] if a["block"] == n)
    paths = [
        urllib.parse.urlsplit(href).path
        for href in (rest if first == home else [first, *rest])
    ]
    return any(all(_is_listed(p, listed) for p in paths) for listed in read["crumbs"])


def _is_listed(path, listed):
    return any(path == p or (p != "/" and path.endswith(p)) for p in listed)


def _repeated(own, other):
    pairs = [
        (shared, share, n, m)
        for n, mine in own.items()
        for m, theirs in other.items()
        if (shared := len(mine.with_own_page & theirs.with_own_page))
        and (share := _share(mine, theirs)) > SAME_BLOCK_OVER
    ]
    paired, taken = set(), set()
    for _, _, n, m in sorted(pairs, key=lambda p: p[:2], reverse=True):
        if n not in paired and m not in taken:
            paired.add(n)
            taken.add(m)
    found = {own[n] for n in paired}
    return {n for n, block in own.items() if block in found}


def _share(a, b):
    return max(len(x & y) / len(x | y) for x, y in zip(a, b, strict=True))


def _back(answers, line, w):
    judged = [s for s in w.steps if s.back is not None]
    if not judged:
        answers.unjudged(line, w.start, f"Back was pressed after no step: {w.ended}")
    for s in judged:
        answers.met(line)
        if _bare(s.back["url"]) != s.url:
            answers.miss(
                line, s.url, f"Back went to {_bare(s.back['url'])}, not this step"
            )
            continue
        held = {f["key"]: f["value"] for f in s.back["fields"]}
        for key, value in s.typed.items():
            if held.get(key) != value:
                answers.miss(
                    line,
                    s.url,
                    f"Back shows {key} as {held.get(key)!r}, not the {value!r} typed",
                )


def _repeat(answers, line, w):
    if len(w.steps) < 2:
        answers.unjudged(line, w.start, f"the flow reached no second step: {w.ended}")
        return
    given = {}
    for s in w.steps:
        for key, token, value in s.arrived:
            t = _token(token)
            if t in given:
                answers.met(line)
                was_key, was = given[t]
                if value != was:
                    answers.miss(
                        line,
                        s.url,
                        f"{key} ({t}) arrives as {value!r}, though {was_key} was given {was!r}",
                    )
        tokens = {k: _token(t) for k, t, _ in s.arrived}
        for key, value in s.typed.items():
            if tokens.get(key) and isinstance(value, str):
                given[tokens[key]] = (key, value)


def device(name):
    from playwright.sync_api import sync_playwright

    browser_room.rerun_when_room()
    with sync_playwright() as play:
        if name not in play.devices:
            near = difflib.get_close_matches(name, list(play.devices), n=3, cutoff=0)
            raise TableError(
                f"Playwright knows no device {name!r}; the nearest it knows: {', '.join(near)}"
            )
        return dict(play.devices[name])


def report(at, found, unread, walks):
    lines = [f"check-cross: {at.url}"]
    for url, why in unread:
        lines.append(f"  not read: {url}: {why}")
    for w in walks:
        lines.append(f"  flow {w.start}: {len(w.steps)} step(s), ended at {w.ended}")
    for f in found:
        lines.append(f"{f['id']}: {f['answer']}")
        for m in f["misses"]:
            lines.append(f"  - [{m['check']}] {m['page']}: {m['what']}")
        for m in f["unjudged"]:
            lines.append(f"  ? [{m['check']}] {m['page']}: {m['what']}")
    return "\n".join(lines)


def parse_args(argv):
    p = argparse.ArgumentParser(
        prog="check-cross.py",
        description="Open every page of a site, and walk each flow, and answer the rule records that compare pages.",
    )
    p.add_argument("url", help="the home page: an http(s) URL, or a local HTML file")
    p.add_argument("--out", required=True, metavar="DIR", help="where cross.json goes")
    p.add_argument(
        "--flow", action="append", default=[], metavar="URL", help="a flow's first step"
    )
    p.add_argument("--form", metavar="SELECTOR", help="the form on every flow step")
    p.add_argument("--table", default=TABLE, metavar="FILE", help="the check table")
    p.add_argument(
        "--timeout",
        type=int,
        default=runner.LOAD_TIMEOUT_MS,
        metavar="MS",
        help="for each load",
    )
    conditions.add_date(p)
    at = p.parse_args(argv)
    try:
        with open(at.table, encoding="utf8") as fh:
            at.lines = parse(fh.read())
    except OSError as exc:
        p.error(f"cannot read --table {at.table}: {exc.strerror}")
    except TableError as exc:
        p.error(f"--table {at.table}: {exc}")
    at.url = runner.page_url(p, at.url)
    at.flow = [runner.page_url(p, f) for f in at.flow]
    return p, at


def main(argv):
    p, at = parse_args(argv)
    when, json_path = answers_file.start(at.out, "cross.json")
    phone_line = next((line for line in at.lines if line.check == "phone"), None)

    def run():
        phone = device(phone_line.value) if phone_line else None
        with conditions.chromium(at) as browser:
            pages, unread = crawl(browser, at.url, read=body_sizes, timeout=at.timeout)
            walks = []
            for start in at.flow:
                walks.append(walk(browser, start, at.form, timeout=at.timeout))
            phones = (
                phone_urls(browser, list(pages), phone, timeout=at.timeout)
                if phone
                else None
            )
            return pages, unread, walks, phones

    try:
        got, code = runner.run_browser(run, at.timeout, at.url)
    except TableError as exc:
        p.print_usage(sys.stderr)
        print(f"check-cross.py: error: --table {at.table}: {exc}", file=sys.stderr)
        return 2
    except form.FormError as exc:
        print(f"check-cross.py: a flow's form: {exc}", file=sys.stderr)
        return 2
    if code:
        return code
    pages, unread, walks, phones = got
    home = next(iter(pages))
    found = findings(
        at.lines,
        pages,
        walks,
        phones=phones,
        home=home,
        unread=unread,
        bodies=readings(pages, home),
    )
    answers_file.write(
        json_path,
        at.url,
        when,
        answers={f["id"]: f["answer"] for f in found},
        findings=found,
        pages=pages,
        unread=[{"url": u, "why": w} for u, w in unread],
        flows=[
            {
                "start": w.start,
                "ended": w.ended,
                "steps": [s._asdict() for s in w.steps],
            }
            for w in walks
        ],
    )
    print(report(at, found, unread, walks))
    print(conditions.shown_line(at))
    return 1 if any(f["misses"] for f in found) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
