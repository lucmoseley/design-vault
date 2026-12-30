#!/usr/bin/env python3
"""Usage: python3 kits/planted-faults/tools/gate-plants.py

Writes the gate copies' fixtures, packets, ids, sources and facts, and fixtures/key.json's gate set, as the kit's
README, Testing the gate critic, gives them.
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


def hearts(filled):
    path = "M12 21C5 15 2 12 2 8a5 5 0 0110-1 5 5 0 0110 1c0 4-3 7-10 13z"
    svgs = "".join(
        f'<svg viewBox="0 0 24 24"{"" if n < filled else ' class="off"'}><path d="{path}"/></svg>'
        for n in range(5)
    )
    return f'<span class="rate" role="img" aria-label="{filled} out of 5">{svgs}</span>'


ROUTES = [
    ("Harbour to Inner Isle", 4, 3, 6, 2, 9),
    ("Harbour to Outer Isle", 12, 9, 15, 6, 19),
    ("Inner Isle to Outer Isle", 9, 6, 13, 4, 18),
    ("Harbour to Skerry Light", 27, 21, 33, 15, None),
    ("Outer Isle to Skerry Light", 18, 13, 24, 9, 31),
]


def cancellations(top, long):
    def x(v):
        return round(230 + 480 * min(v, top) / top, 1)

    rows = []
    for i, (name, mean, low, high, least, most) in enumerate(ROUTES):
        y = 30 + 40 * i
        most = long if most is None else most
        end = (
            f'<path d="M{x(most)} {y - 6}l8 6-8 6z" fill="#0b4f6c"/>'
            if most > top
            else ""
        )
        rows.append(
            f'<text x="0" y="{y + 5}">{name}</text>'
            f'<path d="M{x(least)} {y}H{x(most)}" stroke="#0b4f6c" stroke-width="1.5"/>'
            f'<path d="M{x(low)} {y}H{x(high)}" stroke="#0b4f6c" stroke-width="6"/>'
            f'<circle cx="{x(mean)}" cy="{y}" r="7" fill="#fff" stroke="#0b4f6c" stroke-width="3"/>'
            f'<text x="{x(mean)}" y="{y - 11}" text-anchor="middle">{mean}%</text>{end}'
        )
    ticks = "".join(
        f'<text x="{x(t)}" y="232" text-anchor="middle">{t}%</text>'
        f'<path d="M{x(t)} 10V212" stroke="#ccd6da"/>'
        for t in range(0, top + 1, top // 5)
    )
    return (
        '<svg class="chart" viewBox="0 0 740 240" role="img" aria-label="Chance that a sailing is cancelled, by route">'
        + ticks
        + "".join(rows)
        + "</svg>"
    )


PAGES = {
    "plot-g": {
        "src": "plot-c",
        "faults": [
            {
                "id": "plot-axis",
                "record": "vault.axis-range",
                "stage": "treatment",
                "area": "data",
                "lists": "gate-884",
                "what": "The cancellation chart's axis runs 0% to 100% though every route's figure and likely range sits under about a third, so the marks crowd into the left and most of the plot is empty; only one long thin interval reaches the right end.",
                "edits": [(cancellations(40, 44), cancellations(100, 100))],
            },
            {
                "id": "plot-format",
                "record": "vault.column-format",
                "stage": "treatment",
                "area": "data",
                "lists": "gate-884",
                "what": "The cancellations column of the table mixes a warning icon beside a number on one row with bare numbers on the others.",
                "edits": [
                    (
                        '<td class="num">44</td>',
                        '<td class="num">\u26a0 44</td>',
                    )
                ],
            },
            {
                "id": "plot-group",
                "record": "vault.grouped-rows",
                "stage": "treatment",
                "area": "data",
                "lists": "gate-884",
                "what": "The routes that share one winter boat are not shown as a group: a single table row holds a sentence of links listing them among the ordinary data rows.",
                "edits": [
                    (
                        '<tbody><tr class="group"><th colspan="4" scope="rowgroup">Share one boat in winter</th></tr><tr><th scope="row">Harbour to Skerry Light</th><td class="num">112</td><td class="num">31</td><td>Swell at the landing</td></tr><tr><th scope="row">Outer Isle to Skerry Light</th><td class="num">96</td><td class="num">17</td><td>Swell at the landing</td></tr></tbody>',
                        '<tbody><tr><th scope="row">At least one of <a href="#skerry">Harbour to Skerry Light</a>, <a href="#skerry">Outer Isle to Skerry Light</a> and the <a href="#skerry">winter relief sailing</a></th><td class="num">208</td><td class="num">48</td><td>One boat serves all of them</td></tr></tbody>',
                    )
                ],
            },
        ],
    },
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
            {
                "id": "v5g-marquee",
                "record": "vault.marquee",
                "stage": "treatment",
                "area": "motion",
                "lists": "gate-793",
                "what": "Under the opening a strip of service names (Concession law, PPP units, Procurement rules and so on) scrolls sideways by itself from load, though each name is something a visitor would want to read.",
                "edits": [
                    (
                        '<div class="wrap"><div class="board">',
                        '<div class="strip"><p><span>Concession law</span><span>PPP units</span><span>Procurement rules</span><span>Risk allocation</span><span>Viability funding</span><span>Dispute boards</span><span>Concession law</span><span>PPP units</span><span>Procurement rules</span><span>Risk allocation</span><span>Viability funding</span><span>Dispute boards</span></p></div><div class="wrap"><div class="board">',
                    )
                ],
                "css": ".strip{overflow:hidden;border-block:1px solid #dedede;padding:18px 0}.strip p{display:flex;width:max-content;margin:0;animation:strip 6s linear both}.strip span{font:500 20px 'Source Sans 3',sans-serif;color:#404040;padding-right:72px;white-space:nowrap}@keyframes strip{to{transform:translateX(-50%)}}",
            },
            {
                "id": "v5g-related",
                "record": "vault.related-links",
                "stage": "role",
                "area": "text",
                "lists": "gate-793",
                "what": "A boxed 'Further reading' block with three links sits in the middle of the article, between two of its paragraphs, instead of at its end.",
                "edits": [
                    (
                        "<p>On a more serious note however,",
                        '<aside class="further"><b>Further reading</b><a href="#">What a PPP unit is for</a><a href="#">Unsolicited proposals, and how to treat them</a><a href="#">Who should sign a concession</a></aside><p>On a more serious note however,',
                    )
                ],
                "css": ".further{display:grid;gap:8px;margin:0 0 24px;padding:20px 24px;background:#f3f6f9;font:400 16px/1.5 'Source Sans 3',sans-serif}.further a{color:#0070c0}",
            },
            {
                "id": "v5g-emoji",
                "record": "vault.icon-source",
                "stage": "treatment",
                "area": "imagery",
                "lists": "gate-793",
                "what": "Emoji stand in for icons in the article specimen: a calendar and a page before the document's date and format, and a writing hand before the byline.",
                "edits": [
                    (
                        '<p class="byline">MMM Infra Blog',
                        '<p class="byline">✍️ MMM Infra Blog',
                    ),
                    (
                        "<span>Lecture · 23 April 2026 · PDF</span>",
                        "<span>📅 Lecture · 23 April 2026 · 📄 PDF</span>",
                    ),
                ],
            },
            {
                "id": "v5g-accent",
                "record": "vault.text-accent",
                "stage": "treatment",
                "area": "colour",
                "lists": "gate-793",
                "what": "One word inside the headline, 'infrastructure', is set in the blue the page gives its links and button, while the rest of that line stays grey.",
                "edits": [
                    (
                        "<span>infrastructure advisor</span>",
                        '<span><i class="tint">infrastructure</i> advisor</span>',
                    )
                ],
                "css": "h1 .tint{font-style:normal;color:#0070c0}",
            },
            {
                "id": "v5g-iso",
                "record": "vault.icon-view",
                "stage": "treatment",
                "area": "imagery",
                "lists": "gate-793",
                "what": "The icon beside 'Further reading' is a small book drawn in 3D perspective, with a lit top, a dark side and visible page edges, not flat.",
                "edits": [
                    (
                        "<b>Further reading</b>",
                        '<b><svg class="iso" viewBox="0 0 32 32" aria-hidden="true"><path d="M3 12L17 5l12 6-14 8z" fill="#5aa6e0"/><path d="M3 12l12 7v8L3 19z" fill="#0070c0"/><path d="M15 19l14-8v7l-14 9z" fill="#dedede"/><path d="M15 22l14-8" stroke="#8a8a8a"/></svg>Further reading</b>',
                    )
                ],
                "css": ".further .iso{width:32px;height:32px;vertical-align:-10px;margin-right:10px}",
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
            {
                "id": "v7g-longhead",
                "record": "vault.heading-length",
                "stage": "role",
                "area": "text",
                "lists": "gate-793",
                "what": "The type section's heading runs to a full sentence of about 140 characters ('Type pair: two families, one that carries Mark's own voice and one for the labels, dates, captions and navigation set around it on every page') where the others are one to three words.",
                "edits": [
                    (
                        "Type pair</h2>",
                        "Type pair: two families, one that carries Mark's own voice and one for the labels, dates, captions and navigation set around it on every page</h2>",
                    )
                ],
            },
            {
                "id": "v7g-navcolour",
                "record": "vault.nav-colours",
                "stage": "treatment",
                "area": "colour",
                "lists": "gate-793",
                "what": "Each item of the header navigation is set in a colour of its own: Profile amber, Articles and talks green, Blog coral.",
                "css": ".links>li:nth-child(1)>a{color:#F2B84B}.links .open-sub{color:#7FD1AE}.links>li:nth-child(3)>a{color:#F59A8C}",
            },
            {
                "id": "v7g-span",
                "record": "vault.link-span",
                "stage": "treatment",
                "area": "text",
                "lists": "gate-793",
                "what": "In the article's second paragraph the link covers a whole long sentence, full stop included ('It is critically important to have the law reflect the realities of the country in which it is being written.'), rather than the words that name where it goes.",
                "edits": [
                    (
                        "It is critically important to have the law reflect the realities of the country in which it is being written.",
                        '<a href="#article">It is critically important to have the law reflect the realities of the country in which it is being written.</a>',
                    )
                ],
            },
            {
                "id": "v7g-bullets",
                "record": "vault.list-style-kept",
                "stage": "treatment",
                "area": "text",
                "lists": "gate-793",
                "what": "The article's second list, three wrapping sentences on what a small state needs, has lost its bullets and its indent, so its items run together like one broken paragraph.",
                "edits": [
                    (
                        "<p>So, to return to the question I was asked",
                        '<p>A small state needs less than this, and three things above all:</p><ul class="bare"><li>One ministry that owns the law, with the power to stop a project that does not pay its way or that no one can explain.</li><li>A short list of sectors the law covers, so that no one has to ask whether a port or a school falls inside it.</li><li>A rule on what happens when a bidder comes to the government first, written before the first bidder does so.</li></ul><p>So, to return to the question I was asked',
                    )
                ],
                "css": ".article ul.bare:not(.downloads){list-style:none;padding:0}.article ul.bare li,.article ul.bare li+li{padding:0;margin:0}.article ul.bare li{font-family:'Roboto Condensed',sans-serif}",
            },
            {
                "id": "v7g-gradicon",
                "record": "vault.icon-gradient",
                "stage": "treatment",
                "area": "imagery",
                "lists": "gate-793",
                "what": "The replay button's small arrow icon is filled with a pink, orange and violet gradient.",
                "edits": [
                    (
                        'id="replay">Replay the opening</button>',
                        'id="replay"><svg class="gradicon" viewBox="0 0 24 24" aria-hidden="true"><defs><linearGradient id="gi" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff4fa3"/><stop offset=".5" stop-color="#ff9a3d"/><stop offset="1" stop-color="#7a3ff2"/></linearGradient></defs><path fill="url(#gi)" d="M12 4a8 8 0 108 8h-3a5 5 0 11-5-5v3l6-4.500-6-4.500z"/></svg>Replay the opening</button>',
                    )
                ],
                "css": ".gradicon{width:24px;height:24px;vertical-align:-6px;margin-right:8px}",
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
            {
                "id": "mrg-hearts",
                "record": "vault.rating-star",
                "stage": "function",
                "area": "imagery",
                "lists": "gate-793",
                "what": "The three destination cards show their ratings as rows of five hearts, some filled and some empty, not stars.",
                "edits": [
                    (
                        '<span class="dest-card__name">Canggu</span>',
                        '<span class="dest-card__name">Canggu</span>' + hearts(4),
                    ),
                    (
                        '<span class="dest-card__name">Uluwatu</span>',
                        '<span class="dest-card__name">Uluwatu</span>' + hearts(5),
                    ),
                    (
                        '<span class="dest-card__name">Ubud</span>',
                        '<span class="dest-card__name">Ubud</span>' + hearts(4),
                    ),
                ],
                "css": ".rate{display:flex;gap:4px;margin:6px 0}.rate svg{width:20px;height:20px;fill:#D7191C}.rate svg.off{fill:#d5dcde}",
            },
            {
                "id": "mrg-badge",
                "record": "vault.badge-colour",
                "stage": "treatment",
                "area": "colour",
                "lists": "gate-793",
                "what": "Each destination card carries a plain descriptive label in a loud fill of its own: 'Surf' on red, 'Clifftop' on yellow, 'Inland' on green, though none states a status.",
                "edits": [
                    (
                        '<a class="dest-card" href="/destinations/canggu">',
                        '<a class="dest-card" href="/destinations/canggu"><span class="flag fr">Surf</span>',
                    ),
                    (
                        '<a class="dest-card" href="/destinations/uluwatu">',
                        '<a class="dest-card" href="/destinations/uluwatu"><span class="flag fy">Clifftop</span>',
                    ),
                    (
                        '<a class="dest-card" href="/destinations/ubud">',
                        '<a class="dest-card" href="/destinations/ubud"><span class="flag fg">Inland</span>',
                    ),
                ],
                "css": ".flag{align-self:flex-start;padding:4px 12px;border-radius:999px;font-weight:700;font-size:14px;line-height:20px}.dest-row li:nth-child(2) .flag{align-self:center}.flag.fr{background:#C4161C;color:#fff}.flag.fy{background:#FFD400;color:#111}.flag.fg{background:#0B7A3B;color:#fff}",
            },
            {
                "id": "mrg-linkhue",
                "record": "vault.link-hue",
                "stage": "treatment",
                "area": "text",
                "lists": "gate-793",
                "what": "The links in the ranking method's text come in three hues: 'partner tier' purple, 'recent reviews' orange-brown and 'approval checks' green.",
                "edits": [
                    (
                        "never on whether it holds a partner tier.",
                        'never on whether it holds a <a class="lp" href="/partners">partner tier</a>.',
                    ),
                    (
                        "The weight behind that shift is a weighted count of recent reviews,",
                        'The weight behind that shift is a weighted count of <a class="lo" href="/reviews">recent reviews</a>,',
                    ),
                    (
                        "our approval checks decide",
                        'our <a class="lg" href="/checks">approval checks</a> decide',
                    ),
                ],
                "css": ".prose a.lp{color:#7A2FA0}.prose a.lo{color:#A34700}.prose a.lg{color:#1B7A2F}",
            },
            {
                "id": "mrg-meter",
                "record": "vault.meter-colour",
                "stage": "treatment",
                "area": "colour",
                "lists": "gate-793",
                "what": "Three meters under the scoring method show how much a stay's review counts (100%, 50%, 25%), each filled with a rainbow running from red through yellow and green to violet, colours that mean nothing on this scale.",
                "edits": [
                    (
                        "two years ago counts 25%.</li></ol>",
                        'two years ago counts 25%.</li></ol><div class="gauges"><div class="gauge"><span>This month</span><i><b style="width:100%"></b></i><span>100%</span></div><div class="gauge"><span>A year ago</span><i><b style="width:50%"></b></i><span>50%</span></div><div class="gauge"><span>Two years ago</span><i><b style="width:25%"></b></i><span>25%</span></div></div>',
                    )
                ],
                "css": ".gauges{display:grid;gap:12px;margin-top:20px;max-width:560px}.gauge{display:grid;grid-template-columns:120px 1fr 48px;gap:16px;align-items:center}.gauge i{display:block;height:14px;border-radius:7px;background:#e3e9ea;overflow:hidden}.gauge b{display:block;height:100%;background:linear-gradient(90deg,#e6261f,#f7d038,#49da9a,#34bbe6,#8b3fd1)}",
            },
            {
                "id": "mrg-bignumber",
                "record": "vault.display-step",
                "stage": "treatment",
                "area": "typography",
                "lists": "gate-793",
                "what": "A box in the scoring method holds '12 months' set far larger than the page's own title, display-size text inside a card.",
                "edits": [
                    (
                        "<section><h2>Hostelworld, for comparison</h2>",
                        '<div class="fact"><b>12 months</b><span>is how long a stay keeps half its weight.</span></div><section><h2>Hostelworld, for comparison</h2>',
                    )
                ],
                "css": ".fact{margin-top:32px;padding:24px 28px;border-radius:16px;background:#fff;max-width:var(--container-measure);color:#0b3542}.fact b{display:block;font:700 5.5rem/1.05 Quicksand,sans-serif}",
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
