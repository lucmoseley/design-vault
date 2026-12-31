import json
import os
import pathlib
import sys
import tempfile
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import child  # noqa: E402

SCRIPTS = os.path.join(HERE, "..", "plugin", "skills", "design-round", "scripts")

ONCE = "if (s.isIntersecting) s.target.classList.add('in')"
WHILE_SEEN = "s.target.classList.toggle('in', s.isIntersecting)"
NARROW = ("--devices", "320-325", "--step", "5")
RUN_S = 600  # guess, #1034


def page(on_seen, box="width: 900px"):
    return (
        '<!doctype html><html lang="en"><meta name="viewport" content="width=device-width">'
        "<title>Reveal</title><style>body { color: #000; background: #fff; font: 16px sans-serif }"
        " section { margin-top: 3000px; opacity: 0 } .in { opacity: 1 }"
        f" #late {{ color: #ddd; font-size: 9px; white-space: nowrap; {box} }}</style>"
        '<main><h1>Reveal</h1><section><p id="late">It\'s "late" text</p></section></main>'
        "<script>new IntersectionObserver((seen) => { for (const s of seen)"
        f" {on_seen}; }}).observe(document.querySelector('section'));</script></html>"
    )


class RevealedText(unittest.TestCase):  # #1034
    def checked(self, script, answers, code, on_seen, *args, **shape):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder, "p.html")
            path.write_text(page(on_seen, **shape), encoding="utf8")
            r = child.run(
                [
                    sys.executable,
                    os.path.join(SCRIPTS, script),
                    str(path),
                    "--out",
                    folder,
                    *args,
                ],
                timeout=RUN_S,
            )
            self.assertEqual(r.returncode, code, r.stdout + r.stderr)
            found = json.loads(pathlib.Path(folder, answers).read_text("utf8"))
        return r.stdout, found

    def access(self, code, on_seen, *args, answers="access.json"):
        return self.checked("check-access.py", answers, code, on_seen, *args)[0]

    def test_access_judges_a_revealed_section(self):
        self.assertRegex(self.access(1, ONCE), r"vault\.contrast.*FAIL\n.*p#late")

    def test_access_lists_what_hides_again(self):
        out = self.access(6, WHILE_SEEN)
        self.assertRegex(out, r"cannot measure, .*p#late.*not judged")
        self.assertNotRegex(out, r"vault\.target-size.*: PASS")

    def test_pointer_and_schemes_list_what_hides_again(self):
        for flag, answers in (
            ("--pointer", "pointer.json"),
            ("--schemes", "schemes.json"),
        ):
            with self.subTest(flag):
                out = self.access(6, WHILE_SEEN, flag, answers=answers)
                self.assertRegex(out, r"cannot measure, .*p#late.*not judged")

    def test_text_judges_a_revealed_section(self):
        _, found = self.checked("check-text.py", "text.json", 1, ONCE)
        places = [m["place"] for f in found["findings"] for m in f["misses"]]
        self.assertTrue([p for p in places if "late" in p], found["findings"])
        self.assertEqual(found["hidden"], [])

    def test_text_lists_what_hides_again(self):
        _, found = self.checked("check-text.py", "text.json", 0, WHILE_SEEN)
        unjudged = [u["place"] for f in found["findings"] for u in f["unjudged"]]
        self.assertTrue([p for p in unjudged if "p#late" in p], found["findings"])
        self.assertNotIn("pass", found["answers"].values())

    def test_layout_judges_a_revealed_section(self):
        out, found = self.checked(
            "check-layout.py",
            "layout.json",
            1,
            ONCE,
            *NARROW,
            box="width: 40px; overflow: hidden",
        )
        self.assertEqual(found["answers"]["vault.reflow"], "fail", out)
        self.assertRegex(out, r"text a box hides past its edge: 1\n.*p#late")
        self.assertEqual(found["text_not_judged"], [])

    def test_layout_lists_what_hides_again(self):
        out, found = self.checked(
            "check-layout.py", "layout.json", 6, WHILE_SEEN, *NARROW, box="width: auto"
        )
        self.assertEqual(found["answers"]["vault.reflow"], "cannot measure", out)
        self.assertIn("p#late", found["text_not_judged"][0]["subject"])
        self.assertIn("text not judged:", out)

    def test_layout_passes_no_record_over_unread_text(self):
        out, found = self.checked(
            "check-layout.py",
            "layout.json",
            1,
            WHILE_SEEN,
            *NARROW,
            "--records",
            box="width: auto",
        )
        self.assertNotIn("pass", found["records"]["answers"].values(), out)
        self.assertIn("text not judged", out)


if __name__ == "__main__":
    child.main(workers=child.CHROMIUM_WORKERS)
