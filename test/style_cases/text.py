from style_cases import case

TALE = (
    "Quiet rooms a short walk from the harbour, with breakfast served until noon"
    " and a garden to sit in when the weather is kind, and a library of old books."
)
P = f"<p>{TALE}</p>"
NONE = '<div style="height: 9px"></div>'
AR = "غرف هادئة على بعد خطوات من الميناء مع فطور حتى الظهر وحديقة للجلوس"


def p(style, text=TALE, tag="p", attrs=""):
    return f'<{tag}{attrs} style="{style}">{text}</{tag}>'


def cell(style, text="Sleeps two, by the sea"):
    return f'<table><tr><td style="{style}">{text}</td></tr></table>'


def column(*cells):
    return (
        "<table><tr><th class=n>Price</th></tr>"
        + "".join(f"<tr><td class=n>{c}</td></tr>" for c in cells)
        + "</table>"
    )


CELLS = "th, td { text-align: left; width: 200px } .n { text-align: right }"
WORDED = '<table><tr><th>Room</th></tr><tr><td style="text-align: {}">Garden</td></tr></table>'


def listed(style, item="Sea side", inside=""):
    return f'<ul style="{style}"><li>{inside}{item}</li></ul>'


BADGE = {"parts": {"badge": ".badge"}}
NAME = {"parts": {"user-name": ".name"}}
MISSPELT = {"parts": {"misspelling": ".miss"}}
ICON = {"parts": {"icon": ".icon"}}
WAVY = ".miss { text-decoration-line: spelling-error }"
SHY = "&shy;".join
HYPHENS = "font: 16px monospace; width: 4ch; margin: 0; hyphens: auto"
LINK = '<p style="font-size: 20px">Read the <a href="#a">guide</a> first.</p>'
SVG_TEXT = '<svg width="200" height="40"><text x="5" y="30" style="{}">Sea</text></svg>'
RUBY = "<p><ruby{}>漢<rt>kan</rt></ruby></p>"
CHEVRON = '<svg width="16" height="16" style="{}"><path d="M5 2l6 6-6 6"/></svg>'
PHOTO = '<img alt="Harbour" width="90" height="60" style="{}">'

CASES = {
    "vault.text-align": [
        case("pass", P),
        case("pass", p("text-align: center", "Rooms")),
        case("fail", p("text-align: justify")),
        case("fail", p("text-align: right")),
        case("fail", p("text-align: justify", tag="figcaption")),
        case("fail", listed("", f'<div style="text-align: justify">{TALE}</div>')),
        case(
            "pass",
            listed(
                "text-align: justify", f'<div style="text-align: left">{TALE}</div>'
            ),
        ),
        case("fail", cell("text-align: justify")),
        case("fail", p("text-align: left", AR, attrs=' dir="rtl" lang="ar"')),
        case("pass", p("", AR, attrs=' dir="rtl" lang="ar"')),
        case("no match", NONE),
    ],
    "vault.alignment-count": [
        case("pass", f"<section>{P}{P}</section>"),
        case("pass", f"<section>{P}{p('text-align: left')}</section>"),
        case("fail", f"<section>{P}{p('text-align: right')}</section>"),
        case("fail", f"<section>{P}{p('text-align: right', 'Sea side')}</section>"),
        case("fail", f'<section><h2 style="text-align: right">Rooms</h2>{P}</section>'),
        case(
            "pass", f'<section><h2 style="text-align: center">Rooms</h2>{P}</section>'
        ),
        case("pass", f"<section>{P}{p('text-align: center', 'Sea side')}</section>"),
        case("fail", f"<section>{P}{p('text-align: center')}</section>"),
        case(
            "pass",
            f'<section>{P}<table><tr><th style="text-align: right">Price</th></tr>'
            '<tr><td style="text-align: right">40</td></tr></table></section>',
        ),
        case(
            "pass", f"<section>{P}</section><section>{p('text-align: right')}</section>"
        ),
        case("no match", NONE),

        case(
            "fail",
            f"<section>{p('', 'Sea side')}{p('text-align: center; width: 150px')}</section>",
        ),
    ],
    "vault.justify-space": [
        case("pass", p("text-align: justify; hyphens: auto")),
        case("fail", p("text-align: justify; hyphens: auto; letter-spacing: 0.05em")),
        case("fail", p("text-align: justify; hyphens: manual")),
        case(
            "fail",
            p("text-align: justify; hyphens: auto; letter-spacing: 1px", tag="div"),
        ),
        case("fail", cell("text-align: justify; letter-spacing: 1px; hyphens: auto")),
        case(
            "pass",
            p(
                "text-align: justify; hyphens: auto; letter-spacing: 1px",
                "静かな部屋",
                attrs=' lang="ja"',
            ),
        ),
        case("fail", p("text-align: justify; hyphens: auto", attrs=' lang=""')),
        case("no match", P),
    ],
    "vault.hyphen-chars": [
        case("pass", p("hyphens: auto; hyphenate-limit-chars: 5 2 3")),
        case("fail", p("hyphens: auto")),
        case("fail", p("hyphens: auto; hyphenate-limit-chars: 5 2 2")),
        case("fail", p("hyphens: auto", tag="div")),
        case("no match", P),
    ],
    "vault.hyphen-lines": [
        case("pass", p(HYPHENS, SHY(["aaa"] * 4))),
        case("fail", p(HYPHENS, SHY(["aaa"] * 6))),
        case("fail", p(HYPHENS, SHY(["aaa"] * 6), tag="div")),
        case("no match", P),
    ],
    "vault.hyphen-char": [
        case("pass", p("hyphens: auto")),
        case("fail", p("hyphens: auto; hyphenate-character: '='")),
        case("fail", p("hyphens: auto; hyphenate-character: '='", tag="div")),
        case("fail", p("hyphenate-character: '='", SHY(["harb", "our"]))),
        case("pass", p("", SHY(["harb", "our"]))),
        case("no match", P),
    ],
    "vault.heading-hyphens": [
        case("pass", "<h2>Rooms</h2>"),
        case("pass", '<h2 style="hyphens: none">Rooms</h2>'),
        case("fail", '<h2 style="hyphens: auto">Rooms</h2>'),
        case(
            "fail",
            '<div role="heading" aria-level="2" style="hyphens: auto">Rooms</div>',
        ),
        case("no match", P),
    ],
    "vault.text-wrap": [
        case(
            "pass",
            "<h2>Rooms</h2>" + P,
            "h2 { text-wrap: balance } p { text-wrap: pretty }",
        ),
        case("fail", "<h2>Rooms</h2>", ""),
        case("fail", P),
        case("fail", listed("")),
        case("fail", p("text-wrap: balance")),
        case("fail", '<h2 style="text-wrap: pretty; text-align: center">Rooms</h2>'),
        case(
            "pass",
            '<div style="border: 1px solid; width: 200px"><h2 style="text-wrap: pretty">Rooms</h2></div>',
        ),
        case("fail", "<table><caption>Rooms</caption><tr><td>Loft</td></tr></table>"),
        case(
            "pass",
            '<figure><figcaption style="text-wrap: balance">Loft</figcaption></figure>',
        ),
        case("fail", p("width: 90px; text-wrap: balance", tag="blockquote")),
        case("pass", p("width: 90px; text-wrap: pretty", tag="blockquote")),
        case("fail", f'<blockquote style="width: 90px">{P}</blockquote>'),
        case(
            "pass",
            '<blockquote style="text-wrap: balance"><p>Quiet rooms.</p></blockquote>',
        ),
        case(
            "fail",
            listed(
                "text-wrap: pretty", '<div style="text-wrap: balance">Sea side</div>'
            ),
        ),
        case(
            "pass",
            '<nav><ul><li><a href="#a">Rooms</a></li></ul></nav><h2 style="text-wrap: balance">A</h2>',
        ),
        case(
            "pass",
            '<div contenteditable style="text-wrap: stable"><p>Sea</p></div><h2 style="text-wrap: balance">A</h2>',
        ),
        case("no match", NONE),
    ],
    "vault.edit-wrap": [
        case(
            "pass",
            "<textarea></textarea>",
            "body { text-wrap: pretty } textarea { text-wrap: stable }",
        ),
        case(
            "pass",
            "<textarea></textarea>",
            "body { text-wrap: pretty } textarea { text-wrap: auto }",
        ),
        case("fail", "<textarea></textarea>", "textarea { text-wrap: pretty }"),
        case("fail", "<textarea></textarea>", "body { text-wrap: pretty }"),
        case(
            "fail",
            '<div style="text-wrap: balance"><div contenteditable>Sea</div></div>',
        ),
        case("fail", '<div contenteditable><p style="text-wrap: pretty">Sea</p></div>'),
        case(
            "no match",
            '<div contenteditable="false" style="text-wrap: pretty">Sea</div>',
        ),
        case("no match", P),

        case("no match", "<textarea></textarea>"),
        case(
            "pass",
            '<div style="text-wrap: pretty"><div style="text-wrap: stable">'
            "<textarea></textarea></div></div>",
        ),
    ],
    "vault.text-columns": [
        case("pass", f'<div style="column-count: 2">{P}</div>'),
        case("fail", f'<div style="column-count: 2">{P * 40}</div>'),
        case("fail", f'<div style="column-width: 100px">{P * 40}</div>'),
        case("fail", f'<div style="column-count: 2"><h2>Rooms</h2>{P}</div>'),
        case("fail", f'<div style="column-width: 100px"><h2>Rooms</h2>{P}</div>'),
        case(
            "pass",
            f'<div style="column-count: 2"><h2 style="column-span: all">Rooms</h2>{P}</div>',
        ),
        case(
            "no match",
            '<div style="column-width: 100px">'
            + '<img alt="" width="90" height="900">' * 4
            + "</div>",
        ),
        case("no match", P),
    ],
    "vault.side-indent": [
        case("pass", P),
        case("fail", p("padding-left: 20px")),
        case("fail", p("padding-right: 20px")),
        case("fail", p("margin-left: 20px")),
        case("fail", p("margin-right: 20px")),
        case("fail", p("margin: 0 40px")),
        case("fail", p("padding-inline-start: 20px")),
        case("pass", p("max-width: 20ch; margin: 0 auto")),
        case("pass", p("max-width: 20ch; margin-inline: auto")),
        case("no match", f"<blockquote>{p('padding: 0 20px')}</blockquote>"),
        case("no match", f"<aside>{p('padding: 0 20px')}</aside>"),
        case("no match", f'<div role="note">{p("padding: 0 20px")}</div>'),
        case("pass", p("padding: 8px 16px; background: #eee")),
        case("pass", p("padding-left: 16px; border-left: 4px solid")),
        case("no match", NONE),
    ],
    "vault.measure-unit": [
        case("pass", p("max-width: 34em")),
        case("pass", p("max-inline-size: 60ex")),
        case("pass", p("max-width: min(70ch, 100%)")),
        case("fail", p("max-width: 600px")),
        case("fail", p("max-width: 60%")),
        case("fail", p("width: 600px")),
        case("fail", p("max-width: 600px", tag="div")),
        case("pass", p("max-width: 100%") + p("max-width: 34em")),
        case(
            "pass", '<div style="max-width: 1200px">' + p("max-width: 34em") + "</div>"
        ),
        case("no match", P),
    ],
    "vault.table-align": [
        case("pass", column("£40", "£55"), CELLS),
        case("fail", column("£40", "£55"), "th, td { text-align: left; width: 200px }"),
        case("pass", WORDED.format("left"), CELLS),
        case("fail", WORDED.format("center"), CELLS),
        case("fail", WORDED.format("justify"), CELLS),
        case("pass", column("£40", "£55", "—", "N/A"), CELLS),
        case(
            "fail",
            column("£40").replace("</table>", "<tr><td>N/A</td></tr></table>"),
            CELLS,
        ),
        case("fail", column("£40").replace("<th class=n>", "<th>"), CELLS),
        case("pass", cell("text-align: left", "+44 20 7946 0000"), CELLS),
        case("fail", cell("text-align: right", "+44 20 7946 0000"), CELLS),
        case("fail", cell("text-align: right", "020 7946 0000"), CELLS),
        case("fail", cell("text-align: right", "2026-05-01"), CELLS),
        case("fail", cell("text-align: right", "1 May 2026"), CELLS),
        case("fail", cell("text-align: right", "SW1A 1AA"), CELLS),
        case("no match", P),
    ],
    "vault.list-marker": [
        case("pass", listed("list-style: none"), 'li::before { content: "✓ " }'),
        case("pass", listed("", "★★★★★ Lovely stay")),
        case("pass", listed("")),
        case("pass", listed("list-style-type: square")),
        case("pass", listed("list-style-type: '–'")),
        case("pass", listed("list-style-type: '• '")),
        case(
            "pass",
            listed(
                "list-style: none",
                inside='<svg aria-hidden="true" width="9" height="9"></svg>',
            ),
        ),
        case(
            "fail",
            listed("list-style: none", inside='<svg width="9" height="9"></svg>'),
        ),
        case("fail", listed("list-style-type: '✅'")),
        case("fail", listed(""), 'li::marker { content: "🔥 " }'),
        case("fail", listed("list-style: none"), 'li::before { content: "✅ " }'),
        case("fail", listed("list-style: none", "✅ Sea side")),
        case("fail", listed("list-style-type: decimal")),
        case("fail", listed("list-style-image: linear-gradient(red, red)")),
        case("no match", "<ol><li>Sea side</li></ol>"),
    ],
    "vault.name-case": [
        case("pass", '<p class="name">Ann McNamara</p>', **NAME),
        case(
            "fail",
            '<p class="name">Ann McNamara</p>',
            ".name { text-transform: uppercase }",
            **NAME,
        ),
        case(
            "fail",
            '<p class="name">Ann McNamara</p>',
            ".name { text-transform: capitalize }",
            **NAME,
        ),
        case(
            "fail",
            '<p class="name">Ann McNamara</p>',
            ".name { font-variant: small-caps }",
            **NAME,
        ),
        case("pass", '<input autocomplete="name" aria-label="Name">'),
        case(
            "fail",
            '<input autocomplete="name" aria-label="Name" style="text-transform: uppercase">',
        ),
        case(
            "fail",
            '<input autocomplete="shipping family-name" aria-label="Name" autocapitalize="characters">',
        ),
        case(
            "fail",
            '<input autocomplete="given-name" aria-label="Name" pattern="[A-Z ]+">',
        ),
        case("no match", P),
    ],
    "vault.badge-case": [
        case("pass", '<span class="badge">Sold out</span>', **BADGE),
        case(
            "fail",
            '<span class="badge">Sold out</span>',
            ".badge { text-transform: uppercase }",
            **BADGE,
        ),
        case(
            "fail",
            '<span class="badge">Sold out</span>',
            ".badge { text-transform: capitalize }",
            **BADGE,
        ),
        case(
            "fail",
            '<span class="badge">Sold out</span>',
            ".badge { text-transform: lowercase }",
            **BADGE,
        ),
        case(
            "fail",
            '<span class="badge">Sold out</span>',
            ".badge { font-variant-caps: all-small-caps }",
            **BADGE,
        ),
        case(
            "no match",
            '<span style="text-transform: uppercase">Sold out</span>',
            **BADGE,
        ),
    ],
    "vault.spelling-mark": [
        case(
            "pass",
            '<textarea spellcheck="false"></textarea>',
            "textarea { --m: Menlo, monospace; font-family: var(--m) }",
        ),
        case(
            "pass",
            '<div style="font-family: monospace">'
            '<textarea spellcheck="false" style="font: inherit"></textarea></div>',
        ),
        case("pass", "<textarea></textarea>"),
        case("pass", '<textarea spellcheck="true"></textarea>'),
        case("pass", "<div contenteditable>Sea</div>"),
        case("fail", '<textarea spellcheck="false"></textarea>'),
        case("fail", '<div contenteditable spellcheck="false">Sea</div>'),
        case("fail", '<form spellcheck="false"><textarea></textarea></form>'),
        case(
            "pass",
            '<form spellcheck="false"><textarea spellcheck="true"></textarea></form>',
        ),
        case(
            "pass",
            '<textarea spellcheck="false" style="font-family: monospace"></textarea>',
        ),
        case("pass", '<p><span class="miss">Teh</span></p>', WAVY, **MISSPELT),
        case(
            "pass",
            '<p><span class="miss">Teh</span></p>',
            ".miss { text-decoration-line: grammar-error }",
            **MISSPELT,
        ),
        case(
            "fail",
            '<p><span class="miss">Teh</span></p>',
            ".miss { text-decoration: underline wavy red }",
            **MISSPELT,
        ),
        case("no match", '<input type="password" aria-label="Key" spellcheck="false">'),
    ],
    "vault.skip-ink": [
        case("pass", LINK),
        case("fail", LINK, "a { text-decoration-skip-ink: none }"),
        case("fail", "<p><u style='text-decoration-skip-ink: none'>gypsy</u></p>"),
        case(
            "fail",
            "<div style='text-decoration: underline; text-decoration-skip-ink: none'>gypsy</div>",
        ),
        case(
            "pass",
            '<p lang="ja"><u>静かな部屋</u></p>',
            "u { text-decoration-skip-ink: all }",
        ),
        case("fail", '<p lang="ja"><u>静かな部屋</u></p>'),
        case("no match", P, "p { text-decoration-skip-ink: none }"),
    ],
    "vault.link-red-green": [
        case("pass", LINK, "a { color: #b91c1c }"),
        case("fail", LINK, "a { color: #b91c1c; text-decoration: none }"),
        case(
            "fail",
            LINK,
            "p { color: #111 } a { color: #ef4444; text-decoration: none }",
        ),
        case("fail", LINK, "a { color: #15803d; text-decoration: none }"),
        case("no match", LINK, "a { color: #1d4ed8; text-decoration: none }"),
    ],
    "vault.link-underline-weight": [
        case("pass", LINK),
        case("pass", LINK, "a { text-decoration-thickness: from-font }"),
        case("pass", LINK, "a { text-decoration-thickness: 2px }"),
        case("fail", LINK, "a { text-decoration-thickness: 3px }"),
        case("fail", LINK, "a { text-decoration-thickness: 0.5px }"),
        case("fail", LINK, "a { text-decoration-style: dotted }"),
        case("fail", LINK, "a { text-decoration-style: double }"),
        case("pass", LINK, "a:hover { text-decoration-thickness: 9px }"),
        case("no match", LINK, "a { text-decoration: none }"),
    ],
    "vault.link-underline-offset": [
        case("pass", LINK, "a { text-underline-offset: 0.15em }"),
        case("pass", LINK, "a { text-underline-position: from-font }"),
        case("fail", LINK, "a { text-underline-offset: 0.02em }"),
        case("fail", LINK, "a { text-underline-offset: 0.4em }"),
        case("no match", LINK, "a { text-decoration: none }"),
    ],
    "vault.text-stroke": [
        case(
            "pass",
            "<p>Sea</p>",
            "p { -webkit-text-stroke: 2px; paint-order: stroke fill }",
        ),
        case("fail", "<p>Sea</p>", "p { -webkit-text-stroke: 2px }"),
        case("fail", "<div>Sea</div>", "div { -webkit-text-stroke: 2px }"),
        case("fail", SVG_TEXT.format("stroke: red")),
        case("pass", SVG_TEXT.format("stroke: red; paint-order: stroke fill")),
        case("no match", SVG_TEXT.format("fill: red")),
        case("no match", P),
    ],
    "vault.ruby-position": [
        case("pass", RUBY.format("")),
        case("pass", RUBY.format(' style="writing-mode: vertical-rl"')),
        case("fail", RUBY.format(' style="ruby-position: under"')),
        case("fail", "<p><ruby>漢<rt style='ruby-position: under'>kan</rt></ruby></p>"),
        case("no match", P),
    ],
    "vault.white-space": [
        case("pass", P),
        case("pass", p("white-space: pre-line")),
        case("pass", p("white-space: nowrap", "Sea")),
        case("fail", p("white-space: pre-wrap")),
        case("fail", p("white-space: pre", "Sea", tag="h2")),
        case("fail", p("white-space: pre", "Sea", tag="blockquote")),
        case("fail", "<dl><dd style='white-space: pre'>Sea</dd></dl>"),
        case("fail", cell("white-space: pre")),
        case("fail", "<table><tr><th style='white-space: pre'>Sea</th></tr></table>"),
        case("fail", listed("", "<div style='white-space: pre'>Sea</div>")),
        case("fail", "<p>He said <q style='white-space: pre'>Sea</q></p>"),
        case("pass", listed("", "<pre>  Sea</pre>")),
        case("no match", "<pre>  Sea</pre>"),
    ],
    "vault.rtl-sides": [
        case("pass", P),
        case(
            "pass",
            p(
                "margin-inline-start: 20px; padding-inline-end: 8px; border-inline-start: 2px solid"
            ),
        ),
        case("pass", p("margin: 0 20px; padding: 4px 8px; border: 1px solid")),
        case("fail", p("text-align: left")),
        case("fail", p("text-align: right")),
        case("fail", p("margin-left: 20px")),
        case("fail", p("padding: 0 24px 0 0")),
        case("fail", '<div style="border-left: 4px solid">Sea</div>'),
        case("pass", p("text-align: left", attrs=' dir="ltr" lang="en"')),
        case("fail", p("", AR, attrs=' lang="ar"')),
        case("pass", p("", AR, attrs=' lang="ar" dir="rtl"')),
        case("fail", p("direction: rtl", AR, attrs=' lang="ar"')),
        case("fail", f'<div dir="rtl" lang="ar"><p lang="en">{TALE}</p></div>'),
        case(
            "pass", f'<div dir="rtl" lang="ar"><p lang="en" dir="ltr">{TALE}</p></div>'
        ),
        case("no match", NONE),
    ],
    "vault.rtl-images": [
        case("pass", PHOTO.format("")),
        case("pass", PHOTO.format("transform: rotate(180deg)")),
        case("fail", PHOTO.format("transform: scaleX(-1)")),
        case("fail", PHOTO.format("transform: rotateY(180deg)")),
        case("fail", PHOTO.format("rotate: y 180deg")),
        case("fail", PHOTO.format("scale: -1 1")),
        case("fail", PHOTO.format(""), "[dir=rtl] img { transform: scaleX(-1) }"),
        case("fail", f'<figure style="scale: -1 1">{PHOTO.format("")}</figure>'),
        case(
            "fail",
            '<svg role="img" aria-label="Harbour" width="90" height="60" style="scale: -1 1">'
            '<path d="M0 0h9v9z"/></svg>',
        ),
        case("no match", CHEVRON.format("transform: scaleX(-1)")),
        case(
            "no match",
            '<img class="icon" alt="" width="16" height="16" style="scale: -1 1">',
            **ICON,
        ),
        case("no match", P),
    ],
}
