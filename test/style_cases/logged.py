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
        ),
        case("pass", BAND + DARK_OWNER, OWNER_CSS, **OWNER),
        case(
            "pass",
            BAND
            + '<footer><a href="/a">Rooms</a><div style="background: #1a1a1a; color: #eee">'
            '<div class="owner">Run by Acme Ltd</div></div></footer>',
            "body { background: #fff }",
            **OWNER,
        ),
        case("fail", DARK_OWNER, OWNER_CSS),
        case("no match", "<p>Rooms by the sea.</p>"),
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
        ),
        case("fail", HELD, **OWNER),
        case("pass", CARD, "body { background: #fff }", **OWNER),
        case("no match", "<footer><a href='/a'>Rooms</a></footer>", **OWNER),
    ],
    "vault.forced-colour-edges": [
        case("fail", FIELD + "<button>Go</button>", SHADOWED),
        case(
            "pass",
            FIELD,
            "input { border: 0; outline: 1px solid #777; box-shadow: 0 0 0 1px #777 }",
        ),
        case("pass", FIELD, "input { border: 0; border-bottom: 1px solid #777 }"),
        case("no match", "<p>Prose</p>"),
    ],
    "vault.hyphens-body": [
        case("fail", f'<p lang="de">{GERMAN}</p>', AT_48),
        case("fail", f'<ul lang="de"><li><div>{GERMAN}</div></li></ul>', AT_48),
        case("pass", f'<p lang="de">{GERMAN}</p>', AT_48 + " p { hyphens: auto }"),
        case("pass", f"<p>{TEXT}</p>", AT_48),
        case(
            "pass",
            WRAPPED % TEXT,
            "body { font: 16px monospace } li { width: 30ch; hyphens: manual }"
            " .t { hyphens: auto }",
        ),
        case(
            "fail",
            WRAPPED % TEXT,
            "body { font: 16px monospace } li { width: 30ch; hyphens: auto }"
            " .t { hyphens: manual }",
        ),
        case("no match", "<h2>Rooms</h2>"),
    ],
    "vault.type-leading": [
        case(
            "pass",
            WRAPPED % TEXT,
            NARROW + " li { line-height: 1 } .t { line-height: 1.5 }",
        ),
        case(
            "fail",
            WRAPPED % TEXT,
            NARROW + " li { line-height: 1.5 } .t { line-height: 1.1 }",
        ),
        case("no match", '<img alt="" width="9" height="9">'),
    ],
    "vault.centred-text": [
        case(
            "pass",
            WRAPPED % "Quiet rooms",
            "li { text-align: left } .t { text-align: center }",
        ),
        case("fail", WRAPPED % TEXT, "li { width: 120px } .t { text-align: center }"),
        case("pass", STACK, "li { text-align: center }"),
        case("no match", f"<p>{TEXT}</p>"),
    ],
}
