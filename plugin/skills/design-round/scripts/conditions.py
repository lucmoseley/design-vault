import argparse
import contextlib
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402
from fail_open import expected  # noqa: E402

runner = siblings.load(HERE, "runner.py")
sheets = siblings.load(HERE, "sheets.py")

DESKTOP_SCREEN = (1920, 1080)  # measured: the commonest desktop screen, #183
DESKTOP_BARS = 135  # measured on Windows 11 with Chromium, #197
DESKTOP_WINDOW = (DESKTOP_SCREEN[0], DESKTOP_SCREEN[1] - DESKTOP_BARS)
DESKTOP = f"{DESKTOP_WINDOW[0]}x{DESKTOP_WINDOW[1]}"
with open(
    os.path.join(HERE, "sweep-span.json"),
    encoding="utf8",
) as f:
    SPAN = json.load(f)
LOW, HIGH = SPAN["low"]["value"], SPAN["high"]["value"]
BANDS = (
    ("phone", LOW, 767),
    ("tablet", 768, 1023),
    ("desktop", 1024, HIGH),
)  # guess, #501
PHONE_MAX = BANDS[0][2]
HEIGHTS = (664, 921, 768 - DESKTOP_BARS)  # measured 390x664, 768x921, #252
MOTION_HEIGHTS = (*HEIGHTS[:2], DESKTOP_WINDOW[1])
PHONE_WIDTH, DESKTOP_WIDTH = 390, DESKTOP_SCREEN[0]  # guess, #197
PHONE = {"has_touch": True}  # #229
PHONE_ACROSS = (844, 340)  # guess, #795: a phone on its side
MOBILE = {**PHONE, "is_mobile": True}

SETTLE_JS = r"""
async () => {
  await document.fonts.ready;
  let looping = 0;
  for (const a of document.getAnimations()) { try { a.finish(); } catch (e) { looping++; } }
  await new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  scrollTo({ top: 0, left: 0, behavior: 'instant' });
  return looping;
}
"""

FACES_SETTLED_JS = (
    "() => { document.body?.offsetWidth; return document.fonts.status === 'loaded'; }"
)
ANY_FAILED_FACE_JS = "() => [...document.fonts].some((f) => f.status === 'error')"

FAILED_FACES_JS = r"""
(texts) => {
  const DESCRIPTORS = { weight: 'font-weight', style: 'font-style', stretch: 'font-stretch', unicodeRange: 'unicode-range' };
  const family = (f) => f.family.replace(/^["'\\]+|["'\\]+$/g, '');
  const key = (f) => JSON.stringify([family(f), ...Object.keys(DESCRIPTORS).map((name) => f[name])]);
  const fetched = new Map();
  const walk = (rules) => {
    for (const rule of rules) {
      if (rule instanceof CSSFontFaceRule) {
        const read = (property) => rule.style.getPropertyValue(property);
        const written = Object.entries(DESCRIPTORS).map(([name, property]) => [name, read(property)]).filter(([, value]) => value);
        const face = key(new FontFace(read('font-family'), read('src'), Object.fromEntries(written)));
        fetched.set(face, fetched.get(face) || /\burl\(/.test(read('src')));
      } else if (rule.cssRules) walk(rule.cssRules);
    }
  };
  for (const text of texts) {
    const sheet = new CSSStyleSheet();
    sheet.replaceSync(text);
    walk(sheet.cssRules);
  }
  const failed = [...document.fonts].filter((f) => f.status === 'error' && fetched.get(key(f)) !== false);
  return failed.map((f) => [[family(f), f.weight, f.style].filter((part) => part !== 'normal').join(' '), family(f)]);
}
"""

PLAIN_UA = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
)
SCHEMES = ("light", "dark")
# https://playwright.dev/python/docs/api/class-browser#browser-new-context-option-color-scheme
SCHEME_UNSET = "light"
POINTERS = ("coarse", "fine")
BLOCKABLE = ("script", "image")
# guess, #778: about 130,000 px at a phone's 664, three times the longest page seen (#836)
SCREENS_MOST = 200

DIRECTION_JS = r"""
(() => {
  const set = () => document.documentElement.setAttribute('dir', '%s');
  if (document.documentElement) return set();
  new MutationObserver((_, observer) => {
    if (!document.documentElement) return;
    set();
    observer.disconnect();
  }).observe(document, { childList: true });
})();
"""


EVERY_JS = r"""
  const every = (within) => [...within.querySelectorAll('*')].flatMap((el) =>
    [el, ...(el.shadowRoot ? every(el.shadowRoot) : [])]);
"""


def direction_js(direction):
    return DIRECTION_JS % direction


def height_at(width, heights):
    for (_, low, high), tall in zip(BANDS, heights, strict=True):
        if low <= width <= high:
            return tall
    raise ValueError(f"{width} px is outside {LOW}–{HIGH}")


def is_phone(width):
    return width <= PHONE_MAX


def device(width):
    return PHONE if is_phone(width) else {}


VIEWPORTS = tuple(
    (name, width, height_at(width, HEIGHTS))
    for name, width in (
        ("desktop", DESKTOP_WIDTH),
        ("phone", PHONE_WIDTH),
    )
)


def size_arg(p, flag, value, *, number=int, example=DESKTOP):
    try:
        w, h = (number(n) for n in value.lower().split("x", 1))
    except ValueError:
        p.error(f"{flag} wants WxH, e.g. {example} — got {value!r}")
    return {"width": w, "height": h}


def day(value):
    try:
        date = datetime.date.fromisoformat(value)
    except ValueError:
        date = None
    if date is None or date.isoformat() != value:
        raise argparse.ArgumentTypeError(
            f"wants a day as YYYY-MM-DD, e.g. 2026-12-20 — got {value!r}"
        )
    return date


def add_date(p):
    p.add_argument(
        "--date",
        type=day,
        metavar="YYYY-MM-DD",
        help="the day to show the page on, at noon, a web worker's own code excepted; the machine's own time if not given",
    )


@contextlib.contextmanager
def chromium(at, args=(), launch=None):
    with runner.chromium(args, launch, date=at.date) as browser:
        at.shown = runner.day_shown(browser)
        yield browser


def shown_line(at):
    return f"shown on {at.shown}; --date {at.shown} shows that day again"


def one_of(name, value, allowed):
    if value not in allowed:
        raise ValueError(f"{name} must be one of {', '.join(allowed)}, not {value!r}")


@contextlib.contextmanager
def open_page(
    browser,
    url,
    *,
    forced_colours=False,
    scheme=None,
    print_media=False,
    locale=None,
    direction=None,
    pointer=None,
    block=(),
    scripts_off=False,
    init_scripts=(),
    width=None,
    timeout=None,
    **context_options,
):
    if scheme is not None:
        one_of("scheme", scheme, SCHEMES)
    if pointer is not None:
        one_of("pointer", pointer, POINTERS)
    if locale is not None and not locale:
        raise ValueError("locale must be a BCP 47 tag such as de-DE, not empty")
    for kind in block:
        one_of("block", kind, BLOCKABLE)
    options = {}
    if width is not None:
        options.update(device(width))
        if "viewport" not in context_options:
            options["viewport"] = {"width": width, "height": height_at(width, HEIGHTS)}
    options.update(context_options)
    if forced_colours:
        options["forced_colors"] = "active"
    if scheme:
        options["color_scheme"] = scheme
    if locale:
        options["locale"] = locale
    if pointer:
        options["has_touch"] = pointer == "coarse"
    if scripts_off:
        options["java_script_enabled"] = False
    context = runner.new_context(browser, **options)
    try:
        if timeout is not None:
            context.set_default_timeout(timeout)
        if direction:
            context.add_init_script(direction_js(direction))
        for script in init_scripts:
            context.add_init_script(script)
        if block:
            blocked = frozenset(block)
            context.route(
                "**/*",
                lambda route: (
                    route.abort()
                    if route.request.resource_type in blocked
                    else route.continue_()
                ),
            )
        page = context.new_page()
        if print_media:
            page.emulate_media(media="print")
        page.goto(url, wait_until="load")
        yield page
    finally:
        context.close()


def clear_run(prog, out, manifest, images_of):
    path = os.path.join(out, manifest)
    try:
        with open(path, encoding="utf8") as fh:
            images = images_of(json.load(fh))
    except FileNotFoundError as exc:
        expected(exc, "no earlier run to clear")
        return
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        print(
            f"{prog}: {path} is not a run this script wrote ({exc!r}); "
            "delete it and the images beside it",
            file=sys.stderr,
        )
        sys.exit(2)
    for name in {*images, manifest}:
        with contextlib.suppress(FileNotFoundError):
            os.remove(os.path.join(out, os.path.basename(name)))


def stamp(when):
    return when.strftime("%Y%m%dT%H%M%SZ")


def settle(page):
    return page.evaluate(SETTLE_JS)


def family_by_failed_face(page):
    if not page.evaluate(FACES_SETTLED_JS):
        page.wait_for_function(FACES_SETTLED_JS)
    if not page.evaluate(ANY_FAILED_FACE_JS):
        return {}
    texts = [text for _, text in sheets.attached(page)]
    return dict(page.evaluate(FAILED_FACES_JS, texts))


def endless():
    return runner.UnmeasurableError(
        [f"runs past {SCREENS_MOST} screens, so it may never end"]
    )


def never_loaded(name):
    return f"the web face {name} never loaded"


def drawn_in_fallback(name):
    return f"{never_loaded(name)}, so its text is drawn in a fallback; make it load, then run again"


def failed_faces(page):
    return [drawn_in_fallback(name) for name in family_by_failed_face(page)]


def refuse_failed_faces(page):
    failed = failed_faces(page)
    if failed:
        raise runner.UnmeasurableError(failed)


def settle_drawn(page):
    looping = settle(page)
    refuse_failed_faces(page)
    return looping


STEPPED = 1920  # guess, #197
GATE_STEP = 5  # guess, #78


def sweep_widths(step, low=LOW, high=HIGH):
    widths = list(range(low, min(high, STEPPED) + 1, step)) or [low]
    for end in (min(high, STEPPED), high):
        if widths[-1] < end:
            widths.append(end)
    return widths


def span(held):
    return (
        f"{held['from']} px"
        if held["from"] == held["to"]
        else f"{held['from']}–{held['to']} px"
    )


def load(page, url, width, heights, *, view=None):
    w, h = view or (width, height_at(width, heights))
    page.set_viewport_size({"width": w, "height": h})
    page.goto(url, wait_until="load")
    return settle(page)


def load_drawn(page, url, width, heights, *, view=None):
    looping = load(page, url, width, heights, view=view)
    refuse_failed_faces(page)
    return looping


def gating(at):
    return at.step <= GATE_STEP and at.span == at.devices


def not_gating(at):
    if gating(at):
        return None
    low, high = at.devices
    return f"NOT A GATING SWEEP: the craft gate needs {low}–{high} px every {GATE_STEP} px or finer{f' to {STEPPED}' if high > STEPPED else ''}"


def span_options(p, at):
    devices = _span(p, "--devices", at.devices, (LOW, HIGH))
    return devices, _span(p, "--widths", at.widths, devices)


def _span(p, flag, value, within):
    if value is None:
        return within
    m = re.fullmatch(r"(\d+)-(\d+)", value)
    span = (int(m[1]), int(m[2])) if m else ()
    if not span or not within[0] <= span[0] <= span[1] <= within[1]:
        p.error(
            f"{flag} wants LOW-HIGH within {within[0]}-{within[1]}, e.g. 1100-1340 — got {value!r}"
        )
    return span


def span_arguments(p, read="sweep"):
    p.add_argument(
        "--devices",
        metavar="LOW-HIGH",
        help=f"the device range the project states, within {LOW}–{HIGH} px; a whole sweep covers it",
    )
    p.add_argument(
        "--widths",
        metavar="LOW-HIGH",
        help=f"part of the device range to {read}",
    )
    runner.jobs_argument(p, read)


def cannot_check(url):
    return (f"cannot check {url}, because this page:", "No question is answered.")
