import contextlib
import os
import pathlib
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402
from fail_open import expected, fail_open  # noqa: E402

runner = siblings.load(HERE, "runner.py")

# #939
HOLD_CSS_JS = r"""
const holdCss = (text) => {
  const held = new CSSStyleSheet();
  held.replaceSync(text);
  document.adoptedStyleSheets.push(held);
  return () => { document.adoptedStyleSheets = document.adoptedStyleSheets.filter((s) => s !== held); };
};
"""


def add_css(page, css):
    return page.evaluate_handle(
        f"(css) => {{{HOLD_CSS_JS} return holdCss(css); }}", css
    )


@contextlib.contextmanager
def held_css(page, css):
    release = add_css(page, css)
    try:
        yield
    finally:
        release.evaluate("(release) => release()")


def _path(href):
    return pathlib.Path(urllib.request.url2pathname(urllib.parse.urlparse(href).path))


def _fetch(page, href):
    if not href:
        return None
    from playwright.sync_api import Error as PlaywrightError

    try:
        if href.startswith("file://"):
            return _path(href).read_text(encoding="utf-8-sig"), href
        r = page.request.get(href)
        return (r.text(), r.url) if r.ok else None
    except (OSError, UnicodeDecodeError, PlaywrightError) as exc:
        # #86
        fail_open(exc, f"{href} is left unread")
        return None


def attached(page):
    devtools = page.context.new_cdp_session(page)
    headers = []
    devtools.on("CSS.styleSheetAdded", lambda e: headers.append(e["header"]))
    try:
        devtools.send("DOM.enable")
        devtools.send("CSS.enable")
        return [
            (
                h,
                devtools.send(
                    "CSS.getStyleSheetText", {"styleSheetId": h["styleSheetId"]}
                )["text"],
            )
            for h in headers
        ]
    finally:
        devtools.detach()
        # #929
        page.emulate_media()


def as_loaded(page, hrefs):
    # #850
    opened_ms, charset = page.evaluate(
        "() => [performance.timeOrigin, document.characterSet]"
    )
    opened_ms -= runner.shift_ms(page.context)
    return {href: _as_loaded(href, opened_ms, charset) for href in hrefs}


def _as_loaded(href, opened_ms, charset):
    try:
        with _path(href).open("rb") as fh:
            text = fh.read().decode("utf-8-sig")
            changed_ms = os.fstat(fh.fileno()).st_ctime * 1000
    except (OSError, UnicodeDecodeError) as exc:
        expected(exc, "the sheet is left unread")
        return None
    if changed_ms >= opened_ms or (charset != "UTF-8" and not text.isascii()):
        return None
    return text


def read(page, href, walk, text=None):
    results, unread, seen = [], [], set()
    todo = [(href, text)]
    while todo:
        at, body = todo.pop(0)
        if at in seen:
            continue
        seen.add(at)
        got = (body, at) if body is not None else _fetch(page, at)
        if got is None:
            unread.append(at)
            continue
        body, base = got
        # #939
        with contextlib.closing(page.context.new_page()) as blank:
            got = blank.evaluate(
                "({ text, base }) => { const doc = document.implementation.createHTMLDocument('');"
                " const style = doc.createElement('style'); style.textContent = text; doc.head.append(style);"
                " const rules = style.sheet.cssRules;"
                " const imports = [...rules].filter((r) => r instanceof CSSImportRule)"
                "   .map((r) => new URL(r.href, base).href);"
                f" return {{ result: ({walk})(rules, base), imports }}; }}",
                {"text": body, "base": base},
            )
        results.append(got["result"])
        todo += [(i, None) for i in got["imports"]]
    return results, unread
