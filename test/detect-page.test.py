import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

SCRIPT = os.path.join(
    os.path.dirname(__file__),
    "..",
    "plugin",
    "skills",
    "design-round",
    "scripts",
    "detect-page.py",
)


class DetectPage(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = pathlib.Path(folder.name)
        self.launcher = self.folder / "scripts" / "impeccable"
        self.launcher.parent.mkdir()

    def run_on(self, page, exit_code):
        self.launcher.write_text(
            f'#!/bin/sh\necho "$IMPECCABLE_BROWSER" "$@"\nexit {exit_code}\n'
        )
        self.launcher.chmod(0o755)
        return subprocess.run(
            [sys.executable, SCRIPT, "--impeccable", str(self.folder)]
            + ["--viewport", "390x844", page],
            capture_output=True,
            text=True,
            check=False,
            cwd=self.folder,
            env={**os.environ, "DESIGN_VAULT_NO_BROWSER_WAIT": "1"},
        )

    def test_a_preview_link_is_scanned_as_given(self):
        done = self.run_on("http://localhost:3000/a", 0)
        self.assertEqual(done.returncode, 0, done.stderr)
        browser, *args = done.stdout.split()
        self.assertTrue(browser)
        self.assertEqual(
            args,
            ["detect", "--json", "--viewport", "390x844", "http://localhost:3000/a"],
        )

    def test_a_path_is_scanned_as_an_encoded_file_url(self):
        (self.folder / "h#1.html").write_text("<p>x</p>")
        done = self.run_on("h#1.html", 2)
        self.assertEqual(done.returncode, 2, done.stderr)
        self.assertTrue(done.stdout.split()[-1].startswith("file:///"))
        self.assertTrue(done.stdout.split()[-1].endswith("/h%231.html"))

    def test_a_failed_scan_prints_no_findings(self):
        done = self.run_on("http://localhost:3000/a", 1)
        self.assertEqual(done.returncode, 1)
        self.assertEqual(done.stdout, "")
        self.assertIn("not scanned", done.stderr)


if __name__ == "__main__":
    unittest.main()
