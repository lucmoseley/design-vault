#!/usr/bin/env python3
"""Usage: python3 kits/planted-faults/tools/gate-plants.py

Writes the gate copies' fixtures, packets, ids, sources and facts, and fixtures/key.json's gate set, as the kit's
README, Testing the gate trio, gives them.
"""

import json
import pathlib
import re
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import runner

ROOT = pathlib.Path(__file__).resolve().parent.parent
VAULT = ROOT.parents[1]
STORE = VAULT / "plugin/skills/design-critique/rules"
# guess, #501
RENDER_TIMEOUT = 300
CONDENSED = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Roboto+Condensed:wght@400&display=swap">'
ICON = '<svg class="deco" viewBox="0 0 24 24" aria-hidden="true"><path d="{d}" fill="currentColor"/></svg>'
STAR = "M12 2l2.9 6.9 7.1.6-5.4 4.7 1.6 7-6.2-3.8-6.2 3.8 1.6-7L2 9.5l7.1-.6z"
BOLT = "M13 2L4 14h7l-1 8 9-12h-7z"
DROP = "M12 2C8 8 5 11.5 5 15a7 7 0 0014 0c0-3.5-3-7-7-13z"
LEAF = (
    "M20 4C10 4 4 9 4 17c0 1 .2 2 .5 3C6 13 10 10 16 9c-5 2-8 6-9 11h2c1-6 5-9 11-10V4z"
)
SPARK = "M12 1l2.5 8.5L23 12l-8.5 2.5L12 23l-2.5-8.5L1 12l8.5-2.5z"

PAGES = {
    "r1-v5g": {
        "src": "r1-v5",
        "faults": [
            {
                "id": "v5g-carousel",
                "record": "vault.carousel-use",
                "stage": "function",
                "area": "navigation",
                "lists": "gate-415",
                "what": "The hero, one message, is dressed as a carousel: previous and next arrows and four dots ('1 / 4') sit under the 'Get in touch' button, as if the opening rotated through slides.",
                "edits": [
                    (
                        'stroke-width="1.6"/></svg></a>',
                        'stroke-width="1.6"/></svg></a><div class="slides"><button type="button" aria-label="Previous slide">&#8249;</button>'
                        '<span class="dots"><i class="on"></i><i></i><i></i><i></i></span><span class="count">1 / 4</span>'
                        '<button type="button" aria-label="Next slide">&#8250;</button></div>',
                    )
                ],
                "css": ".slides{display:flex;align-items:center;gap:14px;margin-top:40px;font:500 15px 'Source Sans 3',sans-serif;color:#404040}"
                ".slides button{width:40px;height:40px;border:1px solid #404040;border-radius:50%;background:#fff;font-size:22px;line-height:1;cursor:pointer;color:#404040}"
                ".slides .dots{display:flex;gap:8px}.slides .dots i{width:9px;height:9px;border-radius:50%;background:#dedede}.slides .dots i.on{background:#0070c0}",
            },
            {
                "id": "v5g-current",
                "record": "vault.sibling-emphasis",
                "stage": "role",
                "area": "text",
                "lists": "gate-415",
                "what": "In the header navigation the current page's link, Profile, is set apart from Articles, Blog and Contact only by semibold against their regular weight, a step too small to catch at a glance, with no change of colour, fill, size or place.",
                "edits": [
                    (
                        '<nav aria-label="Main"><a href="#">Profile</a>',
                        '<nav aria-label="Main"><a href="#" aria-current="page">Profile</a>',
                    )
                ],
                "css": ".top nav a[aria-current]{font-weight:600}",
            },
            {
                "id": "v5g-case",
                "record": "vault.text-case",
                "stage": "treatment",
                "area": "text",
                "lists": "gate-415",
                "what": "The section headings and two button labels are in title case: 'Type Pair', 'An Article Page', 'Motion Sketch', 'Get In Touch' and 'Play Again'.",
                "edits": [
                    (
                        '<h2 id="h-type">Type pair</h2>',
                        '<h2 id="h-type">Type Pair</h2>',
                    ),
                    (
                        '<h2 id="h-art">An article page</h2>',
                        '<h2 id="h-art">An Article Page</h2>',
                    ),
                    (
                        '<h2 id="h-mot">Motion sketch</h2>',
                        '<h2 id="h-mot">Motion Sketch</h2>',
                    ),
                    ('">Get in touch <svg', '">Get In Touch <svg'),
                    (
                        'id="replay">Play again</button>',
                        'id="replay">Play Again</button>',
                    ),
                ],
            },
            {
                "id": "v5g-icon",
                "record": "vault.button-icon",
                "stage": "treatment",
                "area": "buttons",
                "lists": "gate-415",
                "what": "The motion sketch's replay button carries a four-pointed sparkle icon before its label, a symbol with no settled meaning for 'play again', where a replay arrow or no icon would do.",
                "edits": [
                    (
                        'id="replay">Play Again</button>',
                        'id="replay">' + ICON.format(d=SPARK) + "Play Again</button>",
                    )
                ],
                "css": "#replay .deco{width:15px;height:15px;vertical-align:-2px;margin-right:7px;color:#0070c0}",
            },
            {
                "id": "v5g-split",
                "record": "vault.pane-split",
                "stage": "role",
                "area": "layout",
                "lists": "gate-415",
                "what": "At desktop width the opening's two panes are split the wrong way: the portrait stand-in, the supporting pane, takes more than half the width, and the name, lead and 'Get in touch' button, the main pane, are squeezed into the rest.",
                "css": "@media (min-width:761px){.hero{grid-template-columns:minmax(0,1fr) 55%!important}h1 .ln>span{white-space:normal}}",
            },
            {
                "id": "v5g-twinkle",
                "record": "vault.motion-purpose",
                "stage": "treatment",
                "area": "motion",
                "lists": "gate-711",
                "what": "As the page loads, three small blue sparkles pop up and twinkle out one after another beside the headline: scattered motion that starts by itself on nothing the brief names, beside the one element the motion sketch enters.",
                "edits": [
                    (
                        '<div class="hero-copy">',
                        '<div class="hero-copy"><span class="twinkle" aria-hidden="true">'
                        + 3 * ICON.replace(' class="deco"', "").format(d=SPARK)
                        + "</span>",
                    )
                ],
                "css": ".hero-copy{position:relative}.twinkle svg{position:absolute;width:64px;height:64px;color:#0070c0;opacity:0;pointer-events:none}"
                ".twinkle svg:nth-child(1){left:58%;top:24px}.twinkle svg:nth-child(2){left:76%;top:120px;width:48px;height:48px}"
                ".twinkle svg:nth-child(3){left:46%;top:196px;width:52px;height:52px}"
                "@keyframes twinkle{0%{opacity:0;transform:scale(0) rotate(0)}50%{opacity:1;transform:scale(1) rotate(45deg)}100%{opacity:0;transform:scale(0) rotate(90deg)}}"
                "@media (prefers-reduced-motion:no-preference){.play .twinkle svg{animation:twinkle 450ms var(--quick) both}"
                ".play .twinkle svg:nth-child(1){animation-delay:25ms}.play .twinkle svg:nth-child(2){animation-delay:275ms}.play .twinkle svg:nth-child(3){animation-delay:525ms}}",
            },
        ],
    },
    "r2-v7g": {
        "src": "r2-v7",
        "faults": [
            {
                "id": "v7g-icons",
                "record": "vault.icon-use",
                "stage": "function",
                "area": "imagery",
                "lists": "gate-415",
                "what": "Each section heading (Palette, Type pair, Texture, An article page, Motion sketch) opens with a large decorative icon in the heading's ink (a star, a lightning bolt, a drop, a leaf, a sparkle) that marks no action or information.",
                "edits": [
                    (f'<h2 id="h-{h}">', f'<h2 id="h-{h}">' + ICON.format(d=d))
                    for h, d in (
                        ("palette", STAR),
                        ("type", BOLT),
                        ("texture", DROP),
                        ("article", LEAF),
                        ("motion", SPARK),
                    )
                ],
                "css": "h2 .deco{width:30px;height:30px;vertical-align:-9px;margin-right:12px;color:var(--ink)}",
            },
            {
                "id": "v7g-stack",
                "record": "vault.stack-order",
                "stage": "function",
                "area": "layout",
                "lists": "gate-415",
                "what": "At phone width the article specimen's side note ('Text on a 32 px line…', 'Grey for reading…') stacks above the article itself, so the supporting pane comes before the main content.",
                "css": "@media (max-width:900px){.article-wrap .aside{order:-1}}",
            },
            {
                "id": "v7g-zebra",
                "record": "vault.zebra-rows",
                "stage": "treatment",
                "area": "data",
                "lists": "gate-415",
                "what": "The short motion timeline table, four narrow columns, has heavy alternating row fills, mid grey and pale grey, on a table too small for the eye to lose its row.",
                "css": ".timeline tbody tr:nth-child(odd) td{background:#A8A8A8!important;color:#1a1a1a}.timeline tbody tr:nth-child(even) td{background:#E6E6E6!important}",
            },
            {
                "id": "v7g-condensed",
                "record": "vault.type-width",
                "stage": "treatment",
                "area": "typography",
                "lists": "gate-415",
                "what": "The article's running text (its paragraphs and numbered list) is set in a condensed sans, Roboto Condensed, a narrow width in long reading text.",
                "font": CONDENSED,
                "css": ".article > p:not(.byline),.article ol li{font-family:'Roboto Condensed',sans-serif!important;font-weight:400}",
            },
            {
                "id": "v7g-align",
                "record": "vault.alignment-break",
                "stage": "treatment",
                "area": "layout",
                "lists": "gate-415",
                "what": "The Texture section alone is pushed about 120 px in from the left edge every other section shares, for no reason the page shows.",
                "css": ".part[aria-labelledby=h-texture]{padding-left:120px}@media (max-width:700px){.part[aria-labelledby=h-texture]{padding-left:40px}}",
            },
            {
                "id": "v7g-loadbar",
                "record": "vault.motion-frequency-look",
                "stage": "treatment",
                "area": "motion",
                "lists": "gate-720",
                "what": "On every page load a thick progress bar runs along the top of the window, then bounces in a squash and throws a burst from its end before it fades: long, expressive motion spent on something a visitor meets on every page, not kept for a rare moment.",
                "edits": [
                    (
                        '<header class="hero" id="top">',
                        '<div class="loadbar" aria-hidden="true"><i></i><b></b></div><header class="hero" id="top">',
                    )
                ],
                "css": ".loadbar{position:fixed;left:0;right:0;top:0;height:14px;z-index:50;pointer-events:none}"
                ".loadbar i{position:absolute;inset:0;background:var(--paper);transform-origin:left top;transform:scaleX(0)}"
                ".loadbar b{position:absolute;right:40px;top:-34px;width:96px;height:96px;border-radius:50%;border:8px solid var(--paper);opacity:0}"
                "@keyframes load-fill{from{transform:scaleX(0)}to{transform:scaleX(1)}}"
                "@keyframes load-squash{0%{transform:scaleY(1)}35%{transform:scaleY(2.6)}65%{transform:scaleY(.6)}100%{transform:scaleY(1)}}"
                "@keyframes load-out{from{opacity:1}to{opacity:0}}"
                "@keyframes load-pop{0%{opacity:1;transform:scale(.2)}60%{opacity:1;transform:scale(1.3)}100%{opacity:0;transform:scale(1.8)}}"
                "@media (prefers-reduced-motion:no-preference){body.play .loadbar i{animation:load-fill 450ms var(--ease) both,load-squash 400ms var(--ease) 450ms,load-out 300ms linear 950ms forwards}"
                "body.play .loadbar b{animation:load-pop 450ms var(--ease) 450ms both}}"
                "@media (prefers-reduced-motion:reduce){.loadbar{display:none}}",
            },
            {
                "id": "v7g-menu",
                "record": "vault.motion-frequency",
                "stage": "treatment",
                "area": "motion",
                "set": "script",
                "subject": "button.open-sub",
                "what": "The nav's 'Articles and talks' opens a menu of Articles and Talks that, opened from the keyboard, fades and slides in over 450 ms: slow motion on a menu a visitor opens often.",
                "edits": [
                    (
                        '<li><a href="#article">Articles and talks</a></li>',
                        '<li class="sub"><button type="button" class="open-sub" aria-expanded="false" aria-controls="sub-at">Articles and talks</button>'
                        '<ul id="sub-at" class="sub-list"><li><a href="#article">Articles</a></li><li><a href="#article">Talks</a></li></ul></li>',
                    ),
                    (
                        "</body>",
                        "<script>(function(){var b=document.querySelector('.open-sub'),m=document.getElementById('sub-at');"
                        "function set(on){b.setAttribute('aria-expanded',String(on));m.classList.toggle('open',on);}"
                        "b.addEventListener('click',function(){set(b.getAttribute('aria-expanded')!=='true');});"
                        "addEventListener('keydown',function(e){if(e.key==='Escape')set(false);});})();</script></body>",
                    ),
                ],
                "css": ".links .sub{position:relative}"
                ".links .open-sub{font:500 0.9375rem/1.5rem var(--sans);color:var(--mist);background:none;border:0;padding:0;cursor:pointer}"
                ".sub-list{position:absolute;top:100%;left:0;margin:.5rem 0 0;padding:.75rem 1rem;list-style:none;background:#fff;"
                "opacity:0;visibility:hidden;transform:translateY(-12px);transition:opacity 450ms var(--ease),transform 450ms var(--ease),visibility 0s 450ms}"
                ".sub-list.open{opacity:1;visibility:visible;transform:none;transition:opacity 450ms var(--ease),transform 450ms var(--ease)}"
                ".sub-list a{color:#404040}",
            },
        ],
    },
    "manta-rank-g": {
        "src": "manta-rank",
        "faults": [
            {
                "id": "mrg-oneoff",
                "record": "vault.text-style-count",
                "stage": "value",
                "area": "typography",
                "lists": "gate-415",
                "what": "The sentence under the lede ('Scores weight toward recent stays…') is set in a style found nowhere else on the page: an italic serif, larger than the body text, in purple.",
                "edits": [
                    (
                        "</p><p>Scores weight toward",
                        '</p><p class="aside-note">Scores weight toward',
                    )
                ],
                "css": ".prose p.aside-note{font:italic 400 1.2rem/1.5 Georgia,'Times New Roman',serif;color:#7a3fa0}",
            },
            {
                "id": "mrg-tabbar",
                "record": "vault.component-swap",
                "stage": "role",
                "area": "layout",
                "lists": "gate-415",
                "what": "At phone width the header's Menu button, which opens Destinations and How we rank, is gone, and a bar fixed to the bottom of the screen takes its place with other links in it: Search, Saved and Account.",
                "edits": [
                    (
                        "<next-route-announcer",
                        '<nav class="tabbar" aria-label="Main"><a href="/search">Search</a><a href="/saved">Saved</a><a href="/account">Account</a></nav><next-route-announcer',
                    )
                ],
                "css": ".tabbar{display:none}@media (max-width:767px){.site-nav__toggle{display:none!important}"
                ".tabbar{display:flex;position:fixed;left:0;right:0;bottom:0;z-index:20;justify-content:space-around;background:#0a3542;border-top:1px solid #23bfb2;padding:6px 0 10px}"
                ".tabbar a{color:#fff;font-weight:600;min-height:44px;display:inline-flex;align-items:center;text-decoration:none}}",
            },
            {
                "id": "mrg-deadline",
                "record": "vault.offer-deadline",
                "stage": "treatment",
                "area": "content",
                "lists": "gate-415",
                "what": "A red strip under the navigation sells the partner tier with a ticking countdown, 'Partner launch price ends in 02:14:37', and a 'Only 3 spots left' badge.",
                "edits": [
                    (
                        '</nav><button type="button" class="site-nav__backdrop"',
                        '</nav><div class="urgent"><span>Partner launch price: 40% off ends in <b class="clock">02:14:37</b></span>'
                        '<em>Only 3 spots left!</em></div><button type="button" class="site-nav__backdrop"',
                    )
                ],
                "css": ".urgent{display:flex;justify-content:center;align-items:center;gap:16px;flex-wrap:wrap;background:#D7191C;color:#fff;font-weight:700;padding:10px 16px;font-size:16px}"
                ".urgent .clock{font-variant-numeric:tabular-nums;font-size:20px;background:#fff;color:#D7191C;padding:2px 8px;border-radius:4px}"
                ".urgent em{font-style:normal;background:#FFD400;color:#111;padding:3px 10px;border-radius:999px;text-transform:uppercase;font-size:13px}",
            },
            {
                "id": "mrg-card",
                "record": "vault.card-type",
                "stage": "treatment",
                "area": "surfaces",
                "lists": "gate-415",
                "what": "A row of three destination cards (Canggu, Uluwatu, Ubud) under the ranking principles, each a link of the same kind, and the middle one alone (Uluwatu) is shaped differently: square corners where the others are rounded, and its text centred where theirs is set left.",
                "edits": [
                    (
                        "average.</li></ol><section><h2>Ranking method",
                        'average.</li></ol><ul class="dest-grid dest-row"><li><a class="dest-card" href="/destinations/canggu"><span class="dest-card__region">Bali</span><span class="dest-card__name">Canggu</span><span class="dest-card__cta">See the ranking</span></a></li>'
                        '<li><a class="dest-card" href="/destinations/uluwatu"><span class="dest-card__region">Bali</span><span class="dest-card__name">Uluwatu</span><span class="dest-card__cta">See the ranking</span></a></li>'
                        '<li><a class="dest-card" href="/destinations/ubud"><span class="dest-card__region">Bali</span><span class="dest-card__name">Ubud</span><span class="dest-card__cta">See the ranking</span></a></li></ul>'
                        "<section><h2>Ranking method",
                    )
                ],
                "css": ".prose ul.dest-row{padding:0;margin-top:24px}.prose ul.dest-row li{margin:0}.prose ul.dest-row a{text-decoration:none;font-weight:inherit}"
                ".prose ul.dest-row li:nth-child(2) .dest-card{border-radius:0;align-items:center;text-align:center;justify-content:center}",
            },
        ],
    },
}


def apply(name, spec):
    html = (ROOT / "fixtures" / spec["src"] / "index.html").read_text()
    css, links = [], []
    for f in spec["faults"]:
        for old, new in f.get("edits", []):
            if html.count(old) != 1:
                sys.exit(
                    f"{f['id']}: edit matched {html.count(old)} times, wanted 1: {old[:60]!r}"
                )
            html = html.replace(old, new)
        if f.get("css"):
            css.append(f["css"])
        if f.get("font"):
            links.append(f["font"])
    assert html.count("</head>") == 1
    html = html.replace(
        "</head>", "".join(links) + "<style>" + "\n".join(css) + "</style></head>"
    )
    out = ROOT / "fixtures" / name / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html)
    return out


def packet(name, spec, page):
    folder = ROOT / "packets" / name
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "brief.md").write_text(
        (ROOT / "packets" / spec["src"] / "brief.md").read_text()
    )
    with tempfile.TemporaryDirectory() as pm:
        script = VAULT / "plugin/skills/design-round/scripts/parts-map.py"
        subprocess.run(
            [sys.executable, str(script), str(page), "--out", pm],
            check=True,
            capture_output=True,
            timeout=RENDER_TIMEOUT,
        )
        subprocess.run(
            [
                sys.executable,
                str(ROOT / "tools/parts-txt.py"),
                f"{pm}/parts.json",
                str(folder / "parts.txt"),
            ],
            check=True,
        )


def asked(load):
    lists = runner.lists_dir(load)
    return set(
        re.findall(
            r"^\d+\. (vault\.[\w-]+)",
            "".join(p.read_text() for p in lists.glob("look-*.txt")),
            re.M,
        )
    )


def check_store(spec):
    for f in spec["faults"]:
        area = f["area"]
        text = (
            (STORE / f"{area}.md").read_text()
            if (STORE / f"{area}.md").exists()
            else ""
        )
        m = re.search(
            rf"^### {re.escape(f['record'])}\n(.*?)(?=^### |\Z)", text, re.S | re.M
        )
        fields = dict(re.findall(r"^- ([\w-]+): (.*)$", m.group(1), re.M)) if m else {}
        if fields.get("stage") != f["stage"]:
            sys.exit(
                f"{f['id']}: {f['record']} is not a {f['stage']} record in {area}.md"
            )
        if runner.is_script_plant(f):
            if f["record"] not in runner.script_records():
                sys.exit(
                    f"{f['id']}: {f['record']} is not a record check-flow.table answers"
                )
            continue
        old, new = test_loads(f["lists"])
        if f["record"] not in asked(new) or f["record"] in asked(old):
            sys.exit(
                f"{f['id']}: {f['record']} is not a question {new} asks and {old} does not; cut the lists with runner.py gate-lists"
            )


def test_loads(lists):
    loads = [load for load, g in runner.GATE.items() if g["lists"] == lists]
    old = [load for load in loads if runner.GATE[load].get("role") == "old"]
    new = [load for load in loads if runner.GATE[load].get("role") == "new"]
    if len(old) != 1 or len(new) != 1:
        sys.exit(f"{lists}: runner.GATE names no one old and one new load for it")
    return old[0], new[0]


def main():
    meta_file = ROOT / "packets/meta.json"
    meta = json.load(open(meta_file))
    key_file = ROOT / "fixtures/key.json"
    key = [
        k
        for k in json.load(open(key_file))
        if k.get("set") != "gate" and not runner.is_script_plant(k)
    ]
    for name, spec in PAGES.items():
        check_store(spec)
        page = apply(name, spec)
        packet(name, spec, page)
        if name not in meta["ids"]:
            meta["ids"][name] = f"c{len(meta['ids']) + 1:02d}"
        meta["project"][name] = meta["project"][spec["src"]]
        meta["facts"][name] = meta["facts"][spec["src"]]
        for f in spec["faults"]:
            key.append(
                {
                    "candidate": name,
                    "set": f.get("set", "gate"),
                    **{k: f[k] for k in ("id", "record", "stage", "area")},
                    **(
                        {"subject": f["subject"]}
                        if runner.is_script_plant(f)
                        else {"lists": f["lists"]}
                    ),
                    "what": f["what"],
                }
            )
    meta["gate_pages"] = sorted(PAGES)
    meta["sources"] = {name: spec["src"] for name, spec in sorted(PAGES.items())}
    json.dump(meta, open(meta_file, "w"), indent=1, ensure_ascii=False)
    key_file.write_text(json.dumps(key, indent=1))
    faults = [f for s in PAGES.values() for f in s["faults"]]
    scripted = sum(runner.is_script_plant(f) for f in faults)
    print(
        len(faults) - scripted,
        "gate faults and",
        scripted,
        "script plant(s) on",
        len(PAGES),
        "pages",
    )


if __name__ == "__main__":
    main()
