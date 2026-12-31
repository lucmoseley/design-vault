import collections
import itertools
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)
import siblings  # noqa: E402

page_reading = siblings.load(HERE, "page-reading.py")
conditions = siblings.load(HERE, "conditions.py")

NUMBER = r"(\d+(?:\.\d+)?)"
CHECKS = {
    "site-sizes": re.compile(rf"<=\s*{NUMBER}"),
    "screen-sizes": re.compile(rf"<=\s*{NUMBER}"),
    "heading-order": None,
    "largest": re.compile(rf"<=\s*{NUMBER}px"),
    "span": re.compile(rf"<=\s*{NUMBER}"),
    "body-growth": re.compile(rf"between\s+{NUMBER}\s+and\s+{NUMBER}"),
    "heading-shrink": re.compile(rf">\s*{NUMBER}\s+x\s+body"),
}
KIND = "kind"
TOOL = "app"
# guess, #795: sizes closer than this are drawn alike
SAME_PX = 0.1
# guess, #795: rounding a phone size to a whole px moves its share of the desktop size by up to this
ROUNDING = 0.02

Found = collections.namedtuple("Found", "line subject value why verdict width")
Heading = collections.namedtuple(
    "Heading", "at level label text region hero size weight"
)

At = collections.namedtuple("At", "width read")

READ_JS = (
    "({ hero, logo }) => {\n"
    + page_reading.LABEL_JS
    + page_reading.CLIP_JS
    + r"""
  if (!document.body) return { runs: [], headings: [], slides: [], height: 0 };
  const css = (el) => getComputedStyle(el);
  const { clippedAway } = clipTests({ flatHides: false });
  const known = new Map();
  const drawn = (el) => {
    if (!known.has(el)) {
      const r = el.getBoundingClientRect();
      known.set(el, el.checkVisibility({ opacityProperty: true, visibilityProperty: true }) && (css(el).display === 'contents' || (r.width > 0 && r.height > 0)) && !clippedAway(el));
    }
    return known.get(el);
  };
  const HEADING = 'h1, h2, h3, h4, h5, h6, [role="heading"]';
  const PROSE = 'p, li, dd, blockquote';
  const NOT_PROSE = `nav, [role="navigation"], header, footer, [role="contentinfo"], aside, table, figcaption, button, label, ${HEADING}`;
  const REGION = 'footer, [role="contentinfo"], aside, [role="complementary"], nav, [role="navigation"], dialog, [role="dialog"]';
  const LOGO = ':is(header, footer, nav, [role="banner"]) :is([class~="logo" i], [id="logo" i])';
  const all = [...document.body.querySelectorAll('*')];
  const place = new Map(all.map((el, i) => [el, i]));
  const at = (el) => (el ? place.get(el) ?? -1 : null);
  const within = (el, selector) => (selector ? el.closest(selector) : null);
  const letters = (text) => (text.match(/[\p{L}\p{N}]/gu) ?? []).length;
  const isProse = (el) => !!el.closest(PROSE) && !el.closest(NOT_PROSE);
  const blockOf = (el) => { let e = el; while (e !== document.body && /^(inline|contents|ruby)/.test(css(e).display)) e = e.parentElement; return e; };
  const isFixed = (el) => { for (let e = el; e; e = e.parentElement) if (css(e).position === 'fixed') return true; return false; };
  const textNodes = (root) => {
    const out = [], walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    for (let n = walker.nextNode(); n; n = walker.nextNode()) if (!n.parentElement.closest('svg, script, style, noscript, template, option')) out.push(n);
    return out;
  };
  const range = document.createRange(), runs = [], headings = new Map();
  for (const node of textNodes(document.body)) {
    const el = node.parentElement;
    if (!drawn(el) || within(el, logo || LOGO)) continue;
    const cs = css(el), size = parseFloat(cs.fontSize);
    if (!size) continue;
    range.selectNodeContents(node);
    const lines = [...range.getClientRects()].filter((r) => r.width > 0 && r.height > 0).map((r) => [r.top + scrollY, r.bottom + scrollY]);
    const blank = !/\S/.test(node.data);
    if (!blank && !lines.length) continue;
    const head = el.closest(HEADING), block = blockOf(el);
    if (head && !blank && !headings.has(head)) headings.set(head, { at: at(head), label: label(head),
      level: head.hasAttribute('aria-level') ? parseInt(head.getAttribute('aria-level')) : /^h[1-6]$/.test(head.localName) ? +head.localName[1] : 2,
      text: head.textContent.replace(/\s+/g, ' ').trim(), region: at(head.closest(REGION)), hero: at(within(head, hero) || head.closest('[role="banner"]')) });
    runs.push({ text: node.data, blank, letters: letters(node.data), size, weight: +cs.fontWeight, lines, fixed: isFixed(el),
      block: at(block), label: label(block), heading: head ? at(head) : null, prose: isProse(el), region: at(el.closest(REGION)) });
  }
  const slides = [];
  const tallyOf = (slide) => {
    const by = {};
    for (const node of textNodes(slide)) {
      const el = node.parentElement, size = parseFloat(css(el).fontSize);
      if (isProse(el) && letters(node.data)) by[size] = (by[size] ?? 0) + letters(node.data);
    }
    return { label: label(slide), by };
  };
  const marked = [...document.querySelectorAll('[aria-roledescription="carousel" i]')]
    .map((c) => [c, [...c.querySelectorAll('[aria-roledescription="slide" i]')]]);
  const snapping = all.filter((el) => /^(x|inline|both)\b/.test(css(el).scrollSnapType) && !marked.some(([c]) => c === el || c.contains(el) || el.contains(c)))
    .map((el) => [el, [...el.children]]);
  for (const [carousel, items] of [...marked, ...snapping]) if (items.length > 1) slides.push({ label: label(carousel), slides: items.map(tallyOf) });
  return { runs, headings: [...headings.values()], slides, height: document.documentElement.scrollHeight };
}
"""
)


def read(page, *, hero=None, logo=None):
    conditions.settle(page)
    return page.evaluate(READ_JS, {"hero": hero, "logo": logo})


def value_of(_n, _check, m):
    return None if m is None else [float(g) for g in m.groups()]


def _px(size):
    return f"{round(size, 1):g} px"


def _commonest(runs):
    weight = collections.Counter()
    for r in runs:
        weight[r["size"]] += r["letters"]
    return weight.most_common(1)[0][0] if any(weight.values()) else None


def _texts(got):
    return [r for r in got["runs"] if not r["blank"]]


def body_size(got):
    return _commonest([r for r in _texts(got) if r["prose"]])


def slide_sizes(carousel):
    out = []
    for slide in carousel["slides"]:
        if slide["by"]:
            size = max(slide["by"], key=lambda px: slide["by"][px])
            out.append((slide["label"], float(size)))
    return out


def distinct(sizes):
    out = []
    for size in sorted(sizes):
        if not out or size - out[-1] >= SAME_PX - 1e-6:
            out.append(size)
    return out


def alike(a, b):
    return abs(a - b) < SAME_PX - 1e-6


def crowded_screen(got, tall):
    texts = _texts(got)
    always = [r["size"] for r in texts if r["fixed"]]
    lines = sorted(
        (top, bottom, r["size"])
        for r in texts
        if not r["fixed"]
        for top, bottom in r["lines"]
    )
    last = max(0, got["height"] - tall)
    best = (0, [])
    for start in sorted({min(top, last) for top, _, _ in lines} | {0}):
        shown = [
            size
            for top, bottom, size in lines
            if top >= start and bottom <= start + tall
        ]
        sizes = distinct(always + shown)
        if len(sizes) > len(best[1]):
            best = (start, sizes)
    return best


def _is_one_word(runs):
    text = "".join(r["text"] for r in runs)
    return len(text.split()) <= 1 or not re.search(r"[^\W\d_]", text)


def running(got, over=0):
    out = []
    blocks = collections.defaultdict(list)
    for r in got["runs"]:
        if r["blank"] or r["size"] > over:
            blocks[r["block"]].append(r)
    for runs in blocks.values():
        texts = [r for r in runs if not r["blank"]]
        if texts and not _is_one_word(runs):
            out += texts
    return out


def headings_of(got):
    out = []
    for h in got["headings"]:
        runs = [r for r in _texts(got) if r["heading"] == h["at"]]
        size = _commonest(runs)
        if size is not None:
            weight = max(r["weight"] for r in runs if r["size"] == size)
            out.append(Heading(**h, size=size, weight=weight))
    return out


def _without_display_lines(headings):
    top = {}
    for h in headings:
        if h.hero is not None:
            top[h.hero] = max(top.get(h.hero, 0), h.size)
    return [h for h in headings if h.hero is None or h.size < top[h.hero]]


def _under(headings, i):
    for h in headings[i + 1 :]:
        if h.level <= headings[i].level or h.region != headings[i].region:
            return
        yield h


def _headed_body(got, headings, h):
    texts = _texts(got)
    order = [r["heading"] for r in texts]
    own = max(n for n, at in enumerate(order) if at == h.at)
    after = itertools.takewhile(lambda r: r["heading"] is None, texts[own + 1 :])
    return _commonest([r for r in after if r["prose"] and r["region"] == h.region])


def _site_sizes(line, pages, width):
    first = {}
    for url, got in pages.items():
        for r in _texts(got):
            first.setdefault(r["size"], (url, r["label"]))
    sizes = distinct(first)
    if not sizes:
        return
    most = line.value[0]
    over = len(sizes) > most
    where = [f"{_px(s)} ({first[s][1]} on {first[s][0]})" for s in sizes]
    yield Found(
        line,
        f"{len(pages)} page{'' if len(pages) == 1 else 's'}",
        len(sizes),
        f"sets {len(sizes)} text sizes, over {most:g}: {', '.join(where)}",
        "miss" if over else "pass",
        width,
    )


def _screen_sizes(line, got, width):
    if not _texts(got):
        return
    start, sizes = crowded_screen(got, conditions.height_at(width, conditions.HEIGHTS))
    most = line.value[0]
    yield Found(
        line,
        f"the screen from {round(start)} px down",
        len(sizes),
        f"shows {len(sizes)} text sizes, over {most:g}: {', '.join(map(_px, sizes))}",
        "miss" if len(sizes) > most else "pass",
        width,
    )


def _heading_order(line, got, width):
    headings = _without_display_lines(headings_of(got))
    for i, h in enumerate(headings):
        why = None
        for low in _under(headings, i):
            if alike(h.size, low.size):
                if h.weight <= low.weight:
                    why = f"is {_px(h.size)} at weight {h.weight:g}, no larger or heavier than {low.label} under it"
            elif h.size < low.size:
                why = f"is {_px(h.size)}, smaller than {low.label} under it at {_px(low.size)}"
            if why:
                break
        body = _headed_body(got, headings, h)
        if not why and body and h.size < body and not alike(h.size, body):
            why = f"is {_px(h.size)}, smaller than the {_px(body)} text it heads"
        yield Found(line, h.label, h.size, why, "miss" if why else "pass", width)


def _largest(line, got, width):
    cap = line.value[0]
    texts = _texts(got)
    if not texts:
        return
    over = {r["block"]: r for r in running(got, over=cap)}
    for r in over.values():
        yield Found(
            line,
            r["label"],
            r["size"],
            f"sets more than one word at {_px(r['size'])}, over {cap:g} px",
            "miss",
            width,
        )
    if not over:
        yield Found(line, "the page", None, None, "pass", width)


def _span(line, got, width):
    texts = running(got)
    if not texts:
        return
    big = max(texts, key=lambda r: r["size"])
    small = min(texts, key=lambda r: r["size"])
    ratio = round(big["size"] / small["size"], 2)
    yield Found(
        line,
        big["label"],
        ratio,
        f"at {_px(big['size'])} is {ratio:g} times {small['label']}'s {_px(small['size'])}, over {line.value[0]:g}",
        "miss" if ratio > line.value[0] else "pass",
        width,
    )


def _body_growth(line, phone, desktop):
    narrow, wide = body_size(phone.read), body_size(desktop.read)
    if narrow is None or wide is None:
        return
    low, high = line.value
    growth = round(wide / narrow, 3)
    yield Found(
        line,
        "body text",
        growth,
        f"is {_px(narrow)} at {phone.width} px and {_px(wide)} at {desktop.width} px, {growth:g} times, not {low:g} to {high:g}",
        "pass" if low <= growth <= high else "miss",
        desktop.width,
    )


def _paired(narrow, wide):
    def keyed(headings):
        seen, out = collections.Counter(), {}
        for h in headings:
            key = (h.level, h.text)
            out[(*key, seen[key])] = h
            seen[key] += 1
        return out

    small = keyed(narrow)
    return [(small[k], h) for k, h in keyed(wide).items() if k in small]


def _heading_shrink(line, phone, desktop, *, brief):
    body = body_size(desktop.read)
    if body is None:
        return
    pairs = [
        (n, w)
        for n, w in _paired(headings_of(phone.read), headings_of(desktop.read))
        if w.size > line.value[0] * body
    ]
    if not pairs:
        return
    if all(alike(n.size, w.size) for n, w in pairs):
        if brief.get(KIND) == TOOL:
            return
        if KIND not in brief:
            why = f"every heading keeps one size at both widths, which only a tool may: --brief gives no {KIND}"
            yield Found(line, "the headings", None, why, "unjudged", phone.width)
            return
    share = {w.at: n.size / w.size for n, w in pairs}
    top_px = max(w.size for _, w in pairs)
    top = max((w for _, w in pairs if alike(w.size, top_px)), key=lambda w: share[w.at])
    for n, w in pairs:
        why = None
        if n.size >= w.size or alike(n.size, w.size):
            why = f"is {_px(n.size)} at {phone.width} px, not smaller than its {_px(w.size)} at {desktop.width} px"
        elif share[w.at] < share[top.at] - ROUNDING:
            why = f"comes down to {share[w.at]:.0%} of its {_px(w.size)}, further than {top.label}, the largest, at {share[top.at]:.0%}"
        else:
            passed = next(
                (
                    m
                    for m, v in pairs
                    if v.size < w.size
                    and not alike(v.size, w.size)
                    and m.size > n.size
                    and not alike(m.size, n.size)
                ),
                None,
            )
            if passed:
                why = f"is {_px(n.size)} at {phone.width} px, under {passed.label} at {_px(passed.size)}, which it tops at {desktop.width} px"
        yield Found(line, w.label, n.size, why, "miss" if why else "pass", phone.width)


ON_A_PAGE = {
    "screen-sizes": _screen_sizes,
    "heading-order": _heading_order,
    "largest": _largest,
    "span": _span,
}


def judge(lines, reads, *, homes, brief):
    phone, desktop = (At(w, reads[w][homes[w]]) for w in (min(reads), max(reads)))
    out = []
    for line in lines:
        if line.check == "site-sizes":
            for width, pages in reads.items():
                out += _site_sizes(line, pages, width)
        elif line.check in ON_A_PAGE:
            for width, pages in reads.items():
                out += ON_A_PAGE[line.check](line, pages[homes[width]], width)
        elif not conditions.is_phone(phone.width) or conditions.is_phone(desktop.width):
            continue
        elif line.check == "body-growth":
            out += _body_growth(line, phone, desktop)
        else:
            out += _heading_shrink(line, phone, desktop, brief=brief)
    return out
