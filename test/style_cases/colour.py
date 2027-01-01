from style_cases import case

DARK = (
    "@media (prefers-color-scheme: dark) { body { background: #111; color: #eee } %s }"
)


def parts(**declared):
    return {"parts": {name.replace("_", "-"): sel for name, sel in declared.items()}}


def buttons(*styles):
    return "".join(f'<button style="{s}">Go</button>' for s in styles)


def metas(content):
    return f'</style><meta name="color-scheme" content="{content}"><style>'


PROSE = "<p>Rooms by the sea.</p>"
BLUE = "background: #1d4ed8; color: #fff; border: 0"
RED = "background: #b91c1c; color: #fff; border: 0"
GREEN = "background: #15803d; color: #fff; border: 0"
GREY = "background: #e5e7eb; color: #111; border: 0"
DARK_GREY = "background: #4b5563; color: #fff; border: 0"

NIGHT = "body { background: #121212; color: #eee }"
GHOST = "background: transparent; border: 1px solid"

PICTURE = "url(data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7)"
PHOTO = '<img src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7" alt="" style="width: 100%; height: 100%">'
SLOT = (
    '<div style="position: relative; height: 200px">'
    + PHOTO
    + '<div class="wash" style="position: absolute; inset: 0"></div></div>'
)

TICK = '<label><input type="checkbox" checked> Breakfast</label>'
ACT = '<button class="a">Book</button>'
ACTION = parts(primary_action=".a")


def painted(gradient, inner=""):
    return f'<div style="height: 80px; background-image: {gradient}">{inner}</div>'


def cue(rules):
    return f"<style>{rules}</style><video></video>"


CASES = {
    "vault.action-colour": [
        case(
            "pass",
            buttons(BLUE, RED, "background: none; border: 0"),
            title="passes an action fill and a danger fill beside an unfilled button",
        ),
        case(
            "pass",
            buttons(BLUE, GREY, DARK_GREY),
            title="passes one action fill beside grey fills under the chroma floor",
        ),
        case(
            "pass",
            buttons(RED, "background: #dc2626; color: #fff"),
            title="passes two shades of the danger hue",
        ),
        case(
            "fail", buttons(BLUE, RED, GREEN), title="fails three coloured button fills"
        ),
        case(
            "fail",
            buttons(BLUE, GREEN),
            title="fails two coloured fills outside the danger hue #1037",
        ),
        case(
            "no match",
            buttons(GREY, "background: none; border: 0"),
            title="leaves out buttons with only grey or no fill",
        ),
        case("no match", PROSE, title="leaves out a page with no button"),
    ],
    "vault.action-on-dark": [
        case(
            "pass",
            buttons("background: #fff; color: #111; border: 0"),
            NIGHT,
            title="passes a light filled button on a dark ground",
        ),
        case(
            "pass",
            buttons(f"{GHOST} #eee; color: #eee"),
            NIGHT,
            title="passes a light edged and labelled secondary button on a dark ground",
        ),
        case(
            "fail",
            buttons("background: #222; color: #eee; border: 0"),
            NIGHT,
            title="fails a dim fill under 3 to 1 on a dark ground",
        ),
        case(
            "fail",
            buttons(f"{GHOST} #333; color: #eee"),
            NIGHT,
            title="fails a dim edge under 3 to 1 on a dark ground",
        ),
        case(
            "fail",
            buttons(f"{GHOST} #eee; color: #333"),
            NIGHT,
            title="fails a dark label on an unfilled button on a dark ground #1037",
        ),
        case(
            "pass",
            buttons(
                "background: none; border: 0; color: #eee; text-decoration: underline"
            ),
            NIGHT,
            title="passes an underlined text button with no fill or edge on a dark ground #1037",
        ),
        case(
            "pass",
            buttons("background: #fff; color: #111")
            + "<button disabled style='background: #222; color: #777; border: 0'>No</button>",
            NIGHT,
            title="passes by leaving out a disabled dim button #1037",
        ),
        case(
            "fail",
            '<div class="brand"><button style="background: #e6c200; color: #111; border: 0">Go</button></div>',
            ".brand { background: #ffdd00 }",
            **parts(brand_fill=".brand"),
            title="fails a yellow fill on a light brand ground #1037",
        ),
        case(
            "pass",
            '<div class="brand"><button style="background: #111; color: #fff; border: 0">Go</button></div>',
            ".brand { background: #ffdd00 }",
            **parts(brand_fill=".brand"),
            title="passes a dark fill on a light brand ground #1037",
        ),
        case(
            "no match",
            buttons(GREY),
            title="leaves out a button on a light ground outside the brand fill",
        ),
    ],
    "vault.button-group-size": [
        case(
            "pass",
            "<div>"
            + buttons(
                "height: 40px; border-radius: 8px", "height: 40px; border-radius: 8px"
            )
            + "</div>",
            title="passes a group of one height and one corner shape",
        ),
        case(
            "fail",
            "<div>" + buttons("height: 40px", "height: 56px") + "</div>",
            title="fails two heights in one group",
        ),
        case(
            "fail",
            "<div>" + buttons("border-radius: 8px", "border-radius: 0") + "</div>",
            title="fails two corner shapes in one group",
        ),
        case(
            "pass",
            "<div>"
            + buttons(
                "border-radius: 8px 0 0 8px; height: 40px",
                "border-radius: 0; height: 40px",
                "border-radius: 0 8px 8px 0; height: 40px",
            )
            + "</div>",
            title="passes the unequal end corners of a segmented control #1037",
        ),
        case(
            "pass",
            "<div>"
            + buttons(f"height: 40px; {BLUE}", f"height: 40px; {GREY}")
            + "</div>",
            title="passes two fills of one height in one group",
        ),
        case("no match", PROSE, title="leaves out a page with no button group"),
    ],
    "vault.button-size": [
        case(
            "pass",
            buttons("height: 32px", "height: 40px", "height: 56px"),
            title="passes three button heights",
        ),
        case(
            "fail",
            buttons("height: 32px", "height: 40px", "height: 48px", "height: 56px"),
            title="fails four button heights",
        ),
        case(
            "fail",
            buttons("height: 32px", "height: 40px", "height: 48px")
            + f'<a href="/book" style="display: inline-block; height: 56px; {BLUE}">Book</a>',
            title="fails a fourth height brought by a link styled as a button #1037",
        ),
        case(
            "pass",
            buttons("height: 32px", "height: 40px", "height: 48px")
            + '<p>See <a href="/a" style="background: #eee">our rooms</a> today.</p>'
            '<a href="/b">Rooms</a><nav><a href="/c" style="display: block; height: 70px; background: #eee">Home</a></nav>'
            '<a href="/d" style="display: block; height: 200px; border: 1px solid"><h3>Loft</h3></a>',
            title="passes three heights beside inline links, bare links, navigation links and card links",
        ),
        case(
            "no match",
            PROSE,
            title="leaves out a page with no button or button styled link",
        ),
    ],
    "vault.key-action": [
        case(
            "pass",
            ACT + "<button>Back</button>",
            ".a { height: 48px; border-radius: 24px } button { height: 40px }",
            **ACTION,
            title="passes a capsule main action taller than the other buttons",
        ),
        case(
            "fail",
            ACT + "<button>Back</button>",
            ".a { height: 48px; border-radius: 8px } button { height: 40px }",
            **ACTION,
            title="fails a main action rounded under half its height",
        ),
        case(
            "fail",
            ACT + "<button>Back</button>",
            ".a { height: 40px; border-radius: 24px } button { height: 40px }",
            **ACTION,
            title="fails a capsule main action no taller than another button",
        ),
        case(
            "fail",
            ACT,
            ".a { height: 48px; border-radius: 24px 24px 0 0 }",
            **ACTION,
            title="fails a main action whose bottom corners are square #1037",
        ),
        case(
            "no match",
            "<button>Back</button>",
            title="leaves out a page with no declared main action",
        ),
    ],
    "vault.destructive-fill": [
        case(
            "pass",
            ACT + '<button class="d">Delete</button>',
            ".a { background: #1d4ed8 } .d { background: #b91c1c }",
            **parts(primary_action=".a", destructive_action=".d"),
            title="passes a destructive fill unlike the main action's",
        ),
        case(
            "pass",
            ACT + '<button class="d">Delete</button>',
            ".a { background: linear-gradient(in oklab, #1d4ed8, #172554) transparent } .d { background: transparent }",
            **parts(primary_action=".a", destructive_action=".d"),
            title="passes an unfilled destructive button beside a gradient main action #1037",
        ),
        case(
            "fail",
            ACT + '<button class="d">Delete</button>',
            ".a, .d { background: #1d4ed8 }",
            **parts(primary_action=".a", destructive_action=".d"),
            title="fails a destructive button in the main action's fill",
        ),
        case(
            "no match",
            ACT,
            **ACTION,
            title="leaves out a page with no declared destructive action",
        ),
    ],
    "vault.body-ink": [
        case(
            "pass",
            "<p>Rooms by the sea.</p>",
            "p { color: #333 }",
            title="passes dark grey body text over 7 to 1",
        ),
        case(
            "fail",
            "<p>Rooms by the sea.</p>",
            "p { color: #6b6b6b }",
            title="fails mid grey body text under 7 to 1",
        ),
        case(
            "pass",
            '<p>Rooms by the sea.</p><p class="meta">Updated today</p>',
            "p { color: #222 } .meta { color: #6b6b6b }",
            **parts(secondary_text=".meta"),
            title="passes by leaving declared secondary text to its own record #1037",
        ),
        case(
            "no match",
            PROSE,
            "body { background: #121212; color: #eee }",
            title="leaves out body text on a dark ground",
        ),
        case(
            "no match", "<h2>Rooms</h2>", title="leaves out a page with only a heading"
        ),
    ],
    "vault.text-steps": [
        case(
            "pass",
            '<p>Loft</p><p class="b">Sea</p>',
            "p { color: #222 } .b { color: #666 }",
            title="passes two readable greys on one ground",
        ),
        case(
            "fail",
            '<p>Loft</p><p class="b">Sea</p><p class="c">Sand</p>',
            "p { color: #222 } .b { color: #555 } .c { color: #6b6b6b }",
            title="fails a third readable grey on one ground",
        ),
        case(
            "fail",
            '<p>Loft</p><p class="b">Sea</p>',
            "p { color: #222 } .b { color: #999 }",
            title="fails a secondary grey under 4.5 to 1 #1037",
        ),
        case(
            "fail",
            "<p>Loft</p>",
            "p { color: rgb(0 0 0 / 0.7) }",
            title="fails a see through text colour #1037",
        ),
        case(
            "pass",
            '<p>Loft</p><p class="b">Sea</p><p class="err">Name is missing</p>',
            "p { color: #222 } .b { color: #666 } .err { color: #b91c1c }",
            title="passes a status hue beside two greys #1037",
        ),
        case(
            "pass",
            '<p>Loft</p><p class="b">Sea</p><label>Name <input disabled></label>'
            "<fieldset disabled><label>Town</label></fieldset><input id='t' disabled><label for='t'>Post</label>",
            "p { color: #222 } .b { color: #666 } label { color: #aaa }",
            title="passes by leaving out disabled controls and their labels #1037",
        ),
        case(
            "no match",
            '<img alt="" width="9" height="9">',
            title="leaves out a page with no readable text",
        ),
    ],
    "vault.text-on-dark": [
        case(
            "pass",
            PROSE,
            NIGHT + " p { color: #e6e6e6 }",
            title="passes off white body text on a near black ground",
        ),
        case(
            "fail",
            PROSE,
            NIGHT + " p { color: #fff }",
            title="fails pure white body text on a near black ground",
        ),
        case(
            "pass",
            PROSE,
            "body { background: #172554; color: #fff }",
            title="passes pure white on a dark ground lighter than near black #1037",
        ),
        case(
            "fail",
            "<figcaption>Sea side</figcaption>",
            NIGHT + " figcaption { color: #888 }",
            title="fails small secondary text under 7 to 1 on a dark ground #1037",
        ),
        case(
            "pass",
            "<h2>Sea side</h2>",
            NIGHT + " h2 { color: #888; font-size: 32px }",
            title="passes large text under 7 to 1 but over 4.5 on a dark ground #1037",
        ),
        case(
            "pass",
            "<p>Sea side</p>",
            NIGHT + " p { color: #888; font: bold 20px serif }",
            title="passes bold text over 18.66px under 7 to 1 but over 4.5 on a dark ground #1037",
        ),
        case(
            "fail",
            '<span class="e">Name is missing</span>',
            NIGHT + " .e { color: #ff8a80 }",
            **parts(status_error=".e"),
            title="fails a status shown by small coloured text on a dark ground #1037",
        ),
        case(
            "pass",
            '<div class="e">Name is missing</div>',
            NIGHT + " .e { color: #e6e6e6; border-left: 4px solid #ff8a80 }",
            **parts(status_error=".e"),
            title="passes a status shown by a coloured border beside off white text #1037",
        ),
        case("no match", PROSE, title="leaves out text on a light ground"),
    ],
    "vault.dark-ground": [
        case("pass", PROSE, NIGHT, title="passes a near black base ground"),
        case(
            "fail",
            PROSE,
            "body { background: #000; color: #eee }",
            title="fails a pure black base ground",
        ),
        case(
            "fail",
            PROSE,
            "body { background: #333; color: #eee }",
            title="fails a dark base ground lighter than the near black band",
        ),
        case(
            "no match",
            "<video></video>",
            "body { background: #000 }",
            title="leaves out a black media view holding a video #1037",
        ),
        case(
            "fail",
            "<section><p>Night</p></section>",
            "section { background: #000; color: #eee }",
            title="fails a pure black section on a light page #1037",
        ),
        case(
            "pass",
            "<section><p>Night</p></section>",
            NIGHT + " section { background: #262626 }",
            title="passes a raised section lighter than the band on a near black page",
        ),
        case(
            "no match",
            "<section><p>Night</p></section>",
            "section { background: #1e3a8a; color: #eee }",
            title="leaves out a tinted dark section on a light page",
        ),
        case(
            "fail",
            PROSE,
            "@media (prefers-color-scheme: dark) { body { background: #000; color: #eee } }",
            title="fails a pure black ground drawn only in the dark colour scheme",
        ),
        case("no match", PROSE, title="leaves out a page with no dark ground"),
    ],
    "vault.color-scheme": [
        case(
            "pass",
            PROSE,
            metas("light") + ":root { color-scheme: light }",
            title="passes a light scheme declared on the root with its matching meta",
        ),
        case(
            "fail",
            PROSE,
            ":root { color-scheme: light }",
            title="fails a root declaration with no meta tag #1037",
        ),
        case(
            "fail",
            PROSE,
            metas("light"),
            title="fails a meta tag with no root declaration",
        ),
        case(
            "fail",
            PROSE,
            metas("dark") + ":root { color-scheme: light }",
            title="fails a meta tag naming another scheme than the root",
        ),
        case(
            "fail",
            PROSE,
            ':root { color-scheme: light }</style><meta name="color-scheme" content="light"><style>',
            title="fails a meta tag placed after a filled style block #1037",
        ),
        case(
            "fail",
            PROSE,
            metas("light") + ":root { color-scheme: light }" + DARK % "",
            title="fails a dark scheme styled but not declared #1037",
        ),
        case(
            "pass",
            PROSE,
            metas("light dark") + ":root { color-scheme: light dark }" + DARK % "",
            title="passes both schemes styled and declared",
        ),
        case(
            "fail",
            PROSE,
            metas("dark") + ":root { color-scheme: dark } body { background: #fff }",
            title="fails a declared dark scheme drawing a light ground #1037",
        ),
        case(
            "pass",
            PROSE,
            metas("dark") + ":root { color-scheme: dark }",
            title="passes a dark only scheme declared with its meta",
        ),
        case("no match", "", title="leaves out an empty page #1037"),
    ],
    "vault.colour-pair": [
        case(
            "pass",
            PROSE,
            "body { color: #222; background: #fff }",
            title="passes a text colour and background set together",
        ),
        case(
            "fail",
            PROSE,
            "p { color: #222 }",
            title="fails a text colour with no background behind it",
        ),
        case(
            "fail",
            PROSE,
            "p { background: #eee }",
            title="fails an element background with no text colour above it #1037",
        ),
        case(
            "fail",
            PROSE,
            "body { background-color: #eee }",
            title="fails a body background colour with no text colour #1037",
        ),
        case(
            "fail",
            PROSE,
            "html { background: #eee }",
            title="fails a root background with no text colour #1037",
        ),
        case(
            "pass",
            PROSE,
            "body { color: #222; background: #fff } p { background: #eee }",
            title="passes an inner background under a pair set on the body",
        ),
        case(
            "pass",
            "<div><p>Loft</p></div>",
            "div { color: #222; background: #fff } p { background: #eee }",
            title="passes an inner background under a pair set on a wrapper",
        ),
        case("no match", PROSE, title="leaves out a page setting no colour"),
    ],
    "vault.image-fallback-colour": [
        case(
            "pass",
            "<div><h2>Sea side</h2></div>",
            f"div {{ background: {PICTURE} #111; color: #fff }}",
            title="passes a dark fallback colour under white text over an image",
        ),
        case(
            "fail",
            "<div><h2>Sea side</h2></div>",
            f"div {{ background-image: {PICTURE}; color: #111 }}",
            title="fails text over an image with no fallback colour",
        ),
        case(
            "fail",
            "<div><h2>Sea side</h2></div>",
            f"div {{ background: {PICTURE} #ddd; color: #fff }}",
            title="fails a light fallback colour under white heading text",
        ),
        case(
            "fail",
            "<div><p>Sea side</p></div>",
            f"div {{ background: {PICTURE} #777; color: #fff }}",
            title="fails small text under 4.5 to 1 on the fallback colour",
        ),
        case(
            "pass",
            "<div><h2>Sea side</h2></div>",
            f"div {{ background: {PICTURE} #777; color: #fff }}",
            title="passes large text between 3 and 4.5 to 1 on the fallback colour #1037",
        ),
        case(
            "no match",
            PROSE,
            title="leaves out text with no background image behind it",
        ),
    ],
    "vault.image-wash": [
        case(
            "pass",
            SLOT,
            ".wash { background: rgb(0 0 0 / 0.5) }",
            title="passes a half strength wash over an image",
        ),
        case(
            "fail",
            SLOT,
            ".wash { background: rgb(0 0 0 / 0.95) }",
            title="fails a flat wash at 0.9 alpha or more",
        ),
        case(
            "fail",
            SLOT,
            ".wash { background: linear-gradient(rgb(0 0 0 / 0.95), rgb(0 0 0 / 0.92)) }",
            title="fails a gradient wash at 0.9 alpha or more at every stop #1037",
        ),
        case(
            "pass",
            SLOT,
            ".wash { background: linear-gradient(to top, rgb(0 0 0 / 0.95), transparent) }",
            title="passes a gradient wash fading from over 0.9 to clear #1037",
        ),
        case("no match", PROSE, title="leaves out a page with no wash over an image"),
    ],
    "vault.heading-fill": [
        case("pass", "<h2>Rooms</h2>", title="passes a heading with no fill"),
        case(
            "fail",
            "<h2>Rooms</h2>",
            "h2 { background: #eee }",
            title="fails a colour fill on a heading",
        ),
        case(
            "fail",
            '<div role="heading">Rooms</div>',
            "div { background: #eee }",
            title="fails a colour fill on a heading by role #1037",
        ),
        case(
            "fail",
            "<h2>Rooms</h2>",
            "h2 { background-image: linear-gradient(#eee, #ddd) }",
            title="fails a gradient fill on a heading #1037",
        ),
        case("no match", PROSE, title="leaves out a page with no heading"),
    ],
    "vault.disabled-dim": [
        case(
            "pass",
            "<button>Go</button><button disabled class='d'>No</button>",
            "button { background: #1d4ed8 } .d { background: #d1d5db }",
            title="passes a disabled button in its own solid fill",
        ),
        case(
            "fail",
            "<input disabled>",
            "input { opacity: 0.5 }",
            title="fails an opacity dimming a disabled input",
        ),
        case(
            "fail",
            "<fieldset disabled><input></fieldset>",
            "fieldset { opacity: 0.5 }",
            title="fails an opacity dimming a disabled fieldset #1037",
        ),
        case(
            "fail",
            '<div role="button" aria-disabled="true">No</div>',
            "div { opacity: 0.4 }",
            title="fails an opacity on a button disabled by aria",
        ),
        case(
            "fail",
            "<button>Go</button><button disabled>No</button>",
            "button { background: #1d4ed8 }",
            title="fails a disabled button sharing a live button's fill",
        ),
        case(
            "fail",
            '<input type="submit" value="Go"><input type="submit" value="No" disabled>',
            "input { background: #1d4ed8 }",
            title="fails a disabled submit input sharing a live one's fill #1037",
        ),
        case(
            "no match",
            '<table><tr aria-disabled="true"><td>Full</td></tr></table>',
            "tr { opacity: 0.5 }",
            title="leaves out a dimmed table row that is not a control #1037",
        ),
        case(
            "no match",
            "<button>Go</button>",
            title="leaves out a page with no disabled control",
        ),
    ],
    "vault.price-ground": [
        case(
            "pass",
            "<section><p>Loft</p><p>£20 a night</p></section>",
            "section { background: #eee; color: #111 }",
            title="passes a price on its section's own ground",
        ),
        case(
            "fail",
            '<p>Loft</p><div class="band"><p>£20 a night</p></div>',
            ".band { background: #111; color: #fff }",
            title="fails a dark band wrapped around a price",
        ),
        case(
            "fail",
            '<p>Loft</p><p class="band">From £20</p>',
            ".band { background: #ddd }",
            title="fails a band filled on the price itself #1037",
        ),
        case(
            "fail",
            "<p>Loft £20</p>",
            "p { color: #aaa }",
            title="fails a price in a line of text under the contrast floor #1037",
        ),
        case(
            "pass",
            '<div class="card"><p>£20 buys a bed in the loft room, with breakfast.</p></div>',
            ".card { background: #eee }",
            title="passes a price inside a sentence on a banded card #1037",
        ),
        case(
            "no match",
            "<button>£20</button>",
            "button { background: #1d4ed8; color: #fff }",
            title="leaves out a price on a button #1037",
        ),
        case("no match", PROSE, title="leaves out a page with no price"),
    ],
    "vault.region-fill": [
        case(
            "pass",
            "<aside>Filters</aside>",
            "aside { background: #f3f4f6 }",
            title="passes an aside on a neutral ground",
        ),
        case(
            "fail",
            "<aside>Filters</aside>",
            "aside { background: #bfdbfe }",
            title="fails an aside on a tinted ground",
        ),
        case(
            "fail",
            "<nav>Home</nav>",
            "nav { background: #1d4ed8; color: #fff }",
            title="fails a navigation region on a strong ground",
        ),
        case(
            "fail",
            '<div role="toolbar">Bold</div>',
            "div { background: #bfdbfe }",
            title="fails a toolbar role on a tinted ground #1037",
        ),
        case(
            "pass",
            "<header><nav>Home</nav></header><aside>Filters</aside>",
            "header { background: #1d4ed8; color: #fff }",
            title="passes by leaving a navigation inside the site header to the bar record #1037",
        ),
        case(
            "pass",
            '<nav class="s">Rooms</nav><aside>Filters</aside>',
            ".s { background: #bfdbfe }",
            **parts(service_bar=".s"),
            title="passes by leaving a declared service bar to the bar record #1037",
        ),
        case(
            "no match",
            PROSE,
            title="leaves out a page with no navigation region or aside",
        ),
    ],
    "vault.bar-ground": [
        case(
            "pass",
            "<header><nav>Home</nav></header><p>Prose</p>",
            "header { background: #1d4ed8; color: #fff }",
            title="passes one strong ground on the site header #1037",
        ),
        case(
            "fail",
            "<header>Acme</header><nav>Home</nav>",
            "header, nav { background: #1d4ed8; color: #fff }",
            title="fails a second bar on a strong ground",
        ),
        case(
            "pass",
            '<header class="b">Acme</header><nav class="s">Rooms</nav>',
            ".b { background: #1d4ed8; color: #fff } .s { background: #bfdbfe }",
            **parts(brand_bar=".b", service_bar=".s"),
            title="passes a service bar on a light tint under a strong brand bar #1037",
        ),
        case(
            "fail",
            '<header class="b">Acme</header><nav class="s">Rooms</nav>',
            ".b { background: #bfdbfe } .s { background: #1d4ed8; color: #fff }",
            **parts(brand_bar=".b", service_bar=".s"),
            title="fails a service bar darker than the brand bar above it",
        ),
        case(
            "fail",
            '<header class="b">Acme</header><nav class="s">Rooms</nav>',
            ".b { background: #0b1d4d; color: #fff } .s { background: #1d4ed8; color: #fff }",
            **parts(brand_bar=".b", service_bar=".s"),
            title="fails a service bar lighter than the brand bar but not a light tint",
        ),
        case(
            "fail",
            '<div role="toolbar">Bold</div>',
            "div { background: #1d4ed8; color: #fff }",
            title="fails a toolbar on a strong ground #1037",
        ),
        case(
            "fail",
            '<div class="c">We use cookies</div>',
            ".c { background: #1d4ed8; color: #fff }",
            **parts(cookie_banner=".c"),
            title="fails a cookie banner on a strong ground #1037",
        ),
        case("no match", PROSE, title="leaves out a page with no bar or banner #1037"),
    ],
    "vault.tag-fill": [
        case(
            "pass",
            '<span class="t">Sold out</span>',
            ".t { background: #fee2e2; color: #7f1d1d }",
            **parts(tag=".t"),
            title="passes a light tint tag with darker text",
        ),
        case(
            "fail",
            '<span class="t">Sold out</span>',
            ".t { background: #7f1d1d; color: #fff }",
            **parts(tag=".t"),
            title="fails a tag in a bold dark fill #1037",
        ),
        case(
            "fail",
            '<span class="t">Sold out</span>',
            ".t { color: #7f1d1d }",
            **parts(tag=".t"),
            title="fails a tag with no fill #1037",
        ),
        case(
            "fail",
            '<span class="t">New</span>',
            ".t { background: #7f1d1d; color: #fff }",
            **parts(badge=".t"),
            title="fails a worded badge in a bold dark fill #1037",
        ),
        case(
            "pass",
            '<span class="t">New</span><span class="n">3</span>',
            ".t { background: #dbeafe; color: #1e3a8a } .n { background: #b91c1c; color: #fff }",
            **parts(tag=".t, .n"),
            title="passes a bare count in a bold dark fill",
        ),
        case(
            "no match", PROSE, title="leaves out a page with no declared tag or badge"
        ),
    ],
    "vault.list-header-fill": [
        case(
            "pass",
            '<h3 class="h">Today</h3><ul><li>Loft</li></ul>',
            ".h { background: #eee }",
            **parts(list_header=".h"),
            title="passes a list header on a neutral fill unlike its rows",
        ),
        case(
            "fail",
            '<h3 class="h">Today</h3><ul><li>Loft</li></ul>',
            **parts(list_header=".h"),
            title="fails a list header with no fill of its own",
        ),
        case(
            "fail",
            '<h3 class="h">Today</h3><ul><li>Loft</li></ul>',
            ".h { background: #1d4ed8; color: #fff }",
            **parts(list_header=".h"),
            title="fails a list header on a strong coloured fill #1037",
        ),
        case(
            "no match",
            "<h3>Today</h3><ul><li>Loft</li></ul>",
            title="leaves out a heading not declared a list header",
        ),
    ],
    "vault.caption-colours": [
        case(
            "pass",
            cue("::cue { color: #fff; background-color: #000 }"),
            title="passes a caption colour and solid background at 4.5 to 1",
        ),
        case(
            "pass",
            cue("::cue { color: #fff; background: rgb(0 0 0 / 0.8) }"),
            title="passes a translucent caption background holding its text over any frame",
        ),
        case(
            "fail",
            cue("::cue { color: #666; background-color: #000 }"),
            title="fails caption text under 4.5 to 1",
        ),
        case(
            "fail",
            cue("::cue { color: #fff; background-color: rgb(0 0 0 / 0.3) }"),
            title="fails a caption background too thin to hold white text over a white frame",
        ),
        case(
            "fail",
            cue("::cue { color: yellow }"),
            title="fails a caption colour with no background",
        ),
        case(
            "fail",
            cue("::cue { background-color: #000 }"),
            title="fails a caption background with no colour",
        ),
        case(
            "no match", "<video></video>", title="leaves out a video with no cue rule"
        ),
    ],
    "vault.native-accent": [
        case(
            "pass",
            ACT + TICK,
            ".a { background: #1d4ed8; color: #fff } :root { accent-color: #1d4ed8 }",
            **ACTION,
            title="passes the action colour set as the accent colour",
        ),
        case(
            "fail",
            ACT + TICK,
            ".a { background: #1d4ed8; color: #fff }",
            **ACTION,
            title="fails a native control left on the default accent",
        ),
        case(
            "no match", PROSE, title="leaves out a page with no browser drawn control"
        ),
    ],
    "vault.text-colour-strength": [
        case(
            "pass",
            "<p>Saved</p>",
            "p { color: #15803d }",
            title="passes small coloured text from a dark step of its hue",
        ),
        case(
            "fail",
            "<p>Saved</p>",
            "p { color: #16a34a }",
            title="fails small coloured text from a light step of its hue",
        ),
        case(
            "no match",
            "<p>Saved</p>",
            "p { color: #222 }",
            title="leaves out grey text",
        ),
    ],
    "vault.selection-colour": [
        case(
            "pass",
            PROSE,
            "::selection { background: #bfdbfe; color: #111 }",
            title="passes a selection rule setting background and text colour",
        ),
        case(
            "fail",
            PROSE,
            "::selection { background: #bfdbfe }",
            title="fails a selection background with no text colour",
        ),
        case("no match", PROSE, title="leaves out a page with no selection rule"),
    ],
    "vault.switch-on": [
        case(
            "pass",
            ACT + '<input type="checkbox" role="switch" class="s" checked>',
            ".a { background: #1d4ed8 } .s { appearance: none; width: 40px; height: 20px; background: #777 } .s:checked { background: #1d4ed8 }",
            **ACTION,
            title="passes an on track filled in the action colour",
        ),
        case(
            "fail",
            ACT + '<input type="checkbox" role="switch" class="s" checked>',
            ".a { background: #1d4ed8 } .s { appearance: none; width: 40px; height: 20px; background: #777 } .s:checked { background: #7c3aed }",
            **ACTION,
            title="fails an on track in a colour neither action nor success",
        ),
        case("no match", TICK, title="leaves out a page with no switch"),
    ],
    "vault.skeleton-colour": [
        case(
            "pass",
            '<div class="k" style="height: 20px; background: #e8e8e8"></div>',
            **parts(skeleton=".k"),
            title="passes a pale neutral skeleton block",
        ),
        case(
            "fail",
            '<div class="k" style="height: 20px; background: #777"></div>',
            **parts(skeleton=".k"),
            title="fails a skeleton block too strong against its ground",
        ),
        case("no match", PROSE, title="leaves out a page with no declared skeleton"),
    ],
    "vault.status-hue": [
        case(
            "pass",
            '<p class="e">Name is missing</p>',
            ".e { border-left: 4px solid #b91c1c }",
            **parts(status_error=".e"),
            title="passes an error edge in the error hue",
        ),
        case(
            "fail",
            '<p class="e">Name is missing</p>',
            ".e { border-left: 4px solid #15803d }",
            **parts(status_error=".e"),
            title="fails an error edge in a green hue",
        ),
        case(
            "no match",
            '<p class="i">Check in from 3</p>',
            ".i { border-left: 4px solid #6b7280 }",
            **parts(status_information=".i"),
            title="leaves out a neutral grey information edge",
        ),
        case("no match", PROSE, title="leaves out a page with no declared status"),
    ],
    "vault.gradient-kind": [
        case(
            "pass",
            painted("linear-gradient(#111, #999)"),
            title="passes a linear gradient on a plain box",
        ),
        case(
            "pass",
            painted("radial-gradient(#fff, #999)"),
            title="passes a single radial gradient",
        ),
        case(
            "fail",
            painted(
                "radial-gradient(at 0 0, #fff, transparent), radial-gradient(at 100% 0, #999, transparent)"
            ),
            title="fails two radial gradients layered as a mesh #1037",
        ),
        case(
            "fail",
            painted(f"radial-gradient(#000, transparent), {PICTURE}"),
            title="fails a radial gradient laid over an image #1037",
        ),
        case(
            "fail",
            SLOT,
            ".wash { background: radial-gradient(rgb(0 0 0 / 0.5), transparent) }",
            title="fails a radial wash over a photo slot",
        ),
        case(
            "fail",
            painted("conic-gradient(#111, #999)"),
            title="fails a conic gradient on a plain box #1037",
        ),
        case(
            "pass",
            '<div style="width: 80px; height: 80px; border-radius: 50%; background-image: conic-gradient(#111 40%, #ddd 0)"></div>',
            title="passes a conic gradient drawing a ring",
        ),
        case(
            "pass",
            '<div role="progressbar" style="width: 80px; height: 80px; background-image: conic-gradient(#111 40%, #ddd 0)"></div>',
            title="passes a conic gradient on a progress bar",
        ),
        case(
            "pass",
            '<div class="c" style="height: 80px; background-image: conic-gradient(#111 40%, #ddd 0)"></div>',
            **parts(chart=".c"),
            title="passes a conic gradient on a declared chart",
        ),
        case(
            "fail",
            painted("repeating-linear-gradient(#111 0 4px, #999 4px 8px)"),
            title="fails a repeating gradient outside the brand fill",
        ),
        case(
            "pass",
            '<div class="b" style="height: 80px; background-image: repeating-linear-gradient(#111 0 4px, #999 4px 8px)"></div>',
            **parts(brand_fill=".b"),
            title="passes a repeating gradient on the brand fill #1037",
        ),
        case("no match", PROSE, title="leaves out a page with no gradient #1037"),
    ],
    "vault.gradient-space": [
        case(
            "pass",
            painted("linear-gradient(in oklab, #36c, #c33)"),
            title="passes hex stops blended in oklab",
        ),
        case(
            "pass",
            painted("linear-gradient(in oklch longer hue, red, blue)"),
            title="passes a longer hue spectrum blended in oklch",
        ),
        case(
            "pass",
            painted("linear-gradient(oklch(0.5 0.2 20), oklch(0.7 0.1 200))"),
            title="passes oklch stops that name no interpolation space",
        ),
        case(
            "pass",
            painted("linear-gradient(lab(30 40 20), lab(70 -30 -20))"),
            title="passes lab stops that name no interpolation space #1037",
        ),
        case(
            "no match",
            painted("linear-gradient(#3366cc, #3065cb)"),
            title="leaves out hex stops one token apart #1037",
        ),
        case(
            "no match",
            painted("linear-gradient(rgb(0 0 0 / 0.6), transparent)"),
            title="leaves out a fade to a transparent stop #1037",
        ),
        case(
            "fail",
            painted("linear-gradient(#36c, #c33)"),
            title="fails far apart hex stops with no named space",
        ),
        case(
            "fail",
            painted("linear-gradient(hsl(200 80% 40%), #fff)"),
            title="fails far apart hsl stops with no named space",
        ),
        case(
            "fail",
            painted("linear-gradient(in srgb, #36c, #c33)"),
            title="fails a gradient blended in srgb",
        ),
        case("no match", PROSE, title="leaves out a page with no gradient"),
        case(
            "no match",
            painted("linear-gradient(#888, #999)"),
            title="leaves out two close greys with no muddy middle #1059",
        ),
        case(
            "no match",
            painted("linear-gradient(#36c, transparent, #c33)"),
            title="leaves out a transparent middle stop between two hues #1059",
        ),
        case(
            "no match",
            painted("linear-gradient(red 50%, green 50%)"),
            title="leaves out a hard edge where two hues meet at one position #1059",
        ),
        case(
            "fail",
            painted("linear-gradient(red 20%, green 80%)"),
            title="fails two hues blending between separate stop positions #1059",
        ),
        case(
            "fail",
            painted("linear-gradient(red, green)"),
            title="fails far apart named colours with no named space #1059",
        ),
        case(
            "fail",
            painted("linear-gradient(#888, #999), linear-gradient(90deg, red, green)"),
            title="fails a muddy second layer behind a close first layer #1059",
        ),
    ],
    "vault.gradient-text": [
        case(
            "pass",
            "<h1>Sea</h1>" + painted("linear-gradient(#eee, #ddd)", "Loft"),
            title="passes a gradient behind text that is not clipped to it",
        ),
        case(
            "fail",
            "<h1>Sea</h1>",
            "h1 { background: linear-gradient(#36c, #c33); -webkit-background-clip: text; color: transparent }",
            title="fails heading text filled by a prefixed text clip",
        ),
        case(
            "fail",
            "<div><b>Sea</b></div>",
            "div { background: linear-gradient(#36c, #c33); background-clip: text; color: transparent }",
            title="fails non heading text filled by a gradient clip #1037",
        ),
        case(
            "no match",
            "<h1>Sea</h1>",
            "h1 { background: linear-gradient(#36c, #c33); background-clip: text; color: transparent }",
            **parts(brand_fill="h1"),
            title="leaves out a gradient word declared as brand fill #1037",
        ),
        case(
            "no match", "<h1>Sea</h1>", title="leaves out text with no gradient #1037"
        ),
    ],
    "vault.gradient-place": [
        case(
            "pass",
            "<section class='h'><h1>Sea</h1></section>",
            ".h { background-image: linear-gradient(#eee, #ddd) }",
            **parts(hero=".h"),
            title="passes a linear gradient behind the hero",
        ),
        case(
            "fail",
            "<form><input></form>",
            "form { background-image: linear-gradient(#eee, #ddd) }",
            title="fails a gradient behind a form",
        ),
        case(
            "fail",
            "<table><tr><td>Loft</td></tr></table>",
            "td { background-image: linear-gradient(#eee, #ddd) }",
            title="fails a gradient behind a table cell #1037",
        ),
        case(
            "fail",
            '<div role="listbox"><div role="option">Loft</div></div>',
            "[role=listbox] { background-image: linear-gradient(#eee, #ddd) }",
            title="fails a gradient behind a list box",
        ),
        case(
            "fail",
            "<div><form><input></form></div>",
            "div { background-image: linear-gradient(#eee, #ddd) }",
            title="fails a gradient behind a box holding a form #1037",
        ),
        case(
            "fail",
            "<section class='h'><h1>Sea</h1></section>",
            ".h { background-image: radial-gradient(#eee, #ddd) }",
            **parts(hero=".h"),
            title="fails a radial gradient on the hero itself",
        ),
        case(
            "fail",
            "<section class='h'><h1>Sea</h1><div class='g'></div></section>",
            ".g { height: 80px; background-image: radial-gradient(#eee, #ddd) }",
            **parts(hero=".h"),
            title="fails a radial gradient on a box inside the hero #1037",
        ),
        case(
            "fail",
            "<div>Sea</div>",
            "div { text-shadow: 0 0 8px #36c }",
            title="fails a glow on text #1037",
        ),
        case(
            "pass",
            "<h1>Sea</h1>",
            "h1 { text-shadow: 1px 1px 2px #777 }",
            title="passes an offset text shadow",
        ),
        case(
            "no match",
            PROSE,
            title="leaves out a page with no gradient or text shadow #1037",
        ),
    ],
}
