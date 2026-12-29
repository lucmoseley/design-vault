#!/usr/bin/env python3
"""Writes down what a gate critic with no browser cannot see in a page's slices:
facts from its markup, and its controls hovered and focused.

USAGE
  python3 critic-facts.py <url or file> --out DIR [--timeout MS]

It loads the page at conditions.py's desktop width and writes:

- DIR/markup.txt: tables, each button's and link's name and destination, forms
  and fields, dialogs, time limits, scripts that read the device's motion, disabled controls, dragged and sideways-scrolled parts,
  generated content, languages, kept line breaks, edges drawn by shadow, the
  outer containers' edges, deadlines, enlarged images, each text style with
  how often it is used, and the page's order at 200% zoom. A
  heading with nothing under it says "none".
- DIR/states-<n>.png: one row a control, at rest, hovered and focused by the
  keyboard, for each control styled unlike the ones before it, disabled ones
  first, ROWS a sheet and SHEETS sheets at most. markup.txt names any it left out.
- DIR/facts.json: how many of each kind the page has, for gate-critics.py.

It reads the page as it loads: what a click, a later step or a server would add
is not there.

EXITS 0 written / 2 the arguments are wrong / 3 Playwright, its browser or
Pillow is missing / 4 the page could not be read / 5 the browser hung
"""

import argparse
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

runner = siblings.load(HERE, "runner.py")
conditions = siblings.load(HERE, "conditions.py")
answers_file = siblings.load(HERE, "answers-file.py")
pointer = siblings.load(HERE, "drive-pointer.py")

ROWS = 8  # guess, #962
SHEETS = 2  # guess, #962
SHOT = (420, 120)  # guess, #962: CSS px round a control's centre
# guess, #973: words an offer's urgency is written in
URGENT = r"\b(ends? (in|on|at|soon|today|tonight)|expires?|\d+ (?:[\w-]+ )?(?:left|remaining)|last chance|hurry|limited time|countdown)\b"
ZOOM = 2
TEXT = 14  # guess, #962: px, read at the sheet's own size
LABEL = 22  # guess, #962: px, one line of TEXT and its padding
SHOWN = 90  # guess, #962: characters of a part's own text
GRID_ROWS = 3  # guess, #962: two like rows are no grid
STATES = ("rest", "hover", "focus")
PASSWORD = re.compile(
    r"type password|autocomplete [\w-]*(?:password|one-time-code|username)"
)
SECTIONS = (
    ("tables", "Tables and ARIA tables"),
    ("grids", "Rows and columns built from other elements"),
    ("leaving", "Links to other sites"),
    (
        "controls",
        "Buttons and links: the name a screen reader gives, what shows, and where a link goes",
    ),
    ("fields", "Form fields"),
    ("forms", "Forms"),
    ("dialogs", "Dialogs and popovers, closed ones included"),
    ("limits", "Time limits in the markup"),
    ("motion_input", "Scripts written in the page that read how the device moves"),
    ("disabled", "Disabled controls"),
    ("drags", "Dragged parts, sliders and parts that scroll sideways"),
    ("generated", "Generated content (::before, ::after)"),
    ("languages", "Languages"),
    ("deadlines", "Text that sets a deadline, a countdown or a scarcity"),
    ("enlarged", "Images drawn larger than their own size"),
    ("breaks", "Text that keeps its typed breaks"),
    ("edges", "Edges drawn by a shadow, no border or outline"),
    ("containers", "The main content's outer containers"),
    ("styles", "Text styles: face, size, weight, colour, and how many texts use each"),
)

FACTS_JS = r"""
({ KINDS, SHOWN, GRID_ROWS, URGENT }) => {
  const out = Object.fromEntries(KINDS.map((k) => [k, []]));
  const cut = (s) => (s || '').replace(/\s+/g, ' ').trim().slice(0, SHOWN);
  const drawn = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(el).visibility !== 'hidden'; };
  const name = (el) => { const c = [...el.classList].slice(0, 2).join('.'); return el.tagName.toLowerCase() + (el.id ? '#' + el.id : c ? '.' + c : ''); };
  const all = (sel) => [...document.querySelectorAll(sel)];
  const labelOf = (el) => cut(el.getAttribute('aria-label') || (el.labels && [...el.labels].map((l) => l.innerText).join(' ')) || el.placeholder || el.innerText);
  for (const t of all('table, [role=table], [role=grid]')) {
    const rows = t.querySelectorAll('tr, [role=row]');
    const heads = t.querySelectorAll('th, [role=columnheader], [role=rowheader]');
    out.tables.push(`${name(t)}: ${rows.length} rows, ${rows[0] ? rows[0].children.length : 0} columns, ${heads.length} header cells, first headers "${cut([...heads].map((h) => h.textContent).join(' | '))}"${drawn(t) ? '' : ', not drawn'}`);
  }
  for (const g of all('body *')) {
    if (!drawn(g) || g.closest('table, [role=table], [role=grid], svg')) continue;
    const kids = [...g.children].filter(drawn);
    if (kids.length < GRID_ROWS || kids[0].children.length < 2) continue;
    const xs = kids.map((k) => [...k.children].filter(drawn).map((c) => Math.round(c.getBoundingClientRect().left)).join());
    const same = xs.filter((x) => x === xs[0]).length;
    const beside = new Set(xs[0].split(',')).size;
    if (same === kids.length && beside >= 2) out.grids.push(`${name(g)}: ${kids.length} rows of ${beside} columns, first row "${cut(kids[0].innerText)}"`);
  }
  for (const a of all('a[href]')) {
    if (!/^https?:$/.test(a.protocol) || (location.host ? a.host === location.host : false)) continue;
    const icon = a.querySelector('svg, img') ? 'an icon inside' : 'no icon inside';
    const made = ['::before', '::after'].map((p) => getComputedStyle(a, p).content).filter((c) => c !== 'none' && c !== 'normal');
    out.leaving.push(`"${labelOf(a)}" to ${a.host}: ${icon}${made.length ? `, generated ${made.join(' ')}` : ''}${a.target === '_blank' ? ', opens a new tab' : ''}${drawn(a) ? '' : ', not drawn'}`);
  }
  for (const c of all('a[href], button, [role=button], summary'))
    out.controls.push(`${c.getAttribute('aria-label') ? `named "${cut(c.getAttribute('aria-label'))}", ` : ''}shows "${cut(c.innerText)}"${c.querySelector('svg, img') ? ' and an icon' : ''}${c.title ? `, title "${cut(c.title)}"` : ''}${c.getAttribute('href') ? `, to ${cut(c.getAttribute('href'))}` : ''}`);
  for (const f of all('input:not([type=hidden]), select, textarea, [contenteditable=true], [role=textbox], [role=combobox]'))
    out.fields.push(`${name(f)} type ${f.type || 'none'}: "${labelOf(f)}"${f.autocomplete ? `, autocomplete ${f.autocomplete}` : ''}${f.hasAttribute('onpaste') ? ', handles paste inline' : ''}${f.required ? ', required' : ''}`);
  for (const f of all('form')) out.forms.push(`${name(f)}: ${f.elements.length} controls, buttons "${cut([...f.querySelectorAll('button, [type=submit]')].map((b) => b.innerText || b.value).join(' | '))}"`);
  for (const d of all('dialog, [role=dialog], [role=alertdialog], [popover]')) out.dialogs.push(`${name(d)}: "${cut(d.textContent)}", buttons "${cut([...d.querySelectorAll('button')].map((b) => b.textContent).join(' | '))}"`);
  for (const b of all('[aria-haspopup=dialog]')) out.dialogs.push(`${name(b)}: "${labelOf(b)}" opens one`);
  for (const m of all('meta[http-equiv=refresh i]')) out.limits.push(`meta refresh: ${m.content}`);
  for (const s of all('script')) if (/devicemotion|deviceorientation/.test(s.textContent)) out.motion_input.push(cut(s.textContent));
  const urgent = new RegExp(URGENT, 'i');
  const lines = (s) => (s || '').replace(/[^\S\n]+/g, ' ');
  const dated = all('body *').filter((el) => drawn(el) && urgent.test(lines(el.innerText)));
  for (const d of dated) {
    const inner = dated.filter((o) => o !== d && d.contains(o));
    const own = lines(inner.reduce((t, o) => t.replace(o.innerText, '\n'), d.innerText));
    const at = own.search(urgent);
    if (at >= 0) out.deadlines.push(`${name(d)}: "${cut(own.slice(Math.max(0, at - SHOWN / 2)))}"`);
  }
  for (const d of all(':disabled, [aria-disabled=true]')) out.disabled.push(`${name(d)}: "${labelOf(d)}", ${d.matches(':disabled') ? 'disabled' : 'aria-disabled, still focusable'}`);
  for (const i of all('img')) if (i.naturalWidth && i.getBoundingClientRect().width > i.naturalWidth) out.enlarged.push(`${name(i)} ${cut(i.getAttribute('src'))}: ${i.naturalWidth} px drawn at ${Math.round(i.getBoundingClientRect().width)}, image-rendering ${getComputedStyle(i).imageRendering}`);
  for (const d of all('[draggable=true], input[type=range], [role=slider]')) out.drags.push(`${name(d)}: "${labelOf(d)}"`);
  const texts = new Map();
  for (const el of all('body, body *')) {
    if (el.closest('svg') && el.tagName !== 'svg') continue;
    const cs = getComputedStyle(el), on = drawn(el);
    if (on && /auto|scroll/.test(cs.overflowX) && el.scrollWidth > el.clientWidth + 1) out.drags.push(`${name(el)} scrolls sideways: ${el.scrollWidth} px in ${el.clientWidth}`);
    for (const p of on ? ['::before', '::after', '::marker'] : []) {
      const c = getComputedStyle(el, p).content;
      if (c && !['none', 'normal', '""', "''", '-moz-alt-content'].includes(c)) out.generated.push(`${name(el)}${p} ${c}${el.closest('[aria-hidden=true]') ? ', aria-hidden' : ''}, on "${cut(el.innerText)}"`);
    }
    if (el.lang) out.languages.push(`${name(el)} lang="${el.lang}"${el.tagName === 'HTML' ? '' : `: "${cut(el.innerText)}"`}`);
    const own = [...el.childNodes].filter((n) => n.nodeType === 3 && n.data.trim()).map((n) => n.data).join(' ');
    if (!on) continue;
    if (own && /^(pre|pre-wrap|pre-line|break-spaces)$/.test(cs.whiteSpace)) out.breaks.push(`${name(el)} ${cs.whiteSpace}: "${cut(own)}"`);
    if (cs.boxShadow !== 'none' && ['Top', 'Right', 'Bottom', 'Left'].every((s) => parseFloat(cs[`border${s}Width`]) === 0) && cs.outlineStyle === 'none') out.edges.push(`${name(el)}: ${cs.boxShadow}`);
    if (own) {
      const key = `${cs.fontFamily.split(',')[0]} ${cs.fontSize} ${cs.fontWeight}${cs.fontStyle === 'normal' ? '' : ' ' + cs.fontStyle} ${cs.color}`;
      const was = texts.get(key) || [0, `${name(el)} "${cut(own)}"`];
      texts.set(key, [was[0] + 1, was[1]]);
    }
  }
  if (document.documentElement.lang) out.languages.unshift(`html lang="${document.documentElement.lang}"`);
  const main = document.querySelector('main') || document.body;
  for (const c of [main, ...main.children].filter(drawn)) { const r = c.getBoundingClientRect(); out.containers.push(`${name(c)}: ${getComputedStyle(c).display}, x ${Math.round(r.left)} to ${Math.round(r.right)}`); }
  out.styles = [...texts].sort((a, b) => b[1][0] - a[1][0]).map(([k, [n, eg]]) => `${n} x ${k}, such as ${eg}`);
  return out;
}
"""

ORDER_JS = r"""
(SHOWN) => [...document.querySelectorAll('h1, h2, h3, h4, header, nav, main, aside, footer, form')]
  .map((el) => [el, el.getBoundingClientRect()])
  .filter(([, r]) => r.width && r.height)
  .map(([el, r]) => [Math.round(r.top + scrollY), Math.round(r.left), `${el.tagName.toLowerCase()} "${(el.innerText || '').replace(/\s+/g, ' ').trim().slice(0, SHOWN)}"`])
  .sort((a, b) => a[0] - b[0] || a[1] - b[1])
  .map(([top, left, what]) => `${top} px down, ${left} px across: ${what}`)
"""

CONTROLS_JS = r"""
(SHOWN) => {
  const seen = new Set(), out = [];
  const off = ':disabled, [aria-disabled=true]';
  const sel = 'a[href], button, input:not([type=hidden]), select, textarea, summary, [tabindex]:not([tabindex="-1"]), [role=button]';
  for (const el of [...document.querySelectorAll(off), ...document.querySelectorAll(sel)]) {
    const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
    if (!r.width || !r.height || cs.visibility === 'hidden') continue;
    const look = [el.matches(off), el.tagName, el.type || '', el.className, cs.color, cs.backgroundColor, cs.borderStyle, cs.fontSize, cs.textDecorationLine].join('|');
    if (seen.has(look)) continue;
    seen.add(look);
    el.dataset.vaultControl = out.length;
    out.push((el.getAttribute('aria-label') || el.innerText || (el.labels && el.labels[0] && el.labels[0].innerText) || el.value || el.tagName).replace(/\s+/g, ' ').trim().slice(0, SHOWN));
  }
  return out;
}
"""


def clip_round(page, box):
    size = page.viewport_size
    w, h = SHOT
    x = min(max(0, box["x"] + box["width"] / 2 - w / 2), size["width"] - w)
    y = min(max(0, box["y"] + box["height"] / 2 - h / 2), size["height"] - h)
    return {"x": x, "y": y, "width": w, "height": h}


def shots_of(page, n):
    control = page.locator(f'[data-vault-control="{n}"]')
    control.evaluate(
        "(el) => el.scrollIntoView({ block: 'center', behavior: 'instant' })"
    )
    box = control.bounding_box()
    if not box:
        return None
    clip = clip_round(page, box)
    page.mouse.move(0, 0)
    shots = [page.screenshot(clip=clip)]
    page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    pointer.settle(page)
    shots.append(page.screenshot(clip=clip))
    page.mouse.move(0, 0)
    # https://html.spec.whatwg.org/#dom-focusoptions-focusvisible
    page.keyboard.press("Shift")
    control.evaluate("(el) => el.focus({ preventScroll: true, focusVisible: true })")
    pointer.settle(page)
    shots.append(page.screenshot(clip=clip))
    page.evaluate("() => document.activeElement && document.activeElement.blur()")
    return shots


def sheet(rows):
    from PIL import Image, ImageDraw, ImageFont

    w, h = SHOT
    out = Image.new("RGB", (w * len(STATES), (h + LABEL) * len(rows)), "white")
    pen = ImageDraw.Draw(out)
    font = ImageFont.load_default(TEXT)
    for r, (label, shots) in enumerate(rows):
        top = r * (h + LABEL)
        for c, (state, png) in enumerate(zip(STATES, shots, strict=True)):
            pen.text((c * w + 6, top + 4), f"{state}: {label}", fill="black", font=font)
            out.paste(Image.open(io.BytesIO(png)).convert("RGB"), (c * w, top + LABEL))
    return out


def run(at):
    with runner.chromium() as browser:
        opened = conditions.open_page(
            browser,
            at.url,
            width=conditions.DESKTOP_WIDTH,
            timeout=at.timeout,
        )
        with opened as page:
            conditions.settle(page)
            told = {
                "KINDS": [k for k, _ in SECTIONS],
                "SHOWN": SHOWN,
                "GRID_ROWS": GRID_ROWS,
                "URGENT": URGENT,
            }
            facts = page.evaluate(FACTS_JS, told)
            controls = page.evaluate(CONTROLS_JS, SHOWN)
            shot = [
                (label, shots_of(page, n))
                for n, label in enumerate(controls[: ROWS * SHEETS])
            ]
        width = conditions.DESKTOP_WIDTH // ZOOM
        opened = conditions.open_page(browser, at.url, width=width, timeout=at.timeout)
        with opened as page:
            conditions.settle(page)
            order = page.evaluate(ORDER_JS, SHOWN)
    return facts, order, [r for r in shot if r[1]], controls[ROWS * SHEETS :]


def markup(facts, order, left_out):
    lines = [
        "What the page's markup says, read at desktop width as the page loads.",
        "",
    ]
    for kind, title in SECTIONS:
        lines += [f"{title}:", *(f"- {line}" for line in facts[kind] or ["none"]), ""]
    lines += [
        f"Headings and landmarks at {ZOOM * 100}% browser zoom, in the order they show:",
        *(f"- {line}" for line in order or ["none"]),
        "",
    ]
    if left_out:
        lines += [
            "Controls the state sheets leave out:",
            *(f"- {label}" for label in left_out),
            "",
        ]
    return "\n".join(lines)


def parse(argv):
    p = argparse.ArgumentParser(
        prog="critic-facts.py",
        description="Write down the markup facts and state shots a gate critic with no browser needs.",
    )
    p.add_argument("url", help="an http(s) URL, or a local HTML file")
    p.add_argument("--out", required=True, metavar="DIR", help="where the files go")
    p.add_argument(
        "--timeout",
        type=int,
        default=runner.LOAD_TIMEOUT_MS,
        metavar="MS",
        help="for each load",
    )
    at = p.parse_args(argv)
    at.url = runner.page_url(p, at.url)
    return at


def main(argv):
    at = parse(argv)
    _, json_path = answers_file.start(
        at.out, "facts.json", "states-*.png", "markup.txt"
    )
    got, code = runner.run_browser(lambda: run(at), at.timeout, at.url)
    if code:
        return code
    facts, order, rows, left_out = got
    with open(os.path.join(at.out, "markup.txt"), "w", encoding="utf8") as fh:
        fh.write(markup(facts, order, left_out))
    sheets = [rows[i : i + ROWS] for i in range(0, len(rows), ROWS)]
    for n, some in enumerate(sheets, 1):
        sheet(some).save(os.path.join(at.out, f"states-{n}.png"))
    counts = {kind: len(facts[kind]) for kind, _ in SECTIONS}
    counts["passwords"] = sum(bool(PASSWORD.search(f)) for f in facts["fields"])
    with open(json_path, "w", encoding="utf8") as fh:
        json.dump({"url": at.url, "counts": counts}, fh, indent=1)
        fh.write("\n")
    print(
        f"wrote {at.out}: markup.txt, {len(sheets)} state sheet(s) of {len(rows)} control(s)"
        + (f", {len(left_out)} left out" if left_out else "")
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
