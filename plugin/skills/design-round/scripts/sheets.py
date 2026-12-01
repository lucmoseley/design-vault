import os
import pathlib
import sys
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
from fail_open import fail_open  # noqa: E402


def fetch(page, href):
    if not href:
        return None
    from playwright.sync_api import Error as PlaywrightError

    try:
        if href.startswith("file://"):
            return pathlib.Path(
                urllib.request.url2pathname(urllib.parse.urlparse(href).path)
            ).read_text(encoding="utf8")
        r = page.request.get(href)
        return r.text() if r.ok else None
    except (OSError, UnicodeDecodeError, PlaywrightError) as exc:
        # #86
        fail_open(exc, f"{href} is left unread")
        return None


def read(page, href, walk):
    text = fetch(page, href)
    if text is None:
        return None
    return page.evaluate(
        "({ text, base }) => { const sheet = new CSSStyleSheet(); sheet.replaceSync(text);"
        f" return ({walk})(sheet.cssRules, base); }}",
        {"text": text, "base": href},
    )
