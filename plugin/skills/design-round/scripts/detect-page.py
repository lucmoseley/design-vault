#!/usr/bin/env python3
import argparse
import os
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.realpath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import browser_room  # noqa: E402
import runner  # noqa: E402


def not_scanned(why):
    print(f"the page was not scanned: {why}", file=sys.stderr)
    return 1


class Parser(argparse.ArgumentParser):
    def error(self, message):
        sys.exit(not_scanned(message))


def main():
    p = Parser(
        description="Run impeccable's browser detector on a page, starting no server. "
        "Exit 0: no primary finding. 2: findings. 1: the page was not scanned."
    )
    p.add_argument("page", help="a file's path or an http URL")
    p.add_argument("--impeccable", required=True)
    p.add_argument("--viewport", required=True)
    args = p.parse_args()
    url = runner.page_url(p, args.page)
    browser_room.rerun_when_room()
    if url.startswith(("http://", "https://")):
        try:
            with urllib.request.urlopen(url, timeout=runner.LOAD_TIMEOUT_MS / 1000):
                pass
        except OSError as exc:
            sys.exit(not_scanned(f"{url}: {exc}"))
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit(not_scanned(runner.INSTALL_HINT))
    with sync_playwright() as play:
        browser = play.chromium.executable_path
    launcher = os.path.join(args.impeccable, "scripts", "impeccable")
    try:
        done = subprocess.run(
            [launcher, "detect", "--json", "--viewport", args.viewport, url],
            capture_output=True,
            text=True,
            check=False,
            env={**os.environ, "IMPECCABLE_BROWSER": browser},
        )
    except OSError as exc:
        sys.exit(not_scanned(str(exc)))
    if done.returncode not in (0, 2):
        return not_scanned(done.stderr.strip())
    sys.stdout.write(done.stdout)
    return done.returncode


if __name__ == "__main__":
    sys.exit(main())
