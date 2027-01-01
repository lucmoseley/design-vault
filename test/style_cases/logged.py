# #1037
from style_cases import case

OWNER = {"parts": {"owner-block": ".owner"}}
DARK_OWNER = (
    '<p>Rooms by the sea.</p><footer><a href="/a">Rooms</a>'
    '<div class="owner">Run by Acme Ltd</div></footer>'
)
OWNER_CSS = "body { background: #fff } .owner { background: #1a1a1a; color: #eee }"
HELD = (
    '<footer><div style="background: #1a1a1a; color: #eee"><a href="/a" style="color: #eee">'
    'Rooms</a><div class="owner" style="background: #1a1a1a">Run by Acme Ltd</div></div></footer>'
)
CARD = (
    '<div><p>Loft</p><footer style="background: #111; color: #eee">By Ann</footer></div>'
    '<footer><a href="/a">Rooms</a><div class="owner" style="background: #555; color: #fff">'
    "Run by Acme Ltd</div></footer>"
)
SHADOWED = "input, button { border: 0 solid; box-shadow: 0 0 0 1px #777 }"
FIELD = '<input aria-label="Name">'
GERMAN = (
    "Die Zimmer liegen wenige Schritte vom Hafen entfernt, mit Frühstück bis"
    " zum Mittag und einem Garten zum Sitzen bei gutem Wetter."
)
AT_48 = "p, div { font: 16px/1.5 monospace; width: 48ch; margin: 0 }"
TEXT = (
    "Quiet rooms a short walk from the harbour, with breakfast served until noon"
    " and a garden to sit in when the weather is kind, and a library of old books."
)
WRAPPED = '<ul><li><div class="t">%s</div></li></ul>'
NARROW = "body { font: 16px monospace } li { width: 50ch }"
STACK = "<ul><li><div>Loft</div><div>Sleeps two</div><div>Sea side</div></li></ul>"

BAND = '<section style="background: #eee">Sea side</section>'

CASES = {
    "vault.ground-step": [
        case(
            "fail",
            '<footer style="background: #1a1a1a; color: #eee">Rooms</footer>',
            "body { background: #fff }",
            title="fails a dark footer grey far past the span from a white page #1037",
        ),
        case(
            "pass",
            BAND + DARK_OWNER,
            OWNER_CSS,
            **OWNER,
            title="passes a declared dark owner block under a light band #1037",
        ),
        case(
            "pass",
            BAND
            + '<footer><a href="/a">Rooms</a><div style="background: #1a1a1a; color: #eee">'
            '<div class="owner">Run by Acme Ltd</div></div></footer>',
            "body { background: #fff }",
            **OWNER,
            title="passes a dark wrapper holding only the declared owner block #1037",
        ),
        case(
            "fail",
            DARK_OWNER,
            OWNER_CSS,
            title="fails the same dark box where no owner block is declared",
        ),
        case(
            "no match",
            "<p>Rooms by the sea.</p>",
            title="leaves out a page with no neighbouring grey grounds",
        ),
    ],
    "vault.footer-ground": [
        case(
            "fail",
            '<footer style="background: #1a1a1a"><div style="background: #fff">'
            '<a href="/a">Rooms</a> <a href="/b">Food</a></div>'
            '<div class="owner" style="background: #1a1a1a; color: #eee">'
            "Run by Acme Ltd</div></footer>",
            "body { background: #fff } footer > div:first-child { height: 20px } "
            "footer { padding: 60px 0 }",
            **OWNER,
            title="fails an owner block on the footer's own dark fill below a white link strip #1037",
        ),
        case(
            "fail",
            HELD,
            **OWNER,
            title="fails an owner block no darker than the dark box that holds it #1037",
        ),
        case(
            "pass",
            CARD,
            "body { background: #fff }",
            **OWNER,
            title="passes an owner block judged against the page footer rather than a card's darker one #1037",
        ),
        case(
            "no match",
            "<footer><a href='/a'>Rooms</a></footer>",
            **OWNER,
            title="leaves out a footer with no declared owner block",
        ),
    ],
    "vault.forced-colour-edges": [
        case(
            "fail",
            FIELD + "<button>Go</button>",
            SHADOWED,
            title="fails a field and button edged by a shadow over a zero width border",
        ),
        case(
            "pass",
            FIELD,
            "input { border: 0; outline: 1px solid #777; box-shadow: 0 0 0 1px #777 }",
            title="passes a field whose shadow is backed by an outline #1037",
        ),
        case(
            "pass",
            FIELD,
            "input { border: 0; border-bottom: 1px solid #777 }",
            title="passes a field drawing only its underline #1037",
        ),
        case(
            "no match",
            "<p>Prose</p>",
            title="leaves out a page with no form control or button",
        ),
    ],
    "vault.hyphens-body": [
        case(
            "fail",
            f'<p lang="de">{GERMAN}</p>',
            AT_48,
            title="fails unhyphenated German body text under 50 characters a line #1037",
        ),
        case(
            "fail",
            f'<ul lang="de"><li><div>{GERMAN}</div></li></ul>',
            AT_48,
            title="fails an unhyphenated German list item under 50 characters a line #1037",
        ),
        case(
            "pass",
            f'<p lang="de">{GERMAN}</p>',
            AT_48 + " p { hyphens: auto }",
            title="passes hyphenated German body text under 50 characters a line with lang declared #1037",
        ),
        case(
            "pass",
            f"<p>{TEXT}</p>",
            AT_48,
            title="passes unhyphenated body text at a normal measure outside the long word languages #1037",
        ),
        case(
            "pass",
            WRAPPED % TEXT,
            "body { font: 16px monospace } li { width: 30ch; hyphens: manual }"
            " .t { hyphens: auto }",
            title="passes a narrow list item hyphenated by the block that sets its text #1037",
        ),
        case(
            "fail",
            WRAPPED % TEXT,
            "body { font: 16px monospace } li { width: 30ch; hyphens: auto }"
            " .t { hyphens: manual }",
            title="fails a narrow list item whose text block turns hyphenation off #1037",
        ),
        case(
            "no match", "<h2>Rooms</h2>", title="leaves out a page with only a heading"
        ),
    ],
    "vault.type-leading": [
        case(
            "pass",
            WRAPPED % TEXT,
            NARROW + " li { line-height: 1 } .t { line-height: 1.5 }",
            title="passes list item leading read from the block that sets its text over a tight item #1037",
        ),
        case(
            "fail",
            WRAPPED % TEXT,
            NARROW + " li { line-height: 1.5 } .t { line-height: 1.1 }",
            title="fails tight leading on the block that sets a list item's text #1037",
        ),
        case(
            "no match",
            '<img alt="" width="9" height="9">',
            title="leaves out a page with no text",
        ),
    ],
    "vault.centred-text": [
        case(
            "pass",
            WRAPPED % "Quiet rooms",
            "li { text-align: left } .t { text-align: center }",
            title="passes a short centred phrase in a block inside a left aligned list item #1037",
        ),
        case(
            "fail",
            WRAPPED % TEXT,
            "li { width: 120px } .t { text-align: center }",
            title="fails a long centred passage in a block inside a list item #1037",
        ),
        case(
            "pass",
            STACK,
            "li { text-align: center }",
            title="passes centred list items stacking short blocks of one line each",
        ),
        case(
            "no match",
            f"<p>{TEXT}</p>",
            title="leaves out running text that is not centred",
        ),
    ],
}
