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
            "pass",
            OVER % "<button>Book</button>",
            HERO + "button { background: #fff }",
            title="passes a button with a solid fill over a photo",
        ),
        case(
            "fail",
            OVER % "<button>Book</button>",
            HERO + "button { background: none; border: 1px solid #fff }",
            title="fails a button held by a hairline border alone",
        ),
        case(
            "fail",
            OVER % "<button>Book</button>",
            HERO + "button { background: none; border: 0; box-shadow: 0 0 8px #000 }",
            title="fails a button held by a shadow alone",
        ),
        case(
            "fail",
            OVER % '<a href="/a">Rooms</a>',
            HERO,
            title="fails a bare link on a photo",
        ),
        case(
            "pass",
            OVER % '<div class="plate"><a href="/a">Rooms</a></div>',
            HERO + ".plate { background: #fff }",
            title="passes a link on a wrapper's solid plate #1037",
        ),
        case(
            "pass",
            '<div class="page"><div class="hero"><div class="plate"><button>Book</button></div>'
            "</div></div>",
            HERO + ".plate { background: rgb(255 255 255 / 0.95) }"
            " button { background: none } .page { background: #fff }",
            title="passes a near-solid plate between a button and the photo #1037",
        ),
        case(
            "fail",
            '<div style="position: relative; background: #fff"><img alt="" style="width: 300px;'
            f' height: 200px; display: block" src="{PHOTO[4:-1]}">'
            '<a href="/a" style="position: absolute; top: 40px; left: 40px">Rooms</a></div>',
            title="fails a link over an img photo despite a white fill beneath the photo",
        ),
        case(
            "fail",
            OVER % '<span class="tag">New</span>',
            HERO,
            **TAG,
            title="fails a bare tag on a photo #1037",
        ),
        case(
            "pass",
            OVER % '<span class="tag">New</span>',
            HERO + ".tag { background: #fff }",
            **TAG,
            title="passes a filled tag on a photo #1037",
        ),
        case(
            "no match",
            "<button>Book</button>",
            title="leaves out a button that is over no image",
        ),
        case(
            "pass",
            OVER % '<span class="plate"></span><a href="/a">Rooms</a>',
            HERO
            + ".hero { position: relative } a { position: relative; color: #000 } .plate { position: absolute; left: 0; top: 0; width: 240px; height: 120px; background: #fff }",
            title="passes a positioned sibling plate painted under a link #1059",
        ),
        case(
            "fail",
            OVER % '<span class="plate"></span><a href="/a">Rooms</a>',
            HERO
            + ".hero { position: relative } a { position: relative; color: #000 } .plate { position: absolute; left: 0; top: 0; width: 240px; height: 120px; background: rgb(255 255 255 / 0.1) }",
            title="fails a sibling plate too faint to hold contrast #1059",
        ),
        case(
            "pass",
            OVER % "<button>Book</button>",
            HERO
            + "button { border: 0; color: #000; background: linear-gradient(#fff, #eee) }",
            title="passes a gradient fill whose every stop holds contrast #1059",
        ),
        case(
            "fail",
            OVER % "<button>Book</button>",
            HERO
            + "button { border: 0; color: #000; background: linear-gradient(#fff, #000) }",
            title="fails a gradient fill with one stop too dark for the text #1059",
        ),
        case(
            "fail",
            OVER % "<button>Book</button>",
            HERO
            + "button { border: 0; color: #000; background: linear-gradient(#fff, transparent) }",
            title="fails a gradient fill that fades to transparent behind text #1059",
        ),
        case(
            "fail",
            OVER % '<button aria-label="Save"></button>',
            HERO
            + "button { width: 44px; height: 44px; border: 0; background: linear-gradient(#fff, transparent) }",
            title="fails an icon-only button on a fill that fades to nothing #1059",
        ),
        case(
            "pass",
            OVER % '<a href="/a" style="color: #000">Rooms</a>',
            HERO
            + f".hero {{ background-image: linear-gradient(#fff, #fff), {PHOTO} }}",
            title="passes a covering gradient layered above the photo #1059",
        ),
        case(
            "fail",
            OVER % '<span class="plate"></span><a href="/a">Rooms</a>',
            PLATE % "background: #fff; opacity: 0.1",
            title="fails a sibling plate faded by its opacity #1059",
        ),
        case(
            "pass",
            OVER % '<span class="plate"></span><a href="/a">Rooms</a>',
            PLATE % "background: #fff; pointer-events: none",
            title="passes a sibling plate that ignores pointer events #1059",
        ),
        case(
            "pass",
            LINK,
            SCRIM % (".hero::before", "inset: 0"),
            title="passes a pseudo-element scrim covering the whole hero #1059",
        ),
        case(
            "fail",
            LINK,
            SCRIM % (".hero::before", "left: 0; top: 0; width: 4px; height: 4px"),
            title="fails a pseudo-element patch that misses the link's centre #1059",
        ),
        case(
            "pass",
            LINK,
            SCRIM % ("a::before", "inset: -8px; z-index: -1") + " a { z-index: 0 }",
            title="passes a pseudo-element plate drawn behind the link #1059",
        ),
        case(
            "pass",
            OVER
            % f'<img alt="" src="{PHOTO[4:-1]}" style="position: absolute; inset: 0; width: 100%; height: 100%"><a href="/a" style="position: relative; color: #000">Rooms</a>',
            HERO.replace(PHOTO, "none")
            + ".hero { position: relative } .hero::after { content: ''; position: absolute; inset: 0; background: #fff }",
            title="passes a pseudo-element overlay painted over an img photo #1059",
        ),
        case(
            "fail",
            LINK,
            HERO
            + "a { color: #000; background: linear-gradient(#fff, #fff) no-repeat 0 100% / 100% 2px }",
            title="fails a gradient drawn only as an underline #1059",
        ),
        case(
            "fail",
            LINK,
            HERO
            + "a { color: #000; background: linear-gradient(#fff, #eee); background-clip: text }",
            title="fails a gradient clipped to the text #1059",
        ),
    ],
    "vault.image-scaling": [
        case(
            "pass",
            DOT,
            ".px { image-rendering: pixelated }",
            **PIXEL,
            title="passes a declared pixel image set to pixelated",
        ),
        case(
            "pass",
            f'<div class="px">{DOT}</div>',
            ".px { image-rendering: pixelated }",
            **PIXEL,
            title="passes a pixelated image inside a declared wrapper",
        ),
        case("fail", DOT, **PIXEL, title="fails a pixel image left to smooth scaling"),
        case(
            "fail",
            DOT,
            ".px { image-rendering: crisp-edges }",
            **PIXEL,
            title="fails a pixel image set to crisp-edges",
        ),
        case(
            "fail",
            DOT + DOT.replace("px", "px soft"),
            ".px:not(.soft) { image-rendering: pixelated }",
            **PIXEL,
            title="fails one smooth image among the declared pixel images",
        ),
        case("no match", DOT, title="leaves out an image not declared as pixel art"),
    ],
    "vault.zebra-tint": [
        case(
            "pass",
            STRIPED,
            ".odd { background: #f2f2f2 }",
            title="passes a faint stripe on a light ground",
        ),
        case(
            "fail",
            STRIPED,
            ".odd { background: #ccc }",
            title="fails a row stripe too strong for a light ground",
        ),
        case(
            "fail",
            STRIPED,
            ".odd td { background: #ccc }",
            title="fails a strong stripe painted on data cells",
        ),
        case(
            "fail",
            STRIPED,
            ".odd th { background: #ccc }",
            title="fails a strong stripe painted on row header cells #1037",
        ),
        case(
            "pass",
            STRIPED,
            DARK + ".odd { background: #2a2a2a }",
            title="passes a faint stripe on a dark ground",
        ),
        case(
            "fail",
            STRIPED,
            DARK + ".odd { background: #555 }",
            title="fails a stripe too strong for a dark ground",
        ),
        case(
            "no match",
            ROWS % (ROW % ' aria-selected="true"'),
            "tbody tr { background: #999 }",
            title="leaves out the fill of a selected row",
        ),
        case(
            "no match",
            STRIPED,
            "thead tr { background: #999 }",
            title="leaves out the fill of a head row",
        ),
    ],
    "vault.full-height": [
        case(
            "pass",
            "<main>Rooms</main>",
            "main { min-height: 100dvh }",
            title="passes a minimum height in dvh",
        ),
        case(
            "fail",
            "<main>Rooms</main>",
            "html { min-height: 100vh }",
            title="fails a 100vh minimum height on the root element #1037",
        ),
        case(
            "fail",
            "<main>Rooms</main>",
            "body { min-height: 100vh }",
            title="fails a 100vh minimum height on the body",
        ),
        case(
            "no match",
            "<main>Rooms</main>",
            title="leaves out a section not sized to the viewport",
        ),
    ],
    "vault.table-text-narrow": [
        case(
            "pass",
            TABLE,
            "td { font-size: 16px }",
            title="passes table text at its usual size and width",
        ),
        case(
            "pass",
            TABLE,
            "td { font-size: 14px }",
            title="passes table text made smaller at normal width",
        ),
        case(
            "pass",
            TABLE,
            "td { font-size: 16px; font-stretch: 75% }",
            title="passes table text condensed at its usual size",
        ),
        case(
            "fail",
            TABLE,
            "td { font-size: 14px; font-stretch: 75% }",
            title="fails table text both smaller and condensed by font-stretch",
        ),
        case(
            "fail",
            TABLE,
            "td { font-size: 14px; font-variation-settings: 'wdth' 75 }",
            title="fails table text both smaller and condensed by a width axis #1037",
        ),
        case(
            "pass",
            TABLE,
            "td { font-size: 14px; font-variation-settings: 'wdth' 100 }",
            title="passes smaller table text with its width axis at normal",
        ),
        case(
            "fail",
            TABLE,
            "td { font-size: 14px; font-family: 'Roboto Condensed', sans-serif }",
            title="fails smaller table text in a condensed family #1037",
        ),
        case(
            "fail",
            TABLE,
            "td { font-size: 13px }",
            title="fails table text under the dense floor of 14px",
        ),
        case(
            "pass",
            TABLE,
            "@media (min-width: 900px) { td { font-size: 13px } }",
            title="passes a size under the floor applied only at desktop width",
        ),
        case("no match", PROSE, title="leaves out a page with no table"),
    ],
    "vault.stacked-row-header": [
        case(
            "pass",
            LABELLED,
            STACK,
            title="passes a stacked row opening on its row header",
        ),
        case("fail", TABLE, STACK, title="fails a stacked row opening on a data cell"),
        case(
            "fail",
            LABELLED.replace(" scope='row'", ""),
            STACK,
            title="fails a stacked row header with no row scope",
        ),
        case(
            "fail",
            TABLE,
            "td { display: block }",
            title="fails cells stacked inside rows not themselves restyled #1037",
        ),
        case(
            "pass",
            "<table><thead><tr><th scope='col'>Room</th></tr></thead><tbody><tr>"
            "<th scope='row'>Garden</th></tr></tbody></table>",
            STACK,
            title="passes a stacked table whose head row holds column headers #1037",
        ),
        case("no match", TABLE, title="leaves out a table that is not stacked"),
        case(
            "no match",
            TABLE,
            "td:first-child { display: flex }",
            title="leaves out a first cell made flex in an unstacked row",
        ),
    ],
    "vault.tag-shape": [
        case(
            "pass",
            PILL,
            PILL_CSS + "border-radius: 999px }",
            **TAG,
            title="passes a pill radius far over half the height",
        ),
        case(
            "pass",
            PILL,
            PILL_CSS + "border-radius: 12px }",
            **TAG,
            title="passes a radius of exactly half the height",
        ),
        case(
            "pass",
            PILL,
            PILL_CSS + "border-radius: 50% }",
            **TAG,
            title="passes a radius of 50 per cent #1037",
        ),
        case(
            "fail",
            PILL,
            PILL_CSS + "border-radius: 11px }",
            **TAG,
            title="fails a radius just under half the height",
        ),
        case(
            "fail",
            PILL,
            PILL_CSS + "border-radius: 99px 0 0 99px }",
            **TAG,
            title="fails a tag rounded on one side only #1037",
        ),
        case(
            "pass",
            PILL,
            PILL_CSS
            + "border-radius: 99px } @media (min-width: 900px) { .tag { border-radius: 0 } }",
            **TAG,
            title="passes a tag squared only at desktop width",
        ),
        case("no match", PILL, title="leaves out an element not declared as a tag"),
    ],
    "vault.table-print-header": [
        case(
            "pass",
            HEADED,
            LONG,
            title="passes a long table with its header row in thead",
        ),
        case(
            "pass",
            HEADED,
            LONG + "@media screen { thead { display: none } }",
            title="passes a thead hidden on screen alone",
        ),
        case(
            "fail",
            HEADLESS,
            LONG,
            title="fails a long table whose header row sits in the body",
        ),
        case(
            "fail",
            HEADED.replace("<tr><th>Room</th></tr>", ""),
            LONG,
            title="fails a long table with an empty thead #1037",
        ),
        case(
            "fail",
            HEADED,
            LONG + "@media print { thead { display: table-row-group } }",
            title="fails a thead that stops repeating in print",
        ),
        case(
            "no match",
            HEADLESS,
            title="leaves out a headless table too short to break across pages #1037",
        ),
        case(
            "no match",
            HEADLESS.replace("<table>", '<table role="presentation">'),
            LONG,
            title="leaves out a long layout table #1037",
        ),
        case("no match", PROSE, title="leaves out a page with no data table #1037"),
        case(
            "no match",
            HEADED,
            "@media print { thead { display: table-row-group } }",
            title="leaves out a short table whose thead stops repeating in print #1059",
        ),
    ],
    "vault.spacing-step": [
        case(
            "pass",
            "<p>Rooms</p>",
            "p { padding: 12px 6px; margin: 16px 0; }",
            title="passes spaces on the 4px and 2px steps",
        ),
        case(
            "pass",
            "<div><p>A</p></div>",
            "div { display: grid; gap: 2px } p { margin: -4px 0 0 }",
            title="passes a small gap and a negative margin on the step",
        ),
        case(
            "pass",
            "<p>Rooms</p>",
            "p { width: 101px; margin: 0 auto; padding: 0 }",
            title="passes a horizontal auto margin on an odd width",
        ),
        case(
            "pass",
            '<div style="display: flex; flex-direction: column; height: 101px"><p>A</p></div>',
            "p { margin: auto 0 0 }",
            title="passes a vertical auto margin that takes up free space #1037",
        ),
        case(
            "fail",
            "<p>Rooms</p>",
            "p { padding-bottom: 10px }",
            title="fails padding over 8px off the 4px step #1037",
        ),
        case(
            "fail",
            "<p>Rooms</p>",
            "p { padding-right: 5px }",
            title="fails padding under 8px off the 2px step #1037",
        ),
        case(
            "fail",
            "<p>Rooms</p>",
            "p { margin-bottom: 18px }",
            title="fails a bottom margin off the step #1037",
        ),
        case(
            "fail",
            "<p>Rooms</p>",
            "p { margin-left: -10px }",
            title="fails a negative margin off the step #1037",
        ),
        case(
            "fail",
            "<p>Rooms</p>",
            "p { margin-right: 7px }",
            title="fails a right margin off the step #1037",
        ),
        case(
            "fail",
            "<p>Rooms</p>",
            "body { padding: 5px }",
            title="fails body padding off the step #1037",
        ),
        case("no match", "<p>Rooms</p>", title="leaves out a page that sets no space"),
    ],
    "vault.calm-colour-share": [
        case(
            "pass",
            '<div style="height: 20px; background: #c00"></div><div style="height: 1000px"></div>',
            **CALM,
            title="passes a small band of colour on a calm page",
        ),
        case(
            "pass",
            '<div style="height: 600px; background: #f3f2f0"></div>',
            **CALM,
            title="passes a large area of near-neutral tint",
        ),
        case(
            "fail",
            '<div style="height: 600px; background: #c00"></div>',
            **CALM,
            title="fails a large area of colour on a calm page",
        ),
        case(
            "no match",
            '<div style="height: 600px; background: #c00"></div>',
            brief={"energy": "bold"},
            title="leaves out a page briefed as bold",
        ),
    ],
    "vault.size-count": [
        case(
            "pass",
            sized(14, 16, 20, 24, 32),
            title="passes five text sizes on one screen",
        ),
        case(
            "fail",
            sized(12, 14, 16, 20, 24, 32),
            title="fails six text sizes on one screen",
        ),
        case("no match", NOTHING, title="leaves out a page with no text to count"),
    ],
    "vault.heading-sizes": [
        case(
            "pass",
            TITLED,
            title="passes heading levels that step down to the body text",
        ),
        case(
            "fail",
            "<h2>Rooms</h2><h3 style='font-size: 40px'>The loft</h3>" + PROSE,
            title="fails a lower heading level set larger than the one above",
        ),
        case("no match", PROSE, title="leaves out a page with no headings"),
    ],
    "vault.size-ceiling": [
        case("pass", sized(96), title="passes text at 96px"),
        case("fail", sized(97), title="fails a phrase over 96px"),
        case("no match", NOTHING, title="leaves out a page with no text to cap"),
    ],
    "vault.size-span": [
        case(
            "pass", sized(16, 160), title="passes a largest size ten times the smallest"
        ),
        case(
            "fail",
            sized(16, 170),
            title="fails a largest size over ten times the smallest",
        ),
        case("no match", NOTHING, title="leaves out a page with no text to compare"),
    ],
    "vault.body-width-size": [
        case("pass", PROSE, title="passes body text the same size at both widths"),
        case(
            "fail",
            PROSE,
            "@media (min-width: 900px) { p { font-size: 22px } }",
            title="fails body text over a quarter larger at desktop width",
        ),
        case("no match", NOTHING, title="leaves out a page with no body text"),
    ],
    "vault.heading-narrow": [
        case(
            "pass",
            TITLED,
            "@media (max-width: 640px) { h1 { font-size: 22px } h2 { font-size: 20px } }",
            title="passes headings that shrink at phone width",
        ),
        case(
            "fail",
            TITLED,
            **SITE,
            title="fails a site's headings held at desktop size on a phone",
        ),
        case(
            "no match",
            TITLED,
            **APP,
            title="leaves out an app that keeps one scale at every width",
        ),
        case(
            "not judged",
            TITLED,
            title="does not judge unshrunk headings where the brief names no kind",
        ),
        case("no match", PROSE, title="leaves out a page with no headings to shrink"),
    ],
}
