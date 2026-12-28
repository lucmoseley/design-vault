import json
import pathlib
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import child  # noqa: E402

SCRIPT = HERE.parent / "plugin/skills/design-round/scripts/critic-facts.py"
PAGE = """<!doctype html><html lang="en"><title>t</title>
<style>button { width: 200px; height: 60px; background: #fff; border: 0 }
.go:hover { background: #f00 } .go:focus-visible { outline: 6px solid #00f }
.edge { box-shadow: 0 0 0 1px #999 } h1::before { content: "New" }</style>
<main><h1>Title</h1><p lang="fr">Bonjour</p><button class="go">Go</button><button disabled>Off</button>
<table><tr><th>Day</th><th>Dose</th></tr><tr><td>1</td><td>2</td></tr></table>
<form><label for="p">Password</label><input id="p" type="password"></form>
<div class="edge">edged</div></main></html>"""


def run(*args):
    # guess, #962
    return child.run([sys.executable, str(SCRIPT), *map(str, args)], timeout=180)


class CriticFacts(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.out = pathlib.Path(tmp.name) / "facts"
        self.page = pathlib.Path(tmp.name) / "page.html"

    def make(self):
        self.page.write_text(PAGE)
        got = run(self.page, "--out", self.out)
        self.assertEqual(got.returncode, 0, got.stdout + got.stderr)

    def test_the_markup_facts_name_what_the_page_has_and_count_it(self):
        self.make()
        told = (self.out / "markup.txt").read_text()
        for fact in ("Day | Dose", "Password", "New", "fr"):
            self.assertIn(fact, told)
        counts = json.loads((self.out / "facts.json").read_text())["counts"]
        self.assertEqual(
            {
                k: counts[k]
                for k in (
                    "disabled",
                    "tables",
                    "forms",
                    "passwords",
                    "dialogs",
                    "edges",
                )
            },
            {
                "disabled": 1,
                "tables": 1,
                "forms": 1,
                "passwords": 1,
                "dialogs": 0,
                "edges": 1,
            },
        )

    def test_a_control_is_shot_at_rest_hovered_and_focused_over_an_old_run(self):
        self.out.mkdir()
        (self.out / "states-2.png").write_text("old")
        self.make()
        self.assertFalse((self.out / "states-2.png").exists())
        with Image.open(self.out / "states-1.png") as sheet:
            pixels = np.asarray(sheet.convert("RGB")).astype(int)
        rest, hover, focus = np.array_split(pixels, 3, axis=1)

        def has(part, colour):
            return bool((np.abs(part - colour).max(axis=2) < 9).any())

        red, blue = (255, 0, 0), (0, 0, 255)
        self.assertEqual([has(p, red) for p in (rest, hover)], [False, True])
        self.assertEqual(
            [has(p, blue) for p in (rest, hover, focus)], [False, False, True]
        )

    def test_a_page_that_is_not_there_is_refused(self):
        self.assertEqual(run(self.page, "--out", self.out).returncode, 2)


if __name__ == "__main__":
    unittest.main()
