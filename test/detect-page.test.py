import functools
import http.server
import os
import pathlib
import subprocess
import sys
import tempfile
import threading
import unittest

import child

SCRIPT = os.path.join(
    os.path.dirname(__file__),
    "..",
    "plugin",
    "skills",
    "design-round",
    "scripts",
    "detect-page.py",
)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class DetectPage(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = pathlib.Path(folder.name)
        self.launcher = self.folder / "scripts" / "impeccable"
        self.launcher.parent.mkdir()
        server = http.server.ThreadingHTTPServer(
            ("127.0.0.1", 0), functools.partial(Quiet, directory=folder.name)
        )
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        (self.folder / "a").write_text("<p>x</p>")
        self.served = f"http://127.0.0.1:{server.server_port}/"

    def run_on(self, page, exit_code, skill=None):
        self.launcher.write_text(
            f'#!/bin/sh\necho "$IMPECCABLE_BROWSER" "$@"\necho why >&2\nexit {exit_code}\n'
        )
        self.launcher.chmod(0o755)
        return subprocess.run(
            [sys.executable, SCRIPT, "--impeccable", str(skill or self.folder)]
            + ["--viewport", "390x844", page],
            capture_output=True,
            text=True,
            check=False,
            cwd=self.folder,
            env={**os.environ, "DESIGN_VAULT_NO_BROWSER_WAIT": "1"},
        )

    def test_a_preview_link_is_scanned_as_given(self):
        done = self.run_on(self.served + "a", 0)
        self.assertEqual(done.returncode, 0, done.stderr)
        browser, *args = done.stdout.split()
        self.assertTrue(browser)
        self.assertEqual(
            args,
            ["detect", "--json", "--viewport", "390x844", self.served + "a"],
        )

    def test_a_path_is_scanned_as_an_encoded_file_url(self):
        (self.folder / "h#1.html").write_text("<p>x</p>")
        done = self.run_on("h#1.html", 2)
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertTrue(done.stdout.split()[-1].startswith("file:///"))
        self.assertTrue(done.stdout.split()[-1].endswith("/h%231.html"))

    def assert_not_scanned(self, done, why):
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertEqual(done.stdout, "")
        self.assertIn("not scanned", done.stderr)
        self.assertIn(why, done.stderr)

    def test_a_failed_scan_prints_no_findings(self):
        self.assert_not_scanned(self.run_on(self.served + "a", 1), "why")

    def test_an_error_page_is_not_scanned(self):
        self.assert_not_scanned(self.run_on(self.served + "gone", 0), "404")

    def test_a_missing_file_is_not_a_finding(self):
        self.assert_not_scanned(self.run_on("gone.html", 0), "no such file")

    def test_a_wrong_skill_base_is_named(self):
        done = self.run_on(self.served + "a", 0, skill=self.folder / "none")
        self.assert_not_scanned(done, "none/scripts/impeccable")


if __name__ == "__main__":
    child.main()
