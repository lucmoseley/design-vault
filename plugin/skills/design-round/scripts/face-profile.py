#!/usr/bin/env python3
"""USAGE
  python3 face-profile.py <url or file> --out DIR [--widths W,W,…] [--wait SEL]
        [--timeout MS]

It loads the page at conditions.py's phone and desktop widths (--widths
names others), the phone with a touch screen, and lets its fonts load and its
animations finish as conditions.py does. A page that watches its scrolling is
scrolled through first, as scroll-reveal.py does, and text still not drawn or
still moving is listed, with its widths, under "text not judged". Each element drawing text of its
own is put under a setting: its font family, weight, style, stretch, size,
font-size-adjust, font-variation-settings and font-optical-sizing. A setting
is read once, through a ruler element given those properties and no
letter-spacing, word-spacing or text-transform:

  x-height  the ex unit over the font size, so font-size-adjust counts
  width     a pangram's width over its characters and the font size: the
            average character, spaces included, as check-measure.py counts
            characters
  weight    the computed font-weight, and the stem: the thickness of an
            upright stroke, a lowercase l's middle row of ink, over the size,
            drawn at 200 px with the optical size pinned to the text's own
  axes      which of wght, wdth, opsz and GRAD the font varies on: present
            where pushing the axis past both ends of any range moves the
            pangram's width or the stem
  opsz      with an opsz axis, the value in use (font-optical-sizing: auto
            sets it to the used size in px; an opsz in
            font-variation-settings overrides it) and the range the font
            clamps it to, read off a ladder of values by where the width
            stops moving; null where opsz moves the ink alone

Each setting also gives the faces DevTools says drew its first element's
text (`rendered`) and its
characters by role: heading (h1–h6, role=heading), code (code, kbd, samp,
pre), control (button, input, select, textarea, label) and body, the rest.
The body setting is the one holding the most body characters at a width; a
setting under its size is small text.

DIR/face-profile.json holds every width's settings; an earlier run's is
deleted first, so a failed run leaves none. A family script reads a page it has loaded and settled with
profile(page).

EXITS 0 the profile is written / 2 the arguments are wrong / 3 Playwright or its
browser is missing / 4 the page did not render in time / 5 the browser refused
the page / 6 the page draws no text at any width, or a web face it uses never
loaded / 7 a call hung that would never
return. Exits 0 and 6 print on stdout; the rest on stderr.
"""

import argparse
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

conditions = siblings.load(HERE, "conditions.py")
runner = siblings.load(HERE, "runner.py")
reveal = siblings.load(HERE, "scroll-reveal.py")

AXES = ("wght", "wdth", "opsz", "GRAD")
BEYOND = {  # guess, #501
    "wght": (1, 1000),
    "wdth": (1, 1000),
    "opsz": (0.1, 1000),
    "GRAD": (-1000, 1000),
}
LADDER = (  # guess, #501
    1,
    5,
    6,
    8,
    10,
    12,
    14,
    16,
    18,
    20,
    24,
    28,
    32,
    40,
    48,
    60,
    72,
    96,
    120,
    144,
    200,
    288,
    1000,
)
STEM_PX = 200  # guess, #501
WIDTH_PX = 1000  # measured under 0.01% rounding at 100 and 1000 px, #861
MOVED_PX = 0.5  # guess, #501
AT_END_PX = MOVED_PX / 10  # guess, #501
INKED = 0.5  # guess, #501
PANGRAM = "the quick brown fox jumps over the lazy dog"
ROLES = ("body", "heading", "code", "control")

TEXT_JS = r"""
() => {
  const SETTING = ['font-family', 'font-weight', 'font-style', 'font-stretch', 'font-size',
    'font-size-adjust', 'font-variation-settings', 'font-optical-sizing'];
  const out = [];
  let mark = 0;
  for (const el of document.body.querySelectorAll('*')) {
    if (el.closest('script, style, noscript, template, svg, math')) continue;
    let chars = 0;
    for (const n of el.childNodes) if (n.nodeType === 3) chars += n.data.replace(/\s+/g, '').length;
    const field = el.matches('input:not([type=hidden]), textarea') ? (el.value || el.placeholder || '').replace(/\s+/g, '').length : 0;
    if (!chars && !field) continue;
    if (!el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
    const r = el.getBoundingClientRect();
    if (r.width <= 1 && r.height <= 1) continue;
    const cs = getComputedStyle(el);
    const role = el.closest('h1, h2, h3, h4, h5, h6, [role=heading]') ? 'heading'
      : el.closest('code, kbd, samp, pre') ? 'code'
      : el.closest('button, input, select, textarea, label, [role=button]') ? 'control' : 'body';
    el.setAttribute('data-face-profile', String(mark));
    out.push({ mark: mark++, role, chars: chars + field,
      setting: Object.fromEntries(SETTING.map((p) => [p, cs.getPropertyValue(p)])) });
  }
  return out;
}
"""

RULER_JS = r"""
() => {
  const base = 'position:absolute;left:0;top:0;margin:0;padding:0;border:0;letter-spacing:normal;' +
    'word-spacing:normal;text-transform:none;line-height:normal;white-space:pre;' +
    'transition:none!important;animation:none!important;';
  const box = document.createElement('div');
  const line = document.createElement('span');
  box.style.cssText = base + 'visibility:hidden;height:0;width:1000ex';
  line.style.cssText = base + 'visibility:hidden';
  document.body.append(box, line);
  const apply = (el, setting, extra) => {
    for (const [p, v] of Object.entries(setting)) el.style.setProperty(p, v);
    for (const [p, v] of Object.entries(extra || {})) el.style.setProperty(p, v);
  };
  window.__faceRuler = (setting, extra) => {
    apply(box, setting, extra);
    apply(line, setting, extra);
    line.textContent = __PANGRAM__;
    return { ex: box.getBoundingClientRect().width / 1000, line: line.getBoundingClientRect().width };
  };
  const host = document.createElement('div');
  host.popover = 'manual';
  const root = host.attachShadow({ mode: 'open' });
  const own = new CSSStyleSheet();
  const boxless = { display: 'block', position: 'fixed', left: '0', top: '0', width: '100%', height: '100%',
    margin: '0', border: '0', padding: '0', background: 'none', overflow: 'visible', transform: 'none',
    translate: 'none', scale: 'none', rotate: 'none', zoom: '1', opacity: '1', filter: 'none', contain: 'none',
    'clip-path': 'none', mask: 'none', 'box-shadow': 'none', outline: 'none', 'writing-mode': 'horizontal-tb', direction: 'ltr',
    visibility: 'visible' };
  own.replaceSync(':host{' + Object.entries(boxless).map(([p, v]) => `${p}:${v}!important`).join(';') + '}' +
    ':host::before,:host::after,:host::backdrop{display:none!important}');
  root.adoptedStyleSheets = [own];
  window.__faceShow = (wanted) => {
    root.replaceChildren();
    document.body.append(host);
    host.showPopover();
    const rects = [];
    let x = 0, y = 0, below = 0;
    for (const [setting, extra] of wanted) {
      const shot = document.createElement('div');
      root.append(shot);
      shot.style.cssText = base + 'position:fixed;z-index:2147483647;background:#fff;color:#000;' +
        'text-shadow:none;-webkit-text-stroke:0;filter:none;transform:none;opacity:1;padding:8px 40px'; // guess, #501
      apply(shot, setting, extra);
      shot.textContent = 'l';
      const put = () => {
        shot.style.left = `${x}px`;
        shot.style.top = `${y}px`;
        return shot.getBoundingClientRect();
      };
      let r = put();
      if (rects.length && r.right > innerWidth) {
        x = 0;
        y = below;
        r = put();
      }
      const fits = r.right <= innerWidth && r.bottom <= innerHeight &&
        rects.every((o) => r.left >= o.x + o.width || r.top >= o.y + o.height);
      if (rects.length && !fits) {
        shot.remove();
        break;
      }
      rects.push({ x: r.left, y: r.top, width: r.width, height: r.height });
      x = Math.ceil(r.right);
      below = Math.max(below, Math.ceil(r.bottom));
    }
    return rects;
  };
  window.__faceDone = () => {
    box.remove();
    line.remove();
    host.remove();
  };
}
""".replace("__PANGRAM__", json.dumps(PANGRAM))


def variations(setting):
    held = {}
    text = setting.get("font-variation-settings", "normal").strip()
    if text != "normal":
        for part in text.split(","):
            tag, _, value = part.strip().partition(" ")
            held[tag.strip("\"'")] = float(value)
    return held


def variation(setting, **axes):
    held = {**variations(setting), **axes}
    return ", ".join(f'"{tag}" {value:g}' for tag, value in held.items()) or "normal"


def stem_of(shot):
    import numpy as np

    ink = 1 - np.asarray(shot, dtype=float) / 255
    rows = np.flatnonzero(ink.max(axis=1) > INKED)
    if not len(rows):
        return 0.0
    return float(ink[(rows[0] + rows[-1]) // 2].sum())


class Ruler:
    def __init__(self, page):
        self.page = page

    def line(self, setting, **extra):
        return self.page.evaluate(
            "([s, e]) => window.__faceRuler(s, e)", [setting, extra]
        )

    def stems(self, wanted):
        from PIL import Image

        wanted = [[s, {"font-size": f"{STEM_PX}px", **extra}] for s, extra in wanted]
        found = []
        while len(found) < len(wanted):
            boxes = self.page.evaluate(
                "(w) => window.__faceShow(w)", wanted[len(found) :]
            )
            left = min(b["x"] for b in boxes)
            top = min(b["y"] for b in boxes)
            clip = {
                "x": left,
                "y": top,
                "width": max(b["x"] + b["width"] for b in boxes) - left,
                "height": max(b["y"] + b["height"] for b in boxes) - top,
            }
            png = self.page.screenshot(clip=clip, animations="disabled")
            shot = Image.open(io.BytesIO(png)).convert("L")
            for b in boxes:
                x, y = b["x"] - left, b["y"] - top
                edges = (x, y, x + b["width"], y + b["height"])
                limits = (*shot.size, *shot.size)
                found.append(
                    stem_of(
                        shot.crop(
                            [min(int(e), m) for e, m in zip(edges, limits, strict=True)]
                        )
                    )
                )
        return found

    def width_at(self, setting, axes):
        return self.line(
            setting,
            **{
                "font-size": f"{WIDTH_PX}px",
                "font-variation-settings": variation(setting, **axes),
            },
        )["line"]

    def axes(self, settings):
        ends = [
            (n, tag, {tag: value})
            for n in range(len(settings))
            for tag in AXES
            for value in BEYOND[tag]
        ]
        stems = self.stems(
            [
                (
                    settings[n],
                    {"font-variation-settings": variation(settings[n], **end)},
                )
                for n, _, end in ends
            ]
        )
        inked = {}
        for (n, tag, _), stem in zip(ends, stems, strict=True):
            inked.setdefault((n, tag), []).append(stem)
        out = []
        for n, setting in enumerate(settings):
            found = {}
            for tag in AXES:
                low, high = ({tag: v} for v in BEYOND[tag])
                moved_width = (
                    abs(self.width_at(setting, low) - self.width_at(setting, high))
                    > MOVED_PX
                )
                low_stem, high_stem = inked[n, tag]
                found[tag] = moved_width or abs(low_stem - high_stem) > MOVED_PX
            out.append(found)
        return out

    def opsz_range(self, setting):
        widths = [self.width_at(setting, {"opsz": v}) for v in LADDER]
        low, high = widths[0], widths[-1]
        if abs(low - high) <= MOVED_PX:
            return None
        lo = max(
            v for v, w in zip(LADDER, widths, strict=True) if abs(w - low) <= AT_END_PX
        )
        hi = min(
            v for v, w in zip(LADDER, widths, strict=True) if abs(w - high) <= AT_END_PX
        )
        return [lo, hi]


def rendered(page, mark):
    devtools = page.context.new_cdp_session(page)
    try:
        devtools.send("DOM.enable")
        devtools.send("CSS.enable")
        root = devtools.send("DOM.getDocument", {"depth": 0})["root"]["nodeId"]
        node = devtools.send(
            "DOM.querySelector",
            {"nodeId": root, "selector": f'[data-face-profile="{mark}"]'},
        )["nodeId"]
        fonts = devtools.send("CSS.getPlatformFontsForNode", {"nodeId": node})["fonts"]
        return [f["familyName"] for f in fonts]
    finally:
        devtools.detach()


def font_of(setting):
    return tuple(
        setting[k] for k in ("font-family", "font-weight", "font-style", "font-stretch")
    )


def profile(page):
    texts = page.evaluate(TEXT_JS)
    groups = {}
    for t in texts:
        key = json.dumps(t["setting"], sort_keys=True)
        g = groups.setdefault(
            key,
            {"setting": t["setting"], "marks": [], "roles": dict.fromkeys(ROLES, 0)},
        )
        g["marks"].append(t["mark"])
        g["roles"][t["role"]] += t["chars"]
    page.evaluate(RULER_JS)
    ruler = Ruler(page)
    read = []
    try:
        fonts = {}
        for g in groups.values():
            fonts.setdefault(font_of(g["setting"]), g["setting"])
        by_font = {
            font: (axes, ruler.opsz_range(s) if axes["opsz"] else None)
            for (font, s), axes in zip(
                fonts.items(), ruler.axes(list(fonts.values())), strict=True
            )
        }
        for g in groups.values():
            s = g["setting"]
            size = float(s["font-size"].removesuffix("px"))
            axes, span = by_font[font_of(s)]
            opsz = variations(s).get("opsz")
            if opsz is None and axes["opsz"] and s["font-optical-sizing"] == "auto":
                opsz = size
            in_use = None
            if axes["opsz"] and opsz is not None:
                in_use = min(max(opsz, span[0]), span[1]) if span else opsz
            pin = {"font-optical-sizing": "none"}
            if in_use is not None:
                pin["font-variation-settings"] = variation(s, opsz=in_use)
            read.append((g, s, size, axes, span, in_use, pin))
        out = []
        stems = ruler.stems([(s, pin) for _, s, *_, pin in read])
        for (g, s, size, axes, span, in_use, pin), stem in zip(
            read, stems, strict=True
        ):
            line = ruler.line(s)
            pangram = ruler.line(s, **{"font-size": f"{WIDTH_PX}px", **pin})["line"]
            out.append(
                {
                    "family": s["font-family"],
                    "rendered": rendered(page, g["marks"][0]),
                    "size": size,
                    "weight": float(s["font-weight"]),
                    "style": s["font-style"],
                    "stretch": s["font-stretch"],
                    "variation": s["font-variation-settings"],
                    "optical_sizing": s["font-optical-sizing"],
                    "size_adjust": s["font-size-adjust"],
                    "xheight": round(line["ex"] / size, 4),
                    "width": round(pangram / len(PANGRAM) / WIDTH_PX, 4),
                    "stem": round(stem / STEM_PX, 4),
                    "axes": [tag for tag in AXES if axes[tag]],
                    "opsz": {"in_use": in_use, "range": span} if axes["opsz"] else None,
                    "roles": g["roles"],
                    "characters": sum(g["roles"].values()),
                    "elements": len(g["marks"]),
                }
            )
    finally:
        page.evaluate(
            "() => { window.__faceDone?.(); document.querySelectorAll('[data-face-profile]').forEach((e) => e.removeAttribute('data-face-profile')); }"
        )
    out.sort(key=lambda f: (-f["roles"]["body"], -f["characters"]))
    if out and out[0]["roles"]["body"]:
        body = out[0]["size"]
        for f in out:
            f["small"] = f["size"] < body
        out[0]["body"] = True
    return out


def describe(f):
    role = "body setting" if f.get("body") else max(ROLES, key=lambda r: f["roles"][r])
    if f.get("small"):
        role += ", small"
    axes = " ".join(f["axes"]) or "none"
    opsz = ""
    if f["opsz"]:
        span = f["opsz"]["range"]
        opsz = (
            f"  opsz {f['opsz']['in_use']:g}"
            if f["opsz"]["in_use"] is not None
            else "  opsz unset"
        )
        opsz += f" of {span[0]:g}–{span[1]:g}" if span else " (range unread)"
    used = ", ".join(f["rendered"]) or "unknown"
    return (
        f"  {role}: {f['size']:g}px {f['weight']:g} {f['style']} in {used} ({f['family']})\n"
        f"    x-height {f['xheight']:.3f}  width {f['width']:.3f}  stem {f['stem']:.3f}  axes {axes}{opsz}"
        f"  — {f['characters']} characters in {f['elements']} element(s)"
    )


def parse(argv):
    p = argparse.ArgumentParser(
        prog="face-profile.py",
        description="Read the x-height, width, weight and optical size of each typeface setting a page draws text in.",
    )
    p.add_argument("url", help="an http(s) URL, or a local HTML file")
    p.add_argument("--out", required=True, metavar="DIR")
    p.add_argument(
        "--widths",
        metavar="W,W,…",
        help=f"the viewport widths in px; {conditions.PHONE_WIDTH} and {conditions.DESKTOP_WIDTH} by default",
    )
    p.add_argument("--wait", metavar="SELECTOR")
    p.add_argument("--timeout", type=int, default=runner.PLAY_TIMEOUT_MS, metavar="MS")
    at = p.parse_args(argv)
    if at.widths:
        try:
            at.widths = sorted({int(w) for w in at.widths.split(",")})
        except ValueError:
            p.error(f"--widths wants whole px, e.g. 390,1440 — got {at.widths!r}")
        if not all(conditions.LOW <= w <= conditions.HIGH for w in at.widths):
            p.error(f"--widths wants widths from {conditions.LOW} to {conditions.HIGH}")
    else:
        at.widths = [conditions.PHONE_WIDTH, conditions.DESKTOP_WIDTH]
    at.url = runner.page_url(p, at.url)
    return at


def run(at):
    found, unread = {}, {}
    with runner.chromium() as browser:
        for w in at.widths:
            with conditions.open_page(
                browser,
                at.url,
                width=w,
                timeout=at.timeout,
                init_scripts=(reveal.WATCH_JS,),
            ) as page:
                if at.wait:
                    page.wait_for_selector(at.wait, timeout=at.timeout)
                reveal.settle_revealed(page)
                for missed in reveal.unread_texts(page):
                    unread.setdefault(tuple(missed), []).append(w)
                found[w] = profile(page)
    listed = [
        {"subject": subject, "why": why, "widths": widths}
        for (subject, why), widths in unread.items()
    ]
    return found, listed


def main(argv):
    at = parse(argv)
    path = os.path.join(at.out, "face-profile.json")
    if os.path.exists(path):
        os.remove(path)
    got, code = runner.run_browser(
        lambda: run(at),
        at.timeout,
        at.url,
        (f"cannot profile {at.url}, because this page:", "No profile is written."),
    )
    if code:
        return code
    found, unread = got
    os.makedirs(at.out, exist_ok=True)
    with open(path, "w", encoding="utf8") as fh:
        json.dump(
            {
                "url": at.url,
                "widths": {str(w): faces for w, faces in found.items()},
                "text_not_judged": unread,
            },
            fh,
            indent=2,
        )
    lines = [f"face-profile: {at.url}"]
    for w, faces in found.items():
        lines.append(
            f"{w}px: {len(faces)} setting(s)" if faces else f"{w}px: no text drawn"
        )
        lines += [describe(f) for f in faces]
    if unread:
        lines.append("text not judged:")
        lines.extend(
            f"  {u['subject']}: {u['why']} (at {', '.join(map(str, u['widths']))} px)"
            for u in unread
        )
    lines.append(f"written: {path}")
    print("\n".join(lines))
    return 0 if any(found.values()) else 6


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
