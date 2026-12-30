#!/usr/bin/env python3
"""USAGE
  python3 page-slices.py <url or file> --device WxH [--device WxH …] --out DIR
        [--scheme light|dark] [--reduced-motion] [--wait SEL]
        [--date YYYY-MM-DD] [--timeout MS]

A device is a browser window in CSS px, one the brief's Devices line names. At
each it loads the page as a plain desktop Chrome and scrolls it once to the end
so that what loads late is in. It then shoots the window from the top down to
the page's end, so a sticky or fixed part shows where the reader sees it, each
shot taken once two in a row match. The next slice starts where the last one's
clear view ended. Fixed parts at the top or bottom edge, and sticky ones that
reach across it, hide the page under them, so where they take up to BAR_SHARE of
the window the slices overlap by their height. The last slice overlaps the one
before. --scheme loads the page as a visitor whose device asks for that theme,
and --reduced-motion as one whose device asks for reduced motion.
Each panel that scrolls inside the window and fills PANEL_SHARE of it is sliced
first, then the page. A CSS or Web Animations animation that ends is shot at its
end, and one driven by the scroll where the scroll puts it.

It writes DIR/slice-<WxH>-<n>-<run time>.png, each at the device's own size.
Where two or more fit side by side on a sheet of Claude's standard image tier,
it also writes DIR/sheet-<WxH>-<n>-<run time>.png, the slices at full size and
labelled. DIR/slices.json lists every slice with its place on the page and,
under each device's `show`, the files to give a critic: the sheets where there
are any, the slices otherwise. It first deletes the images an earlier run's
slices.json in DIR names, and a run that fails writes none. The report gives
each device's slice and image count, any fixed part that hides the page where no
scroll shows it, any slice still moving after MOVING_S, what the images cost a
critic in full sheets of that tier, and the run's length.

EXITS 0 written / 2 the arguments are wrong, or DIR holds a slices.json this
script did not write / 3 Playwright, its browser or
Pillow is missing / 4 the page did not render in time / 5 the browser refused
the page / 6 the page cannot be sliced: a web face never loaded, it
answered an HTTP error, it drew nothing at a
device, it does not stay where it is scrolled, its fixed bars
leave no room between them, or it never ends / 7 a call hung that would never
return. Exits 0 and 6 print on stdout; the rest print on stderr.
"""

import argparse
import contextlib
import datetime
import itertools
import json
import math
import os
import shutil
import sys
import tempfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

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
BAR_SHARE = 1 / 2  # guess, #778
# guess, #778: narrower sticky parts sit in a column of their own
BAR_ACROSS = 1 / 2
# guess, #778: a panel that scrolls less of the window is a part of the page
PANEL_SHARE = 1 / 2
# Claude's standard image tier: at most 1568 px a long edge and 1568 tokens of 28x28 px,
# https://platform.claude.com/docs/en/build-with-claude/vision
TIER_EDGE = TIER_TOKENS = 1568
TOKEN_SIDE = 28
MOVING_S = 3  # guess, #778
HTTP_ERROR = 400
GAP = 8  # guess, #778
LABEL = 14  # guess, #778

NO_SNAP_CSS = "* { scroll-snap-type: none !important; }"

EVERY_JS = r"""
  const every = (within) => [...within.querySelectorAll('*')].flatMap((el) =>
    [el, ...(el.shadowRoot ? every(el.shadowRoot) : [])]);
"""

SCROLLERS_JS = (
    r"""
(share) => {
"""
    + EVERY_JS
    + r"""
  const root = document.scrollingElement || document.documentElement;
  const area = (el) => {
    const r = el.getBoundingClientRect();
    return Math.max(0, Math.min(r.right, innerWidth) - Math.max(r.left, 0))
      * Math.max(0, Math.min(r.bottom, innerHeight) - Math.max(r.top, 0));
  };
  const moves = (el) => {
    const was = el.scrollTop;
    el.scrollTo({ top: was + 1, behavior: 'instant' });
    const moved = el.scrollTop !== was;
    el.scrollTo({ top: was, behavior: 'instant' });
    return moved;
  };
  const panels = every(document).filter((el) =>
    el !== root && el.scrollHeight > el.clientHeight + 1 && /auto|scroll/.test(getComputedStyle(el).overflowY)
    && area(el) >= innerWidth * innerHeight * share && moves(el));
  const scrolls = panels.reverse();
  if (root.scrollHeight > innerHeight + 1 || !scrolls.length) scrolls.push(root);
  return scrolls;
}
"""
)

NAMED_JS = r"""
  const named = (el) => el.tagName.toLowerCase()
    + (el.id ? '#' + el.id : [...el.classList].map((c) => '.' + c).join(''));
"""

NAME_JS = (
    "(el) => {"
    + NAMED_JS
    + r"""
  return el === document.scrollingElement || el === document.documentElement ? null : named(el);
}
"""
)

PLACE_JS = (
    r"""
async (el, [y, share, acrossShare]) => {
"""
    + EVERY_JS
    + NAMED_JS
    + r"""
  const drawn = () => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)));
  el.scrollTo({ top: y, left: 0, behavior: 'instant' });
  const put = el.scrollTop;
  await drawn();
  for (const a of document.getAnimations()) {
    if (a.timeline !== document.timeline || !a.playbackRate || a.effect?.getComputedTiming().endTime === Infinity) continue;
    a.finish();
  }
  await drawn();
  const root = el === document.scrollingElement || el === document.documentElement;
  const top = root ? 0 : el.getBoundingClientRect().top + el.clientTop;
  const height = root ? innerHeight : el.clientHeight;
  const width = root ? innerWidth : el.clientWidth;
  const bottom = top + height;
  const fixed = { top: [], bottom: [] }, sticky = { top: [], bottom: [] }, over = [];
  const uppermost = (part, r) => {
    const x = (Math.max(r.left, 0) + Math.min(r.right, innerWidth)) / 2;
    const y = (Math.max(r.top, 0) + Math.min(r.bottom, innerHeight)) / 2;
    let hit = document.elementFromPoint(x, y);
    while (hit && hit !== part) hit = hit.assignedSlot || hit.parentNode || hit.host;
    return hit === part;
  };
  for (const part of every(document)) {
    const css = getComputedStyle(part);
    if (css.position !== 'fixed' && css.position !== 'sticky') continue;
    if (!part.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
    const r = part.getBoundingClientRect();
    if (!r.width || !r.height || r.right <= 0 || r.left >= innerWidth || r.bottom <= top || r.top >= bottom) continue;
    const held = css.position === 'fixed' ? fixed : sticky;
    const kept = (edge, gap) => held === fixed || Math.abs(gap - parseFloat(css[edge])) <= 1;
    if (r.bottom <= top + height * share) { if (kept('top', r.top - top)) held.top.push(r); }
    else if (r.top >= bottom - height * share) { if (kept('bottom', bottom - r.bottom)) held.bottom.push(r); }
    else if (held === fixed && uppermost(part, r)) over.push(named(part));
  }
  const across = (rects) => {
    let end = -Infinity, sum = 0;
    for (const r of rects.sort((a, b) => a.left - b.left)) {
      sum += Math.max(0, r.right - Math.max(end, r.left));
      end = Math.max(end, r.right);
    }
    return sum >= width * acrossShare ? rects : [];
  };
  const bars = (edge) => [...fixed[edge], ...across(sticky[edge])];
  return {
    put,
    y: el.scrollTop,
    max: el.scrollHeight - el.clientHeight,
    height,
    top: Math.max(0, Math.ceil(Math.max(top, ...bars('top').map((r) => r.bottom)) - top)),
    bottom: Math.max(0, Math.ceil(bottom - Math.min(bottom, ...bars('bottom').map((r) => r.top)))),
    over,
  };
}
"""
)

PICTURES_IN_JS = r"""
() => [...document.images].every((img) => {
  const r = img.getBoundingClientRect();
  return img.complete || r.bottom <= 0 || r.top >= innerHeight || !r.width;
})
"""


STATUS_JS = "() => performance.getEntriesByType('navigation')[0].responseStatus"


def place(page, scroller, y):
    at = scroller.evaluate(PLACE_JS, [y, BAR_SHARE, BAR_ACROSS])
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
    seen = place(page, scroller, 0)
    for _ in range(MAX_SLICES):
        if seen["y"] >= seen["max"] - 1:
            place(page, scroller, 0)
            return
        seen = place(page, scroller, seen["y"] + seen["height"])
    raise endless()


def place_going_down(page, scroller, above, y):
    place(page, scroller, above)
    return place(page, scroller, y)


def next_place(page, scroller, last):
    clear_to = last["y"] + last["height"] - last["bottom"]
    seen = place(page, scroller, clear_to)
    while seen["y"] + seen["top"] > clear_to:
        lower = clear_to - seen["top"]
        if lower <= last["y"]:
            raise UnmeasurableError(
                ["has fixed bars that leave no room to read between them"]
            )
        seen = place_going_down(page, scroller, last["y"], lower)
        if seen["y"] > lower:
            raise UnmeasurableError(
                [f"will not stop at {lower:g} px, only at {seen['y']:g} px"]
            )
    return seen


def places(page, scroller):
    seen = place(page, scroller, 0)
    for _ in range(MAX_SLICES):
        yield seen
        if seen["y"] >= seen["max"] - 1:
            return
        seen = next_place(page, scroller, seen)
    raise endless()


@contextlib.contextmanager
def opened(browser, at, device):
    with conditions.open_page(
        browser,
        at.url,
        width=device["width"],
        viewport=device,
        timeout=at.timeout,
        user_agent=conditions.PLAIN_UA,
        scheme=at.scheme,
        reduced_motion="reduce" if at.reduced_motion else "no-preference",
    ) as page:
        status = page.evaluate(STATUS_JS)
        if status >= HTTP_ERROR:
            raise UnmeasurableError([f"answered HTTP {status}, not the page"])
        if at.wait:
            page.wait_for_selector(at.wait)
        conditions.refuse_failed_faces(page)
        with sheets.held_css(page, NO_SNAP_CSS):
            yield page


def named(device):
    return f"{device['width']}x{device['height']}"


def settled_shot(page, path):
    shot, still = page.screenshot(), False
    until = time.monotonic() + MOVING_S
    while not still and time.monotonic() < until:
        last, shot = shot, page.screenshot()
        still = shot == last
    with open(path, "wb") as fh:
        fh.write(shot)
    return still


def every_place(page, scrollers):
    for scroller in scrollers:
        scroll_through(page, scroller)
    for k, scroller in enumerate(scrollers):
        name = scroller.evaluate(NAME_JS)
        already_shot = 1 if k else 0
        for seen in itertools.islice(places(page, scroller), already_shot, None):
            yield {"scrolls": name, **seen}


def one_colour(folder, slices):
    seen = set()
    for s in slices:
        with Image.open(os.path.join(folder, s["file"])) as im:
            seen.add(im.convert("RGB").getextrema())
    return len(seen) == 1 and all(low == high for low, high in seen.pop())


def shoot(browser, at, device, folder, *, stamp):
    slices = []
    with opened(browser, at, device) as page:
        found = page.evaluate_handle(SCROLLERS_JS, PANEL_SHARE).get_properties()
        scrollers = [found[k].as_element() for k in sorted(found, key=int)]
        for n, seen in enumerate(every_place(page, scrollers), 1):
            file = f"slice-{named(device)}-{n:02d}-{stamp}.png"
            still = settled_shot(page, os.path.join(folder, file))
            slices.append({"n": n, "file": file, "still": still, **seen})
    if one_colour(folder, slices):
        raise UnmeasurableError(
            [f"drew nothing at {named(device)}: every slice is the same flat colour"]
        )
    return {"device": named(device), "slices": slices}


def sheet_size(device, columns):
    return (
        columns * (device["width"] + GAP) + GAP,
        device["height"] + LABEL + 2 * GAP,
    )


def tokens(size):
    return math.ceil(size[0] / TOKEN_SIDE) * math.ceil(size[1] / TOKEN_SIDE)


def fits(size):
    return max(size) <= TIER_EDGE and tokens(size) <= TIER_TOKENS


def columns_for(device):
    columns = 1
    while fits(sheet_size(device, columns + 1)):
        columns += 1
    return columns


def cost_in_sheets(folder, files):
    total = 0
    for name in files:
        with Image.open(os.path.join(folder, name)) as im:
            total += tokens(im.size)
    return math.ceil(total / TIER_TOKENS)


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
            inside = f" in {s['scrolls']}" if s["scrolls"] else ""
            label = f"{named(device)}  slice {s['n']} of {len(slices)}, from {s['y']:g} px{inside}"
            draw.text((x, GAP), label, fill="black")
            with Image.open(os.path.join(out, s["file"])) as im:
                board.paste(im, (x, GAP + LABEL))
        files.append(f"sheet-{named(device)}-{k // columns + 1:02d}-{stamp}.png")
        board.save(os.path.join(out, files[-1]))
    return files


def images_of(run):
    return [
        name
        for d in run["devices"]
        for name in [*d["show"], *(s["file"] for s in d["slices"])]
    ]


def run(at, folder, stamp):
    with conditions.chromium(at) as browser:
        return [shoot(browser, at, d, folder, stamp=stamp) for d in at.device]


def notes(slices):
    for name in sorted({name for s in slices for name in s["over"]}):
        yield f"{name} is fixed over the page: whatever it hides shows on no slice"
    moving = [str(s["n"]) for s in slices if not s["still"]]
    if moving:
        yield f"still moving when shot: slice {', '.join(moving)}"


def report(at, shots, seconds):
    lines = [f"page-slices: {at.url}"]
    for shot in shots:
        panels = dict.fromkeys(s["scrolls"] for s in shot["slices"] if s["scrolls"])
        inside = f", scrolling {', '.join(panels)}" if panels else ""
        lines.append(
            f"  {shot['device']}: {len(shot['slices'])} slice(s){inside}, "
            f"{len(shot['show'])} image(s) to show"
        )
        lines.extend(f"    {note}" for note in notes(shot["slices"]))
    images = sum(len(shot["show"]) for shot in shots)
    cost = sum(shot["sheets"] for shot in shots)
    lines.append(
        f"{images} image(s) for a critic, counting as {cost} sheet(s), listed under `show` in "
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
    p.add_argument(
        "--scheme",
        choices=conditions.SCHEMES,
        help="the theme the visitor's device asks for",
    )
    p.add_argument(
        "--reduced-motion",
        action="store_true",
        help="shoot the page's reduced-motion version",
    )
    p.add_argument("--wait", metavar="SELECTOR")
    p.add_argument("--timeout", type=int, default=runner.PLAY_TIMEOUT_MS, metavar="MS")
    conditions.add_date(p)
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


def main(argv, now=None):
    at = parse(argv)
    os.makedirs(at.out, exist_ok=True)
    conditions.clear_run("page-slices.py", at.out, "slices.json", images_of)
    began = time.monotonic()
    stamp = conditions.stamp(now or datetime.datetime.now(datetime.UTC))
    with tempfile.TemporaryDirectory() as folder:
        shots, code = runner.run_browser(
            lambda: run(at, folder, stamp),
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
            shot["show"] = lay_out(folder, device, shot, stamp=stamp)
            shot["sheets"] = cost_in_sheets(folder, shot["show"])
        for name in os.listdir(folder):
            shutil.move(os.path.join(folder, name), at.out)
    with open(os.path.join(at.out, "slices.json"), "w", encoding="utf8") as fh:
        json.dump({"page": at.url, "run_at": stamp, "devices": shots}, fh, indent=1)
        fh.write("\n")
    print(report(at, shots, time.monotonic() - began))
    print(conditions.shown_line(at))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
