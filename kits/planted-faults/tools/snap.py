#!/usr/bin/env python3
"""Usage:
python3 kits/planted-faults/tools/snap.py save  <url> <out.html> <base>   static, script-free DOM snapshot with <base href>
python3 kits/planted-faults/tools/snap.py overview <url-or-file> <out.png> <WxH>   the whole page at that window, scaled down
"""

import sys
import re
import pathlib
from playwright.sync_api import sync_playwright
from PIL import Image

sys.path.insert(
    0,
    str(pathlib.Path(__file__).parents[3] / "plugin/skills/design-round/scripts"),
)
from runner import HINTING_ARGS  # noqa: E402


def url_of(x):
    p = pathlib.Path(x)
    return p.resolve().as_uri() if p.exists() else x


def save(url, out, base):
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=list(HINTING_ARGS))
        pg = b.new_page(viewport={"width": 1440, "height": 900})
        pg.goto(url, wait_until="networkidle")
        pg.wait_for_timeout(1500)
        html = pg.content()
        b.close()
    html = re.sub(r"<script\b[^>]*>.*?</script>", "", html, flags=re.S | re.I)
    html = re.sub(
        r"<link[^>]+rel=\"(?:preload|modulepreload)\"[^>]*as=\"script\"[^>]*/?>",
        "",
        html,
    )
    html = html.replace("<head>", f'<head><base href="{base}">', 1)
    pathlib.Path(out).write_text(html)


def overview(src, out, window):
    width, height = map(int, window.split("x"))
    with sync_playwright() as pw:
        b = pw.chromium.launch(args=list(HINTING_ARGS))
        pg = b.new_page(viewport={"width": width, "height": height})
        pg.goto(url_of(src), wait_until="networkidle")
        pg.wait_for_timeout(5000)
        pg.screenshot(path=out, full_page=True)
        b.close()
    im = Image.open(out)
    im.thumbnail((1568, 1568))
    im.save(out)


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "save":
        save(*sys.argv[2:5])
    elif cmd == "overview":
        overview(*sys.argv[2:5])
