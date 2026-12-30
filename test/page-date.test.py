import http.server
import os
import pathlib
import sys
import tempfile
import typing
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import child  # noqa: E402
import localhost  # noqa: E402

SCRIPTS = pathlib.Path(HERE, "..", "plugin", "skills", "design-round", "scripts")
RUN_S = 300  # guess, #501
DAY = "2027-01-20"

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<title>Diary</title><meta name="viewport" content="width=device-width">
<script>
  const now = new Date();
  new Image().src = `/day/${now.getFullYear()}-${now.getMonth() + 1}-${now.getDate()}`;
</script>
<style>
body { margin: 0; font: 17px/1.5 sans-serif }
#mover { width: 80px; height: 40px; background: #147; animation: go 400ms linear both }
@keyframes go { from { transform: none } to { transform: translateX(200px) } }
</style></head><body>
<main><h1>Diary</h1><p>Every entry is kept for a week, then moved to the archive, where you can still read it, print it or send it to a friend who asks what the day was like.</p>
<button type="button">Add an entry</button> <a href="#more">Read more</a>
<ul id="slides"><li>One</li><li>Two</li></ul>
<div id="mover"></div><h2 id="more">More</h2></main></body></html>"""
GIVEN = {
    "asset.svg": "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 80 40'>"
    "<rect width='80' height='40' fill='#147'/></svg>",
    "probe.table": "A | css:p | style:margin-top | >= 0px\n",
    "parts.json": '{"declared": {"carousel": "#slides", "cookie-banner": null}}',
}


class Site(localhost.Quiet, http.server.BaseHTTPRequestHandler):
    days: typing.ClassVar[list] = []

    @typing.override
    def do_GET(self):
        if self.path.startswith("/day/"):
            self.days.append(self.path.removeprefix("/day/"))
        self.send_response(200 if self.path == "/" else 404)
        self.send_header("Content-Type", "text/html")
        self.end_headers()
        if self.path == "/":
            self.wfile.write(PAGE.encode())


OUT = ("--out", "{at}/out")
NARROW = (*OUT, "--widths", "390-390")
STATE, FLOW_RECORDS = "check-state.py", "check-flow.py --records"
RUNS = {
    "check-measure.py": ("--widths", "390,1440"),
    "check-layout.py": (*NARROW, "--text", "zoom"),
    "check-layout.py --records": NARROW,
    "check-text.py": OUT,
    "check-access.py": OUT,
    "check-access.py --pointer": OUT,
    "check-access.py --schemes": OUT,
    "check-dom.py": OUT,
    "check-style.py": NARROW,
    "check-markup.py": OUT,
    "check-cross.py": OUT,
    STATE: OUT,
    "check-flow.py": OUT,
    FLOW_RECORDS: (*OUT, "--parts", "{at}/parts.json"),
    "check-frames.py last": (*OUT, "--at", "#mover", "--asset", "{at}/asset.svg"),
    "check-frames.py hash": (*OUT, "--times", "0"),
    "probe.py": (*NARROW, "--table", "{at}/probe.table"),
    "parts-map.py": OUT,
    "page-slices.py": (*OUT, "--device", "390x664"),
    "contact-sheet.py": OUT,
    "critic-facts.py": OUT,
    "look-renders.py contacts": (*OUT, "--contact", "a=5,5"),
    "look-renders.py bends": OUT,
    "look.py zoom": ("--clip", "0,0,99,99", "--after", "0", "--out", "{at}/zoom.png"),
    "look.py scrub": (*OUT, "--until", "0"),
    "look.py measure": ("--at", "5,5", "--after", "0"),
}


def run(name, url, folder, *more):
    (folder / "out").mkdir()
    for file, text in GIVEN.items():
        (folder / file).write_text(text)
    script, *mode = name.split()
    args = [arg.format(at=folder) for arg in RUNS[name]]
    return child.run(
        [sys.executable, str(SCRIPTS / script), *mode, url, *args, *more],
        timeout=RUN_S,
    )


class PageDate(unittest.TestCase):
    def assert_dated(self, *names):
        for name in names:
            with (
                self.subTest(name),
                tempfile.TemporaryDirectory() as folder,
                localhost.served(Site) as url,
            ):
                Site.days.clear()
                r = run(name, url + "/", pathlib.Path(folder), "--date", DAY)
                said = r.stdout + r.stderr
                self.assertIn(r.returncode, (0, 1, 6), said)
                self.assertRegex(said, rf"(?m)^ *shown on {DAY}; --date {DAY} shows")
                self.assertEqual(set(Site.days), {"2027-1-20"}, said)

    def test_every_page_the_state_check_opens_is_on_the_date_given_928(self):
        self.assert_dated(STATE)

    def test_every_page_the_flow_records_open_is_on_the_date_given_928(self):
        self.assert_dated(FLOW_RECORDS)

    def test_every_page_each_other_script_opens_is_on_the_date_given_928(self):
        self.assert_dated(*(name for name in RUNS if name not in (STATE, FLOW_RECORDS)))


if __name__ == "__main__":
    child.main(workers=child.CHROMIUM_WORKERS)
