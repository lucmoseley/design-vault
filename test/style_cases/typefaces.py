import pathlib

from style_cases import case

PLAIN = (pathlib.Path(__file__).parents[1] / "fixtures/face/plain.ttf").as_uri()


def face(name, extra=""):
    return f'@font-face {{ font-family: "{name}"; src: url("{PLAIN}"); {extra} }}'


NONE = '<div><img alt="" width="9" height="9"></div>'
SANS = "body { font: 16px/1.5 'DejaVu Sans', sans-serif }"
WORDS = "Quiet rooms a short walk from the harbour."
P = f"<p>{WORDS}</p>"
DARK = "body { background: #111; color: #eee }"
STATES = (
    '<nav><ul><li><a href="/a" aria-current="page">Rooms</a></li>'
    '<li><a href="/b">Food</a></li></ul></nav>'
)
TABS = (
    '<div role="tablist"><button role="tab" aria-selected="true">Rooms</button>'
    '<button role="tab" aria-selected="false">Food</button></div>'
)
TAB_CSS = "button { font: inherit }"
FALLBACK = (
    '@font-face { font-family: "Back"; src: local("DejaVu Sans"); size-adjust: 104% }'
)
WEB = "p { font-family: Web, sans-serif }"
WEB_BACK = "p { font-family: Web, Back, sans-serif }"


def tracked(want, tag, css, text="Rooms by the sea"):
    return case(want, f"<{tag}>{text}</{tag}>", f"{tag} {{ {css} }}")


CASES = {
    "vault.face-count": [
        case(
            "pass",
            f"<h2>Rooms</h2>{P}<p><code>ls</code></p>",
            "h2 { font-family: serif } p { font-family: sans-serif }",
        ),
        case(
            "pass",
            f"{P}<blockquote>{WORDS}</blockquote>",
            "p { font-family: 'DejaVu Serif', serif }"
            ' blockquote { font-family: "DejaVu Serif", Georgia, serif }',
        ),
        case(
            "fail",
            f"<h2>Rooms</h2>{P}<small>Terms</small>",
            "h2 { font-family: serif } p { font-family: sans-serif }"
            " small { font-family: cursive }",
        ),
        case("fail", "<h1>Rooms</h1><h2>Food</h2>", "h1 { font-family: serif }"),
        case(
            "fail",
            f"{P}<blockquote>{WORDS}</blockquote>",
            "p { font-family: sans-serif }",
        ),
        case("fail", "<p><code>ls</code></p>", "code { font-family: serif }"),
        case("no match", NONE),
    ],
    "vault.weight-count": [
        case("pass", "<h2>Rooms</h2><p>A <strong>quiet</strong> room.</p>"),
        case("pass", "<h2>Rooms <strong>by the sea</strong></h2><p>Quiet.</p>"),
        case("fail", P),
        case(
            "fail",
            "<h2>Rooms</h2><p>Quiet.</p>",
            "p { font-weight: 500 } body { font-weight: 500 }",
        ),
        case(
            "fail",
            "<h2>Rooms</h2><p>A <strong>quiet</strong> room.</p>",
            "strong { font-weight: 800 }",
        ),
        case(
            "fail",
            "<h2>Rooms</h2><p>A</p><small>B</small><a href='/'>C</a><b>D</b>",
            "p { font-weight: 300 } small { font-weight: 500 }"
            " a { font-weight: 600 } b { font-weight: 700 } h2 { font-weight: 800 }",
        ),
        case("no match", NONE),
    ],
    "vault.emphasis-weight": [
        case("pass", "<p>A <strong>quiet</strong> room.</p>"),
        case(
            "pass",
            "<p>A <strong>quiet</strong> room.</p>",
            "p { font-weight: 300 } strong { font-weight: 600 }",
        ),
        case("fail", "<p>A <b>quiet</b> room.</p>", "b { font-weight: 500 }"),
        case(
            "fail",
            "<p>A <strong>quiet</strong> room.</p>",
            "strong { font-weight: 600 }",
        ),
        case("no match", "<h2>Rooms <strong>by the sea</strong></h2>"),
        case("pass", STATES, "[aria-current] { font-weight: 700 }"),
        case("fail", STATES, "[aria-current] { font-weight: 500 }"),
        case("pass", TABS, TAB_CSS + " [aria-selected=true] { font-weight: 700 }"),
        case("fail", TABS, TAB_CSS + " [aria-selected=true] { font-weight: 600 }"),
        case(
            "no match", STATES, "a { font-weight: 600 } [aria-current] { color: #000 }"
        ),
        case("no match", P),
    ],
    "vault.type-weight": [
        case("pass", P),
        case("pass", P, "p { font: 300 18px serif }"),
        case("pass", f"<h1>Rooms</h1>{P}", "h1 { font: 900 48px serif }"),
        case("fail", P, "p { font: 300 17px serif }"),
        case("fail", P, "p { font: 800 14px serif }"),
        case("fail", P, "p { font: 900 16px serif }"),
        case(
            "fail",
            P,
            "p { font-size: 20px } @media (prefers-color-scheme: dark)"
            " { p { font-weight: 300 } }",
        ),
        case(
            "no match",
            P,
            "p { font: 700 20px serif } @media (prefers-color-scheme: dark)"
            " { p { font-weight: 800 } }",
        ),
        case(
            "fail",
            P,
            "@media (min-resolution: 2dppx) { p { font-weight: 300 } }",
        ),
        case("no match", NONE),
    ],
    "vault.true-faces": [
        case("pass", P, face("Web") + " p { font-family: Web }"),
        case(
            "pass",
            P,
            face("Web", "font-weight: 100 900;") + " p { font: 700 16px Web }",
        ),
        case("fail", P, face("Web") + " p { font: 700 16px Web }"),
        case("fail", P, face("Web") + " p { font: italic 16px Web }"),
        case(
            "pass",
            '<p lang="ja">朝食は7時からです</p>',
            "p { font-synthesis: none }",
        ),
        case("fail", '<p lang="ja">朝食は7時からです</p>'),
        case("no match", NONE),
    ],
    "vault.kerning": [
        case("pass", P),
        case("pass", P, "p { font-kerning: normal }"),
        case("fail", P, "p { font-kerning: none }"),
        case("fail", P, "p { text-rendering: optimizeSpeed }"),
        case(
            "no match",
            "<code>ls -l</code>",
            "code { font-family: monospace; font-kerning: none }",
        ),
        case("no match", NONE),
    ],
    "vault.font-stack": [
        case("pass", P, "p { font-family: Georgia, serif }"),
        case("pass", P, "p { font-family: ui-monospace, monospace }"),
        case("fail", P, "p { font-family: Georgia }"),
        case("fail", P, "p { font-family: Kitsch-serif }"),
        case("no match", NONE),
        case(
            "pass",
            P,
            'p { font-family: Arial, sans-serif, "Apple Color Emoji", "Segoe UI Emoji",'
            ' "Segoe UI Symbol", "Noto Color Emoji" }',
        ),
        case("fail", P, 'p { font-family: Georgia, "Segoe UI Emoji" }'),
        case("fail", P, "p { font-family: sans-serif, Arial }"),
        case("fail", f"<div>{WORDS}</div>", "div { font-family: Georgia }"),
        case(
            "pass",
            f"<div>{P}</div>",
            "div { font-family: Georgia } p { font-family: serif }",
        ),
    ],
    "vault.fallback-metrics": [
        case("fail", P, face("Web", "font-display: swap;") + WEB),
        case("fail", P, face("Web", "font-display: fallback;") + WEB),
        case("pass", P, face("Web", "font-display: swap;") + FALLBACK + WEB_BACK),
        case(
            "pass",
            P,
            face("Web", "font-display: swap;") + WEB + " p { font-size-adjust: 0.52 }",
        ),
        case("no match", P, face("Web", "font-display: optional;") + WEB),
        case(
            "no match",
            P,
            '@font-face { font-family: "Own"; src: local("DejaVu Sans") }'
            " p { font-family: Own, sans-serif }",
        ),
        case("no match", P),
    ],
    "vault.axis-properties": [
        case("pass", P),
        case("pass", P, 'p { font-variation-settings: "GRAD" -25, "CASL" 1 }'),
        case("fail", P, 'p { font-variation-settings: "wght" 500 }'),
        case("fail", P, 'p { font-variation-settings: "opsz" 20 }'),
        case("fail", P, "p { font-optical-sizing: none }"),
        case("no match", NONE),
    ],
    "vault.font-smoothing": [
        case("pass", P, DARK + " p { -webkit-font-smoothing: antialiased }"),
        case("fail", P, DARK),
        case(
            "fail",
            P,
            "p { font-weight: 300; font-size: 20px; -webkit-font-smoothing: antialiased }",
        ),
        case("pass", P, "p { font-weight: 300; font-size: 20px }"),
        case("no match", P),
    ],
    "vault.prose-width": [
        case("pass", P),
        case("fail", P, "p { font-stretch: condensed }"),
        case("fail", "<ul><li>Sea view</li></ul>", "li { font-stretch: 110% }"),
        case("no match", "<h1>Rooms</h1>", "h1 { font-stretch: condensed }"),
    ],
    "vault.figures": [
        case(
            "pass",
            "<table><tr><td>£45</td></tr></table>",
            "td { font-variant-numeric: tabular-nums lining-nums }",
        ),
        case("fail", "<table><tr><td>£45</td></tr></table>"),
        case("fail", "<output>45</output>"),
        case(
            "fail",
            '<div aria-live="polite">45 left</div>',
            "div { font-variant-numeric: tabular-nums oldstyle-nums }",
        ),
        case("pass", "<p>Breakfast is served until 12 noon.</p>"),
        case(
            "fail",
            "<p>Breakfast is served until 12 noon.</p>",
            "p { font-variant-numeric: tabular-nums }",
        ),
        case(
            "fail",
            "<p>Prices include VAT 20 per cent on every room.</p>",
            "p { font-variant-numeric: oldstyle-nums }",
        ),
        case(
            "fail",
            "<h2>Room 12</h2>",
            "h2 { text-transform: uppercase; font-variant-numeric: oldstyle-nums }",
        ),
        case(
            "pass",
            "<p>Breakfast is served until 12 noon.</p>",
            "p { font-variant-numeric: oldstyle-nums }",
        ),
        case("no match", P),
    ],
    "vault.emphasis-form": [
        case("pass", "<p>A <em>quiet</em> <strong>room</strong>.</p>"),
        case(
            "fail", "<p>A <em>quiet</em> room.</p>", "em { text-decoration: underline }"
        ),
        case("fail", "<p>A <u>quiet</u> room.</p>"),
        case("fail", "<p>A <strong><em>quiet</em></strong> room.</p>"),
        case("fail", "<p>A <em><strong>quiet</strong></em> room.</p>"),
        case("no match", "<h2>Rooms <em>by the sea</em></h2>"),
        case("no match", P),
    ],
    "vault.emphasis-cue": [
        case("pass", "<p>A <strong>quiet</strong> <em>room</em>.</p>"),
        case(
            "fail",
            "<p>A <strong>quiet</strong> room.</p>",
            "strong { font-size: 20px }",
        ),
        case("fail", "<p>A <em>quiet</em> room.</p>", "em { color: #a00 }"),
        case("fail", "<p>A <mark>quiet</mark> room.</p>", "mark { font-size: 20px }"),
        case(
            "pass",
            "<div><strong>98%</strong><p>Rooms taken in June.</p></div>",
            "strong { font-size: 48px }",
        ),
        case(
            "fail",
            "<p>A</p><h2>B</h2><small>C</small><ul><li>D</li></ul>",
            "h2 { color: #333 } small { color: #777 } li { color: #555 }",
        ),
        case("no match", NONE),
    ],
    "vault.breakpoint-unit": [
        case("pass", P, "@media (width >= 40em) { p { margin: 0 } }"),
        case("fail", P, "@media (width >= 640px) { p { margin: 0 } }"),
        case(
            "fail",
            '<div style="container-type: inline-size"><p>Rooms</p></div>',
            "@container (width >= 400px) { p { margin: 0 } }",
        ),
        case("no match", P, "@media print { p { margin: 0 } }"),
    ],
    "vault.font-unit": [
        case("pass", P, "p { font-size: 1.125rem }"),
        case("fail", P, "p { font-size: 18px }"),
        case("no match", P, "p { font-size: 4vw }"),
    ],
    "vault.root-size": [
        case("pass", P),
        case("fail", P, "html { font-size: 62.5% }"),
        case(
            "no match",
            "<script>document.replaceChild(document.createElementNS("
            "'http://www.w3.org/2000/svg', 'svg'), document.documentElement)</script>",
        ),
    ],
    "vault.type-size": [
        case("pass", P, "body { font: 17px/1.5 'DejaVu Sans', sans-serif }"),
        case("fail", P, "body { font: 15px/1.5 'DejaVu Sans', sans-serif }"),
        case(
            "pass",
            "<table><tr><td>Loft</td></tr></table>",
            SANS + " td { font-size: 14.5px }",
        ),
        case(
            "fail",
            "<table><tr><td>Loft</td></tr></table>",
            SANS + " td { font-size: 13px }",
        ),
        case(
            "fail",
            "<table><tr><td><p>Loft</p></td></tr></table>",
            SANS + " p { font-size: 13px }",
        ),
        case(
            "no match",
            '<nav><ul><li><a href="/a">Rooms</a></li></ul></nav>',
            SANS + " li { font-size: 14px }",
        ),
        case("no match", NONE),
        case("fail", P, face("Web") + " body { font: 24px/1.5 Web, sans-serif }"),
        case(
            "pass",
            P,
            face("Web") + FALLBACK + " body { font: 24px/1.5 Web, Back, sans-serif }",
        ),
    ],
    "vault.type-floor": [
        case("pass", "<small>Terms apply</small>", SANS + " small { font-size: 13px }"),
        case("pass", "<span>New</span>", SANS + " span { font-size: 11.5px }"),
        case(
            "fail", "<small>Terms apply</small>", SANS + " small { font-size: 11.5px }"
        ),
        case("fail", "<span>New</span>", SANS + " span { font-size: 10px }"),
        case("no match", NONE),
    ],
    "vault.code-size": [
        case("pass", "<p>Run <code>ls</code> now.</p>", "code { font: inherit }"),
        case(
            "fail",
            "<p>Run <code>ls</code> now.</p>",
            "code { font: inherit; font-size: 0.85em }",
        ),
        case(
            "fail",
            "<ul><li>Press <kbd>Q</kbd></li></ul>",
            "kbd { font: inherit; font-size: 0.85em }",
        ),
        case(
            "fail",
            "<blockquote>Run <samp>ok</samp></blockquote>",
            "samp { font: inherit; font-size: 0.85em }",
        ),
        case("no match", "<pre><code>ls</code></pre>", "code { font-size: 0.85em }"),
        case("no match", P),
    ],
    "vault.fluid-type": [
        case("pass", P, "p { font-size: clamp(1rem, 0.9rem + 0.5vw, 1.25rem) }"),
        case(
            "pass",
            P,
            ":root { --step: clamp(1rem, 0.9rem + 0.5vw, 1.25rem) }"
            " p { font-size: var(--step) }",
        ),
        case(
            "pass",
            P,
            "p { font-size: 1rem } @media (width >= 40em) { p { font-size: 1.25rem } }",
        ),
        case("fail", P, "p { font-size: 4vw }"),
        case("fail", P, "p { font-size: clamp(1rem, 4vw, 2rem) }"),
        case("fail", P, "p { font-size: clamp(16px, 1rem + 1vw, 24px) }"),
        case("fail", "<div>Rooms</div>", "body { font-size: 2vw }"),
        case("no match", P, "p { font-size: 1.125rem }"),
    ],
    "vault.leading-unitless": [
        case("pass", P, "p { line-height: 1.5 }"),
        case("pass", P, ":root { --lead: 1.5 } p { line-height: var(--lead) }"),
        case("fail", P, "p { line-height: 24px }"),
        case("fail", P, "p { line-height: 150% }"),
        case("fail", P, ":root { --lead: 24px } p { line-height: var(--lead) }"),
        case("fail", P, "body { line-height: 24px }"),
        case("fail", P, "p { font: 16px/24px serif }"),
        case("no match", NONE),
    ],
    "vault.heading-space": [
        case(
            "fail",
            f"{P}<h2>Rooms</h2>{P}",
            "h2 { margin: 16px 0 } p { margin: 0 }",
        ),
        case(
            "pass",
            f"{P}<h2>Rooms</h2>{P}",
            "h2 { margin: 48px 0 16px } p { margin: 0 }",
        ),
        case(
            "pass",
            f"{P}<h2>Rooms</h2>{P}",
            "h2 { margin: 0; padding-top: 40px } p { margin: 0 }",
        ),
        case(
            "fail",
            f"<section>{P}<h2>Rooms</h2>{P}</section>",
            "section { display: flex; flex-direction: column; gap: 24px }"
            " h2, p { margin: 0 }",
        ),
        case("no match", f"<h2>Rooms</h2>{P}"),
    ],
    "vault.type-tracking": [
        tracked("pass", "p", "letter-spacing: 0", "私は毎朝NHKのニュースを見ます"),
        tracked("pass", "p", "letter-spacing: 0", "Бесплатный WIFI и USB в номерах"),
        tracked("no match", "td", "letter-spacing: 0", "10 GB"),
        tracked("pass", "p", "letter-spacing: 0"),
        tracked("fail", "p", "letter-spacing: 0.02em"),
        tracked("fail", "div", "letter-spacing: 0.05em"),
        tracked("fail", "div", "font-size: 12px", "BOOK NOW TODAY"),
        tracked("fail", "p", "font-family: 'SF Mono'; letter-spacing: -0.01em"),
        tracked("pass", "p", "text-transform: uppercase; letter-spacing: 0.08em"),
        tracked("fail", "p", "text-transform: uppercase"),
        tracked("pass", "h2", "letter-spacing: 0.06em", "FAQ"),
        tracked("fail", "h2", "letter-spacing: 0", "OPENING HOURS"),
        tracked("pass", "h2", "text-transform: uppercase; letter-spacing: 0.06em"),
        tracked("fail", "p", "font-variant-caps: small-caps"),
        tracked("fail", "small", "font-size: 12px"),
        tracked("pass", "small", "font-size: 12px; letter-spacing: 0.025em"),
        tracked("fail", "h2", "letter-spacing: 0.02em"),
        tracked("fail", "h3", "font-size: 20px; letter-spacing: 0.02em"),
        tracked(
            "pass", "h1", "font-size: 72px; font-weight: 400; letter-spacing: -0.03em"
        ),
        tracked(
            "fail", "h1", "font-size: 72px; font-weight: 400; letter-spacing: -0.04em"
        ),
        tracked(
            "fail", "h1", "font-size: 72px; font-weight: 700; letter-spacing: -0.01em"
        ),
        tracked(
            "fail",
            "h1",
            "font-size: 72px; font-weight: 400; font-stretch: condensed;"
            " letter-spacing: -0.01em",
        ),
        case("no match", NONE),
        *(
            tracked("pass", "p", f"font-family: {face_}; letter-spacing: -0.01em")
            for face_ in (
                "Inter",
                "Roboto",
                "'IBM Plex Sans'",
                "-apple-system",
                "'SF Pro Text'",
            )
        ),
        tracked("fail", "p", "font-family: Interstate; letter-spacing: -0.01em"),
        tracked("fail", "p", "font-family: Inter; letter-spacing: -0.05em"),
        tracked("fail", "p", "font-family: Inter; text-transform: uppercase"),
        tracked(
            "fail", "p", "font-family: Inter; font-weight: 700; letter-spacing: -0.01em"
        ),
    ],
}
