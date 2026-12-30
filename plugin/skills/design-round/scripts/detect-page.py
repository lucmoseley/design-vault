#!/usr/bin/env python3
"""Run the pinned impeccable's browser detector on a candidate, starting no
server.

    python3 detect-page.py --impeccable <skill base> --viewport 390x844 <page>

<page> is a file's path or an http URL. Prints the detector's JSON: exit 0 with
no primary finding, 2 with some, and 1, printing none, where the page was not
scanned."""

import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import browser_room  # noqa: E402
import runner  # noqa: E402


def not_scanned(why):
    print(f"the page was not scanned: {why}", file=sys.stderr)
    return 1


def main():
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("page")
    p.add_argument("--impeccable", required=True)
    p.add_argument("--viewport", required=True)
    args = p.parse_args()
    url = runner.page_url(p, args.page)
    browser_room.rerun_when_room()
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        return not_scanned(runner.INSTALL_HINT)
    with sync_playwright() as play:
        browser = play.chromium.executable_path
    launcher = os.path.join(args.impeccable, "scripts", "impeccable")
    done = subprocess.run(
        [launcher, "detect", "--json", "--viewport", args.viewport, url],
        capture_output=True,
        text=True,
        check=False,
        env={**os.environ, "IMPECCABLE_BROWSER": browser},
    )
    if done.returncode not in (0, 2):
        return not_scanned(done.stderr.strip())
    sys.stdout.write(done.stdout)
    return done.returncode


if __name__ == "__main__":
    sys.exit(main())
