from style_cases import case

PHOTO = "url(data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7)"
HERO = f".hero {{ height: 240px; padding: 40px; background-image: {PHOTO} }} "
OVER = '<div class="hero">%s</div>'
TAG = {"parts": {"tag": ".tag"}}
PIXEL = {"parts": {"pixel-image": ".px"}}
LINK = OVER % '<a href="/a">Rooms</a>'
PLATE = (
    HERO
    + ".hero { position: relative } a { position: relative; color: #000 } .plate { position: absolute; inset: 0; %s }"
)
SCRIM = (
    HERO
    + ".hero { position: relative } a { position: relative; color: #000 } %s { content: ''; position: absolute; %s; background: #fff }"
)
DOT = '<img class="px" alt="" width="64" height="64" src="data:image/gif;base64,R0lGODlhAQABAAAAACw=">'
ROWS = "<table><thead><tr><th>Room</th><th>Price</th></tr></thead><tbody>%s</tbody></table>"
ROW = '<tr%s><th scope="row">Loft</th><td>24</td></tr>'
STRIPED = ROWS % (ROW % "" + ROW % ' class="odd"')
DARK = "body { background: #111; color: #eee } "
STACK = "table, tbody, tr, th, td { display: block } "
LABELLED = "<table><tbody><tr><th scope='row'>Garden</th><td>Price 24</td></tr></tbody></table>"
TABLE = "<table><tbody><tr><td>Garden</td><td>24</td></tr></tbody></table>"
PILL = '<span class="tag">New</span>'
PILL_CSS = (
    ".tag { display: inline-block; height: 24px; line-height: 24px; padding: 0 8px; "
)
LONG = "td { height: 1500px } "
HEADED = "<table><thead><tr><th>Room</th></tr></thead><tbody><tr><td>Loft</td></tr></tbody></table>"
HEADLESS = "<table><tbody><tr><th>Room</th></tr><tr><td>Loft</td></tr></tbody></table>"
CALM = {"brief": {"energy": "calm"}}
APP = {"brief": {"kind": "app"}}
SITE = {"brief": {"kind": "site"}}
PROSE = "<p>Quiet rooms a short walk from the harbour.</p>"
TITLED = "<h1>Rooms by the sea</h1><h2>The loft</h2>" + PROSE
NOTHING = '<img alt="" width="9" height="9">'


def sized(*sizes):
    return "".join(f'<p style="font-size: {s}px">Quiet rooms here</p>' for s in sizes)


CASES = {
    "vault.edge-over-image": [
        case(
            "pass", OVER % "<button>Book</button>", HERO + "button { background: #fff }"
        ),
        case(
            "fail",
            OVER % "<button>Book</button>",
            HERO + "button { background: none; border: 1px solid #fff }",
        ),
        case(
            "fail",
            OVER % "<button>Book</button>",
            HERO + "button { background: none; border: 0; box-shadow: 0 0 8px #000 }",
        ),
        case("fail", OVER % '<a href="/a">Rooms</a>', HERO),
        case(
            "pass",
            OVER % '<div class="plate"><a href="/a">Rooms</a></div>',
            HERO + ".plate { background: #fff }",
        ),
        case(
            "pass",
            '<div class="page"><div class="hero"><div class="plate"><button>Book</button></div>'
            "</div></div>",
            HERO + ".plate { background: rgb(255 255 255 / 0.95) }"
            " button { background: none } .page { background: #fff }",
        ),
        case(
            "fail",
            '<div style="position: relative; background: #fff"><img alt="" style="width: 300px;'
            f' height: 200px; display: block" src="{PHOTO[4:-1]}">'
            '<a href="/a" style="position: absolute; top: 40px; left: 40px">Rooms</a></div>',
        ),
        case("fail", OVER % '<span class="tag">New</span>', HERO, **TAG),
        case(
            "pass",
            OVER % '<span class="tag">New</span>',
            HERO + ".tag { background: #fff }",
            **TAG,
        ),
        case("no match", "<button>Book</button>"),
        case(
            "pass",
            OVER % '<span class="plate"></span><a href="/a">Rooms</a>',
            HERO
            + ".hero { position: relative } a { position: relative; color: #000 } .plate { position: absolute; left: 0; top: 0; width: 240px; height: 120px; background: #fff }",
        ),
        case(
            "fail",
            OVER % '<span class="plate"></span><a href="/a">Rooms</a>',
            HERO
            + ".hero { position: relative } a { position: relative; color: #000 } .plate { position: absolute; left: 0; top: 0; width: 240px; height: 120px; background: rgb(255 255 255 / 0.1) }",
        ),
        case(
            "pass",
            OVER % "<button>Book</button>",
            HERO
            + "button { border: 0; color: #000; background: linear-gradient(#fff, #eee) }",
        ),
        case(
            "fail",
            OVER % "<button>Book</button>",
            HERO
            + "button { border: 0; color: #000; background: linear-gradient(#fff, #000) }",
        ),
        case(
            "fail",
            OVER % "<button>Book</button>",
            HERO
            + "button { border: 0; color: #000; background: linear-gradient(#fff, transparent) }",
        ),
        case(
            "fail",
            OVER % '<button aria-label="Save"></button>',
            HERO
            + "button { width: 44px; height: 44px; border: 0; background: linear-gradient(#fff, transparent) }",
        ),
        case(
            "pass",
            OVER % '<a href="/a" style="color: #000">Rooms</a>',
            HERO
            + f".hero {{ background-image: linear-gradient(#fff, #fff), {PHOTO} }}",
        ),
        case(
            "fail",
            OVER % '<span class="plate"></span><a href="/a">Rooms</a>',
            PLATE % "background: #fff; opacity: 0.1",
        ),
        case(
            "pass",
            OVER % '<span class="plate"></span><a href="/a">Rooms</a>',
            PLATE % "background: #fff; pointer-events: none",
        ),
        case("pass", LINK, SCRIM % (".hero::before", "inset: 0")),
        case(
            "fail",
            LINK,
            SCRIM % (".hero::before", "left: 0; top: 0; width: 4px; height: 4px"),
        ),
        case(
            "pass",
            LINK,
            SCRIM % ("a::before", "inset: -8px; z-index: -1") + " a { z-index: 0 }",
        ),
        case(
            "pass",
            OVER
            % f'<img alt="" src="{PHOTO[4:-1]}" style="position: absolute; inset: 0; width: 100%; height: 100%"><a href="/a" style="position: relative; color: #000">Rooms</a>',
            HERO.replace(PHOTO, "none")
            + ".hero { position: relative } .hero::after { content: ''; position: absolute; inset: 0; background: #fff }",
        ),
        case(
            "fail",
            LINK,
            HERO
            + "a { color: #000; background: linear-gradient(#fff, #fff) no-repeat 0 100% / 100% 2px }",
        ),
        case(
            "fail",
            LINK,
            HERO
            + "a { color: #000; background: linear-gradient(#fff, #eee); background-clip: text }",
        ),
    ],
    "vault.image-scaling": [
        case("pass", DOT, ".px { image-rendering: pixelated }", **PIXEL),
        case(
            "pass",
            f'<div class="px">{DOT}</div>',
            ".px { image-rendering: pixelated }",
            **PIXEL,
        ),
        case("fail", DOT, **PIXEL),
        case("fail", DOT, ".px { image-rendering: crisp-edges }", **PIXEL),
        case(
            "fail",
            DOT + DOT.replace("px", "px soft"),
            ".px:not(.soft) { image-rendering: pixelated }",
            **PIXEL,
        ),
        case("no match", DOT),
    ],
    "vault.zebra-tint": [
        case("pass", STRIPED, ".odd { background: #f2f2f2 }"),
        case("fail", STRIPED, ".odd { background: #ccc }"),
        case("fail", STRIPED, ".odd td { background: #ccc }"),
        case("fail", STRIPED, ".odd th { background: #ccc }"),
        case("pass", STRIPED, DARK + ".odd { background: #2a2a2a }"),
        case("fail", STRIPED, DARK + ".odd { background: #555 }"),
        case(
            "no match",
            ROWS % (ROW % ' aria-selected="true"'),
            "tbody tr { background: #999 }",
        ),
        case("no match", STRIPED, "thead tr { background: #999 }"),
    ],
    "vault.full-height": [
        case("pass", "<main>Rooms</main>", "main { min-height: 100dvh }"),
        case("fail", "<main>Rooms</main>", "html { min-height: 100vh }"),
        case("fail", "<main>Rooms</main>", "body { min-height: 100vh }"),
        case("no match", "<main>Rooms</main>"),
    ],
    "vault.table-text-narrow": [
        case("pass", TABLE, "td { font-size: 16px }"),
        case("pass", TABLE, "td { font-size: 14px }"),
        case("pass", TABLE, "td { font-size: 16px; font-stretch: 75% }"),
        case("fail", TABLE, "td { font-size: 14px; font-stretch: 75% }"),
        case(
            "fail", TABLE, "td { font-size: 14px; font-variation-settings: 'wdth' 75 }"
        ),
        case(
            "pass", TABLE, "td { font-size: 14px; font-variation-settings: 'wdth' 100 }"
        ),
        case(
            "fail",
            TABLE,
            "td { font-size: 14px; font-family: 'Roboto Condensed', sans-serif }",
        ),
        case("fail", TABLE, "td { font-size: 13px }"),
        case("pass", TABLE, "@media (min-width: 900px) { td { font-size: 13px } }"),
        case("no match", PROSE),
    ],
    "vault.stacked-row-header": [
        case("pass", LABELLED, STACK),
        case("fail", TABLE, STACK),
        case("fail", LABELLED.replace(" scope='row'", ""), STACK),
        case("fail", TABLE, "td { display: block }"),
        case(
            "pass",
            "<table><thead><tr><th scope='col'>Room</th></tr></thead><tbody><tr>"
            "<th scope='row'>Garden</th></tr></tbody></table>",
            STACK,
        ),
        case("no match", TABLE),
        case("no match", TABLE, "td:first-child { display: flex }"),
    ],
    "vault.tag-shape": [
        case("pass", PILL, PILL_CSS + "border-radius: 999px }", **TAG),
        case("pass", PILL, PILL_CSS + "border-radius: 12px }", **TAG),
        case("pass", PILL, PILL_CSS + "border-radius: 50% }", **TAG),
        case("fail", PILL, PILL_CSS + "border-radius: 11px }", **TAG),
        case("fail", PILL, PILL_CSS + "border-radius: 99px 0 0 99px }", **TAG),
        case(
            "pass",
            PILL,
            PILL_CSS
            + "border-radius: 99px } @media (min-width: 900px) { .tag { border-radius: 0 } }",
            **TAG,
        ),
        case("no match", PILL),
    ],
    "vault.table-print-header": [
        case("pass", HEADED, LONG),
        case("pass", HEADED, LONG + "@media screen { thead { display: none } }"),
        case("fail", HEADLESS, LONG),
        case("fail", HEADED.replace("<tr><th>Room</th></tr>", ""), LONG),
        case(
            "fail", HEADED, LONG + "@media print { thead { display: table-row-group } }"
        ),
        case("no match", HEADLESS),
        case(
            "no match", HEADLESS.replace("<table>", '<table role="presentation">'), LONG
        ),
        case("no match", PROSE),
        case("no match", HEADED, "@media print { thead { display: table-row-group } }"),
    ],
    "vault.spacing-step": [
        case("pass", "<p>Rooms</p>", "p { padding: 12px 6px; margin: 16px 0; }"),
        case(
            "pass",
            "<div><p>A</p></div>",
            "div { display: grid; gap: 2px } p { margin: -4px 0 0 }",
        ),
        case("pass", "<p>Rooms</p>", "p { width: 101px; margin: 0 auto; padding: 0 }"),
        case(
            "pass",
            '<div style="display: flex; flex-direction: column; height: 101px"><p>A</p></div>',
            "p { margin: auto 0 0 }",
        ),
        case("fail", "<p>Rooms</p>", "p { padding-bottom: 10px }"),
        case("fail", "<p>Rooms</p>", "p { padding-right: 5px }"),
        case("fail", "<p>Rooms</p>", "p { margin-bottom: 18px }"),
        case("fail", "<p>Rooms</p>", "p { margin-left: -10px }"),
        case("fail", "<p>Rooms</p>", "p { margin-right: 7px }"),
        case("fail", "<p>Rooms</p>", "body { padding: 5px }"),
        case("no match", "<p>Rooms</p>"),
    ],
    "vault.calm-colour-share": [
        case(
            "pass",
            '<div style="height: 20px; background: #c00"></div><div style="height: 1000px"></div>',
            **CALM,
        ),
        case("pass", '<div style="height: 600px; background: #f3f2f0"></div>', **CALM),
        case("fail", '<div style="height: 600px; background: #c00"></div>', **CALM),
        case(
            "no match",
            '<div style="height: 600px; background: #c00"></div>',
            brief={"energy": "bold"},
        ),
    ],
    "vault.size-count": [
        case("pass", sized(14, 16, 20, 24, 32)),
        case("fail", sized(12, 14, 16, 20, 24, 32)),
        case("no match", NOTHING),
    ],
    "vault.heading-sizes": [
        case("pass", TITLED),
        case("fail", "<h2>Rooms</h2><h3 style='font-size: 40px'>The loft</h3>" + PROSE),
        case("no match", PROSE),
    ],
    "vault.size-ceiling": [
        case("pass", sized(96)),
        case("fail", sized(97)),
        case("no match", NOTHING),
    ],
    "vault.size-span": [
        case("pass", sized(16, 160)),
        case("fail", sized(16, 170)),
        case("no match", NOTHING),
    ],
    "vault.body-width-size": [
        case("pass", PROSE),
        case("fail", PROSE, "@media (min-width: 900px) { p { font-size: 22px } }"),
        case("no match", NOTHING),
    ],
    "vault.heading-narrow": [
        case(
            "pass",
            TITLED,
            "@media (max-width: 640px) { h1 { font-size: 22px } h2 { font-size: 20px } }",
        ),
        case("fail", TITLED, **SITE),
        case("no match", TITLED, **APP),
        case("not judged", TITLED),
        case("no match", PROSE),
    ],
}
