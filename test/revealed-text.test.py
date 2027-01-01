import http.server
import json
import os
import pathlib
import sys
import tempfile
import threading
import unittest

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import child  # noqa: E402

SCRIPTS = os.path.join(HERE, "..", "plugin", "skills", "design-round", "scripts")

ONCE = "if (s.isIntersecting) s.target.classList.add('in')"
WHILE_SEEN = "s.target.classList.toggle('in', s.isIntersecting)"
NARROW = ("--devices", "320-325", "--step", "5")
RUN_S = 600  # guess, #1034


def page(on_seen, box="width: 900px", shut=False):
    section = '<section><p id="late">It\'s "late" text</p></section>'
    if shut:
        section = f"<details><summary>More</summary>{section}</details>"
    return (
        '<!doctype html><html lang="en"><meta name="viewport" content="width=device-width">'
        "<title>Reveal</title><style>body { color: #000; background: #fff; font: 16px sans-serif }"
        " section { margin-top: 3000px; opacity: 0 } .in { opacity: 1 }"
        " summary { min-height: 48px }"
        f" #late {{ color: #ddd; font-size: 9px; white-space: nowrap; {box} }}</style>"
        f"<main><h1>Reveal</h1>{section}</main>"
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

    def dom_served(self, on_seen, missing):
        class Site(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                home = self.path == "/"
                body = "<!doctype html><title>Home</title><h1>Home</h1>"
                self.send_response(200 if home else 404)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.end_headers()
                self.wfile.write((body if home else page(on_seen)).encode())

            def log_message(self, *args):
                pass

        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Site)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        with tempfile.TemporaryDirectory() as folder:
            table = pathlib.Path(folder, "t.table")
            table.write_text(
                "vault.title | css:h1 | count | >= 1\n"
                f"on missing page\nvault.lost | css:{missing} | count | >= 1\nend\n",
                encoding="utf8",
            )
            r = child.run(
                [
                    sys.executable,
                    os.path.join(SCRIPTS, "check-dom.py"),
                    f"http://127.0.0.1:{server.server_port}/",
                    "--out",
                    folder,
                    "--table",
                    str(table),
                ],
                timeout=RUN_S,
            )
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            found = json.loads(pathlib.Path(folder, "dom.json").read_text("utf8"))
        return r.stdout, found

    def dom(self, code, on_seen, lines=""):
        with tempfile.TemporaryDirectory() as folder:
            table = pathlib.Path(folder, "t.table")
            table.write_text(
                "vault.late | css:p#late | count | >= 1\n"
                "vault.title | css:h1 | count | >= 1\n" + lines,
                encoding="utf8",
            )
            return self.checked(
                "check-dom.py", "dom.json", code, on_seen, "--table", str(table)
            )

    def access(self, code, on_seen, *args, answers="access.json", **shape):
        return self.checked("check-access.py", answers, code, on_seen, *args, **shape)[
            0
        ]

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

    # #1052
    def test_dom_judges_a_revealed_section(self):
        out, found = self.dom(0, ONCE)
        self.assertEqual(found["answers"]["vault.late"], "pass", out)
        self.assertEqual(found["text_not_judged"], [])

    def test_dom_passes_no_record_over_unread_text(self):
        out, found = self.dom(0, WHILE_SEEN)
        self.assertEqual(set(found["answers"].values()), {"not judged"}, out)
        self.assertIn("p#late", found["text_not_judged"][0]["subject"])
        self.assertRegex(out, r"text not judged:\n  .*p#late")

    def test_dom_judges_a_revealed_section_on_a_turned_page(self):
        lines = "under orientation\nvault.turned | css:p#late | count | >= 1\nend\n"
        out, found = self.dom(0, ONCE, lines)
        self.assertEqual(found["answers"]["vault.turned"], "pass", out)

    def test_dom_judges_a_revealed_section_on_the_missing_page(self):
        out, found = self.dom_served(ONCE, "p#late")
        self.assertEqual(found["answers"]["vault.lost"], "pass", out)

    def test_dom_keeps_a_record_whose_load_left_no_text_unread(self):
        out, found = self.dom_served(WHILE_SEEN, "h1")
        self.assertEqual(
            found["answers"],
            {"vault.title": "pass", "vault.lost": "not judged"},
            out,
        )
        self.assertEqual(found["text_not_judged"][0]["load"], "on missing page")

    def faces(self, on_seen):
        return self.checked("face-profile.py", "face-profile.json", 0, on_seen)

    def test_face_profile_reads_a_revealed_section(self):
        out, found = self.faces(ONCE)
        for faces in found["widths"].values():
            self.assertIn(9, [f["size"] for f in faces], out)
        self.assertEqual(found["text_not_judged"], [])

    def test_face_profile_lists_what_hides_again(self):
        out, found = self.faces(WHILE_SEEN)
        self.assertIn("p#late", found["text_not_judged"][0]["subject"])
        self.assertRegex(out, r"text not judged:\n  .*p#late")

    def test_access_judges_a_reveal_inside_a_closed_details(self):
        out = self.access(1, ONCE, shut=True)
        self.assertRegex(out, r"vault\.contrast.*FAIL\n.*p#late")

    def test_access_lists_what_hides_again_inside_a_closed_details(self):
        for flags, answers in (
            ((), "access.json"),
            (("--pointer",), "pointer.json"),
            (("--schemes",), "schemes.json"),
        ):
            with self.subTest(flags):
                out = self.access(6, WHILE_SEEN, *flags, answers=answers, shut=True)
                self.assertRegex(out, r"cannot measure, .*p#late.*not judged")
                self.assertNotRegex(out, r"desktop, desktop|phone, phone")


if __name__ == "__main__":
    child.main(workers=child.CHROMIUM_WORKERS)
