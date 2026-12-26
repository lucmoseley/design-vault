import contextlib
import functools
import http.server
import json
import os
import pathlib
import sys
import tempfile
import time
import types
import typing
import unittest
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import child  # noqa: E402
import localhost  # noqa: E402

SCRIPTS = pathlib.Path(HERE, "..", "plugin", "skills", "design-round", "scripts")
sys.path.insert(0, str(SCRIPTS))
import siblings  # noqa: E402

conditions = siblings.load(str(SCRIPTS), "conditions.py")
flow = siblings.load(str(SCRIPTS), "check-flow.py")
runner = siblings.load(str(SCRIPTS), "runner.py")

FACE = pathlib.Path(HERE, "fixtures", "text", "quicksand.ttf")
DELAY_S = 0.3  # guess, past the ~100 ms an optional face is waited for, #865
RUN_S = 180  # guess, #501
NAMED = (
    "  - the web face Slow 400 never loaded, so its text is drawn in a fallback; "
    "make it load, then run again\n"
)

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<link rel="stylesheet" href="/face.css?{query}">
<style>
body {{ margin: 0; font: 17px/1.5 Slow, monospace }}
p {{ width: 600px; max-width: 100%; margin: 0 }}
.wide {{ white-space: nowrap }}
#mover {{ display: inline-block; animation: go 400ms linear both }}
@keyframes go {{ from {{ transform: none }} to {{ transform: translateX(100%) }} }}
#logo {{ width: 200px; height: 120px; vertical-align: top }}
</style></head><body>
{extra}<p>{text}</p>
<div class="wide">{wide}</div>
<div id="mover">illicitly willing little lilies</div>
<div><span>illicitly willing</span><img id="logo" src="/logo.svg" alt=""></div>
</body></html>"""
LOGO = (
    "<svg xmlns='http://www.w3.org/2000/svg' width='200' height='120' viewBox='0 0 200 120'>"
    "<rect x='12' y='32' width='96' height='56' fill='rgb(20,40,120)'/></svg>"
)


EXTRAS = {
    "late": """<span id="late" style="font-family: Late, monospace">illicitly willing</span>
<script>setTimeout(() => {{
  const link = document.createElement('link');
  link.rel = 'stylesheet';
  link.href = '/face.css?{display}&second';
  document.head.append(link);
}}, 60)</script>""",
    "local": """<style>
@font-face {{ font-family: "Slow Fallback"; src: local("No Such Font"); size-adjust: 98% }}
body {{ font-family: Slow, "Slow Fallback", monospace }}
</style>""",
}


class Site(localhost.Quiet, http.server.BaseHTTPRequestHandler):
    @typing.override
    def do_GET(self):
        url = urllib.parse.urlsplit(self.path)
        display, _, extra = url.query.partition("&")
        font = "/slow.ttf"
        if display == "gone":
            display, font = "block", "/gone.ttf"
        family = "Late" if extra == "second" else "Slow"
        found = {
            "/": (
                "text/html",
                PAGE.format(
                    query=url.query.partition("&")[0],
                    extra=EXTRAS.get(extra, "").format(display=display),
                    text="illicitly willing little lilies fill still hills " * 20,
                    wide="illicitly willing little lilies " * 8,
                ).encode(),
            ),
            "/face.css": (
                "text/css",
                f"@font-face {{ font-family: {family}; font-weight: 400; src: url({font}?{extra}); font-display: {display} }}".encode(),
            ),
            "/slow.ttf": ("font/ttf", FACE.read_bytes()),
            "/logo.svg": ("image/svg+xml", LOGO.encode()),
        }.get(url.path)
        if url.path == "/slow.ttf":
            time.sleep(2 * DELAY_S if url.query == "second" else DELAY_S)
        self.send_response(200 if found else 404)
        if found:
            self.send_header("Content-Type", found[0])
        self.end_headers()
        if found:
            self.wfile.write(found[1])


def script(name, *args):
    return child.run(
        [sys.executable, str(SCRIPTS / name), *map(str, args)], timeout=RUN_S
    )


def measured(url, out):
    r = script("check-measure.py", url, "--widths", "1440")
    return r, lambda: r.stdout.replace(url, "")


def zoomed(url, out):
    shot = out / "zoom.png"
    r = script(
        *("look.py", "zoom", url, "--clip", "0,0,600,200", "--scale", "1"),
        *("--after", "0", "--out", shot),
    )
    return r, shot.read_bytes


def pointed(url, out):
    r = script("look.py", "measure", url, "--at", "5,5", "--after", "0")
    return r, lambda: r.stdout


def scrubbed(url, out):
    r = script("look.py", "scrub", url, "--until", "0", "--out", out)
    return r, (out / "t00000.png").read_bytes


def swept(url, out):
    r = script("check-layout.py", url, "--out", out, "--widths", "390-390")
    return r, lambda: json.loads((out / "layout.json").read_text())["widths"]


def flowed(url, out):
    r = script("check-flow.py", url, "--out", out)

    def travel():
        elements = json.loads((out / "flow.json").read_text())["elements"]
        return [(e["label"], e["channels"]["position"][-1]) for e in elements]

    return r, travel


def recorded(url, out):
    return script("check-flow.py", url, "--records", "--out", out), None


def placed(url, out):
    logo = out / "logo.svg"
    logo.write_text(LOGO)
    r = script("check-logo.py", "--logo", logo, url, "--at", "#logo")
    return r, lambda: r.stdout.replace(url, "").replace(str(out), "")


READERS = {
    "check-measure": measured,
    "look zoom": zoomed,
    "look measure": pointed,
    "look scrub": scrubbed,
    "check-layout": swept,
    "check-flow": flowed,
    "check-logo": placed,
}
CLOSING = {
    "check-measure": "The Measure lens is unjudged.",
    "look zoom": "Nothing was shot.",
    "look measure": "Nothing was measured.",
    "look scrub": "Scrub it by eye",
    "check-layout": "No question is answered.",
    "check-flow": "Check this page's flow by hand",
    "check-logo": "Compare it with the file by eye.",
    "check-flow --records": "No motion record is answered.",
}


class WebFace(unittest.TestCase):  # #865
    @functools.cached_property
    def origin(self):
        return self.enterContext(localhost.served(Site))

    @contextlib.contextmanager
    def ran(self, reader, query):
        with tempfile.TemporaryDirectory() as out:
            yield reader(f"{self.origin}/?{query}", pathlib.Path(out))

    def test_a_late_optional_face_reads_as_its_block_twin(self):
        for name, reader in READERS.items():
            with self.subTest(name):
                got = {}
                for display in ("optional", "block"):
                    with self.ran(reader, display) as (r, result):
                        self.assertIn(r.returncode, (0, 1), r.stdout + r.stderr)
                        got[display] = result()
                self.assertEqual(got["optional"], got["block"])

    def test_a_face_that_never_loads_is_named_and_never_passes(self):
        for name, reader in {**READERS, "check-flow --records": recorded}.items():
            with self.subTest(name), self.ran(reader, "gone") as (r, _):
                self.assertEqual(r.returncode, 6, r.stdout + r.stderr)
                self.assertIn(NAMED + CLOSING[name], r.stdout)

    def test_a_failed_face_leaves_no_layout_json(self):
        with tempfile.TemporaryDirectory() as out:
            left = pathlib.Path(out, "layout.json")
            left.write_text("{}")
            r, _ = swept(f"{self.origin}/?gone", pathlib.Path(out))
            self.assertEqual(r.returncode, 6, r.stdout + r.stderr)
            self.assertFalse(left.exists())

    def test_a_motion_records_load_draws_a_late_optional_face(self):
        widths = []
        with runner.chromium() as browser:
            for display in ("optional", "block"):
                at = types.SimpleNamespace(
                    url=f"{self.origin}/?{display}", timeout=runner.LOAD_TIMEOUT_MS
                )
                page = flow.Opener(browser, at)({"width": 1440, "height": 900})
                widths.append(page.evaluate("mover.offsetWidth"))
        self.assertEqual(*widths)

    def test_a_second_optional_face_starting_during_the_first_is_drawn(self):
        widths = []
        with runner.chromium() as browser:
            for display in ("optional", "block"):
                with conditions.open_page(
                    browser, f"{self.origin}/?{display}&late"
                ) as page:
                    page.wait_for_function("document.fonts.size === 2")
                    conditions.settle(page)
                    widths.append(page.evaluate("late.offsetWidth"))
        self.assertEqual(*widths)

    def test_a_missing_local_fallback_face_is_no_failure(self):
        errors = "[...document.fonts].filter((f) => f.status === 'error').length"
        with runner.chromium() as browser:
            for display, failed in (("swap", 0), ("gone", 1)):
                with conditions.open_page(
                    browser, f"{self.origin}/?{display}&local"
                ) as page:
                    self.assertEqual(len(conditions.failed_faces(page)), failed)
                    self.assertEqual(page.evaluate(errors), failed + 1)

    def test_an_unused_face_is_no_failure_and_optional_still_reads_as_written(self):
        with (
            runner.chromium() as browser,
            conditions.open_page(browser, f"{self.origin}/?optional") as page,
        ):
            page.add_style_tag(
                content="@font-face { font-family: Unused; src: url(/gone.ttf) }"
            )
            conditions.settle(page)
            self.assertEqual(conditions.failed_faces(page), [])
            self.assertEqual(
                page.evaluate("[...document.fonts].map((f) => [f.status, f.display])"),
                [["loaded", "optional"], ["unloaded", "auto"]],
            )


if __name__ == "__main__":
    child.main()
