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


def tracked(want, tag, css, text="Rooms by the sea", *, title):
    return case(want, f"<{tag}>{text}</{tag}>", f"{tag} {{ {css} }}", title=title)


CASES = {
    "vault.face-count": [
        case(
            "pass",
            f"<h2>Rooms</h2>{P}<p><code>ls</code></p>",
            "h2 { font-family: serif } p { font-family: sans-serif }",
            title="passes a heading face and a text face with code in monospace",
        ),
        case(
            "pass",
            f"{P}<blockquote>{WORDS}</blockquote>",
            "p { font-family: 'DejaVu Serif', serif }"
            ' blockquote { font-family: "DejaVu Serif", Georgia, serif }',
            title="passes stacks that differ only in their fallbacks after one first family #1037",
        ),
        case(
            "fail",
            f"<h2>Rooms</h2>{P}<small>Terms</small>",
            "h2 { font-family: serif } p { font-family: sans-serif }"
            " small { font-family: cursive }",
            title="fails a third typeface",
        ),
        case(
            "fail",
            "<h1>Rooms</h1><h2>Food</h2>",
            "h1 { font-family: serif }",
            title="fails headings set in two faces",
        ),
        case(
            "fail",
            f"{P}<blockquote>{WORDS}</blockquote>",
            "p { font-family: sans-serif }",
            title="fails running text set in two faces",
        ),
        case(
            "fail",
            "<p><code>ls</code></p>",
            "code { font-family: serif }",
            title="fails code set outside a monospace face",
        ),
        case(
            "no match", NONE, title="leaves out a page with no text to read a face from"
        ),
    ],
    "vault.weight-count": [
        case(
            "pass",
            "<h2>Rooms</h2><p>A <strong>quiet</strong> room.</p>",
            title="passes a regular body with a bold for emphasis and headings",
        ),
        case(
            "pass",
            "<h2>Rooms <strong>by the sea</strong></h2><p>Quiet.</p>",
            title="passes a still heavier run inside a heading, which is not emphasis #1037",
        ),
        case("fail", P, title="fails a page set in a single weight #1037"),
        case(
            "fail",
            "<h2>Rooms</h2><p>Quiet.</p>",
            "p { font-weight: 500 } body { font-weight: 500 }",
            title="fails body text under 18px set at 500 instead of 400 #1037",
        ),
        case(
            "fail",
            "<h2>Rooms</h2><p>A <strong>quiet</strong> room.</p>",
            "strong { font-weight: 800 }",
            title="fails emphasis heavier than 700",
        ),
        case(
            "fail",
            "<h2>Rooms</h2><p>A</p><small>B</small><a href='/'>C</a><b>D</b>",
            "p { font-weight: 300 } small { font-weight: 500 }"
            " a { font-weight: 600 } b { font-weight: 700 } h2 { font-weight: 800 }",
            title="fails more than four weights",
        ),
        case(
            "no match",
            NONE,
            title="leaves out a page with no text to read a weight from",
        ),
    ],
    "vault.emphasis-weight": [
        case(
            "pass",
            "<p>A <strong>quiet</strong> room.</p>",
            title="passes emphasis 300 units over regular text",
        ),
        case(
            "pass",
            "<p>A <strong>quiet</strong> room.</p>",
            "p { font-weight: 300 } strong { font-weight: 600 }",
            title="passes emphasis 300 units over light text",
        ),
        case(
            "fail",
            "<p>A <b>quiet</b> room.</p>",
            "b { font-weight: 500 }",
            title="fails emphasis raised from 400 to only 500",
        ),
        case(
            "fail",
            "<p>A <strong>quiet</strong> room.</p>",
            "strong { font-weight: 600 }",
            title="fails emphasis raised from 400 to only 600",
        ),
        case(
            "no match",
            "<h2>Rooms <strong>by the sea</strong></h2>",
            title="leaves out bold inside a heading #1037",
        ),
        case(
            "pass",
            STATES,
            "[aria-current] { font-weight: 700 }",
            title="passes a current page marked 300 units heavier #1037",
        ),
        case(
            "fail",
            STATES,
            "[aria-current] { font-weight: 500 }",
            title="fails a current page marked only 100 units heavier #1037",
        ),
        case(
            "pass",
            TABS,
            TAB_CSS + " [aria-selected=true] { font-weight: 700 }",
            title="passes a selected tab marked 300 units heavier #1037",
        ),
        case(
            "fail",
            TABS,
            TAB_CSS + " [aria-selected=true] { font-weight: 600 }",
            title="fails a selected tab marked only 200 units heavier #1037",
        ),
        case(
            "no match",
            STATES,
            "a { font-weight: 600 } [aria-current] { color: #000 }",
            title="leaves out a selected state shown by colour with no weight change",
        ),
        case("no match", P, title="leaves out text with no emphasis or selected state"),
    ],
    "vault.type-weight": [
        case("pass", P, title="passes body text at regular weight"),
        case(
            "pass",
            P,
            "p { font: 300 18px serif }",
            title="passes light weight from 18px",
        ),
        case(
            "pass",
            f"<h1>Rooms</h1>{P}",
            "h1 { font: 900 48px serif }",
            title="passes an ultra weight at display size",
        ),
        case(
            "fail",
            P,
            "p { font: 300 17px serif }",
            title="fails light weight under 18px #1037",
        ),
        case(
            "fail", P, "p { font: 800 14px serif }", title="fails an 800 weight at 14px"
        ),
        case(
            "fail",
            P,
            "p { font: 900 16px serif }",
            title="fails a 900 weight at 16px #1037",
        ),
        case(
            "fail",
            P,
            "p { font-size: 20px } @media (prefers-color-scheme: dark)"
            " { p { font-weight: 300 } }",
            title="fails light text on a dark ground under 24px drawn lighter than on light",
        ),
        case(
            "no match",
            P,
            "p { font: 700 20px serif } @media (prefers-color-scheme: dark)"
            " { p { font-weight: 800 } }",
            title="leaves out bold text over 18.66px that changes weight on a dark ground #1037",
        ),
        case(
            "fail",
            P,
            "@media (min-resolution: 2dppx) { p { font-weight: 300 } }",
            title="fails a font weight swapped by screen resolution",
        ),
        case("no match", NONE, title="leaves out a page with no text to weigh"),
    ],
    "vault.true-faces": [
        case(
            "pass",
            P,
            face("Web") + " p { font-family: Web }",
            title="passes a web font set at the one weight it loads",
        ),
        case(
            "pass",
            P,
            face("Web", "font-weight: 100 900;") + " p { font: 700 16px Web }",
            title="passes a bold inside a variable file's weight span",
        ),
        case(
            "fail",
            P,
            face("Web") + " p { font: 700 16px Web }",
            title="fails a bold the browser has to synthesise",
        ),
        case(
            "fail",
            P,
            face("Web") + " p { font: italic 16px Web }",
            title="fails an italic the browser has to synthesise",
        ),
        case(
            "pass",
            '<p lang="ja">朝食は7時からです</p>',
            "p { font-synthesis: none }",
            title="passes Japanese text with synthesis turned off",
        ),
        case(
            "fail",
            '<p lang="ja">朝食は7時からです</p>',
            title="fails Japanese text left open to synthesis #1037",
        ),
        case("no match", NONE, title="leaves out a page with no text to draw"),
    ],
    "vault.kerning": [
        case("pass", P, title="passes kerning left at its default"),
        case(
            "pass",
            P,
            "p { font-kerning: normal }",
            title="passes kerning set to normal",
        ),
        case("fail", P, "p { font-kerning: none }", title="fails kerning turned off"),
        case(
            "fail",
            P,
            "p { text-rendering: optimizeSpeed }",
            title="fails text rendering optimised for speed",
        ),
        case(
            "no match",
            "<code>ls -l</code>",
            "code { font-family: monospace; font-kerning: none }",
            title="leaves out monospace code with kerning off #1037",
        ),
        case("no match", NONE, title="leaves out a page with no text to kern"),
    ],
    "vault.font-stack": [
        case(
            "pass",
            P,
            "p { font-family: Georgia, serif }",
            title="passes a stack ending in serif",
        ),
        case(
            "pass",
            P,
            "p { font-family: ui-monospace, monospace }",
            title="passes a stack ending in monospace after ui-monospace",
        ),
        case(
            "fail",
            P,
            "p { font-family: Georgia }",
            title="fails a named family with nothing after it",
        ),
        case(
            "fail",
            P,
            "p { font-family: Kitsch-serif }",
            title="fails a family name that merely ends like a generic #1037",
        ),
        case("no match", NONE, title="leaves out a page with no text to take a stack"),
        case(
            "pass",
            P,
            'p { font-family: Arial, sans-serif, "Apple Color Emoji", "Segoe UI Emoji",'
            ' "Segoe UI Symbol", "Noto Color Emoji" }',
            title="passes emoji and symbol faces listed after the generic #1059",
        ),
        case(
            "fail",
            P,
            'p { font-family: Georgia, "Segoe UI Emoji" }',
            title="fails emoji faces standing where the generic should be #1059",
        ),
        case(
            "fail",
            P,
            "p { font-family: sans-serif, Arial }",
            title="fails a named face listed after the generic #1059",
        ),
        case(
            "fail",
            f"<div>{WORDS}</div>",
            "div { font-family: Georgia }",
            title="fails a bare stack on a div holding its own words #1059",
        ),
        case(
            "pass",
            f"<div>{P}</div>",
            "div { font-family: Georgia } p { font-family: serif }",
            title="passes a bare stack on a wrapper with no words of its own #1059",
        ),
    ],
    "vault.fallback-metrics": [
        case(
            "fail",
            P,
            face("Web", "font-display: swap;") + WEB,
            title="fails a swapped web font with no matched fallback",
        ),
        case(
            "fail",
            P,
            face("Web", "font-display: fallback;") + WEB,
            title="fails a web font on font-display fallback with no matched fallback",
        ),
        case(
            "pass",
            P,
            face("Web", "font-display: swap;") + FALLBACK + WEB_BACK,
            title="passes a fallback face matched by size-adjust",
        ),
        case(
            "pass",
            P,
            face("Web", "font-display: swap;") + WEB + " p { font-size-adjust: 0.52 }",
            title="passes a fallback matched by font-size-adjust",
        ),
        case(
            "no match",
            P,
            face("Web", "font-display: optional;") + WEB,
            title="leaves out an optional web font",
        ),
        case(
            "no match",
            P,
            '@font-face { font-family: "Own"; src: local("DejaVu Sans") }'
            " p { font-family: Own, sans-serif }",
            title="leaves out a face loaded from the reader's own machine #1037",
        ),
        case("no match", P, title="leaves out a page that loads no web font"),
    ],
    "vault.axis-properties": [
        case("pass", P, title="passes axes left to their own properties"),
        case(
            "pass",
            P,
            'p { font-variation-settings: "GRAD" -25, "CASL" 1 }',
            title="passes custom axes set in font-variation-settings",
        ),
        case(
            "fail",
            P,
            'p { font-variation-settings: "wght" 500 }',
            title="fails weight set in font-variation-settings",
        ),
        case(
            "fail",
            P,
            'p { font-variation-settings: "opsz" 20 }',
            title="fails optical size set in font-variation-settings",
        ),
        case(
            "fail",
            P,
            "p { font-optical-sizing: none }",
            title="fails optical sizing turned off",
        ),
        case("no match", NONE, title="leaves out a page with no text to vary"),
    ],
    "vault.font-smoothing": [
        case(
            "pass",
            P,
            DARK + " p { -webkit-font-smoothing: antialiased }",
            title="passes greyscale smoothing on light text over a dark ground",
        ),
        case(
            "fail",
            P,
            DARK,
            title="fails light text on a dark ground without greyscale smoothing",
        ),
        case(
            "fail",
            P,
            "p { font-weight: 300; font-size: 20px; -webkit-font-smoothing: antialiased }",
            title="fails greyscale smoothing on light-weight text over a light ground",
        ),
        case(
            "pass",
            P,
            "p { font-weight: 300; font-size: 20px }",
            title="passes light-weight text on a light ground left unsmoothed",
        ),
        case(
            "no match",
            P,
            title="leaves out regular text on a light ground with no smoothing rule",
        ),
    ],
    "vault.prose-width": [
        case("pass", P, title="passes running text at normal width"),
        case(
            "fail",
            P,
            "p { font-stretch: condensed }",
            title="fails condensed running text",
        ),
        case(
            "fail",
            "<ul><li>Sea view</li></ul>",
            "li { font-stretch: 110% }",
            title="fails a list item stretched wider than normal",
        ),
        case(
            "no match",
            "<h1>Rooms</h1>",
            "h1 { font-stretch: condensed }",
            title="leaves out a condensed heading",
        ),
    ],
    "vault.figures": [
        case(
            "pass",
            "<table><tr><td>£45</td></tr></table>",
            "td { font-variant-numeric: tabular-nums lining-nums }",
            title="passes a table number in tabular lining figures",
        ),
        case(
            "fail",
            "<table><tr><td>£45</td></tr></table>",
            title="fails a table number left in proportional figures",
        ),
        case(
            "fail",
            "<output>45</output>",
            title="fails an output value left in proportional figures",
        ),
        case(
            "fail",
            '<div aria-live="polite">45 left</div>',
            "div { font-variant-numeric: tabular-nums oldstyle-nums }",
            title="fails old-style figures in a live region even when tabular #1037",
        ),
        case(
            "pass",
            "<p>Breakfast is served until 12 noon.</p>",
            title="passes a number in running text in proportional figures",
        ),
        case(
            "fail",
            "<p>Breakfast is served until 12 noon.</p>",
            "p { font-variant-numeric: tabular-nums }",
            title="fails tabular figures in running text",
        ),
        case(
            "fail",
            "<p>Prices include VAT 20 per cent on every room.</p>",
            "p { font-variant-numeric: oldstyle-nums }",
            title="fails old-style figures beside capitals #1037",
        ),
        case(
            "fail",
            "<h2>Room 12</h2>",
            "h2 { text-transform: uppercase; font-variant-numeric: oldstyle-nums }",
            title="fails old-style figures in text set in capitals by style",
        ),
        case(
            "pass",
            "<p>Breakfast is served until 12 noon.</p>",
            "p { font-variant-numeric: oldstyle-nums }",
            title="passes old-style figures in lowercase running text",
        ),
        case("no match", P, title="leaves out text with no numbers"),
    ],
    "vault.emphasis-form": [
        case(
            "pass",
            "<p>A <em>quiet</em> <strong>room</strong>.</p>",
            title="passes italic and bold used apart",
        ),
        case(
            "fail",
            "<p>A <em>quiet</em> room.</p>",
            "em { text-decoration: underline }",
            title="fails underlined emphasis",
        ),
        case(
            "fail",
            "<p>A <u>quiet</u> room.</p>",
            title="fails text marked with the u element #1037",
        ),
        case(
            "fail",
            "<p>A <strong><em>quiet</em></strong> room.</p>",
            title="fails italic nested inside bold",
        ),
        case(
            "fail",
            "<p>A <em><strong>quiet</strong></em> room.</p>",
            title="fails bold nested inside italic #1037",
        ),
        case(
            "no match",
            "<h2>Rooms <em>by the sea</em></h2>",
            title="leaves out italic inside a heading #1037",
        ),
        case("no match", P, title="leaves out text with no emphasis"),
    ],
    "vault.emphasis-cue": [
        case(
            "pass",
            "<p>A <strong>quiet</strong> <em>room</em>.</p>",
            title="passes emphasis at the size and colour around it",
        ),
        case(
            "fail",
            "<p>A <strong>quiet</strong> room.</p>",
            "strong { font-size: 20px }",
            title="fails emphasis set larger than its sentence",
        ),
        case(
            "fail",
            "<p>A <em>quiet</em> room.</p>",
            "em { color: #a00 }",
            title="fails emphasis in a colour of its own",
        ),
        case(
            "fail",
            "<p>A <mark>quiet</mark> room.</p>",
            "mark { font-size: 20px }",
            title="fails a highlighted phrase set larger than its sentence",
        ),
        case(
            "pass",
            "<div><strong>98%</strong><p>Rooms taken in June.</p></div>",
            "strong { font-size: 48px }",
            title="passes a larger figure standing on its own line #1037",
        ),
        case(
            "fail",
            "<p>A</p><h2>B</h2><small>C</small><ul><li>D</li></ul>",
            "h2 { color: #333 } small { color: #777 } li { color: #555 }",
            title="fails more than three text contrasts on one ground",
        ),
        case("no match", NONE, title="leaves out a page with no text to rank"),
    ],
    "vault.breakpoint-unit": [
        case(
            "pass",
            P,
            "@media (width >= 40em) { p { margin: 0 } }",
            title="passes a media breakpoint in em",
        ),
        case(
            "fail",
            P,
            "@media (width >= 640px) { p { margin: 0 } }",
            title="fails a media breakpoint in px",
        ),
        case(
            "fail",
            '<div style="container-type: inline-size"><p>Rooms</p></div>',
            "@container (width >= 400px) { p { margin: 0 } }",
            title="fails a container breakpoint in px",
        ),
        case(
            "no match",
            P,
            "@media print { p { margin: 0 } }",
            title="leaves out a print query with no width or height",
        ),
    ],
    "vault.font-unit": [
        case(
            "pass", P, "p { font-size: 1.125rem }", title="passes a fixed size in rem"
        ),
        case("fail", P, "p { font-size: 18px }", title="fails a fixed size in px"),
        case(
            "no match",
            P,
            "p { font-size: 4vw }",
            title="leaves out a size that scales with the viewport",
        ),
    ],
    "vault.root-size": [
        case("pass", P, title="passes a root size left alone"),
        case(
            "fail",
            P,
            "html { font-size: 62.5% }",
            title="fails a root size cut to 62.5 per cent",
        ),
        case(
            "no match",
            "<script>document.replaceChild(document.createElementNS("
            "'http://www.w3.org/2000/svg', 'svg'), document.documentElement)</script>",
            title="leaves out a document with no html element",
        ),
    ],
    "vault.type-size": [
        case(
            "pass",
            P,
            "body { font: 17px/1.5 'DejaVu Sans', sans-serif }",
            title="passes body text above 16px",
        ),
        case(
            "fail",
            P,
            "body { font: 15px/1.5 'DejaVu Sans', sans-serif }",
            title="fails body text under 16px",
        ),
        case(
            "pass",
            "<table><tr><td>Loft</td></tr></table>",
            SANS + " td { font-size: 14.5px }",
            title="passes table text between the dense and running floors",
        ),
        case(
            "fail",
            "<table><tr><td>Loft</td></tr></table>",
            SANS + " td { font-size: 13px }",
            title="fails table text under 14px",
        ),
        case(
            "fail",
            "<table><tr><td><p>Loft</p></td></tr></table>",
            SANS + " p { font-size: 13px }",
            title="fails a small paragraph inside a table cell",
        ),
        case(
            "no match",
            '<nav><ul><li><a href="/a">Rooms</a></li></ul></nav>',
            SANS + " li { font-size: 14px }",
            title="leaves out small text in a navigation list #1037",
        ),
        case("no match", NONE, title="leaves out a page with no text to size"),
        case(
            "fail",
            P,
            face("Web") + " body { font: 24px/1.5 Web, sans-serif }",
            title="fails a web body face with no matched fallback #1059",
        ),
        case(
            "pass",
            P,
            face("Web") + FALLBACK + " body { font: 24px/1.5 Web, Back, sans-serif }",
            title="passes a web body face with a matched fallback #1059",
        ),
    ],
    "vault.type-floor": [
        case(
            "pass",
            "<small>Terms apply</small>",
            SANS + " small { font-size: 13px }",
            title="passes fine print above 12px",
        ),
        case(
            "pass",
            "<span>New</span>",
            SANS + " span { font-size: 11.5px }",
            title="passes a short label between 11px and 12px",
        ),
        case(
            "fail",
            "<small>Terms apply</small>",
            SANS + " small { font-size: 11.5px }",
            title="fails fine print between 11px and 12px",
        ),
        case(
            "fail",
            "<span>New</span>",
            SANS + " span { font-size: 10px }",
            title="fails a short label under 11px",
        ),
        case("no match", NONE, title="leaves out a page with no small text"),
    ],
    "vault.code-size": [
        case(
            "pass",
            "<p>Run <code>ls</code> now.</p>",
            "code { font: inherit }",
            title="passes inline code at the size of its sentence",
        ),
        case(
            "fail",
            "<p>Run <code>ls</code> now.</p>",
            "code { font: inherit; font-size: 0.85em }",
            title="fails shrunken inline code in a paragraph",
        ),
        case(
            "fail",
            "<ul><li>Press <kbd>Q</kbd></li></ul>",
            "kbd { font: inherit; font-size: 0.85em }",
            title="fails shrunken keyboard text in a list item #1037",
        ),
        case(
            "fail",
            "<blockquote>Run <samp>ok</samp></blockquote>",
            "samp { font: inherit; font-size: 0.85em }",
            title="fails shrunken sample output in a quotation #1037",
        ),
        case(
            "no match",
            "<pre><code>ls</code></pre>",
            "code { font-size: 0.85em }",
            title="leaves out code in a preformatted block",
        ),
        case("no match", P, title="leaves out text with no inline code"),
    ],
    "vault.fluid-type": [
        case(
            "pass",
            P,
            "p { font-size: clamp(1rem, 0.9rem + 0.5vw, 1.25rem) }",
            title="passes a clamp with rem bounds mixing rem and vw",
        ),
        case(
            "pass",
            P,
            ":root { --step: clamp(1rem, 0.9rem + 0.5vw, 1.25rem) }"
            " p { font-size: var(--step) }",
            title="passes a fluid clamp reached through a variable #1037",
        ),
        case(
            "pass",
            P,
            "p { font-size: 1rem } @media (width >= 40em) { p { font-size: 1.25rem } }",
            title="passes rem sizes stepped at a breakpoint #1037",
        ),
        case("fail", P, "p { font-size: 4vw }", title="fails a size in vw alone"),
        case(
            "fail",
            P,
            "p { font-size: clamp(1rem, 4vw, 2rem) }",
            title="fails a clamp whose preferred value is vw alone #1037",
        ),
        case(
            "fail",
            P,
            "p { font-size: clamp(16px, 1rem + 1vw, 24px) }",
            title="fails a clamp with bounds in px",
        ),
        case(
            "fail",
            "<div>Rooms</div>",
            "body { font-size: 2vw }",
            title="fails a body size in vw inherited by a div #1037",
        ),
        case(
            "no match", P, "p { font-size: 1.125rem }", title="leaves out a fixed size"
        ),
    ],
    "vault.leading-unitless": [
        case(
            "pass", P, "p { line-height: 1.5 }", title="passes a unitless line height"
        ),
        case(
            "pass",
            P,
            ":root { --lead: 1.5 } p { line-height: var(--lead) }",
            title="passes a unitless line height reached through a variable",
        ),
        case("fail", P, "p { line-height: 24px }", title="fails a line height in px"),
        case(
            "fail", P, "p { line-height: 150% }", title="fails a percentage line height"
        ),
        case(
            "fail",
            P,
            ":root { --lead: 24px } p { line-height: var(--lead) }",
            title="fails a px line height reached through a variable #1037",
        ),
        case(
            "fail",
            P,
            "body { line-height: 24px }",
            title="fails a px line height inherited from the body #1037",
        ),
        case(
            "fail",
            P,
            "p { font: 16px/24px serif }",
            title="fails a px line height set in the font shorthand",
        ),
        case("no match", NONE, title="leaves out a page with no text to lead"),
    ],
    "vault.heading-space": [
        case(
            "fail",
            f"{P}<h2>Rooms</h2>{P}",
            "h2 { margin: 16px 0 } p { margin: 0 }",
            title="fails a heading with equal space above and below",
        ),
        case(
            "pass",
            f"{P}<h2>Rooms</h2>{P}",
            "h2 { margin: 48px 0 16px } p { margin: 0 }",
            title="passes a margin above three times the space below",
        ),
        case(
            "pass",
            f"{P}<h2>Rooms</h2>{P}",
            "h2 { margin: 0; padding-top: 40px } p { margin: 0 }",
            title="passes space above a heading made by padding #1037",
        ),
        case(
            "fail",
            f"<section>{P}<h2>Rooms</h2>{P}</section>",
            "section { display: flex; flex-direction: column; gap: 24px }"
            " h2, p { margin: 0 }",
            title="fails equal flex gaps around a heading #1037",
        ),
        case(
            "no match",
            f"<h2>Rooms</h2>{P}",
            title="leaves out a heading with nothing above it",
        ),
    ],
    "vault.type-tracking": [
        tracked(
            "pass",
            "p",
            "letter-spacing: 0",
            "私は毎朝NHKのニュースを見ます",
            title="passes an acronym inside Japanese text left untracked #1037",
        ),
        tracked(
            "pass",
            "p",
            "letter-spacing: 0",
            "Бесплатный WIFI и USB в номерах",
            title="passes acronyms inside a Cyrillic sentence left untracked #1037",
        ),
        tracked(
            "no match",
            "td",
            "letter-spacing: 0",
            "10 GB",
            title="leaves out a table cell holding a number and its unit #1037",
        ),
        tracked(
            "pass", "p", "letter-spacing: 0", title="passes body text at no tracking"
        ),
        tracked(
            "fail",
            "p",
            "letter-spacing: 0.02em",
            title="fails body text opened by 0.02em",
        ),
        tracked(
            "fail",
            "div",
            "letter-spacing: 0.05em",
            title="fails text in a div opened by 0.05em #1059",
        ),
        tracked(
            "fail",
            "div",
            "font-size: 12px",
            "BOOK NOW TODAY",
            title="fails capitals typed into a small div and left untracked #1059",
        ),
        tracked(
            "fail",
            "p",
            "font-family: 'SF Mono'; letter-spacing: -0.01em",
            title="fails negative tracking on SF Mono, which has no published curve #1059",
        ),
        tracked(
            "pass",
            "p",
            "text-transform: uppercase; letter-spacing: 0.08em",
            title="passes body text set in capitals and opened by 0.08em",
        ),
        tracked(
            "fail",
            "p",
            "text-transform: uppercase",
            title="fails body text set in capitals and left unopened",
        ),
        tracked(
            "pass",
            "h2",
            "letter-spacing: 0.06em",
            "FAQ",
            title="passes a short heading typed in capitals and opened #1037",
        ),
        tracked(
            "fail",
            "h2",
            "letter-spacing: 0",
            "OPENING HOURS",
            title="fails a heading typed in capitals and left unopened #1037",
        ),
        tracked(
            "pass",
            "h2",
            "text-transform: uppercase; letter-spacing: 0.06em",
            title="passes a heading set in capitals by style and opened #1037",
        ),
        tracked(
            "fail",
            "p",
            "font-variant-caps: small-caps",
            title="fails small capitals left unopened #1037",
        ),
        tracked(
            "fail",
            "small",
            "font-size: 12px",
            title="fails 12px text with no added tracking",
        ),
        tracked(
            "pass",
            "small",
            "font-size: 12px; letter-spacing: 0.025em",
            title="passes 12px text opened by 0.025em",
        ),
        tracked(
            "fail",
            "h2",
            "letter-spacing: 0.02em",
            title="fails a heading between 22px and 31px opened above zero",
        ),
        tracked(
            "fail",
            "h3",
            "font-size: 20px; letter-spacing: 0.02em",
            title="fails a heading at text size opened above zero #1037",
        ),
        tracked(
            "pass",
            "h1",
            "font-size: 72px; font-weight: 400; letter-spacing: -0.03em",
            title="passes a display heading tightened by 0.03em",
        ),
        tracked(
            "fail",
            "h1",
            "font-size: 72px; font-weight: 400; letter-spacing: -0.04em",
            title="fails a display heading tightened past 0.03em",
        ),
        tracked(
            "fail",
            "h1",
            "font-size: 72px; font-weight: 700; letter-spacing: -0.01em",
            title="fails a bold heading with negative tracking",
        ),
        tracked(
            "fail",
            "h1",
            "font-size: 72px; font-weight: 400; font-stretch: condensed;"
            " letter-spacing: -0.01em",
            title="fails a condensed heading with negative tracking",
        ),
        case("no match", NONE, title="leaves out a page with no text to track"),
        *(
            tracked(
                "pass",
                "p",
                f"font-family: {face_}; letter-spacing: -0.01em",
                title=f"passes {face_.strip(chr(39))} left to its maker's curve #1059",
            )
            for face_ in (
                "Inter",
                "Roboto",
                "'IBM Plex Sans'",
                "-apple-system",
                "'SF Pro Text'",
            )
        ),
        tracked(
            "fail",
            "p",
            "font-family: Interstate; letter-spacing: -0.01em",
            title="fails a face whose name only begins like a published one #1059",
        ),
        tracked(
            "fail",
            "p",
            "font-family: Inter; letter-spacing: -0.05em",
            title="fails a maker's curve face tightened past 0.03em #1059",
        ),
        tracked(
            "fail",
            "p",
            "font-family: Inter; text-transform: uppercase",
            title="fails a maker's curve face in capitals left unopened #1059",
        ),
        tracked(
            "fail",
            "p",
            "font-family: Inter; font-weight: 700; letter-spacing: -0.01em",
            title="fails a bold maker's curve face with negative tracking #1059",
        ),
    ],
}
