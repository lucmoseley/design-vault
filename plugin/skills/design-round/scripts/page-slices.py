#!/usr/bin/env python3
"""page-slices.py — a page as its reader scrolls it: one screenshot per screen.

USAGE
  python3 page-slices.py <url or file> --device WxH [--device WxH …] --out DIR
        [--wait SEL] [--timeout MS]

A device is a browser window in CSS px, one the brief's Devices line names. At
each it loads the page, scrolls it once to the end so that what loads late is
in, then shoots the window from the top down to the page's end, so a sticky or
fixed part shows where the reader sees it. The next slice starts where the last
one's clear view ended: a bar fixed to the top or bottom edge hides the page
under it, so the slices overlap by its height, and the last one overlaps the
one before. Where the page scrolls inside a panel instead of the window, it
scrolls the panel that fills most of the window, and says so. A timed animation
that ends is shot at its end, and one driven by the scroll where the scroll puts
it.

It writes DIR/slice-<WxH>-<n>-<run time>.png, each at the device's own size.
Where two or more fit side by side on a sheet of Claude's standard image tier,
it also writes DIR/sheet-<WxH>-<n>-<run time>.png, the slices at full size and
labelled. DIR/slices.json lists every slice with its place on the page and,
under each device's `show`, the files to give a critic: the sheets where there
are any, the slices otherwise. It first deletes the images an earlier run's
slices.json in DIR names. The report gives each device's slice and image count
and the run's length.

EXITS 0 written / 2 the arguments are wrong / 3 Playwright, its browser or
Pillow is missing / 4 the page did not render in time / 5 the browser refused
the page / 6 the page cannot be sliced: a web face never loaded, it does not
stay where it is scrolled, or it never ends / 7 a call hung that would never
return. Exits 0 and 6 print on stdout; the rest print on stderr.
"""

import argparse
import contextlib
import datetime
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings
from fail_open import expected

runner = siblings.load(HERE, "runner.py")
conditions = siblings.load(HERE, "conditions.py")
sheets = siblings.load(HERE, "sheets.py")
try:
    from PIL import Image, ImageDraw
except ImportError as err:
    sys.exit(runner.missing(err))
UnmeasurableError = runner.UnmeasurableError

# guess, #778: about 130,000 px at a phone's 664, three times the longest page seen (#836)
MAX_SLICES = 200
# guess, #778: a taller fixed part is a panel or a backdrop, not a bar
BAR_SHARE = 1 / 3
# Claude's standard image tier: at most 1568 px a long edge and 1568 tokens of 28x28 px,
# https://platform.claude.com/docs/en/build-with-claude/vision
TIER_EDGE = TIER_TOKENS = 1568
TOKEN_SIDE = 28
GAP = 8  # guess, #778
LABEL = 14  # guess, #778

NO_SNAP_CSS = "* { scroll-snap-type: none !important; }"

SCROLLER_JS = r"""
() => {
  const root = document.scrollingElement || document.documentElement;
  if (root.scrollHeight > innerHeight + 1) return root;
  const area = (el) => {
    const r = el.getBoundingClientRect();
    return Math.max(0, Math.min(r.right, innerWidth) - Math.max(r.left, 0))
      * Math.max(0, Math.min(r.bottom, innerHeight) - Math.max(r.top, 0));
  };
  const scrolls = [...document.querySelectorAll('body *')].filter((el) =>
    el.scrollHeight > el.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(el).overflowY)
    && area(el) >= innerWidth * innerHeight / 2);
  return scrolls.sort((a, b) => area(b) - area(a))[0] || root;
}
"""

NAME_JS = r"""
(el) => el === document.scrollingElement || el === document.documentElement ? null
  : el.tagName.toLowerCase() + (el.id ? '#' + el.id : [...el.classList].map((c) => '.' + c).join(''))
"""

PLACE_JS = r"""
async (el, [y, share]) => {
  const drawn = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  el.scrollTo({ top: y, left: 0, behavior: 'instant' });
  const put = el.scrollTop;
  await drawn();
  for (const a of document.getAnimations()) {
    if (a.timeline !== document.timeline || a.effect?.getComputedTiming().endTime === Infinity) continue;
    a.finish();
  }
  await drawn();
  const root = el === document.scrollingElement || el === document.documentElement;
  const top = root ? 0 : el.getBoundingClientRect().top + el.clientTop;
  const height = root ? innerHeight : el.clientHeight;
  const width = root ? innerWidth : el.clientWidth;
  const bottom = top + height;
  const bars = { top: [], bottom: [] };
  for (const part of document.querySelectorAll('body *')) {
    const css = getComputedStyle(part);
    if (css.position !== 'fixed' && css.position !== 'sticky') continue;
    if (!part.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
    const r = part.getBoundingClientRect();
    if (!r.width || !r.height) continue;
    const held = (edge, gap) => css.position === 'fixed' || Math.abs(gap - parseFloat(css[edge])) <= 1;
    if (r.bottom > top && r.bottom <= top + height * share && held('top', r.top - top)) bars.top.push(r);
    else if (r.top < bottom && r.top >= bottom - height * share && held('bottom', bottom - r.bottom)) bars.bottom.push(r);
  }
  const across = (rects) => {
    let end = -Infinity, sum = 0;
    for (const r of rects.sort((a, b) => a.left - b.left)) {
      sum += Math.max(0, r.right - Math.max(end, r.left));
      end = Math.max(end, r.right);
    }
    return sum >= width / 2;
  };
  return {
    put,
    y: el.scrollTop,
    max: el.scrollHeight - el.clientHeight,
    height,
    top: across(bars.top) ? Math.ceil(Math.max(...bars.top.map((r) => r.bottom)) - top) : 0,
    bottom: across(bars.bottom) ? Math.ceil(bottom - Math.min(...bars.bottom.map((r) => r.top))) : 0,
  };
}
"""

PICTURES_IN_JS = r"""
() => [...document.images].every((img) => {
  const r = img.getBoundingClientRect();
  return img.complete || r.bottom <= 0 || r.top >= innerHeight || !r.width;
})
"""


def place(page, scroller, y):
    at = scroller.evaluate(PLACE_JS, [y, BAR_SHARE])
    put = at.pop("put")
    if abs(at["y"] - put) > 1:
        raise UnmeasurableError(
            [f"scrolls itself to {at['y']:g} px when it is put at {put:g} px"]
        )
    page.wait_for_function(PICTURES_IN_JS)
    return at


def endless():
    return UnmeasurableError([f"runs past {MAX_SLICES} screens, so it may never end"])


def scroll_through(page, scroller):
    at = place(page, scroller, 0)
    for _ in range(MAX_SLICES * math.ceil(1 / BAR_SHARE)):
        if at["y"] >= at["max"] - 1:
            place(page, scroller, 0)
            return
        at = place(page, scroller, at["y"] + at["height"])
    raise endless()


def next_place(page, scroller, last):
    clear_to = last["y"] + last["height"] - last["bottom"]
    at = place(page, scroller, clear_to)
    while at["y"] + at["top"] > clear_to:
        lower = clear_to - at["top"]
        # a header that hides on the way down and returns on the way up is met going down
        place(page, scroller, last["y"])
        at = place(page, scroller, lower)
        if at["y"] > lower:
            raise UnmeasurableError(
                [f"will not stop at {lower:g} px, only at {at['y']:g} px"]
            )
    return at


def places(page, scroller):
    at = place(page, scroller, 0)
    for _ in range(MAX_SLICES):
        yield at
        if at["y"] >= at["max"] - 1:
            return
        at = next_place(page, scroller, at)
    raise endless()


@contextlib.contextmanager
def opened(browser, at, device):
    with conditions.open_page(
        browser, at.url, width=device["width"], viewport=device, timeout=at.timeout
    ) as page:
        if at.wait:
            page.wait_for_selector(at.wait)
        conditions.refuse_failed_faces(page)
        with sheets.held_css(page, NO_SNAP_CSS):
            yield page


def named(device):
    return f"{device['width']}x{device['height']}"


def shoot(browser, at, device, *, stamp):
    slices = []
    with opened(browser, at, device) as page:
        scroller = page.evaluate_handle(SCROLLER_JS).as_element()
        scroll_through(page, scroller)
        for n, seen in enumerate(places(page, scroller), 1):
            file = f"slice-{named(device)}-{n:02d}-{stamp}.png"
            page.screenshot(path=os.path.join(at.out, file))
            slices.append({"n": n, "file": file, **seen})
        return {
            "device": named(device),
            "scrolls": scroller.evaluate(NAME_JS),
            "slices": slices,
        }


def sheet_size(device, columns):
    return (
        columns * (device["width"] + GAP) + GAP,
        device["height"] + LABEL + 2 * GAP,
    )


def fits(size):
    tokens = math.ceil(size[0] / TOKEN_SIDE) * math.ceil(size[1] / TOKEN_SIDE)
    return max(size) <= TIER_EDGE and tokens <= TIER_TOKENS


def columns_for(device):
    columns = 1
    while fits(sheet_size(device, columns + 1)):
        columns += 1
    return columns


def lay_out(out, device, shot, *, stamp):
    slices, columns = shot["slices"], columns_for(device)
    if columns == 1:
        return [s["file"] for s in slices]
    files = []
    for k in range(0, len(slices), columns):
        some = slices[k : k + columns]
        board = Image.new("RGB", sheet_size(device, len(some)), "white")
        draw = ImageDraw.Draw(board)
        for i, s in enumerate(some):
            x = GAP + i * (device["width"] + GAP)
            label = (
                f"{named(device)}  slice {s['n']} of {len(slices)}, from {s['y']:g} px"
            )
            draw.text((x, GAP), label, fill="black")
            with Image.open(os.path.join(out, s["file"])) as im:
                board.paste(im, (x, GAP + LABEL))
        files.append(f"sheet-{named(device)}-{k // columns + 1:02d}-{stamp}.png")
        board.save(os.path.join(out, files[-1]))
    return files


def clear(out):
    path = os.path.join(out, "slices.json")
    try:
        with open(path, encoding="utf8") as fh:
            old = json.load(fh)
    except FileNotFoundError as exc:
        expected(exc, "no earlier run to clear")
        return
    except ValueError as exc:
        sys.exit(
            f"page-slices.py: {path} does not parse ({exc}); delete it and the images beside it"
        )
    named_files = {
        name
        for d in old["devices"]
        for name in [*d["show"], *(s["file"] for s in d["slices"])]
    }
    for name in [*named_files, "slices.json"]:
        with contextlib.suppress(FileNotFoundError):
            os.remove(os.path.join(out, os.path.basename(name)))


def run(at, stamp):
    with runner.chromium() as browser:
        return [shoot(browser, at, d, stamp=stamp) for d in at.device]


def report(at, shots, seconds):
    lines = [f"page-slices: {at.url}"]
    for shot in shots:
        inside = f", scrolling {shot['scrolls']}" if shot["scrolls"] else ""
        lines.append(
            f"  {shot['device']}: {len(shot['slices'])} slice(s){inside}, "
            f"{len(shot['show'])} image(s) to show"
        )
    images = sum(len(shot["show"]) for shot in shots)
    lines.append(
        f"{images} image(s) for a critic, listed under `show` in "
        f"{os.path.join(at.out, 'slices.json')}, in {seconds:.0f} s"
    )
    return "\n".join(lines)


def parse(argv):
    p = argparse.ArgumentParser(
        prog="page-slices.py",
        description="Shoot a page screen by screen, top to end, at each device's window.",
    )
    p.add_argument("url", help="an http(s) URL, or a local HTML file")
    p.add_argument(
        "--device",
        action="append",
        required=True,
        metavar="WxH",
        help="a browser window the brief's Devices line names; repeat for each",
    )
    p.add_argument("--out", required=True, metavar="DIR", help="where the images go")
    p.add_argument("--wait", metavar="SELECTOR")
    p.add_argument("--timeout", type=int, default=runner.PLAY_TIMEOUT_MS, metavar="MS")
    at = p.parse_args(argv)
    at.device = [conditions.size_arg(p, "--device", d) for d in at.device]
    for d in at.device:
        if not conditions.LOW <= d["width"] <= conditions.HIGH or d["height"] < 1:
            p.error(
                f"--device {named(d)} wants a width of {conditions.LOW}–{conditions.HIGH} and a height"
            )
    if len({named(d) for d in at.device}) < len(at.device):
        p.error("--device names one window twice")
    at.url = runner.page_url(p, at.url)
    return at


def main(argv):
    at = parse(argv)
    os.makedirs(at.out, exist_ok=True)
    clear(at.out)
    began = time.monotonic()
    stamp = conditions.stamp(datetime.datetime.now(datetime.UTC))
    shots, code = runner.run_browser(
        lambda: run(at, stamp),
        at.timeout,
        at.url,
        (
            f"cannot slice {at.url}, because this page:",
            "Fix that and run it again; until then no critic has seen the page below its first screen.",
        ),
    )
    if code:
        return code
    for device, shot in zip(at.device, shots, strict=True):
        shot["show"] = lay_out(at.out, device, shot, stamp=stamp)
    with open(os.path.join(at.out, "slices.json"), "w", encoding="utf8") as fh:
        json.dump({"page": at.url, "run_at": stamp, "devices": shots}, fh, indent=1)
        fh.write("\n")
    print(report(at, shots, time.monotonic() - began))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
