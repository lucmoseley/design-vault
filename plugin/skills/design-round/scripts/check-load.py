#!/usr/bin/env python3
"""Measures what a web candidate costs a phone visitor: how long the main
content takes to show (vault.load), how far the layout shifts
(vault.layout-shift) and how long a tap or key press waits for its answer
(vault.input-delay).

USAGE
  python3 check-load.py <url or file> [--runs N] [--limit MS] [--timeout MS]

It loads the page --runs times (3), each in a fresh browser context on Lighthouse's
throttled phone (below), and reads Largest Contentful Paint (LCP): the moment
the largest text block or image in the first screen is drawn, timed from
navigation. It prints each run's LCP and the element drawn, and passes when the
median is at most --limit ms (2500, web.dev's "good" LCP). A local file is
served over HTTP from its own folder, its text files compressed as a host
sends them.

The phone is Lighthouse's default mobile run, applied to a real load
(Lighthouse's "devtools" throttling), so its LCP can differ from a Lighthouse
report's, which is simulated.

The last LCP entry counts: the browser reports a larger element as it is
drawn, so a page that hides its headline behind a fade or a font wait reports
it when it shows. A run ends once no new entry has come for QUIET_MS after
load.

Each of those runs then scrolls to the foot of the page. Cumulative Layout
Shift (CLS) is the largest session window of shifts (under 1 s apart, 5 s at
most), leaving out any just after an input, and passes at 0.1 or less, by the
median of the runs.

One more run presses the controls. It taps the first one over and over while
the page loads, then taps each of the first 20 and presses a key on it, and
passes when the slowest answer takes 200 ms or less. A control no scroll or
focus brings on screen is passed over; one that cannot be tapped, even on a
fresh load, leaves the record not judged. That is a lab reading: web.dev's
Interaction to Next Paint is a field figure, and this covers only the
interactions driven. A CLS over the limit in this run fails too. A link or
form that would leave the page is stopped there, but the page's own handlers
run, so run it on a candidate, never a live site. A page with nothing to
press answers no match.

A development server's page is slower and heavier than what ships, so none of
the three is judged on one, nor is vault.page-weight's size limit. One is told
by Vite's client script (/@vite/client, which Astro, Nuxt, SvelteKit and
Angular's server inject too), Next.js's hot-reload socket (/_next/hmr, or
/_next/webpack-hmr before 16.3) or webpack-dev-server's console lines; any
other development server, Parcel's among them, is not recognised.

Each record prints a line "<id>: pass|fail|no match|not judged".

EXITS 0 no record fails / 1 one does / 8 a development server served the page,
so nothing was timed / 2 the arguments are
wrong / 3 Playwright, its browser, numpy or Pillow is missing / 4 the page did not load in time
/ 5 the browser refused the page / 6 the page drew no LCP element / 7 a call
hung that would never return.
An exception it does not handle exits 2, its traceback on stderr.

FILES MODE
  python3 check-load.py <url or file> --files --out DIR [--parts FILE]
        [--table FILE] [--timeout MS]

It loads the page once, unthrottled, reads every font, image, stylesheet and
script file the page fetches, and answers the rule records that turn on what
those files hold (font-file.py reads the fonts). Which face draws each text
is the browser's own answer (CDP CSS.getPlatformFontsForNode), matched to a
loaded file by its PostScript name. A stylesheet from another site whose rules
the page may not read is parsed for its @font-face rules from the body the
page loaded, or fetched from its address where it holds none; one it cannot
fetch either is named, and a text whose family no read rule names is not
judged. An optional or fallback face is drawn however late it loads. A web face
whose file fails to load is named, and no check of that face is judged on a
text it should draw.
--parts is the building session's parts declaration: it names the
cookie-banner, and any icon parts beyond those found by size. A part declared
null is one the page has none of, so a null cookie-banner is judged as a page
that shows no banner; where it is not named, vault.cookie-banner is not judged.

THE TABLE, by default check-load.table beside this script, gives each line as
fields split by " | ": the record id, the check, and the value it reads,
where it reads one. Blank lines and lines starting with # are skipped.

  coverage            each text's first family draws every character of it:
                      none falls to a later family or the browser's
                      installed fallback, save a later family the page loads
                      as a web font or one named for emoji
  distinct >= D       I, l and 1, each scaled to one height, differ pairwise
                      by D or more of their ink, in every face that sets text
  small-caps          small-caps text is drawn from a file carrying smcp
                      (all-small-caps: and c2sc), with
                      font-synthesis-small-caps none, and italic only from
                      an italic file
  features            every feature font-feature-settings switches on is in
                      the drawing file's GSUB or GPOS and has no font-variant
                      or font-kerning property; so is zero, frac, afrc or ordn
                      where font-variant-numeric switches it on in a text
                      holding a figure; no font-feature-settings or
                      font-variant declaration precedes a font shorthand in
                      one rule
  tabular letters <= N
                      numbers in table cells, live regions and outputs whose
                      whole text holds N letters or fewer are in a face whose
                      figures share one advance under tabular-nums
  variable weights >= N
                      a variable file draws N or more weights, an in-between
                      weight, a width other than 100% or a GRAD setting
  opsz display >= Mpx a file with an opsz axis draws text both under M px
                      and at M px or over
  vector icon <= Npx  every icon is SVG, inline or a file read by its bytes;
                      an icon is a declared icon part, or an image (img, an
                      image input, a CSS background or mask) in a link,
                      button, navigation, list item or label at most N px
                      each way
  banner A, B, …      the declared cookie-banner shows where, and only where,
                      the page needs consent: it sets a cookie or storage
                      entry beginning with a listed name, sets a cookie for
                      another site, or requests or names in a script a listed
                      host (a value holding a dot)
  cookies-page RE     where the page stores anything (a cookie, or a local
                      storage, session storage, IndexedDB, Cache Storage or
                      service worker entry) or needs consent by the banner
                      line, a link in the footer matches RE by its text or
                      address

  preload files <= N  the font files the page's <link rel="preload" as="font">
                      name are N at most, each a woff2 file by its bytes, its
                      link with crossorigin, and each draws text in the first
                      view at PHONE_WIDTH or DESKTOP_WIDTH (conditions.py)
  reserved            every img and video in the page's flow (not absolute,
                      fixed or undisplayed) takes the same box before its file
                      loads as after, whether width and height or CSS holds it
  weight <= N KiB     the first load transfers N KiB or less, as sent
  woff2               every font file the page fetches is WOFF2 by its bytes

Each record id's finding is fail where any check misses, else not judged
where a check could not run, else pass, or no match where nothing on the page
fell under a check. DIR/files.json holds every finding and each file read; an
earlier run's is deleted. The files mode exits as the timing does, 1 meaning
a miss and 2 also a table or declaration it cannot read; it never exits 6.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import crash_exit  # noqa: E402

crash_exit.guard(__name__)

import argparse  # noqa: E402
import base64  # noqa: E402
import collections  # noqa: E402
import contextlib  # noqa: E402
import functools  # noqa: E402
import gzip  # noqa: E402
import http.server  # noqa: E402
import itertools  # noqa: E402
import re  # noqa: E402
import statistics  # noqa: E402
import threading  # noqa: E402
import time  # noqa: E402
import urllib.parse  # noqa: E402

import siblings  # noqa: E402
from fail_open import expected  # noqa: E402


runner = siblings.load(HERE, "runner.py")
answers_file = siblings.load(HERE, "answers-file.py")
fontfile = siblings.load(HERE, "font-file.py")
conditions = siblings.load(HERE, "conditions.py")
probe = siblings.load(HERE, "probe.py")
rule_table = siblings.load(HERE, "rule-table.py")
sheets = siblings.load(HERE, "sheets.py")
pointer = siblings.load(HERE, "drive-pointer.py")
shift_window = siblings.load(HERE, "shift-window.py")

# web.dev's "good" LCP, at the 75th percentile of page loads: https://web.dev/articles/lcp
LIMIT_MS = 2500
# guess, #501
RUNS = 3
# Lighthouse's mobileSlow4G, devtools-scaled, in the bytes per second CDP takes:
# https://github.com/GoogleChrome/lighthouse/blob/main/core/config/constants.js
LATENCY_MS = 150 * 3.75
DOWN_BYTES = 1.6 * 1024 * 0.9 * 1024 / 8
UP_BYTES = 750 * 0.9 * 1024 / 8
CPU_SLOWDOWN = 4
# Lighthouse's mobile screen and user agent: https://github.com/GoogleChrome/lighthouse/blob/main/core/config/constants.js
SCREEN = {"width": 412, "height": 823}
SCALE = 1.75
USER_AGENT = (
    "Mozilla/5.0 (Linux; Android 11; moto g power (2022)) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/136.0.0.0 Mobile Safari/537.36"
)
# guess, #501
QUIET_MS = 5000
# guess, #501
TIMEOUT_MS = 60000
# guess, #501
POLL_MS = 250
# web.dev's "good" CLS and INP: https://web.dev/articles/cls, https://web.dev/articles/inp
SHIFT_LIMIT = 0.1
DELAY_LIMIT_MS = 200
# guess, #804: the pause between taps while the page loads, and how long they go on after it
LOAD_TAP_MS = 100
AFTER_LOAD_MS = 2000
# guess, #804: the most controls pressed and scroll steps taken, and the wait at the foot
CONTROLS = 20
SCROLLS = 50
AT_FOOT_MS = 1000
# guess, #804: between the files mode's scroll steps, so lazy images start
STEP_MS = 20
# The least duration the Event Timing API reports: https://www.w3.org/TR/event-timing/
EVENT_MS = 16
# guess, #804: after two painted frames, for the Event Timing entry to be delivered
PAINT_SETTLE_MS = 50
# guess, #804: a box differing by no more than this is layout rounding
ROUNDING_PX = 1
DEV_EXIT = 8
SERVE_BUILD = "serve the production build and run this again"

OBSERVE_JS = r"""
window.__lcp = null;
window.__shifts = [];
window.__presses = [];
(() => {
  const label = (node) => {
    const el = node && node.nodeType !== 1 ? node.parentElement : node;
    if (!el) return '(removed)';
    return el.tagName.toLowerCase() + (el.id ? '#' + el.id : '');
  };
  new PerformanceObserver((list) => {
    for (const e of list.getEntries()) {
      window.__lcp = { ms: e.startTime, element: label(e.element), at: performance.now() };
    }
  }).observe({ type: 'largest-contentful-paint', buffered: true });
  new PerformanceObserver((list) => {
    for (const e of list.getEntries()) {
      if (e.hadRecentInput) continue;
      window.__shifts.push({ at: e.startTime, value: e.value,
        moved: (e.sources || []).map((x) => label(x.node)) });
    }
  }).observe({ type: 'layout-shift', buffered: true });
  new PerformanceObserver((list) => {
    for (const e of list.getEntries()) {
      if (e.interactionId) window.__presses.push(e.duration);
    }
  }).observe({ type: 'event', buffered: true, durationThreshold: %d });
})();
""".replace("%d", str(EVENT_MS))

CONTROLS_JS = r"""() => [...document.querySelectorAll(
    'a[href], button, input:not([type=hidden]):not([type=file]), select, textarea, summary, [onclick], '
    + '[role=button], [role=tab], [role=switch], [role=checkbox], [role=menuitem]')]
  .filter((el) => !el.disabled && el.checkVisibility({ visibilityProperty: true, opacityProperty: true })
    && el.getBoundingClientRect().width > 0 && el.getBoundingClientRect().height > 0)"""

NAME_JS = r"""(el) => {
  const name = (el.getAttribute('aria-label') || el.innerText || el.value || '')
    .replace(/\s+/g, ' ').trim().slice(0, 40);
  return el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (name ? ` "${name}"` : '');
}"""

KEY_JS = r"""(el) => {
  if (el.matches('select')) return 'ArrowDown';
  if (el.matches('input[type=checkbox], input[type=radio], [role=checkbox], [role=switch]')) return 'Space';
  if (el.matches('textarea, input:not([type=button]):not([type=submit]):not([type=reset]):not([type=image])')) return 'a';
  return 'Enter';
}"""

SHOWN_JS = "(el) => el.isConnected && el.checkVisibility({ visibilityProperty: true })"

REACH_JS = r"""(el) => {
  const on = () => { const r = el.getBoundingClientRect();
    return r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth; };
  el.scrollIntoView({ block: 'nearest', inline: 'nearest', behavior: 'instant' });
  if (!on()) el.focus({ preventScroll: true });
  if (on()) return true;
  el.blur();
  return false;
}"""

FIRST_JS = f"""() => performance.getEntriesByName('first-contentful-paint').length
  && (({CONTROLS_JS})().find({REACH_JS}) || (document.readyState === 'complete' && 'none'))"""

PAINTED_JS = (
    "() => new Promise((done) => requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(done, %d))))"
    % PAINT_SETTLE_MS
)


def _dev_reason(seen):
    return f"a {seen[0]} development server served the page: {SERVE_BUILD}"


def watch_dev(page):
    seen = []

    def request(r):
        if urllib.parse.urlsplit(r.url).path.endswith("/@vite/client"):
            seen.append("Vite")

    def socket(ws):
        path = urllib.parse.urlsplit(ws.url).path
        if path.endswith(("/_next/hmr", "/_next/webpack-hmr")):
            seen.append("Next.js")

    def console(message):
        if message.text.startswith("[webpack-dev-server]"):
            seen.append("webpack")

    page.on("request", request)
    page.on("websocket", socket)
    page.on("console", console)
    return seen


def parse(argv):
    p = argparse.ArgumentParser(
        prog="check-load.py", description=__doc__.split("\n\n")[0]
    )
    p.add_argument("page")
    p.add_argument("--runs", type=int, default=RUNS)
    p.add_argument("--limit", type=int, default=LIMIT_MS)
    p.add_argument("--timeout", type=int, default=TIMEOUT_MS)
    p.add_argument("--files", action="store_true", help="read the files the page loads")
    p.add_argument("--out", metavar="DIR", help="--files: where files.json goes")
    p.add_argument(
        "--parts",
        metavar="FILE",
        help=f"--files: the building session's parts declaration, {probe.DECLARATION}",
    )
    p.add_argument(
        "--table", default=TABLE, metavar="FILE", help="--files: the check table"
    )
    at = p.parse_args(argv)
    if at.runs < 1:
        p.error(f"--runs wants 1 or more — got {at.runs}")
    at.url = runner.page_url(p, at.page)
    if not at.files:
        return at
    if not at.out:
        p.error("--files wants --out DIR")
    try:
        with open(at.table, encoding="utf8") as fh:
            at.lines = parse_table(fh.read())
    except OSError as exc:
        p.error(f"cannot read --table {at.table}: {exc.strerror}")
    except TableError as exc:
        p.error(f"--table {at.table}: {exc}")
    at.declared = {}
    if at.parts:
        try:
            with open(at.parts, encoding="utf8") as fh:
                at.declared = probe.merged_parts(fh.read())
        except OSError as exc:
            p.error(f"cannot read --parts {at.parts}: {exc.strerror}")
        except probe.DeclarationError as exc:
            p.error(f"--parts {at.parts} {exc}")
    return at


COMPRESSED = (".html", ".htm", ".css", ".js", ".mjs", ".json", ".svg", ".txt", ".xml")


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        path = self.translate_path(self.path)
        if not (
            path.lower().endswith(COMPRESSED)
            and os.path.isfile(path)
            and "gzip" in self.headers.get("Accept-Encoding", "")
        ):
            return super().do_GET()
        with open(path, "rb") as fh:
            body = gzip.compress(fh.read())
        self.send_response(200)
        self.send_header("Content-Type", self.guess_type(path))
        self.send_header("Content-Encoding", "gzip")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def serve(url):
    parts = urllib.parse.urlparse(url)
    if parts.scheme != "file":
        return None, url
    path = urllib.parse.unquote(parts.path)
    handler = functools.partial(Quiet, directory=os.path.dirname(path))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    name = urllib.parse.quote(os.path.basename(path))
    return server, f"http://127.0.0.1:{server.server_address[1]}/{name}"


@contextlib.contextmanager
def phone(browser, timeout):
    context = browser.new_context(
        viewport=SCREEN,
        device_scale_factor=SCALE,
        is_mobile=True,
        has_touch=True,
        user_agent=USER_AGENT,
    )
    try:
        page = context.new_page()
        page.set_default_timeout(timeout)
        page.add_init_script(OBSERVE_JS)
        dev = watch_dev(page)
        cdp = context.new_cdp_session(page)
        cdp.send("Network.enable")
        cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
        cdp.send(
            "Network.emulateNetworkConditions",
            {
                "offline": False,
                "latency": LATENCY_MS,
                "downloadThroughput": DOWN_BYTES,
                "uploadThroughput": UP_BYTES,
            },
        )
        cdp.send("Emulation.setCPUThrottlingRate", {"rate": CPU_SLOWDOWN})
        yield page, dev
    finally:
        context.close()


def one_run(browser, url, timeout):
    with phone(browser, timeout) as (page, dev):
        page.goto(url, wait_until="load")
        loaded = page.evaluate("performance.now()")
        waited = 0
        while True:
            lcp = page.evaluate("window.__lcp")
            now = page.evaluate("performance.now()")
            since = now - max(lcp["at"] if lcp else 0, loaded)
            if since >= QUIET_MS:
                break
            if waited >= timeout:
                raise runner.PageTimeoutError(
                    "a new LCP entry kept coming for the whole --timeout"
                )
            page.wait_for_timeout(POLL_MS)
            waited += POLL_MS
        for _ in range(SCROLLS):
            if page.evaluate(
                "() => scrollY + innerHeight >= document.documentElement.scrollHeight - 1"
            ):
                break
            page.evaluate("() => scrollBy({ top: innerHeight, behavior: 'instant' })")
            page.wait_for_timeout(POLL_MS)
        page.wait_for_timeout(AT_FOOT_MS)
        return {
            "lcp": lcp,
            "shifts": page.evaluate("window.__shifts"),
            "dev": list(dev),
        }


def _answered(page, since):
    page.evaluate(PAINTED_JS)
    return max(page.evaluate("window.__presses")[since:], default=0)


def _tap_while_loading(page, url, timeout, tapping):
    loaded = []
    page.on("load", lambda _: loaded.append(time.monotonic()))
    page.goto(url, wait_until="commit")
    el = page.wait_for_function(FIRST_JS, timeout=timeout).as_element()
    if el is None:
        page.wait_for_load_state("load")
        return None
    name = el.evaluate(NAME_JS)
    box = el.bounding_box()
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    tapping[:] = [True]
    deadline = time.monotonic() + timeout / 1000
    while not loaded or time.monotonic() < loaded[0] + AFTER_LOAD_MS / 1000:
        if time.monotonic() > deadline:
            raise runner.PageTimeoutError("the page did not load while it was tapped")
        page.touchscreen.tap(x, y)
        page.wait_for_timeout(LOAD_TAP_MS)
    return name


def _controls(page):
    found = page.evaluate_handle(CONTROLS_JS)
    return [h.as_element() for h in found.get_properties().values()]


def _press(page, el, how):
    if not el.evaluate(SHOWN_JS):
        raise pointer.PointerError("the control is gone from the page", None)
    if not el.evaluate(REACH_JS):
        return []
    name = el.evaluate(NAME_JS)
    since = page.evaluate("window.__presses.length")
    if how == "tap":
        pointer.tap(page, el)
        return [(name, "a tap after it loaded", _answered(page, since))]
    key = el.evaluate(KEY_JS)
    el.focus()
    page.keyboard.press(key)
    ms = _answered(page, since)
    page.keyboard.press("Escape")
    return [(name, "a key press after it loaded", ms)]


def press_run(browser, url, timeout):
    from playwright.sync_api import Error as PlaywrightError

    with phone(browser, timeout) as (page, dev):
        tapping = []

        def stay(route):
            request = route.request
            if tapping and request.is_navigation_request():
                try:
                    top = request.frame.parent_frame is None
                except PlaywrightError as exc:
                    expected(exc, "a new tab's first request, which has no frame yet")
                    top = True
                if top:
                    return route.abort("aborted")
            return route.continue_()

        page.context.route("**/*", stay)
        page.context.on("page", lambda tab: tab.close())
        presses, unreached, shifts = [], [], []
        first = _tap_while_loading(page, url, timeout, tapping)
        if first:
            presses.append((first, "a tap while the page loaded", _answered(page, 0)))

        def reload():
            shifts.append(page.evaluate("window.__shifts"))
            tapping.clear()
            page.goto(url, wait_until="load")
            return _controls(page)

        controls = reload() if first else _controls(page)
        total = len(controls)
        for i, how in itertools.product(range(min(total, CONTROLS)), ("tap", "key")):
            for reloaded in (False, True):
                if reloaded:
                    controls = reload()
                tapping[:] = [True]
                try:
                    if i < len(controls):
                        presses += _press(page, controls[i], how)
                    break
                except (pointer.PointerError, PlaywrightError) as exc:
                    expected(exc, "tried on a fresh load, then said as not reached")
                    if reloaded:
                        unreached.append(runner.first_line(exc))
        shifts.append(page.evaluate("window.__shifts"))
        return {
            "presses": presses,
            "unreached": unreached,
            "unpressed": max(total - CONTROLS, 0),
            "shifts": shifts,
            "dev": list(dev),
        }


TABLE = os.path.join(HERE, "check-load.table")
CHECKS = {
    "coverage": None,
    "distinct": re.compile(r">=\s*(0?\.\d+|[01])"),
    "small-caps": None,
    "features": None,
    "tabular": re.compile(r"letters\s*<=\s*(\d+)"),
    "variable": re.compile(r"weights\s*>=\s*(\d+)"),
    "opsz": re.compile(r"display\s*>=\s*(\d+(?:\.\d+)?)px"),
    "vector": re.compile(r"icon\s*<=\s*(\d+(?:\.\d+)?)px"),
    "banner": re.compile(r"(\S.*)"),
    "cookies-page": re.compile(r"(\S.*)"),
    "preload": re.compile(r"files\s*<=\s*(\d+)"),
    "reserved": None,
    "weight": re.compile(r"<=\s*(\d+) KiB"),
    "woff2": None,
}
# CSS Fonts 4's generic families, and two vendor system-font keywords:
# https://www.w3.org/TR/css-fonts-4/#generic-font-families
GENERIC = {
    "serif",
    "sans-serif",
    "monospace",
    "cursive",
    "fantasy",
    "system-ui",
    "ui-serif",
    "ui-sans-serif",
    "ui-monospace",
    "ui-rounded",
    "emoji",
    "math",
    "fangsong",
    "-apple-system",
    "blinkmacsystemfont",
}
# The feature tag each CSS font-variant property switches on: https://www.w3.org/TR/css-fonts-4/
EQUIVALENT = {
    **dict.fromkeys(("kern",), "font-kerning"),
    **dict.fromkeys(("liga", "clig", "dlig", "hlig", "calt"), "font-variant-ligatures"),
    **dict.fromkeys(("subs", "sups"), "font-variant-position"),
    **dict.fromkeys(
        ("smcp", "c2sc", "pcap", "c2pc", "unic", "titl"), "font-variant-caps"
    ),
    **dict.fromkeys(
        ("lnum", "onum", "pnum", "tnum", "frac", "afrc", "ordn", "zero"),
        "font-variant-numeric",
    ),
    **dict.fromkeys(("hist",), "font-variant-alternates"),
    **dict.fromkeys(
        ("jp78", "jp83", "jp90", "jp04", "smpl", "trad", "fwid", "pwid", "ruby"),
        "font-variant-east-asian",
    ),
}
# The feature tag each value switches on: https://www.w3.org/TR/css-fonts-4/#font-variant-numeric-prop
NUMERIC = {
    "slashed-zero": "zero",
    "diagonal-fractions": "frac",
    "stacked-fractions": "afrc",
    "ordinal": "ordn",
}
FEATURE_PROPERTY = re.compile(r"font-feature-settings|font-variant(-[a-z-]+)?")
PAIRS = (("I", "l"), ("I", "1"), ("l", "1"))
# The width each keyword stands for: https://www.w3.org/TR/css-fonts-4/#font-width-prop
WIDTHS = {
    50: "ultra-condensed",
    62.5: "extra-condensed",
    75: "condensed",
    87.5: "semi-condensed",
    100: "normal",
    112.5: "semi-expanded",
    125: "expanded",
    150: "extra-expanded",
    200: "ultra-expanded",
}
SMALL_CAPS = {"small-caps": ("smcp",), "all-small-caps": ("smcp", "c2sc")}
# https://www.w3.org/TR/WOFF2/#woff20Header
WOFF2 = b"wOF2"
# Image file signatures: https://mimesniff.spec.whatwg.org/#matching-an-image-type-pattern
RASTER = (
    (b"\x89PNG\r\n\x1a\n", "PNG"),
    (b"\xff\xd8\xff", "JPEG"),
    (b"GIF87a", "GIF"),
    (b"GIF89a", "GIF"),
    (b"BM", "BMP"),
    (b"\x00\x00\x01\x00", "ICO"),
)


TableError = rule_table.TableError


def parse_table(text):
    return rule_table.parse(text, CHECKS, _line_value)


def _line_value(n, check, m):
    if m is None:
        return None
    raw = m[1]
    if check in ("distinct", "opsz", "vector"):
        return float(raw)
    if check in ("tabular", "variable", "preload", "weight"):
        return int(raw)
    if check == "banner":
        return [t.strip() for t in raw.split(",") if t.strip()]
    try:
        return re.compile(raw)
    except re.error as exc:
        raise TableError(
            f"line {n}: cookies-page wants a regular expression: {exc}"
        ) from exc


FACES_JS = r"""
(rules, base) => {
  const faces = [];
  const unquote = (v) => v.trim().replace(/^(["'])(.*)\1$/, "$2");
  const walk = (list) => {
    for (const r of list) {
      if (r instanceof CSSFontFaceRule) {
        const src = [...r.style.getPropertyValue("src").matchAll(/url\(\s*(["']?)(.*?)\1\s*\)/g)]
          .map((m) => new URL(m[2], base).href);
        faces.push({ family: unquote(r.style.getPropertyValue("font-family")),
          style: r.style.getPropertyValue("font-style") || "normal", src });
      } else if (r.cssRules) walk(r.cssRules);
    }
  };
  walk(rules);
  return faces;
}
"""

READ_JS = (
    r"""
({ icon, banner }) => {
"""
    + probe.reveal.DRAWN_JS
    + probe.FLOW_OF_JS
    + probe.DRAWN_TEXT_JS
    + r"""
  const drawn = (el) => el.getClientRects().length > 0
    && getComputedStyle(el).visibility !== "hidden";
  const where = (el) => {
    const parts = [];
    for (let e = el; e && e.nodeType === 1 && parts.length < 3; e = e.parentElement) {
      let s = e.tagName.toLowerCase();
      if (e.id) { parts.unshift(`${s}#${e.id}`); break; }
      const same = e.parentElement ? [...e.parentElement.children].filter((c) => c.tagName === e.tagName) : [];
      if (same.length > 1) s += `:nth-of-type(${same.indexOf(e) + 1})`;
      parts.unshift(s);
    }
    return parts.join(" > ");
  };
  const facesIn = """
    + FACES_JS
    + r""";
  const faces = [], unreadSheets = [];
  for (const sheet of document.styleSheets) {
    let rules;
    try { rules = sheet.cssRules; } catch (e) { unreadSheets.push(sheet.href); continue; }
    faces.push(...facesIn(rules, sheet.href || location.href));
  }
  const SKIP = new Set(["SCRIPT", "STYLE", "NOSCRIPT", "TEMPLATE", "TITLE"]);
  const NUMBERS = 'td, th, output, [aria-live]:not([aria-live="off"]), [role="status"], [role="timer"], [role="log"], [role="marquee"]';
  const placed = placedTest();
  const drawnText = drawnTextTest((el) => el.checkVisibility({ visibilityProperty: true }) && placed(el));
  const letters = (el) => (drawnText(el).match(/\p{L}/gu) ?? []).length;
  const texts = [];
  for (const el of [document.body, ...document.body.querySelectorAll("*")]) {
    if (SKIP.has(el.tagName)) continue;
    const own = [...el.childNodes].filter((c) => c.nodeType === 3).map((c) => c.data)
      .join("").replace(/\s+/g, " ").trim();
    if (!own || !drawn(el)) continue;
    const cs = getComputedStyle(el);
    const holder = /\d/.test(own) ? el.closest(NUMBERS) : null;
    el.setAttribute("data-vault-net", texts.length);
    const read = { where: where(el), text: own, family: cs.fontFamily, weight: cs.fontWeight,
      style: cs.fontStyle, stretch: cs.fontStretch, size: parseFloat(cs.fontSize),
      caps: cs.fontVariantCaps, synthesis: cs.fontSynthesisSmallCaps,
      features: cs.fontFeatureSettings, numeric: cs.fontVariantNumeric, variations: cs.fontVariationSettings,
      numbers: !!holder, letters: holder ? letters(holder) : 0 };
    if (read.numbers) {
      const probe = document.createElement("span");
      probe.style.cssText = "position:absolute;visibility:hidden;white-space:pre;font-size:100px;font-variant-numeric:tabular-nums";
      for (const p of ["fontFamily", "fontWeight", "fontStyle", "fontStretch"]) probe.style[p] = cs[p];
      document.body.append(probe);
      read.advances = [..."0123456789"].map((d) => { probe.textContent = d; return probe.getBoundingClientRect().width; });
      probe.remove();
    }
    texts.push(read);
  }
  const ACTION = 'a, button, nav, li, label, summary, [role="button"], [role="link"], [role="menuitem"], [role="tab"]';
  const declared = icon ? [...document.querySelectorAll(icon)] : [];
  const images = [];
  const urls = (v) => [...v.matchAll(/url\(\s*(["']?)(.*?)\1\s*\)/g)].map((m) => new URL(m[2], location.href).href);
  for (const el of document.body.querySelectorAll("*")) {
    if (!drawn(el)) continue;
    const cs = getComputedStyle(el);
    let src = [...urls(cs.backgroundImage), ...urls(cs.maskImage || cs.webkitMaskImage || "")];
    if (el.tagName === "IMG" && (el.currentSrc || el.src)) src.unshift(el.currentSrc || el.src);
    if (el.tagName === "INPUT" && el.type === "image" && el.src) src.unshift(el.src);
    if (!src.length) continue;
    const box = el.getBoundingClientRect();
    images.push({ where: where(el), src, width: box.width, height: box.height,
      action: !!el.closest(ACTION), declared: declared.some((d) => d === el || d.contains(el)) });
  }
  const footer = [...document.querySelectorAll('footer, [role="contentinfo"]')];
  return {
    faces, unreadSheets, texts, images,
    preloads: [...document.querySelectorAll('link[rel~="preload" i][as="font" i][href]')]
      .map((l) => ({ href: l.href, crossorigin: l.hasAttribute("crossorigin") })),
    scripts: [...document.scripts].filter((s) => !s.src).map((s) => s.textContent),
    styles: [...document.querySelectorAll("style")].map((s) => s.textContent),
    inline: [...document.querySelectorAll("[style]")].map((e) => [where(e), e.getAttribute("style")]),
    footer: footer.length ? footer.flatMap((f) => [...f.querySelectorAll("a[href]")]
      .map((a) => [a.textContent.replace(/\s+/g, " ").trim(), a.getAttribute("href")])) : null,
    banner: banner ? [...document.querySelectorAll(banner)].some(drawn) : null,
  };
}
"""
)

STORES_JS = r"""
async () => {
  const names = {
    "local storage": () => Object.keys(localStorage),
    "session storage": () => Object.keys(sessionStorage),
    "IndexedDB": async () => (await indexedDB.databases()).map((d) => d.name),
    "Cache Storage": async () => window.caches ? await caches.keys() : [],
    "service worker": async () => navigator.serviceWorker
      ? (await navigator.serviceWorker.getRegistrations()).map((r) => r.scope) : [],
  };
  const read = {};
  for (const [store, list] of Object.entries(names)) {
    try { read[store] = await list(); } catch (e) { read[store] = null; }
  }
  return read;
}
"""

LOADS_JS = r"""
async (font, text) => {
  try { await document.fonts.load(font, text); return true; }
  catch (e) { if ([...document.fonts].some((f) => f.status === "error")) return false; throw e; }
}
"""

FAILED_FOR_JS = (
    r"""
async ({ families, weight, style, stretch, text }) => {
  const loads = """
    + LOADS_JS
    + r""";
  const failed = [];
  for (const family of families) {
    if (!await loads(`${style} ${weight} ${stretch} 16px ${family}`, text)) failed.push(family);
  }
  return failed;
}
"""
)

DISTINCT_JS = (
    r"""
async ({ family, weight, style, stretch = "normal" }) => {
  const loads = """
    + LOADS_JS
    + r""";
  const S = 200, N = 64;
  const font = `${style} ${weight} ${stretch} ${S}px ${family}`;
  if (!await loads(font, "Il1")) return null;
  const ink = (ch) => {
    const c = document.createElement("canvas"); c.width = S * 2; c.height = S * 2;
    const x = c.getContext("2d"); x.font = font; x.fillText(ch, S / 2, S * 1.5);
    const d = x.getImageData(0, 0, c.width, c.height).data;
    let t = Infinity, b = -1, l = Infinity, r = -1;
    for (let y = 0; y < c.height; y++) for (let i = 0; i < c.width; i++) {
      if (d[(y * c.width + i) * 4 + 3] > 127) { t = Math.min(t, y); b = Math.max(b, y); l = Math.min(l, i); r = Math.max(r, i); }
    }
    if (b < 0) return null;
    const o = document.createElement("canvas"); o.width = 2 * N; o.height = N;
    const w = (r - l + 1) * N / (b - t + 1);
    o.getContext("2d").drawImage(c, l, t, r - l + 1, b - t + 1, N - w / 2, 0, w, N);
    const od = o.getContext("2d").getImageData(0, 0, 2 * N, N).data;
    return Array.from({ length: 2 * N * N }, (_, i) => od[i * 4 + 3] > 127);
  };
  const glyphs = Object.fromEntries([..."Il1"].map((ch) => [ch, ink(ch)]));
  const apart = (a, b) => {
    if (!a || !b) return null;
    let only = 0, either = 0;
    for (let i = 0; i < a.length; i++) { if (a[i] || b[i]) either++; if (a[i] !== b[i]) only++; }
    return only / either;
  };
  return Object.fromEntries([["I", "l"], ["I", "1"], ["l", "1"]].map(([a, b]) => [a + b, apart(glyphs[a], glyphs[b])]));
}
"""
)

UNBROTLI_JS = r"""
async (url) => {
  const bytes = new Uint8Array(await (await fetch(url)).arrayBuffer());
  let s = "";
  for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(s);
}
"""


class _Brotli(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        body = self.server.blobs.get(self.path)
        self.send_response(200)
        if body is None:
            body = b"<!doctype html><title>unbrotli</title>"
            self.send_header("Content-Type", "text/html")
        else:
            self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Encoding", "br")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


@contextlib.contextmanager
def unbrotli(context):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Brotli)
    server.blobs = {}
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_address[1]}"
    page = context.new_page()
    try:
        page.goto(base + "/")

        def decode(data):
            path = f"/{len(server.blobs)}"
            server.blobs[path] = bytes(data)
            return base64.b64decode(page.evaluate(UNBROTLI_JS, base + path))

        yield decode
    finally:
        page.close()
        server.shutdown()


FIRST_VIEW_JS = r"""
() => {
  const texts = [];
  const walk = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let n = walk.nextNode(); n; n = walk.nextNode()) {
    const el = n.parentElement;
    if (!n.data.trim() || !el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
    const range = document.createRange();
    range.selectNodeContents(n);
    const seen = [...range.getClientRects()].some((r) => r.width > 0 && r.height > 0
      && r.top < innerHeight && r.bottom > 0 && r.left < innerWidth && r.right > 0);
    if (!seen) continue;
    if (!el.hasAttribute("data-vault-first")) {
      el.setAttribute("data-vault-first", texts.length);
      texts.push("");
    }
    texts[el.getAttribute("data-vault-first")] += n.data;
  }
  return texts;
}
"""


FETCH_JS = r"""
async (url) => {
  try {
    const got = await fetch(url);
    return got.ok ? [...new Uint8Array(await got.arrayBuffer())] : null;
  } catch (e) { return null; }
}
"""


BOXES_JS = (
    r"""
async () => {
  const where = (el) => {
    const src = el.getAttribute('src') || el.getAttribute('poster') || '';
    return el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (src ? ` (${src.slice(0, 60)})` : '');
  };
  const inFlow = (el) => {
    for (let e = el; e; e = e.parentElement) {
      if (['absolute', 'fixed'].includes(getComputedStyle(e).position)) return false;
    }
    return el.getClientRects().length > 0;
  };
  const unloaded = location.origin + '/__vault_unloaded__';
  const sized = async (el) => {
    if (el.tagName === 'IMG') return el.complete && el.naturalWidth > 0;
    if (el.poster || el.readyState > 0) return true;
    const read = new Promise((done) => {
      el.addEventListener('loadedmetadata', () => done(true), { once: true });
      el.addEventListener('error', () => done(false), { once: true, capture: true });
      setTimeout(() => done(false), %d);
    });
    el.preload = 'metadata';
    el.load();
    return read;
  };
  const boxes = [];
  for (const el of [...document.querySelectorAll('img, video')].filter(inFlow)) {
    if (!await sized(el)) { boxes.push({ where: where(el), failed: true }); continue; }
    const loaded = [el.offsetWidth, el.offsetHeight];
    const whole = el.parentElement.tagName === 'PICTURE' ? el.parentElement : el;
    const copy = document.implementation.createHTMLDocument().importNode(whole, true);
    const media = copy.matches('img, video') ? copy : copy.querySelector('img');
    for (const source of copy.querySelectorAll('source')) {
      if (source.hasAttribute('srcset')) source.setAttribute('srcset', unloaded);
      else source.remove();
    }
    if (media.tagName === 'VIDEO') {
      media.removeAttribute('src');
      if (media.hasAttribute('poster')) media.setAttribute('poster', unloaded);
    } else {
      media.removeAttribute('srcset');
      media.setAttribute('loading', 'eager');
      media.setAttribute('src', unloaded);
    }
    whole.replaceWith(copy);
    const before = [media.offsetWidth, media.offsetHeight];
    copy.replaceWith(whole);
    boxes.push({ where: where(el), loaded, before });
  }
  return boxes;
}
"""
    % QUIET_MS
)


def _weigh(cdp):
    urls, sizes = {}, {}

    def more(e):
        sizes[e["requestId"]] = sizes.get(e["requestId"], 0) + e["encodedDataLength"]

    cdp.on(
        "Network.requestWillBeSent",
        lambda e: urls.__setitem__(e["requestId"], e["request"]["url"]),
    )
    cdp.on("Network.dataReceived", more)
    cdp.on(
        "Network.loadingFinished",
        lambda e: sizes.__setitem__(e["requestId"], e["encodedDataLength"]),
    )
    cdp.send("Network.enable")
    return lambda: [(urls.get(k, k), n) for k, n in sizes.items()]


def _in_flight(page):
    pending = set()
    page.on("request", lambda r: pending.add(r))
    page.on("requestfinished", lambda r: pending.discard(r))
    page.on("requestfailed", lambda r: pending.discard(r))
    return pending


def _settle(page, pending):
    still = 0
    for _ in range(QUIET_MS // POLL_MS):
        page.wait_for_timeout(POLL_MS)
        still = 0 if pending else still + 1
        if still == 2:
            break


def _boxes(page, pending):
    for _ in range(SCROLLS):
        page.evaluate("() => scrollBy({ top: innerHeight, behavior: 'instant' })")
        page.wait_for_timeout(STEP_MS)
    _settle(page, pending)
    page.evaluate("() => scrollTo({ top: 0, behavior: 'instant' })")
    return page.evaluate(BOXES_JS)


def _platform_fonts(cdp, attribute, count):
    from playwright.sync_api import Error as PlaywrightError

    cdp.send("DOM.enable")
    cdp.send("CSS.enable")
    root = cdp.send("DOM.getDocument")["root"]["nodeId"]
    marked = cdp.send(
        "DOM.querySelectorAll", {"nodeId": root, "selector": f"[{attribute}]"}
    )["nodeIds"]
    held = runner.send_all(
        cdp, "DOM.getAttributes", [{"nodeId": node} for node in marked]
    )
    nodes = {}
    for node, got in zip(marked, held, strict=True):
        pairs = got["attributes"]
        nodes[int(dict(zip(pairs[::2], pairs[1::2], strict=True))[attribute])] = node
    if not nodes.keys() >= set(range(count)):
        raise PlaywrightError("the page redrew its text while it was read")
    asked = [{"nodeId": nodes[n]} for n in range(count)]
    got = runner.send_all(cdp, "CSS.getPlatformFontsForNode", asked)
    return [answer["fonts"] for answer in got]


def _first_views(context, url, timeout):
    seen = []
    for width in (conditions.PHONE_WIDTH, conditions.DESKTOP_WIDTH):
        page = context.new_page()
        try:
            page.set_default_timeout(timeout)
            conditions.load(page, url, width, conditions.HEIGHTS)
            conditions.family_by_failed_face(page)
            texts = page.evaluate(FIRST_VIEW_JS)
            fonts = _platform_fonts(
                context.new_cdp_session(page), "data-vault-first", len(texts)
            )
            seen += [
                {"text": text, "fonts": used}
                for text, used in zip(texts, fonts, strict=True)
            ]
        finally:
            page.close()
    return seen


def read_files(browser, url, *, declared, timeout):
    context = runner.new_context(browser)
    try:
        page = context.new_page()
        page.set_default_timeout(timeout)
        responses, requested = [], []
        page.on("response", lambda r: responses.append(r))
        page.on("request", lambda r: requested.append(r.url))
        dev = watch_dev(page)
        pending = _in_flight(page)
        weighed = _weigh(context.new_cdp_session(page))
        page.goto(url, wait_until="load")
        _settle(page, pending)
        transfers = weighed()
        failed = conditions.family_by_failed_face(page)
        read = page.evaluate(
            READ_JS,
            {"icon": declared.get("icon"), "banner": declared.get("cookie-banner")},
        )
        used = _platform_fonts(
            context.new_cdp_session(page), "data-vault-net", len(read["texts"])
        )
        for text, fonts in zip(read["texts"], used, strict=True):
            text["fonts"] = fonts
            text["failed_families"] = _failed_for(page, text, failed.values())
        from playwright.sync_api import Error as PlaywrightError

        bodies, unread = {}, []
        for r in responses:
            kind = r.request.resource_type
            if kind in ("font", "image", "stylesheet", "script") and not (
                300 <= r.status < 400
            ):
                try:
                    bodies[r.url] = (kind, r.body())
                except PlaywrightError as exc:
                    expected(exc, "said as not judged")
                    unread.append((r.url, kind, runner.first_line(exc)))
        for href in {link["href"] for link in read["preloads"]} - set(bodies):
            data = page.evaluate(FETCH_JS, href)
            if data is not None:
                bodies[href] = ("font", bytes(data))
        read["faces_unread"] = []
        for href in read.pop("unreadSheets"):
            kind, body = bodies.get(href, (None, None))
            got, missing = sheets.read(
                page, href, FACES_JS, _text(body) if kind == "stylesheet" else None
            )
            read["faces"] += [face for each in got for face in each]
            read["faces_unread"] += missing
        fonts = {}
        with unbrotli(context) as decode:
            for src in {s for face in read["faces"] for s in face["src"]} | {
                u for u, (kind, _) in bodies.items() if kind == "font"
            }:
                data = bodies.get(src, (None, None))[1] or _data_url(src)
                if data is None:
                    why = next((w for u, _, w in unread if u == src), None)
                    if why:
                        fonts[src] = f"its body was not read: {why}"
                    continue
                try:
                    fonts[src] = fontfile.read(data, decode)
                except fontfile.FontError as exc:
                    expected(exc, "said as not judged")
                    fonts[src] = str(exc)
        faces = sorted(
            {
                (_stack(t["family"])[0], t["weight"], t["style"], _width(t))
                for t in read["texts"]
                if _stack(t["family"])
            }
        )
        read["distinct"] = [
            [
                family,
                weight,
                style,
                width,
                page.evaluate(
                    DISTINCT_JS,
                    {
                        "family": _css_family(family),
                        "weight": weight,
                        "style": style,
                        "stretch": width,
                    },
                ),
            ]
            for family, weight, style, width in faces
        ]
        read["first_view"] = (
            _first_views(context, url, timeout) if read["preloads"] else []
        )
        read["failed_faces"] = list(failed)
        read["cookies"] = context.cookies()
        read["stores"] = page.evaluate(STORES_JS)
        read["requested"] = requested
        read["unread"] = unread
        read["bodies"] = {u: (kind, data) for u, (kind, data) in bodies.items()}
        read["fonts"] = fonts
        read["url"] = page.url
        read["dev"] = list(dev)
        read["refused"] = [r.url for r in responses if not r.ok]
        read["transfers"] = transfers
        read["boxes"] = _boxes(page, pending)
        return read
    finally:
        context.close()


def _width(text):
    percent = float(text["stretch"].rstrip("%"))
    return WIDTHS[min(WIDTHS, key=lambda w: abs(w - percent))]


def _failed_for(page, text, failed):
    names = {f.lower() for f in failed}
    asked = {_css_family(f): f for f in _stack(text["family"]) if f.lower() in names}
    if not asked:
        return []
    got = page.evaluate(
        FAILED_FOR_JS,
        {
            "families": list(asked),
            "weight": text["weight"],
            "style": text["style"],
            "stretch": _width(text),
            "text": text["text"],
        },
    )
    return [asked[f] for f in got]


def _data_url(src):
    if not src.startswith("data:"):
        return None
    head, _, payload = src[5:].partition(",")
    if head.endswith(";base64"):
        return base64.b64decode(payload)
    return urllib.parse.unquote_to_bytes(payload)


def _stack(value):
    return [
        f.strip().strip("\"'")
        for f in re.findall(r'"[^"]*"|\'[^\']*\'|[^,]+', value)
        if f.strip().strip("\"'")
    ]


def _css_family(family):
    return (
        family if family.lower() in GENERIC else '"' + family.replace('"', '\\"') + '"'
    )


class _Faces:
    def __init__(self, read):
        self.by_name = collections.defaultdict(list)
        self.families = collections.defaultdict(set)
        self.italic = collections.defaultdict(bool)
        for src, font in read["fonts"].items():
            if isinstance(font, fontfile.Font) and font.postscript:
                self.by_name[font.postscript].append((src, font))
        for face in read["faces"]:
            for src in face["src"]:
                self.families[src].add(face["family"].lower())
                if face["style"].startswith(("italic", "oblique")):
                    self.italic[src] = True
        self.web = {face["family"].lower() for face in read["faces"]}

    def files(self, used):
        return (
            self.by_name.get(used.get("postScriptName"), [])
            if used["isCustomFont"]
            else []
        )

    def is_family(self, used, family):
        family = family.lower()
        files = self.files(used)
        if files:
            return any(family in self.families[src] for src, _ in files)
        return used["familyName"].lower() == family

    def drawn(self, fonts, family):
        if family.lower() in GENERIC:
            return sorted(fonts, key=lambda f: -f["glyphCount"])[:1]
        return [f for f in fonts if self.is_family(f, family)]

    def first(self, text):
        stack = _stack(text["family"])
        return self.drawn(text["fonts"], stack[0]) if stack else []

    def lost(self, text):
        left = text["fonts"]
        for family in _stack(text["family"]):
            if family in text["failed_families"]:
                return family
            drawn = self.drawn(left, family)
            left = [f for f in left if f not in drawn]
            if not left:
                break
        return None


def _left_unjudged(answers, line, text, faces):
    lost = faces.lost(text)
    if lost is None:
        return False
    answers.unjudged(line, text["where"], conditions.never_loaded(lost))
    return True


def findings(table, read, *, declared):
    answers = rule_table.Answers(table, "where")
    faces = _Faces(read)
    checks = {
        "coverage": _coverage,
        "distinct": _distinct,
        "small-caps": _small_caps,
        "features": _features,
        "tabular": _tabular,
        "variable": _variable,
        "opsz": _opsz,
        "vector": _vector,
        "preload": _preload,
        "reserved": _reserved,
        "weight": _weight,
        "woff2": _woff2,
        "banner": functools.partial(_banner, declared=declared),
        "cookies-page": functools.partial(
            _cookies_page,
            listed=[t for x in table if x.check == "banner" for t in x.value],
        ),
    }
    for line in table:
        checks[line.check](answers, line, read, faces)
    return answers.done()


def _coverage(answers, line, read, faces):
    for t in read["texts"]:
        stack = _stack(t["family"])
        if not stack or not t["fonts"]:
            continue
        answers.met(line)
        if _left_unjudged(answers, line, t, faces):
            continue
        first = faces.first(t)
        if read["faces_unread"] and stack[0].lower() not in faces.web:
            answers.unjudged(
                line,
                t["where"],
                f"{stack[0]} has no @font-face rule read, and "
                f"{', '.join(map(_short, read['faces_unread']))} went unread",
            )
            continue
        if not first:
            answers.miss(
                line, t["where"], f"{stack[0]} draws none of {_quote(t['text'])}"
            )
            continue
        missing = ""
        if stack[0].lower() in faces.web:
            held = set().union(*(f.chars for u in first for _, f in faces.files(u)))
            gone = dict.fromkeys(
                c for c in t["text"] if not c.isspace() and ord(c) not in held
            )
            missing = f" ({''.join(gone)})" if gone else ""
        for used in t["fonts"]:
            if used in first or _on_purpose(used, stack[1:], faces):
                continue
            how = (
                "a later family"
                if any(faces.is_family(used, f) for f in stack[1:])
                else "the browser's installed fallback"
            )
            answers.miss(
                line,
                t["where"],
                f"{used['glyphCount']} glyph(s){missing} of {_quote(t['text'])} fall to "
                f"{used['familyName']}, {how}, not {stack[0]}",
            )


def _preload(answers, line, read, faces):
    links = read["preloads"]
    if not links:
        return
    answers.met(line)
    files = list(dict.fromkeys(link["href"] for link in links))
    if len(files) > line.value:
        answers.miss(
            line,
            "head",
            f"preloads {len(files)} font files, over {line.value}: "
            f"{', '.join(map(_short, files))}",
        )
    drawing = {
        src
        for text in read["first_view"]
        for used in text["fonts"]
        for src, font in faces.files(used)
        if any(ord(c) in font.chars for c in text["text"] if not c.isspace())
    }
    for link in links:
        href = link["href"]
        where = f"preload of {_short(href)}"
        if not link["crossorigin"]:
            answers.miss(line, where, "has no crossorigin, so the file loads twice")
        _, data = read["bodies"].get(href, (None, None))
        if data is None:
            answers.unjudged(line, where, "its file was not read")
            continue
        if not data.startswith(WOFF2):
            answers.miss(line, where, "is not a woff2 file")
        elif href not in drawing:
            answers.miss(
                line, where, "draws no text in the first view of a phone or a desktop"
            )


def _reserved(answers, line, read, faces):
    for box in read["boxes"]:
        if box.get("failed"):
            answers.unjudged(line, box["where"], "its image did not load")
            continue
        answers.met(line)
        if any(
            abs(a - b) > ROUNDING_PX
            for a, b in zip(box["loaded"], box["before"], strict=True)
        ):
            (w0, h0), (w, h) = box["before"], box["loaded"]
            answers.miss(
                line,
                box["where"],
                f"takes {w0}×{h0} px before its file loads and {w}×{h} px after",
            )


def _weight(answers, line, read, faces):
    if read["dev"]:
        answers.unjudged(line, "page", _dev_reason(read["dev"]))
        return
    answers.met(line)
    total = sum(n for _, n in read["transfers"])
    if total > line.value * 1024:
        heaviest = sorted(read["transfers"], key=lambda x: -x[1])[:5]
        listed = ", ".join(f"{_short(u)} {n / 1024:.0f} KiB" for u, n in heaviest)
        answers.miss(
            line,
            "page",
            f"the first load transfers {total / 1024:.0f} KiB, over {line.value} KiB; heaviest: {listed}",
        )


def _woff2(answers, line, read, faces):
    for url, (kind, data) in read["bodies"].items():
        if kind != "font" or url in read["refused"]:
            continue
        answers.met(line)
        if not data.startswith(WOFF2):
            answers.miss(line, _short(url), "a web font that is not a WOFF2 file")
    for url, kind, why in read["unread"]:
        if kind == "font":
            answers.unjudged(line, _short(url), f"its body was not read: {why}")


def _on_purpose(used, later, faces):
    return any(
        faces.is_family(used, f) and (f.lower() in faces.web or "emoji" in f.lower())
        for f in later
    )


def _distinct(answers, line, read, faces):
    for family, weight, style, width, apart in read["distinct"]:
        if apart is None:
            answers.unjudged(line, family, conditions.never_loaded(family))
            continue
        for a, b in PAIRS:
            got = apart.get(a + b)
            if got is None:
                answers.unjudged(line, family, f"{family} draws no {a} or no {b}")
                continue
            answers.met(line)
            if got < line.value:
                answers.miss(
                    line,
                    f"{family} {weight} {style}{'' if width == 'normal' else f' {width}'}",
                    f"{a} and {b} differ by {got:.3f} of their ink, under {line.value}",
                )


def _small_caps(answers, line, read, faces):
    for t in read["texts"]:
        wanted = SMALL_CAPS.get(t["caps"])
        if not wanted:
            continue
        if _left_unjudged(answers, line, t, faces):
            continue
        files = [pair for used in faces.first(t) for pair in faces.files(used)]
        if not files:
            answers.unjudged(
                line,
                t["where"],
                f"{t['caps']} in an installed face, whose file the page does not load",
            )
            continue
        answers.met(line)
        held = set().union(*(f.features for _, f in files))
        for tag in wanted:
            if tag not in held:
                answers.miss(
                    line,
                    t["where"],
                    f"{t['caps']} from a face with no {tag}: synthesised",
                )
        if t["synthesis"] != "none":
            answers.miss(
                line,
                t["where"],
                f"font-synthesis-small-caps is {t['synthesis']}, not none",
            )
        if t["style"] != "normal" and not any(
            f.italic or faces.italic[src] for src, f in files
        ):
            answers.miss(
                line,
                t["where"],
                f"{t['style']} small capitals from an upright face: a synthesised slant",
            )


def _features(answers, line, read, faces):
    for t in read["texts"]:
        on = [
            tag
            for tag, value in re.findall(r'"(\w{4})"\s*(\w*)', t["features"])
            if value in ("", "on") or (value.isdigit() and int(value) > 0)
        ]
        numeric = [
            NUMERIC[value]
            for value in t["numeric"].split()
            if value in NUMERIC and re.search("[0-9]", t["text"])
        ]
        if not on and not numeric:
            continue
        files = [pair for used in faces.first(t) for pair in faces.files(used)]
        held = set().union(*(f.features for _, f in files)) if files else None
        answers.met(line)
        for tag in on:
            if tag in EQUIVALENT:
                answers.miss(
                    line,
                    t["where"],
                    f'font-feature-settings switches on "{tag}", which {EQUIVALENT[tag]} sets',
                )
        needed = [tag for tag in on if tag not in EQUIVALENT] + numeric
        if needed and _left_unjudged(answers, line, t, faces):
            continue
        for tag in needed:
            if held is None:
                answers.unjudged(
                    line,
                    t["where"],
                    f'"{tag}" in an installed face, whose file the page does not load',
                )
            elif tag not in held:
                answers.miss(
                    line,
                    t["where"],
                    f'"{tag}" is switched on, and the face has no {tag}',
                )
    blocks = [
        (sel.strip(), body)
        for css in read["styles"]
        + [d for kind, d in read["bodies"].values() if kind == "stylesheet"]
        for sel, body in re.findall(
            r"([^{}]*)\{([^{}]*)\}", re.sub(r"/\*.*?\*/", "", _text(css), flags=re.S)
        )
    ] + [(where, style) for where, style in read["inline"]]
    for url, kind, why in read["unread"]:
        if kind == "stylesheet":
            answers.unjudged(
                line,
                _short(url),
                f"the stylesheet's body was not read, so its rules' order is not: {why}",
            )
    for where, body in blocks:
        names = [
            d.split(":", 1)[0].strip().lower() for d in body.split(";") if ":" in d
        ]
        if not any(FEATURE_PROPERTY.fullmatch(n) for n in names):
            continue
        answers.met(line)
        shorthand = max((i for i, n in enumerate(names) if n == "font"), default=0)
        for n in names[:shorthand]:
            if FEATURE_PROPERTY.fullmatch(n):
                answers.miss(
                    line, where, f"{n} comes before the font shorthand, which resets it"
                )


def _text(css):
    return css.decode("utf8", "replace") if isinstance(css, bytes) else css


def _tabular(answers, line, read, faces):
    for t in read["texts"]:
        if not t["numbers"] or t["letters"] > line.value:  # ruling:R891-1
            continue
        if _left_unjudged(answers, line, t, faces):
            continue
        answers.met(line)
        widths = sorted(set(t.get("advances", [])))
        if len(widths) > 1:
            answers.miss(
                line,
                t["where"],
                f"{_quote(t['text'])}: {_stack(t['family'])[0]} draws its figures at {len(widths)} advances, even with tabular-nums",
            )


def _drawn_by(read, faces):
    out = collections.defaultdict(list)
    for t in read["texts"]:
        for used in faces.first(t):
            for src, font in faces.files(used):
                if font.axes:
                    out[src].append(t)
    return [(src, read["fonts"][src], texts) for src, texts in out.items()]


def _leave_lost_unjudged(answers, line, read, faces):
    for t in read["texts"]:
        _left_unjudged(answers, line, t, faces)


def _variable(answers, line, read, faces):
    _leave_lost_unjudged(answers, line, read, faces)
    for src, font, texts in _drawn_by(read, faces):
        answers.met(line)
        weights = {float(t["weight"]) for t in texts}
        between = any(w % 100 for w in weights)
        width = any(t["stretch"] not in ("100%", "normal") for t in texts)
        grade = any("GRAD" in t["variations"] for t in texts)
        if len(weights) < line.value and not (between or width or grade):
            shown = ", ".join(f"{w:g}" for w in sorted(weights))
            answers.miss(
                line,
                _short(src),
                f"a variable file ({', '.join(font.axes)}) drawing weight {shown} alone, under {line.value} weights, with no in-between weight, width or grade",
            )


def _opsz(answers, line, read, faces):
    _leave_lost_unjudged(answers, line, read, faces)
    for src, font, texts in _drawn_by(read, faces):
        if "opsz" not in font.axes:
            continue
        answers.met(line)
        sizes = {t["size"] for t in texts}
        if not (min(sizes) < line.value <= max(sizes)):
            span = (
                f"{min(sizes):g}–{max(sizes):g} px"
                if len(sizes) > 1
                else f"{min(sizes):g} px"
            )
            answers.miss(
                line,
                _short(src),
                f"an opsz axis on a face drawn at {span} alone, not both under and from {line.value:g} px",
            )


def _vector(answers, line, read, faces):
    for img in read["images"]:
        small = img["width"] <= line.value and img["height"] <= line.value
        if not (img["declared"] or (img["action"] and small)):
            continue
        for src in img["src"]:
            data = read["bodies"].get(src, (None, None))[1] or _data_url(src)
            if data is None:
                answers.unjudged(line, img["where"], f"{_short(src)} was not fetched")
                continue
            answers.met(line)
            raster = _raster(data)
            if raster:
                answers.miss(
                    line, img["where"], f"an icon drawn from {raster}, {_short(src)}"
                )


def _raster(data):
    head = bytes(data[:64])
    for magic, name in RASTER:
        if head.startswith(magic):
            return f"a {name} file"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "a WebP file"
    if head[4:8] == b"ftyp" and head[8:12] in (b"avif", b"avis"):
        return "an AVIF file"
    text = bytes(data[:1024]).decode("utf8", "replace").lstrip("﻿ \t\r\n")
    if text.startswith(("<svg", "<?xml", "<!DOCTYPE svg", "<!--")) and "<svg" in text:
        return None
    return "a file of no format read here"


def _banner(answers, line, read, faces, *, declared):
    if "cookie-banner" not in declared:
        answers.unjudged(line, "page", "no parts declaration names the cookie-banner")
        return
    answers.met(line)
    storage = _storage(read, line.value)
    if storage.consent:
        if not read["banner"]:
            answers.miss(
                line,
                "page",
                f"needs consent ({'; '.join(storage.consent)}), and no cookie-banner shows",
            )
    elif storage.unread:
        answers.unjudged(
            line,
            "page",
            f"{', '.join(storage.unread)} could not be read, so consent is not ruled out",
        )
    elif read["banner"]:
        answers.miss(
            line,
            "page",
            "a cookie-banner shows, and the page sets only strictly necessary storage",
        )


Storage = collections.namedtuple("Storage", "held consent unread")


def _storage(read, listed):
    names = [t for t in listed if "." not in t]
    hosts = [t for t in listed if "." in t]
    entries = [(store, k) for store, keys in read["stores"].items() for k in keys or ()]
    site = urllib.parse.urlsplit(read["url"]).hostname or ""
    consent = []
    for c in read["cookies"]:
        domain = c["domain"].lstrip(".")
        if any(c["name"].startswith(n) for n in names):
            consent.append(f"cookie {c['name']}")
        elif not (site.endswith(domain) or domain.endswith(site)):
            consent.append(f"cookie {c['name']} for {domain}, another site")
    consent += [
        f"{store} entry {k}"
        for store, k in entries
        if any(k.startswith(n) for n in names)
    ]
    scripts = read["scripts"] + [
        _text(d) for kind, d in read["bodies"].values() if kind == "script"
    ]
    for h in hosts:
        if any(h in urllib.parse.urlsplit(u).netloc for u in read["requested"]):
            consent.append(f"a request to {h}")
        elif any(h in s for s in scripts):
            consent.append(f"a script naming {h}")
    return Storage(
        held=[f"cookie {c['name']}" for c in read["cookies"]]
        + [f"{store} entry {k}" for store, k in entries],
        consent=consent,
        unread=[
            f"{kind} {_short(url)}"
            for url, kind, _ in read["unread"]
            if kind == "script"
        ]
        + [f"the page's {s}" for s, keys in read["stores"].items() if keys is None],
    )


def _cookies_page(answers, line, read, faces, *, listed):
    if any(
        line.value.search(text) or line.value.search(href)
        for text, href in read["footer"] or ()
    ):
        answers.met(line)
        return
    storage = _storage(read, listed)
    if owed := storage.held or storage.consent:
        where, lacks = (
            ("page", "no footer, so no footer link to a cookies page")
            if read["footer"] is None
            else ("footer", f"no footer link matches {line.value.pattern}")
        )
        answers.miss(line, where, f"{lacks}, and the page has {'; '.join(owed)}")
    elif storage.unread:
        answers.unjudged(
            line,
            "page",
            f"{', '.join(storage.unread)} could not be read, so storage is not ruled out",
        )


# guess, #313
def _quote(text):
    return repr(text if len(text) <= 40 else text[:39] + "…")


def _short(src):
    return src if not src.startswith("data:") else src[:40] + "…"


def files_report(url, found, read):
    lines = [f"check-load --files: {url}"]
    for src, kind, why in read["unread"]:
        lines.append(f"  {kind} not read: {_short(src)}: {why}")
    lines += [f"  {conditions.drawn_in_fallback(f)}" for f in read["failed_faces"]]
    for src in read["faces_unread"]:
        lines.append(
            f"  stylesheet not read: {_short(src)}: its @font-face rules are unknown"
        )
    for src, font in read["fonts"].items():
        if not isinstance(font, fontfile.Font):
            lines.append(f"  font not read: {_short(src)}: {font}")
    for f in found:
        lines.append(f"{f['id']}: {f['answer']}")
        for m in f["misses"]:
            lines.append(f"  - [{m['check']}] {m['where']}: {m['what']}")
        for m in f["unjudged"]:
            lines.append(f"  ? [{m['check']}] {m['where']}: {m['what']}")
    return "\n".join(lines)


def files_main(at):
    when, json_path = answers_file.start(at.out, "files.json")
    server, url = serve(at.url)

    def run():
        with runner.chromium() as browser:
            return read_files(browser, url, declared=at.declared, timeout=at.timeout)

    try:
        read, code = runner.run_browser(run, at.timeout, url=at.url)
    finally:
        if server:
            server.shutdown()
    if code:
        return code
    found = findings(at.lines, read, declared=at.declared)
    answers_file.write(
        json_path,
        at.url,
        when,
        answers={f["id"]: f["answer"] for f in found},
        findings=found,
        fonts={
            _short(src): font._replace(
                chars=len(font.chars), features=sorted(font.features)
            )._asdict()
            if isinstance(font, fontfile.Font)
            else {"error": font}
            for src, font in read["fonts"].items()
        },
    )
    print(files_report(at.url, found, read))
    return 1 if any(f["misses"] for f in found) else 0


def _record(name, answer, *notes):
    print(f"{name}: {answer}")
    for note in notes:
        print(f"  - {note}")


def _shift_record(runs, pressed):
    loads = [r["shifts"] for r in runs]
    value, moved = shift_window.worst_shift(loads, pressed["shifts"])
    if value <= SHIFT_LIMIT:
        _record("vault.layout-shift", "pass", f"CLS {value:.3f}")
        return False
    _record(
        "vault.layout-shift",
        "fail",
        f"{', '.join(moved[:5])}: CLS {value:.3f}, over {SHIFT_LIMIT}",
    )
    return True


def _delay_record(pressed):
    presses = pressed["presses"]
    slow = [
        f"{name}: {ms:.0f} ms to answer {how}, over {DELAY_LIMIT_MS} ms"
        for name, how, ms in presses
        if ms > DELAY_LIMIT_MS
    ]
    missed = [
        f"a control not reached: {why}" for why in dict.fromkeys(pressed["unreached"])
    ]
    unpressed = [
        f"{n} more control(s) not pressed: only the first {CONTROLS} are"
        for n in [pressed["unpressed"]]
        if n
    ]
    if slow:
        _record("vault.input-delay", "fail", *slow, *missed, *unpressed)
        return True
    if missed:
        _record("vault.input-delay", "not judged", *missed, *unpressed)
    elif not presses:
        _record("vault.input-delay", "no match")
    else:
        worst = max(ms for _, _, ms in presses)
        note = f"slowest answer {worst:.0f} ms, a lab reading of {len(presses)} interaction(s)"
        _record("vault.input-delay", "pass", note, *unpressed)
    return False


def main(argv):
    at = parse(argv)
    if at.files:
        return files_main(at)
    server, url = serve(at.url)

    def run():
        with runner.chromium() as browser:
            runs = [one_run(browser, url, at.timeout)]
            if runs[0]["dev"]:
                return runs, None
            runs += [one_run(browser, url, at.timeout) for _ in range(at.runs - 1)]
            if not all(r["lcp"] for r in runs):
                return runs, None
            return runs, press_run(browser, url, at.timeout)

    try:
        got, code = runner.run_browser(run, at.timeout, url=at.url)
    finally:
        if server:
            server.shutdown()
    if code:
        return code
    runs, pressed = got
    print(f"check-load: {at.url}")
    if runs[0]["dev"]:
        why = _dev_reason(runs[0]["dev"])
        for name in ("vault.load", "vault.layout-shift", "vault.input-delay"):
            _record(name, "not judged", why)
        return DEV_EXIT
    lcps = [r["lcp"] for r in runs]
    if any(r is None for r in lcps):
        print(
            f"the page drew no LCP element in {sum(r is None for r in lcps)} of {len(lcps)} run(s): no text or image showed"
        )
        return 6
    median = statistics.median(r["ms"] for r in lcps)
    print(
        f"LCP on Lighthouse's throttled phone: {median:.0f} ms, the median of {len(lcps)} run(s); limit {at.limit} ms"
    )
    for r in lcps:
        print(f"  {r['ms']:.0f} ms, {r['element']}")
    slow = median > at.limit
    if slow:
        print(f"over by {median - at.limit:.0f} ms")
    _record("vault.load", "fail" if slow else "pass")
    shifted = _shift_record(runs, pressed)
    stalled = _delay_record(pressed)
    return 1 if slow or shifted or stalled else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
