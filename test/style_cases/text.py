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
        case("pass", P, title="passes a paragraph left at its default alignment"),
        case(
            "pass",
            p("text-align: center", "Rooms"),
            title="passes centred text of one word",
        ),
        case("fail", p("text-align: justify"), title="fails justified body text"),
        case(
            "fail",
            p("text-align: right"),
            title="fails right-aligned text that reads left to right",
        ),
        case(
            "fail",
            p("text-align: justify", tag="figcaption"),
            title="fails a justified figure caption #1037",
        ),
        case(
            "fail",
            listed("", f'<div style="text-align: justify">{TALE}</div>'),
            title="fails a justified block of text inside a list item #1037",
        ),
        case(
            "pass",
            listed(
                "text-align: justify", f'<div style="text-align: left">{TALE}</div>'
            ),
            title="passes a justified list item whose only text sits in a left-aligned block #1037",
        ),
        case(
            "fail",
            cell("text-align: justify"),
            title="fails a justified table cell #1037",
        ),
        case(
            "fail",
            p("text-align: left", AR, attrs=' dir="rtl" lang="ar"'),
            title="fails left-aligned text that reads right to left",
        ),
        case(
            "pass",
            p("", AR, attrs=' dir="rtl" lang="ar"'),
            title="passes right-to-left text left at its default alignment",
        ),
        case("no match", NONE, title="leaves out a page with no text"),
    ],
    "vault.alignment-count": [
        case(
            "pass",
            f"<section>{P}{P}</section>",
            title="passes a section of two blocks at the default alignment",
        ),
        case(
            "pass",
            f"<section>{P}{p('text-align: left')}</section>",
            title="passes a left declaration beside the default in one section #1037",
        ),
        case(
            "fail",
            f"<section>{P}{p('text-align: right')}</section>",
            title="fails a right-aligned passage under a left-aligned one",
        ),
        case(
            "fail",
            f"<section>{P}{p('text-align: right', 'Sea side')}</section>",
            title="fails a right-aligned one-line block beside left-aligned text #1037",
        ),
        case(
            "fail",
            f'<section><h2 style="text-align: right">Rooms</h2>{P}</section>',
            title="fails a right-aligned heading over left-aligned text #1037",
        ),
        case(
            "pass",
            f'<section><h2 style="text-align: center">Rooms</h2>{P}</section>',
            title="passes a short centred heading over left-aligned text",
        ),
        case(
            "pass",
            f"<section>{P}{p('text-align: center', 'Sea side')}</section>",
            title="passes a short centred paragraph beside left-aligned text",
        ),
        case(
            "fail",
            f"<section>{P}{p('text-align: center')}</section>",
            title="fails a long centred paragraph beside left-aligned text",
        ),
        case(
            "pass",
            f'<section>{P}<table><tr><th style="text-align: right">Price</th></tr>'
            '<tr><td style="text-align: right">40</td></tr></table></section>',
            title="passes a table's right-aligned numbers and heading beside left text",
        ),
        case(
            "pass",
            f"<section>{P}</section><section>{p('text-align: right')}</section>",
            title="passes different alignments kept in separate sections",
        ),
        case("no match", NONE, title="leaves out a page with no text blocks"),
        case(
            "fail",
            f"<section>{p('', 'Sea side')}{p('text-align: center; width: 150px')}</section>",
            title="fails a centred block over three lines under a short left one #1059",
        ),
    ],
    "vault.justify-space": [
        case(
            "pass",
            p("text-align: justify; hyphens: auto"),
            title="passes justified text with automatic hyphenation",
        ),
        case(
            "fail",
            p("text-align: justify; hyphens: auto; letter-spacing: 0.05em"),
            title="fails letter spacing in hyphenated justified text",
        ),
        case(
            "fail",
            p("text-align: justify; hyphens: manual"),
            title="fails justified text with manual hyphenation #1037",
        ),
        case(
            "fail",
            p("text-align: justify; hyphens: auto; letter-spacing: 1px", tag="div"),
            title="fails letter spacing in a justified div #1037",
        ),
        case(
            "fail",
            cell("text-align: justify; letter-spacing: 1px; hyphens: auto"),
            title="fails letter spacing in a justified table cell #1037",
        ),
        case(
            "pass",
            p(
                "text-align: justify; hyphens: auto; letter-spacing: 1px",
                "静かな部屋",
                attrs=' lang="ja"',
            ),
            title="passes letter spacing in justified Japanese text #1037",
        ),
        case(
            "fail",
            p("text-align: justify; hyphens: auto", attrs=' lang=""'),
            title="fails justified text whose language is set empty #1037",
        ),
        case("no match", P, title="leaves out text that is not justified"),
    ],
    "vault.hyphen-chars": [
        case(
            "pass",
            p("hyphens: auto; hyphenate-limit-chars: 5 2 3"),
            title="passes hyphenation limited to 5 2 3",
        ),
        case(
            "fail",
            p("hyphens: auto"),
            title="fails automatic hyphenation with no character limits",
        ),
        case(
            "fail",
            p("hyphens: auto; hyphenate-limit-chars: 5 2 2"),
            title="fails limits that let two letters follow the break",
        ),
        case(
            "fail",
            p("hyphens: auto", tag="div"),
            title="fails a hyphenated div with no character limits #1037",
        ),
        case("no match", P, title="leaves out text without automatic hyphenation"),
    ],
    "vault.hyphen-lines": [
        case(
            "pass",
            p(HYPHENS, SHY(["aaa"] * 4)),
            title="passes three hyphenated lines in a row",
        ),
        case(
            "fail",
            p(HYPHENS, SHY(["aaa"] * 6)),
            title="fails more than three hyphenated lines in a row",
        ),
        case(
            "fail",
            p(HYPHENS, SHY(["aaa"] * 6), tag="div"),
            title="fails a run of hyphenated lines in a div #1037",
        ),
        case("no match", P, title="leaves out text without automatic hyphenation"),
    ],
    "vault.hyphen-char": [
        case(
            "pass", p("hyphens: auto"), title="passes the default hyphenation character"
        ),
        case(
            "fail",
            p("hyphens: auto; hyphenate-character: '='"),
            title="fails a replaced hyphenation character",
        ),
        case(
            "fail",
            p("hyphens: auto; hyphenate-character: '='", tag="div"),
            title="fails a replaced hyphenation character in a div #1037",
        ),
        case(
            "fail",
            p("hyphenate-character: '='", SHY(["harb", "our"])),
            title="fails a replaced character on soft hyphen breaks #1037",
        ),
        case(
            "pass",
            p("", SHY(["harb", "our"])),
            title="passes the default character on soft hyphen breaks #1037",
        ),
        case("no match", P, title="leaves out text that is never hyphenated"),
    ],
    "vault.heading-hyphens": [
        case(
            "pass",
            "<h2>Rooms</h2>",
            title="passes a heading left at the default manual hyphenation",
        ),
        case(
            "pass",
            '<h2 style="hyphens: none">Rooms</h2>',
            title="passes a heading with hyphenation set to none",
        ),
        case(
            "fail",
            '<h2 style="hyphens: auto">Rooms</h2>',
            title="fails a heading hyphenated automatically",
        ),
        case(
            "fail",
            '<div role="heading" aria-level="2" style="hyphens: auto">Rooms</div>',
            title="fails automatic hyphenation on an element with the heading role #1037",
        ),
        case("no match", P, title="leaves out a page with no heading"),
    ],
    "vault.text-wrap": [
        case(
            "pass",
            "<h2>Rooms</h2>" + P,
            "h2 { text-wrap: balance } p { text-wrap: pretty }",
            title="passes a balanced heading over a pretty paragraph",
        ),
        case(
            "fail",
            "<h2>Rooms</h2>",
            "",
            title="fails a short heading with no wrap style",
        ),
        case("fail", P, title="fails a paragraph with no wrap style"),
        case("fail", listed(""), title="fails a list item with no wrap style"),
        case("fail", p("text-wrap: balance"), title="fails a balanced paragraph"),
        case(
            "fail",
            '<h2 style="text-wrap: pretty; text-align: center">Rooms</h2>',
            title="fails a centred heading set pretty #1037",
        ),
        case(
            "pass",
            '<div style="border: 1px solid; width: 200px"><h2 style="text-wrap: pretty">Rooms</h2></div>',
            title="passes a pretty left-aligned heading in a bordered box",
        ),
        case(
            "fail",
            "<table><caption>Rooms</caption><tr><td>Loft</td></tr></table>",
            title="fails a table caption with no wrap style #1037",
        ),
        case(
            "pass",
            '<figure><figcaption style="text-wrap: balance">Loft</figcaption></figure>',
            title="passes a balanced figure caption",
        ),
        case(
            "fail",
            p("width: 90px; text-wrap: balance", tag="blockquote"),
            title="fails a balanced quotation over six lines #1037",
        ),
        case(
            "pass",
            p("width: 90px; text-wrap: pretty", tag="blockquote"),
            title="passes a pretty quotation over six lines #1037",
        ),
        case(
            "fail",
            f'<blockquote style="width: 90px">{P}</blockquote>',
            title="fails a long paragraph in a quotation with no wrap style",
        ),
        case(
            "pass",
            '<blockquote style="text-wrap: balance"><p>Quiet rooms.</p></blockquote>',
            title="passes a balanced short quotation holding a paragraph #1037",
        ),
        case(
            "fail",
            listed(
                "text-wrap: pretty", '<div style="text-wrap: balance">Sea side</div>'
            ),
            title="fails a balanced block inside a pretty list item #1037",
        ),
        case(
            "pass",
            '<nav><ul><li><a href="#a">Rooms</a></li></ul></nav><h2 style="text-wrap: balance">A</h2>',
            title="passes an unstyled navigation item beside a balanced heading #1037",
        ),
        case(
            "pass",
            '<div contenteditable style="text-wrap: stable"><p>Sea</p></div><h2 style="text-wrap: balance">A</h2>',
            title="passes an editable region's paragraph beside a balanced heading #1037",
        ),
        case("no match", NONE, title="leaves out a page with no text"),
    ],
    "vault.edit-wrap": [
        case(
            "pass",
            "<textarea></textarea>",
            "body { text-wrap: pretty } textarea { text-wrap: stable }",
            title="passes a stable text area on a pretty page",
        ),
        case(
            "pass",
            "<textarea></textarea>",
            "body { text-wrap: pretty } textarea { text-wrap: auto }",
            title="passes a text area set back to auto on a pretty page #1059",
        ),
        case(
            "fail",
            "<textarea></textarea>",
            "textarea { text-wrap: pretty }",
            title="fails a text area set pretty itself",
        ),
        case(
            "fail",
            "<textarea></textarea>",
            "body { text-wrap: pretty }",
            title="fails a text area that inherits pretty from the page",
        ),
        case(
            "fail",
            '<div style="text-wrap: balance"><div contenteditable>Sea</div></div>',
            title="fails an editable region that inherits balance from its wrapper",
        ),
        case(
            "fail",
            '<div contenteditable><p style="text-wrap: pretty">Sea</p></div>',
            title="fails a pretty paragraph inside an editable region #1037",
        ),
        case(
            "no match",
            '<div contenteditable="false" style="text-wrap: pretty">Sea</div>',
            title="leaves out a region marked not editable #1037",
        ),
        case("no match", P, title="leaves out a page with nothing editable"),
        case(
            "no match",
            "<textarea></textarea>",
            title="leaves out a text area with no wrap style set above it #1059",
        ),
        case(
            "pass",
            '<div style="text-wrap: pretty"><div style="text-wrap: stable">'
            "<textarea></textarea></div></div>",
            title="passes a text area under a stable wrapper inside a pretty one #1059",
        ),
    ],
    "vault.text-columns": [
        case(
            "pass",
            f'<div style="column-count: 2">{P}</div>',
            title="passes columns that fit one screen",
        ),
        case(
            "fail",
            f'<div style="column-count: 2">{P * 40}</div>',
            title="fails counted columns taller than one screen",
        ),
        case(
            "fail",
            f'<div style="column-width: 100px">{P * 40}</div>',
            title="fails width-set columns taller than one screen #1037",
        ),
        case(
            "fail",
            f'<div style="column-count: 2"><h2>Rooms</h2>{P}</div>',
            title="fails a heading that does not span counted columns",
        ),
        case(
            "fail",
            f'<div style="column-width: 100px"><h2>Rooms</h2>{P}</div>',
            title="fails a heading that does not span width-set columns #1037",
        ),
        case(
            "pass",
            f'<div style="column-count: 2"><h2 style="column-span: all">Rooms</h2>{P}</div>',
            title="passes a heading that spans all the columns",
        ),
        case(
            "no match",
            '<div style="column-width: 100px">'
            + '<img alt="" width="90" height="900">' * 4
            + "</div>",
            title="leaves out tall columns holding no running text",
        ),
        case("no match", P, title="leaves out running text not set in columns"),
    ],
    "vault.side-indent": [
        case("pass", P, title="passes a paragraph with no side indent"),
        case(
            "fail",
            p("padding-left: 20px"),
            title="fails left padding on a plain paragraph",
        ),
        case(
            "fail",
            p("padding-right: 20px"),
            title="fails right padding on a plain paragraph #1037",
        ),
        case(
            "fail", p("margin-left: 20px"), title="fails a left margin on a paragraph"
        ),
        case(
            "fail",
            p("margin-right: 20px"),
            title="fails a right margin on a paragraph #1037",
        ),
        case(
            "fail",
            p("margin: 0 40px"),
            title="fails equal margins on both sides of a paragraph",
        ),
        case(
            "fail",
            p("padding-inline-start: 20px"),
            title="fails logical start padding on a paragraph",
        ),
        case(
            "pass",
            p("max-width: 20ch; margin: 0 auto"),
            title="passes auto margins centring a capped paragraph #1037",
        ),
        case(
            "pass",
            p("max-width: 20ch; margin-inline: auto"),
            title="passes logical auto margins centring a capped paragraph #1037",
        ),
        case(
            "no match",
            f"<blockquote>{p('padding: 0 20px')}</blockquote>",
            title="leaves out an indented paragraph in a block quotation",
        ),
        case(
            "no match",
            f"<aside>{p('padding: 0 20px')}</aside>",
            title="leaves out an indented paragraph in an aside",
        ),
        case(
            "no match",
            f'<div role="note">{p("padding: 0 20px")}</div>',
            title="leaves out an indented paragraph in a note",
        ),
        case(
            "pass",
            p("padding: 8px 16px; background: #eee"),
            title="passes side padding on a paragraph with its own fill #1037",
        ),
        case(
            "pass",
            p("padding-left: 16px; border-left: 4px solid"),
            title="passes side padding on a paragraph with its own side rule #1037",
        ),
        case("no match", NONE, title="leaves out a page with no paragraph"),
    ],
    "vault.measure-unit": [
        case("pass", p("max-width: 34em"), title="passes a cap in em"),
        case("pass", p("max-inline-size: 60ex"), title="passes a logical cap in ex"),
        case(
            "pass",
            p("max-width: min(70ch, 100%)"),
            title="passes the smaller of a ch cap and a percentage",
        ),
        case("fail", p("max-width: 600px"), title="fails a cap in pixels"),
        case("fail", p("max-width: 60%"), title="fails a percentage cap under 100"),
        case("fail", p("width: 600px"), title="fails a fixed width with no cap #1037"),
        case(
            "fail",
            p("max-width: 600px", tag="div"),
            title="fails a pixel cap on a div of text #1037",
        ),
        case(
            "pass",
            p("max-width: 100%") + p("max-width: 34em"),
            title="passes a cap of 100 percent beside a cap in em #1037",
        ),
        case(
            "pass",
            '<div style="max-width: 1200px">' + p("max-width: 34em") + "</div>",
            title="passes a pixel cap on a wrapper with no text of its own",
        ),
        case("no match", P, title="leaves out text whose width the page never sets"),
    ],
    "vault.table-align": [
        case(
            "pass",
            column("£40", "£55"),
            CELLS,
            title="passes right-aligned numbers under a right-aligned heading",
        ),
        case(
            "fail",
            column("£40", "£55"),
            "th, td { text-align: left; width: 200px }",
            title="fails left-aligned numbers in a column",
        ),
        case(
            "pass",
            WORDED.format("left"),
            CELLS,
            title="passes a left-aligned text cell",
        ),
        case("fail", WORDED.format("center"), CELLS, title="fails a centred text cell"),
        case(
            "fail", WORDED.format("justify"), CELLS, title="fails a justified text cell"
        ),
        case(
            "pass",
            column("£40", "£55", "—", "N/A"),
            CELLS,
            title="passes a dash and a label aligned with the numbers",
        ),
        case(
            "fail",
            column("£40").replace("</table>", "<tr><td>N/A</td></tr></table>"),
            CELLS,
            title="fails a label left-aligned in a column of numbers",
        ),
        case(
            "fail",
            column("£40").replace("<th class=n>", "<th>"),
            CELLS,
            title="fails a left-aligned heading over right-aligned numbers",
        ),
        case(
            "pass",
            cell("text-align: left", "+44 20 7946 0000"),
            CELLS,
            title="passes a left-aligned phone number",
        ),
        case(
            "fail",
            cell("text-align: right", "+44 20 7946 0000"),
            CELLS,
            title="fails a right-aligned international phone number #1037",
        ),
        case(
            "fail",
            cell("text-align: right", "020 7946 0000"),
            CELLS,
            title="fails a right-aligned phone number opening with zero #1037",
        ),
        case(
            "fail",
            cell("text-align: right", "2026-05-01"),
            CELLS,
            title="fails a right-aligned date in digits #1037",
        ),
        case(
            "fail",
            cell("text-align: right", "1 May 2026"),
            CELLS,
            title="fails a right-aligned date naming its month #1037",
        ),
        case(
            "fail",
            cell("text-align: right", "SW1A 1AA"),
            CELLS,
            title="fails a right-aligned postcode #1037",
        ),
        case("no match", P, title="leaves out a page with no table"),
    ],
    "vault.list-marker": [
        case(
            "pass",
            listed("list-style: none"),
            'li::before { content: "✓ " }',
            title="passes a text tick drawn before an unmarked item #1037",
        ),
        case(
            "pass",
            listed("", "★★★★★ Lovely stay"),
            title="passes an item whose text opens with text stars #1037",
        ),
        case("pass", listed(""), title="passes the default disc marker"),
        case("pass", listed("list-style-type: square"), title="passes a square marker"),
        case(
            "pass",
            listed("list-style-type: '–'"),
            title="passes a dash written as the marker",
        ),
        case(
            "pass",
            listed("list-style-type: '• '"),
            title="passes a bullet and space written as the marker #1037",
        ),
        case(
            "pass",
            listed(
                "list-style: none",
                inside='<svg aria-hidden="true" width="9" height="9"></svg>',
            ),
            title="passes an icon hidden from screen readers in place of a marker",
        ),
        case(
            "fail",
            listed("list-style: none", inside='<svg width="9" height="9"></svg>'),
            title="fails an icon marker that screen readers are not kept from #1037",
        ),
        case(
            "fail",
            listed("list-style-type: '✅'"),
            title="fails an emoji as the marker type",
        ),
        case(
            "fail",
            listed(""),
            'li::marker { content: "🔥 " }',
            title="fails an emoji in the marker's content",
        ),
        case(
            "fail",
            listed("list-style: none"),
            'li::before { content: "✅ " }',
            title="fails an emoji drawn before the item #1037",
        ),
        case(
            "fail",
            listed("list-style: none", "✅ Sea side"),
            title="fails an emoji opening the item's text #1037",
        ),
        case(
            "fail",
            listed("list-style-type: decimal"),
            title="fails numbers marking a bulleted list",
        ),
        case(
            "fail",
            listed("list-style-image: linear-gradient(red, red)"),
            title="fails an image as the marker #1037",
        ),
        case(
            "no match", "<ol><li>Sea side</li></ol>", title="leaves out an ordered list"
        ),
    ],
    "vault.name-case": [
        case(
            "pass",
            '<p class="name">Ann McNamara</p>',
            **NAME,
            title="passes a name shown as typed",
        ),
        case(
            "fail",
            '<p class="name">Ann McNamara</p>',
            ".name { text-transform: uppercase }",
            **NAME,
            title="fails a name transformed to upper case",
        ),
        case(
            "fail",
            '<p class="name">Ann McNamara</p>',
            ".name { text-transform: capitalize }",
            **NAME,
            title="fails a name transformed to title case",
        ),
        case(
            "fail",
            '<p class="name">Ann McNamara</p>',
            ".name { font-variant: small-caps }",
            **NAME,
            title="fails a name set in small capitals #1037",
        ),
        case(
            "pass",
            '<input autocomplete="name" aria-label="Name">',
            title="passes a name field that keeps the typed case #1037",
        ),
        case(
            "fail",
            '<input autocomplete="name" aria-label="Name" style="text-transform: uppercase">',
            title="fails a name field transformed to upper case #1037",
        ),
        case(
            "fail",
            '<input autocomplete="shipping family-name" aria-label="Name" autocapitalize="characters">',
            title="fails a name field that capitalises every character #1037",
        ),
        case(
            "fail",
            '<input autocomplete="given-name" aria-label="Name" pattern="[A-Z ]+">',
            title="fails a name field whose pattern takes only capitals #1037",
        ),
        case("no match", P, title="leaves out a page with no name or name field"),
    ],
    "vault.badge-case": [
        case(
            "pass",
            '<span class="badge">Sold out</span>',
            **BADGE,
            title="passes a badge left as written",
        ),
        case(
            "fail",
            '<span class="badge">Sold out</span>',
            ".badge { text-transform: uppercase }",
            **BADGE,
            title="fails a badge transformed to upper case",
        ),
        case(
            "fail",
            '<span class="badge">Sold out</span>',
            ".badge { text-transform: capitalize }",
            **BADGE,
            title="fails a badge transformed to title case",
        ),
        case(
            "fail",
            '<span class="badge">Sold out</span>',
            ".badge { text-transform: lowercase }",
            **BADGE,
            title="fails a badge transformed to lower case #1037",
        ),
        case(
            "fail",
            '<span class="badge">Sold out</span>',
            ".badge { font-variant-caps: all-small-caps }",
            **BADGE,
            title="fails a badge set in all small capitals #1037",
        ),
        case(
            "no match",
            '<span style="text-transform: uppercase">Sold out</span>',
            **BADGE,
            title="leaves out upper-case text not declared a badge",
        ),
    ],
    "vault.spelling-mark": [
        case(
            "pass",
            '<textarea spellcheck="false"></textarea>',
            "textarea { --m: Menlo, monospace; font-family: var(--m) }",
            title="passes spellcheck off in a monospace face named through a variable #1037",
        ),
        case(
            "pass",
            '<div style="font-family: monospace">'
            '<textarea spellcheck="false" style="font: inherit"></textarea></div>',
            title="passes spellcheck off in a monospace face inherited from a wrapper #1037",
        ),
        case(
            "pass",
            "<textarea></textarea>",
            title="passes a text area at the default spellcheck #1037",
        ),
        case(
            "pass",
            '<textarea spellcheck="true"></textarea>',
            title="passes a text area with spellcheck turned on",
        ),
        case(
            "pass",
            "<div contenteditable>Sea</div>",
            title="passes an editable region at the default spellcheck #1037",
        ),
        case(
            "fail",
            '<textarea spellcheck="false"></textarea>',
            title="fails spellcheck off on a prose text area",
        ),
        case(
            "fail",
            '<div contenteditable spellcheck="false">Sea</div>',
            title="fails spellcheck off on an editable region",
        ),
        case(
            "fail",
            '<form spellcheck="false"><textarea></textarea></form>',
            title="fails a text area that inherits spellcheck off from its form #1037",
        ),
        case(
            "pass",
            '<form spellcheck="false"><textarea spellcheck="true"></textarea></form>',
            title="passes a text area that turns spellcheck back on inside its form",
        ),
        case(
            "pass",
            '<textarea spellcheck="false" style="font-family: monospace"></textarea>',
            title="passes spellcheck off on a text area set in monospace #1037",
        ),
        case(
            "pass",
            '<p><span class="miss">Teh</span></p>',
            WAVY,
            **MISSPELT,
            title="passes a custom mark drawn as a spelling error",
        ),
        case(
            "pass",
            '<p><span class="miss">Teh</span></p>',
            ".miss { text-decoration-line: grammar-error }",
            **MISSPELT,
            title="passes a custom mark drawn as a grammar error",
        ),
        case(
            "fail",
            '<p><span class="miss">Teh</span></p>',
            ".miss { text-decoration: underline wavy red }",
            **MISSPELT,
            title="fails a custom mark drawn as a plain wavy underline",
        ),
        case(
            "no match",
            '<input type="password" aria-label="Key" spellcheck="false">',
            title="leaves out a password input with spellcheck off",
        ),
    ],
    "vault.skip-ink": [
        case(
            "pass", LINK, title="passes an underline that skips descenders by default"
        ),
        case(
            "fail",
            LINK,
            "a { text-decoration-skip-ink: none }",
            title="fails a link underline that never skips ink",
        ),
        case(
            "fail",
            "<p><u style='text-decoration-skip-ink: none'>gypsy</u></p>",
            title="fails an underline element that never skips ink #1037",
        ),
        case(
            "fail",
            "<div style='text-decoration: underline; text-decoration-skip-ink: none'>gypsy</div>",
            title="fails a styled underline on a div that never skips ink #1037",
        ),
        case(
            "pass",
            '<p lang="ja"><u>静かな部屋</u></p>',
            "u { text-decoration-skip-ink: all }",
            title="passes a Japanese underline that skips all ink",
        ),
        case(
            "fail",
            '<p lang="ja"><u>静かな部屋</u></p>',
            title="fails a Japanese underline left at the default #1037",
        ),
        case(
            "no match",
            P,
            "p { text-decoration-skip-ink: none }",
            title="leaves out text with no underline #1037",
        ),
    ],
    "vault.link-red-green": [
        case(
            "pass", LINK, "a { color: #b91c1c }", title="passes an underlined red link"
        ),
        case(
            "fail",
            LINK,
            "a { color: #b91c1c; text-decoration: none }",
            title="fails a red link with no underline",
        ),
        case(
            "fail",
            LINK,
            "p { color: #111 } a { color: #ef4444; text-decoration: none }",
            title="fails a bare red link standing 3 to 1 clear of its words",
        ),
        case(
            "fail",
            LINK,
            "a { color: #15803d; text-decoration: none }",
            title="fails a green link with no underline",
        ),
        case(
            "no match",
            LINK,
            "a { color: #1d4ed8; text-decoration: none }",
            title="leaves out a blue link with no underline",
        ),
    ],
    "vault.link-underline-weight": [
        case("pass", LINK, title="passes an underline at the default thickness"),
        case(
            "pass",
            LINK,
            "a { text-decoration-thickness: from-font }",
            title="passes the font's own underline thickness",
        ),
        case(
            "pass",
            LINK,
            "a { text-decoration-thickness: 2px }",
            title="passes an underline at 0.1 em thick",
        ),
        case(
            "fail",
            LINK,
            "a { text-decoration-thickness: 3px }",
            title="fails an underline over 0.1 em thick",
        ),
        case(
            "fail",
            LINK,
            "a { text-decoration-thickness: 0.5px }",
            title="fails an underline under 1 px thick",
        ),
        case(
            "fail",
            LINK,
            "a { text-decoration-style: dotted }",
            title="fails a dotted underline",
        ),
        case(
            "fail",
            LINK,
            "a { text-decoration-style: double }",
            title="fails a double underline",
        ),
        case(
            "pass",
            LINK,
            "a:hover { text-decoration-thickness: 9px }",
            title="passes a thick underline that shows only on hover",
        ),
        case(
            "no match",
            LINK,
            "a { text-decoration: none }",
            title="leaves out a link with no underline",
        ),
    ],
    "vault.link-underline-offset": [
        case(
            "pass",
            LINK,
            "a { text-underline-offset: 0.15em }",
            title="passes an underline 0.15 em below the baseline",
        ),
        case(
            "pass",
            LINK,
            "a { text-underline-position: from-font }",
            title="passes an underline placed where the font puts it",
        ),
        case(
            "fail",
            LINK,
            "a { text-underline-offset: 0.02em }",
            title="fails an underline offset under 0.1 em",
        ),
        case(
            "fail",
            LINK,
            "a { text-underline-offset: 0.4em }",
            title="fails an underline offset over 0.25 em",
        ),
        case(
            "no match",
            LINK,
            "a { text-decoration: none }",
            title="leaves out a link with no underline",
        ),
    ],
    "vault.text-stroke": [
        case(
            "pass",
            "<p>Sea</p>",
            "p { -webkit-text-stroke: 2px; paint-order: stroke fill }",
            title="passes an outlined paragraph painted stroke first",
        ),
        case(
            "fail",
            "<p>Sea</p>",
            "p { -webkit-text-stroke: 2px }",
            title="fails an outlined paragraph at the default paint order",
        ),
        case(
            "fail",
            "<div>Sea</div>",
            "div { -webkit-text-stroke: 2px }",
            title="fails an outlined div at the default paint order #1037",
        ),
        case(
            "fail",
            SVG_TEXT.format("stroke: red"),
            title="fails stroked SVG text at the default paint order #1037",
        ),
        case(
            "pass",
            SVG_TEXT.format("stroke: red; paint-order: stroke fill"),
            title="passes stroked SVG text painted stroke first #1037",
        ),
        case(
            "no match",
            SVG_TEXT.format("fill: red"),
            title="leaves out SVG text with a fill and no stroke",
        ),
        case("no match", P, title="leaves out page text with no outline"),
    ],
    "vault.ruby-position": [
        case("pass", RUBY.format(""), title="passes ruby at the default position"),
        case(
            "pass",
            RUBY.format(' style="writing-mode: vertical-rl"'),
            title="passes default ruby in vertical writing",
        ),
        case(
            "fail",
            RUBY.format(' style="ruby-position: under"'),
            title="fails ruby set under its base",
        ),
        case(
            "fail",
            "<p><ruby>漢<rt style='ruby-position: under'>kan</rt></ruby></p>",
            title="fails an annotation alone set under its base #1037",
        ),
        case("no match", P, title="leaves out a page with no ruby"),
    ],
    "vault.white-space": [
        case("pass", P, title="passes a paragraph with default collapsing"),
        case(
            "pass",
            p("white-space: pre-line"),
            title="passes a paragraph that keeps only line breaks",
        ),
        case(
            "pass",
            p("white-space: nowrap", "Sea"),
            title="passes a paragraph that only stops wrapping",
        ),
        case(
            "fail",
            p("white-space: pre-wrap"),
            title="fails a paragraph that preserves spaces and wraps",
        ),
        case(
            "fail",
            p("white-space: pre", "Sea", tag="h2"),
            title="fails a heading that preserves spaces",
        ),
        case(
            "fail",
            p("white-space: pre", "Sea", tag="blockquote"),
            title="fails a block quotation that preserves spaces",
        ),
        case(
            "fail",
            "<dl><dd style='white-space: pre'>Sea</dd></dl>",
            title="fails a definition that preserves spaces",
        ),
        case(
            "fail",
            cell("white-space: pre"),
            title="fails a table cell that preserves spaces",
        ),
        case(
            "fail",
            "<table><tr><th style='white-space: pre'>Sea</th></tr></table>",
            title="fails a table heading cell that preserves spaces #1037",
        ),
        case(
            "fail",
            listed("", "<div style='white-space: pre'>Sea</div>"),
            title="fails a block inside a list item that preserves spaces #1037",
        ),
        case(
            "fail",
            "<p>He said <q style='white-space: pre'>Sea</q></p>",
            title="fails an inline quotation that preserves spaces #1037",
        ),
        case(
            "pass",
            listed("", "<pre>  Sea</pre>"),
            title="passes a preformatted block inside a list item",
        ),
        case(
            "no match",
            "<pre>  Sea</pre>",
            title="leaves out a preformatted block on its own",
        ),
    ],
    "vault.rtl-sides": [
        case("pass", P, title="passes a paragraph with no side set"),
        case(
            "pass",
            p(
                "margin-inline-start: 20px; padding-inline-end: 8px; border-inline-start: 2px solid"
            ),
            title="passes sides set by logical properties",
        ),
        case(
            "pass",
            p("margin: 0 20px; padding: 4px 8px; border: 1px solid"),
            title="passes physical sides that match left and right",
        ),
        case(
            "fail",
            p("text-align: left"),
            title="fails text aligned to the physical left",
        ),
        case(
            "fail",
            p("text-align: right"),
            title="fails text aligned to the physical right",
        ),
        case(
            "fail",
            p("margin-left: 20px"),
            title="fails a margin on the physical left only #1037",
        ),
        case(
            "fail",
            p("padding: 0 24px 0 0"),
            title="fails padding on the physical right only #1037",
        ),
        case(
            "fail",
            '<div style="border-left: 4px solid">Sea</div>',
            title="fails a border on the physical left only #1037",
        ),
        case(
            "pass",
            p("text-align: left", attrs=' dir="ltr" lang="en"'),
            title="passes left alignment on text marked left to right #1037",
        ),
        case(
            "fail",
            p("", AR, attrs=' lang="ar"'),
            title="fails a right-to-left language with no dir #1037",
        ),
        case(
            "pass",
            p("", AR, attrs=' lang="ar" dir="rtl"'),
            title="passes a right-to-left language with dir set",
        ),
        case(
            "fail",
            p("direction: rtl", AR, attrs=' lang="ar"'),
            title="fails a direction set by CSS without dir #1037",
        ),
        case(
            "fail",
            f'<div dir="rtl" lang="ar"><p lang="en">{TALE}</p></div>',
            title="fails a left-to-right language that inherits right-to-left direction #1037",
        ),
        case(
            "pass",
            f'<div dir="rtl" lang="ar"><p lang="en" dir="ltr">{TALE}</p></div>',
            title="passes a left-to-right language given its own dir",
        ),
        case("no match", NONE, title="leaves out a page with no text"),
    ],
    "vault.rtl-images": [
        case("pass", PHOTO.format(""), title="passes an untransformed photograph"),
        case(
            "pass",
            PHOTO.format("transform: rotate(180deg)"),
            title="passes a photograph turned half round in the plane #1037",
        ),
        case(
            "fail",
            PHOTO.format("transform: scaleX(-1)"),
            title="fails a photograph flipped by a scale transform",
        ),
        case(
            "fail",
            PHOTO.format("transform: rotateY(180deg)"),
            title="fails a photograph flipped by a 3D rotation transform #1037",
        ),
        case(
            "fail",
            PHOTO.format("rotate: y 180deg"),
            title="fails a photograph flipped by the rotate property #1037",
        ),
        case(
            "fail",
            PHOTO.format("scale: -1 1"),
            title="fails a photograph flipped by the scale property #1037",
        ),
        case(
            "fail",
            PHOTO.format(""),
            "[dir=rtl] img { transform: scaleX(-1) }",
            title="fails a photograph mirrored by a right-to-left style rule",
        ),
        case(
            "fail",
            f'<figure style="scale: -1 1">{PHOTO.format("")}</figure>',
            title="fails a photograph inside a mirrored figure #1037",
        ),
        case(
            "fail",
            '<svg role="img" aria-label="Harbour" width="90" height="60" style="scale: -1 1">'
            '<path d="M0 0h9v9z"/></svg>',
            title="fails a mirrored svg that has a name #1037",
        ),
        case(
            "no match",
            CHEVRON.format("transform: scaleX(-1)"),
            title="leaves out a mirrored svg with no name #1037",
        ),
        case(
            "no match",
            '<img class="icon" alt="" width="16" height="16" style="scale: -1 1">',
            **ICON,
            title="leaves out a mirrored image declared an icon #1037",
        ),
        case("no match", P, title="leaves out a page with no art"),
    ],
}
