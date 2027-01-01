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


def late_page(body, on_seen):
    return (
        '<!doctype html><html lang="en"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width"><title>Late</title>'
        "<style>body { margin: 8px; font: 16px/1.5 monospace }"
        " .late { visibility: hidden } .late.in { visibility: visible }</style>"
        f"{body}<script>const o = new IntersectionObserver((seen) => {{ for (const s of seen)"
        f" {on_seen}; }}); document.querySelectorAll('.late').forEach((e) => o.observe(e));"
        "</script></html>"
    )


def far(inner, tag="details"):
    return (
        f"<{tag}><summary>More</summary>"
        f"<div style='height: 1500px'></div>{inner}</{tag}>"
    )


LONG_LINE = f"<p class='late' style='width: 90ch'>{'abcd ' * 72}</p>"
LINK = "<a class='late' href='https://example.com'>Watch</a>"
CARD = (
    "<div class='late' data-act style='cursor: pointer'>Open card"
    " <a href='https://example.com'>Inner link</a></div>"
    "<script>document.addEventListener('click', (e) => {"
    " if (e.target.closest('[data-act]')) document.title = 'open'; });</script>"
)


class RevealedInDetails(unittest.TestCase):  # #1076
    def ran(self, script, answers, code, html, *args):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder, "p.html")
            path.write_text(html, encoding="utf8")
            r = child.run(
                [
                    sys.executable,
                    os.path.join(SCRIPTS, script),
                    str(path),
                    *(["--out", folder] if answers else []),
                    *args,
                ],
                timeout=RUN_S,
            )
            self.assertEqual(r.returncode, code, r.stdout + r.stderr)
            found = None
            if answers:
                found = json.loads(pathlib.Path(folder, answers).read_text("utf8"))
        return r.stdout, found

    def lines(self, code, on_seen):
        with tempfile.TemporaryDirectory() as folder:
            table = pathlib.Path(folder, "line.table")
            own = os.path.join(SCRIPTS, "check-layout.table")
            rows = pathlib.Path(own).read_text("utf8").splitlines(keepends=True)
            table.write_text(
                "".join(
                    r for r in rows if "phone-width" in r or "| line-length |" in r
                ),
                encoding="utf8",
            )
            return self.ran(
                "check-layout.py",
                "layout.json",
                code,
                late_page(far(LONG_LINE), on_seen),
                "--widths",
                "1280-1280",
                "--records",
                "--table",
                str(table),
            )

    def test_layout_judges_a_line_revealed_in_a_closed_details(self):
        out, found = self.lines(1, ONCE)
        self.assertEqual(found["records"]["answers"]["vault.line-length"], "fail", out)
        self.assertEqual(found["text_not_judged"], [])

    def test_layout_lists_a_line_never_revealed_in_a_closed_details(self):
        out, found = self.lines(6, "void s")
        self.assertEqual(
            [u["subject"] for u in found["text_not_judged"]], ["details > p.late"]
        )
        self.assertNotEqual(found["records"]["answers"]["vault.line-length"], "pass")
        self.assertIn("details > p.late: still hidden", out)

    def test_measure_lists_a_line_never_revealed_and_exits_6(self):
        out, _ = self.ran(
            "check-measure.py",
            None,
            6,
            late_page(far(LONG_LINE), "void s"),
            "--widths",
            "1280",
        )
        self.assertIn("text not judged:\n  details > p.late: still hidden", out)
        self.assertIn("count its lines by hand", out)

    def parts(self, code, body, on_seen):
        out, found = self.ran(
            "parts-map.py", "parts.json", code, late_page(body, on_seen)
        )
        return out, found, {p["text"]: p for p in found["parts"]}

    def test_parts_map_lists_a_link_revealed_in_a_closed_details(self):
        _, found, parts = self.parts(0, far(LINK), ONCE)
        self.assertIn("Watch", parts)
        self.assertEqual(found["text_not_judged"], [])

    def test_parts_map_judges_no_one_target_over_a_link_never_revealed(self):
        for name, tag in (("in a details", "details"), ("on the page", "div")):
            with self.subTest(name):
                out, found, _ = self.parts(6, far(LINK, tag), "void s")
                self.assertEqual(
                    [u["subject"] for u in found["text_not_judged"]],
                    [f"{tag} > a.late"],
                )
                self.assertEqual(
                    found["answers"]["vault.one-target"]["answer"], "not judged"
                )
                self.assertIn(f"{tag} > a.late: still hidden", out)

    def test_parts_map_probes_the_clicks_of_what_a_scroll_reveals(self):
        for name, tag in (("in a details", "details"), ("on the page", "div")):
            with self.subTest(name):
                _, found, _ = self.parts(1, far(CARD, tag), ONCE)
                self.assertEqual(found["answers"]["vault.one-target"]["answer"], "fail")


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
        self.assertIn("on missing page", found["text_not_judged"][0].values())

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
