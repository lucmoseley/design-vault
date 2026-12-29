import pathlib
import sys
import tempfile
import unittest

import numpy as np
from PIL import Image

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import child  # noqa: E402

sys.path.insert(0, str(HERE.parent))
import gate_inputs  # noqa: E402
import gate_needs  # noqa: E402

SCRIPT = HERE.parent / "plugin/skills/design-round/scripts/critic-facts.py"
PAGE = """<!doctype html><html lang="en"><title>t</title>
<style>button { width: 200px; height: 60px; background: #fff; border: 0 }
.go:hover { background: #f00 } .go:focus-visible { outline: 6px solid #00f }
.edge { box-shadow: 0 0 0 1px #999 } h1::before { content: "New" }</style>
<main><h1>Title</h1><p lang="fr">Bonjour</p><button class="go">Go</button><button disabled>Off</button>
<table><tr><th>Day</th><th>Dose</th></tr><tr><td>1</td><td>2</td></tr></table>
<form><label for="p">Password</label><input id="p" type="password"></form>
<button aria-haspopup="dialog">Open</button><a href="/help">Help</a>
<p>Offer ends today</p><p>Only <b>3</b> spots left!</p><p>2 rooms
remaining</p><p hidden>Hurry</p><p>Offer ends in 2 days. <b>Hurry!</b></p><p>Suite 4</p><p>Left wing</p><p>A membership for people who travel often and book late, with rooms held back for them: the launch price ends soon.</p><img width="50" src="data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==">
<div class="edge">edged</div></main></html>"""


def run(*args):
    # guess, #962
    return child.run([sys.executable, str(SCRIPT), *map(str, args)], timeout=180)


class CriticFacts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        folder = pathlib.Path(tmp.name)
        cls.out = folder / "v1-x/facts-1"
        cls.out.mkdir(parents=True)
        (cls.out / "states-2.png").write_text("old")
        (folder / "page.html").write_text(PAGE)
        cls.counts = gate_inputs.make_facts(folder, "v1-x", "page.html", "-1")

    def test_the_markup_facts_name_what_the_page_has_and_count_it(self):
        told = (self.out / "markup.txt").read_text()
        for fact in (
            "Day | Dose",
            "Password",
            "New",
            "fr",
            "to /help",
            "Offer ends today",
            "launch price ends soon",
            "Offer ends in 2 days.",
            "1 px drawn at 50",
            "200% browser zoom",
        ):
            self.assertIn(fact, told)
        by_hand = set(gate_needs.BY_HAND_WHERE_COUNTED.values())
        self.assertLessEqual(by_hand, set(self.counts))
        self.assertEqual(
            {
                k: self.counts[k]
                for k in (
                    "disabled",
                    "tables",
                    "forms",
                    "passwords",
                    "dialogs",
                    "edges",
                    "deadlines",
                )
            },
            {
                "disabled": 1,
                "tables": 1,
                "forms": 1,
                "passwords": 1,
                "dialogs": 1,
                "edges": 1,
                "deadlines": 6,
            },
        )

    # #973
    def test_the_planted_countdown_and_scarcity_line_are_counted(self):
        page = HERE.parent / "kits/planted-faults/fixtures/manta-rank-g/index.html"
        counts = gate_inputs.make_facts(self.out, "rank-g", str(page), "")
        self.assertEqual(counts["deadlines"], 2)

    def test_a_control_is_shot_at_rest_hovered_and_focused_over_an_old_run(self):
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
        gone = self.out / "gone.html"
        got = run(gone, "--out", self.out / "none")
        self.assertEqual(got.returncode, 2)
        self.assertIn(f"no such file: {gone}", got.stderr)


if __name__ == "__main__":
    child.main()
