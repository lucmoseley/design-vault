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
        case("pass", buttons(BLUE, RED, "background: none; border: 0")),
        case("pass", buttons(BLUE, GREY, DARK_GREY)),
        case("pass", buttons(RED, "background: #dc2626; color: #fff")),
        case("fail", buttons(BLUE, RED, GREEN)),
        case("fail", buttons(BLUE, GREEN)),
        case("no match", buttons(GREY, "background: none; border: 0")),
        case("no match", PROSE),
    ],
    "vault.action-on-dark": [
        case("pass", buttons("background: #fff; color: #111; border: 0"), NIGHT),
        case("pass", buttons(f"{GHOST} #eee; color: #eee"), NIGHT),
        case("fail", buttons("background: #222; color: #eee; border: 0"), NIGHT),
        case("fail", buttons(f"{GHOST} #333; color: #eee"), NIGHT),
        case("fail", buttons(f"{GHOST} #eee; color: #333"), NIGHT),
        case(
            "pass",
            buttons(
                "background: none; border: 0; color: #eee; text-decoration: underline"
            ),
            NIGHT,
        ),
        case(
            "pass",
            buttons("background: #fff; color: #111")
            + "<button disabled style='background: #222; color: #777; border: 0'>No</button>",
            NIGHT,
        ),
        case(
            "fail",
            '<div class="brand"><button style="background: #e6c200; color: #111; border: 0">Go</button></div>',
            ".brand { background: #ffdd00 }",
            **parts(brand_fill=".brand"),
        ),
        case(
            "pass",
            '<div class="brand"><button style="background: #111; color: #fff; border: 0">Go</button></div>',
            ".brand { background: #ffdd00 }",
            **parts(brand_fill=".brand"),
        ),
        case("no match", buttons(GREY)),
    ],
    "vault.button-group-size": [
        case(
            "pass",
            "<div>"
            + buttons(
                "height: 40px; border-radius: 8px", "height: 40px; border-radius: 8px"
            )
            + "</div>",
        ),
        case("fail", "<div>" + buttons("height: 40px", "height: 56px") + "</div>"),
        case(
            "fail",
            "<div>" + buttons("border-radius: 8px", "border-radius: 0") + "</div>",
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
        ),
        case(
            "pass",
            "<div>"
            + buttons(f"height: 40px; {BLUE}", f"height: 40px; {GREY}")
            + "</div>",
        ),
        case("no match", PROSE),
    ],
    "vault.button-size": [
        case("pass", buttons("height: 32px", "height: 40px", "height: 56px")),
        case(
            "fail",
            buttons("height: 32px", "height: 40px", "height: 48px", "height: 56px"),
        ),
        case(
            "fail",
            buttons("height: 32px", "height: 40px", "height: 48px")
            + f'<a href="/book" style="display: inline-block; height: 56px; {BLUE}">Book</a>',
        ),
        case(
            "pass",
            buttons("height: 32px", "height: 40px", "height: 48px")
            + '<p>See <a href="/a" style="background: #eee">our rooms</a> today.</p>'
            '<a href="/b">Rooms</a><nav><a href="/c" style="display: block; height: 70px; background: #eee">Home</a></nav>'
            '<a href="/d" style="display: block; height: 200px; border: 1px solid"><h3>Loft</h3></a>',
        ),
        case("no match", PROSE),
    ],
    "vault.key-action": [
        case(
            "pass",
            ACT + "<button>Back</button>",
            ".a { height: 48px; border-radius: 24px } button { height: 40px }",
            **ACTION,
        ),
        case(
            "fail",
            ACT + "<button>Back</button>",
            ".a { height: 48px; border-radius: 8px } button { height: 40px }",
            **ACTION,
        ),
        case(
            "fail",
            ACT + "<button>Back</button>",
            ".a { height: 40px; border-radius: 24px } button { height: 40px }",
            **ACTION,
        ),
        case(
            "fail", ACT, ".a { height: 48px; border-radius: 24px 24px 0 0 }", **ACTION
        ),
        case("no match", "<button>Back</button>"),
    ],
    "vault.destructive-fill": [
        case(
            "pass",
            ACT + '<button class="d">Delete</button>',
            ".a { background: #1d4ed8 } .d { background: #b91c1c }",
            **parts(primary_action=".a", destructive_action=".d"),
        ),
        case(
            "pass",
            ACT + '<button class="d">Delete</button>',
            ".a { background: linear-gradient(in oklab, #1d4ed8, #172554) transparent } .d { background: transparent }",
            **parts(primary_action=".a", destructive_action=".d"),
        ),
        case(
            "fail",
            ACT + '<button class="d">Delete</button>',
            ".a, .d { background: #1d4ed8 }",
            **parts(primary_action=".a", destructive_action=".d"),
        ),
        case("no match", ACT, **ACTION),
    ],
    "vault.body-ink": [
        case("pass", "<p>Rooms by the sea.</p>", "p { color: #333 }"),
        case("fail", "<p>Rooms by the sea.</p>", "p { color: #6b6b6b }"),
        case(
            "pass",
            '<p>Rooms by the sea.</p><p class="meta">Updated today</p>',
            "p { color: #222 } .meta { color: #6b6b6b }",
            **parts(secondary_text=".meta"),
        ),
        case("no match", PROSE, "body { background: #121212; color: #eee }"),
        case("no match", "<h2>Rooms</h2>"),
    ],
    "vault.text-steps": [
        case(
            "pass",
            '<p>Loft</p><p class="b">Sea</p>',
            "p { color: #222 } .b { color: #666 }",
        ),
        case(
            "fail",
            '<p>Loft</p><p class="b">Sea</p><p class="c">Sand</p>',
            "p { color: #222 } .b { color: #555 } .c { color: #6b6b6b }",
        ),
        case(
            "fail",
            '<p>Loft</p><p class="b">Sea</p>',
            "p { color: #222 } .b { color: #999 }",
        ),
        case("fail", "<p>Loft</p>", "p { color: rgb(0 0 0 / 0.7) }"),
        case(
            "pass",
            '<p>Loft</p><p class="b">Sea</p><p class="err">Name is missing</p>',
            "p { color: #222 } .b { color: #666 } .err { color: #b91c1c }",
        ),
        case(
            "pass",
            '<p>Loft</p><p class="b">Sea</p><label>Name <input disabled></label>'
            "<fieldset disabled><label>Town</label></fieldset><input id='t' disabled><label for='t'>Post</label>",
            "p { color: #222 } .b { color: #666 } label { color: #aaa }",
        ),
        case("no match", '<img alt="" width="9" height="9">'),
    ],
    "vault.text-on-dark": [
        case("pass", PROSE, NIGHT + " p { color: #e6e6e6 }"),
        case("fail", PROSE, NIGHT + " p { color: #fff }"),
        case("pass", PROSE, "body { background: #172554; color: #fff }"),
        case(
            "fail",
            "<figcaption>Sea side</figcaption>",
            NIGHT + " figcaption { color: #888 }",
        ),
        case(
            "pass", "<h2>Sea side</h2>", NIGHT + " h2 { color: #888; font-size: 32px }"
        ),
        case(
            "pass",
            "<p>Sea side</p>",
            NIGHT + " p { color: #888; font: bold 20px serif }",
        ),
        case(
            "fail",
            '<span class="e">Name is missing</span>',
            NIGHT + " .e { color: #ff8a80 }",
            **parts(status_error=".e"),
        ),
        case(
            "pass",
            '<div class="e">Name is missing</div>',
            NIGHT + " .e { color: #e6e6e6; border-left: 4px solid #ff8a80 }",
            **parts(status_error=".e"),
        ),
        case("no match", PROSE),
    ],
    "vault.dark-ground": [
        case("pass", PROSE, NIGHT),
        case("fail", PROSE, "body { background: #000; color: #eee }"),
        case("fail", PROSE, "body { background: #333; color: #eee }"),
        case("no match", "<video></video>", "body { background: #000 }"),
        case(
            "fail",
            "<section><p>Night</p></section>",
            "section { background: #000; color: #eee }",
        ),
        case(
            "pass",
            "<section><p>Night</p></section>",
            NIGHT + " section { background: #262626 }",
        ),
        case(
            "no match",
            "<section><p>Night</p></section>",
            "section { background: #1e3a8a; color: #eee }",
        ),
        case(
            "fail",
            PROSE,
            "@media (prefers-color-scheme: dark) { body { background: #000; color: #eee } }",
        ),
        case("no match", PROSE),
    ],
    "vault.color-scheme": [
        case("pass", PROSE, metas("light") + ":root { color-scheme: light }"),
        case("fail", PROSE, ":root { color-scheme: light }"),
        case("fail", PROSE, metas("light")),
        case("fail", PROSE, metas("dark") + ":root { color-scheme: light }"),
        case(
            "fail",
            PROSE,
            ':root { color-scheme: light }</style><meta name="color-scheme" content="light"><style>',
        ),
        case(
            "fail", PROSE, metas("light") + ":root { color-scheme: light }" + DARK % ""
        ),
        case(
            "pass",
            PROSE,
            metas("light dark") + ":root { color-scheme: light dark }" + DARK % "",
        ),
        case(
            "fail",
            PROSE,
            metas("dark") + ":root { color-scheme: dark } body { background: #fff }",
        ),
        case("pass", PROSE, metas("dark") + ":root { color-scheme: dark }"),
        case("no match", ""),
    ],
    "vault.colour-pair": [
        case("pass", PROSE, "body { color: #222; background: #fff }"),
        case("fail", PROSE, "p { color: #222 }"),
        case("fail", PROSE, "p { background: #eee }"),
        case("fail", PROSE, "body { background-color: #eee }"),
        case("fail", PROSE, "html { background: #eee }"),
        case(
            "pass",
            PROSE,
            "body { color: #222; background: #fff } p { background: #eee }",
        ),
        case(
            "pass",
            "<div><p>Loft</p></div>",
            "div { color: #222; background: #fff } p { background: #eee }",
        ),
        case("no match", PROSE),
    ],
    "vault.image-fallback-colour": [
        case(
            "pass",
            "<div><h2>Sea side</h2></div>",
            f"div {{ background: {PICTURE} #111; color: #fff }}",
        ),
        case(
            "fail",
            "<div><h2>Sea side</h2></div>",
            f"div {{ background-image: {PICTURE}; color: #111 }}",
        ),
        case(
            "fail",
            "<div><h2>Sea side</h2></div>",
            f"div {{ background: {PICTURE} #ddd; color: #fff }}",
        ),
        case(
            "fail",
            "<div><p>Sea side</p></div>",
            f"div {{ background: {PICTURE} #777; color: #fff }}",
        ),
        case(
            "pass",
            "<div><h2>Sea side</h2></div>",
            f"div {{ background: {PICTURE} #777; color: #fff }}",
        ),
        case("no match", PROSE),
    ],
    "vault.image-wash": [
        case("pass", SLOT, ".wash { background: rgb(0 0 0 / 0.5) }"),
        case("fail", SLOT, ".wash { background: rgb(0 0 0 / 0.95) }"),
        case(
            "fail",
            SLOT,
            ".wash { background: linear-gradient(rgb(0 0 0 / 0.95), rgb(0 0 0 / 0.92)) }",
        ),
        case(
            "pass",
            SLOT,
            ".wash { background: linear-gradient(to top, rgb(0 0 0 / 0.95), transparent) }",
        ),
        case("no match", PROSE),
    ],
    "vault.heading-fill": [
        case("pass", "<h2>Rooms</h2>"),
        case("fail", "<h2>Rooms</h2>", "h2 { background: #eee }"),
        case("fail", '<div role="heading">Rooms</div>', "div { background: #eee }"),
        case(
            "fail",
            "<h2>Rooms</h2>",
            "h2 { background-image: linear-gradient(#eee, #ddd) }",
        ),
        case("no match", PROSE),
    ],
    "vault.disabled-dim": [
        case(
            "pass",
            "<button>Go</button><button disabled class='d'>No</button>",
            "button { background: #1d4ed8 } .d { background: #d1d5db }",
        ),
        case("fail", "<input disabled>", "input { opacity: 0.5 }"),
        case(
            "fail", "<fieldset disabled><input></fieldset>", "fieldset { opacity: 0.5 }"
        ),
        case(
            "fail",
            '<div role="button" aria-disabled="true">No</div>',
            "div { opacity: 0.4 }",
        ),
        case(
            "fail",
            "<button>Go</button><button disabled>No</button>",
            "button { background: #1d4ed8 }",
        ),
        case(
            "fail",
            '<input type="submit" value="Go"><input type="submit" value="No" disabled>',
            "input { background: #1d4ed8 }",
        ),
        case(
            "no match",
            '<table><tr aria-disabled="true"><td>Full</td></tr></table>',
            "tr { opacity: 0.5 }",
        ),
        case("no match", "<button>Go</button>"),
    ],
    "vault.price-ground": [
        case(
            "pass",
            "<section><p>Loft</p><p>£20 a night</p></section>",
            "section { background: #eee; color: #111 }",
        ),
        case(
            "fail",
            '<p>Loft</p><div class="band"><p>£20 a night</p></div>',
            ".band { background: #111; color: #fff }",
        ),
        case(
            "fail",
            '<p>Loft</p><p class="band">From £20</p>',
            ".band { background: #ddd }",
        ),
        case("fail", "<p>Loft £20</p>", "p { color: #aaa }"),
        case(
            "pass",
            '<div class="card"><p>£20 buys a bed in the loft room, with breakfast.</p></div>',
            ".card { background: #eee }",
        ),
        case(
            "no match",
            "<button>£20</button>",
            "button { background: #1d4ed8; color: #fff }",
        ),
        case("no match", PROSE),
    ],
    "vault.region-fill": [
        case("pass", "<aside>Filters</aside>", "aside { background: #f3f4f6 }"),
        case("fail", "<aside>Filters</aside>", "aside { background: #bfdbfe }"),
        case("fail", "<nav>Home</nav>", "nav { background: #1d4ed8; color: #fff }"),
        case("fail", '<div role="toolbar">Bold</div>', "div { background: #bfdbfe }"),
        case(
            "pass",
            "<header><nav>Home</nav></header><aside>Filters</aside>",
            "header { background: #1d4ed8; color: #fff }",
        ),
        case(
            "pass",
            '<nav class="s">Rooms</nav><aside>Filters</aside>',
            ".s { background: #bfdbfe }",
            **parts(service_bar=".s"),
        ),
        case("no match", PROSE),
    ],
    "vault.bar-ground": [
        case(
            "pass",
            "<header><nav>Home</nav></header><p>Prose</p>",
            "header { background: #1d4ed8; color: #fff }",
        ),
        case(
            "fail",
            "<header>Acme</header><nav>Home</nav>",
            "header, nav { background: #1d4ed8; color: #fff }",
        ),
        case(
            "pass",
            '<header class="b">Acme</header><nav class="s">Rooms</nav>',
            ".b { background: #1d4ed8; color: #fff } .s { background: #bfdbfe }",
            **parts(brand_bar=".b", service_bar=".s"),
        ),
        case(
            "fail",
            '<header class="b">Acme</header><nav class="s">Rooms</nav>',
            ".b { background: #bfdbfe } .s { background: #1d4ed8; color: #fff }",
            **parts(brand_bar=".b", service_bar=".s"),
        ),
        case(
            "fail",
            '<header class="b">Acme</header><nav class="s">Rooms</nav>',
            ".b { background: #0b1d4d; color: #fff } .s { background: #1d4ed8; color: #fff }",
            **parts(brand_bar=".b", service_bar=".s"),
        ),
        case(
            "fail",
            '<div role="toolbar">Bold</div>',
            "div { background: #1d4ed8; color: #fff }",
        ),
        case(
            "fail",
            '<div class="c">We use cookies</div>',
            ".c { background: #1d4ed8; color: #fff }",
            **parts(cookie_banner=".c"),
        ),
        case("no match", PROSE),
    ],
    "vault.tag-fill": [
        case(
            "pass",
            '<span class="t">Sold out</span>',
            ".t { background: #fee2e2; color: #7f1d1d }",
            **parts(tag=".t"),
        ),
        case(
            "fail",
            '<span class="t">Sold out</span>',
            ".t { background: #7f1d1d; color: #fff }",
            **parts(tag=".t"),
        ),
        case(
            "fail",
            '<span class="t">Sold out</span>',
            ".t { color: #7f1d1d }",
            **parts(tag=".t"),
        ),
        case(
            "fail",
            '<span class="t">New</span>',
            ".t { background: #7f1d1d; color: #fff }",
            **parts(badge=".t"),
        ),
        case(
            "pass",
            '<span class="t">New</span><span class="n">3</span>',
            ".t { background: #dbeafe; color: #1e3a8a } .n { background: #b91c1c; color: #fff }",
            **parts(tag=".t, .n"),
        ),
        case("no match", PROSE),
    ],
    "vault.list-header-fill": [
        case(
            "pass",
            '<h3 class="h">Today</h3><ul><li>Loft</li></ul>',
            ".h { background: #eee }",
            **parts(list_header=".h"),
        ),
        case(
            "fail",
            '<h3 class="h">Today</h3><ul><li>Loft</li></ul>',
            **parts(list_header=".h"),
        ),
        case(
            "fail",
            '<h3 class="h">Today</h3><ul><li>Loft</li></ul>',
            ".h { background: #1d4ed8; color: #fff }",
            **parts(list_header=".h"),
        ),
        case("no match", "<h3>Today</h3><ul><li>Loft</li></ul>"),
    ],
    "vault.caption-colours": [
        case("pass", cue("::cue { color: #fff; background-color: #000 }")),
        case("pass", cue("::cue { color: #fff; background: rgb(0 0 0 / 0.8) }")),
        case("fail", cue("::cue { color: #666; background-color: #000 }")),
        case("fail", cue("::cue { color: #fff; background-color: rgb(0 0 0 / 0.3) }")),
        case("fail", cue("::cue { color: yellow }")),
        case("fail", cue("::cue { background-color: #000 }")),
        case("no match", "<video></video>"),
    ],
    "vault.native-accent": [
        case(
            "pass",
            ACT + TICK,
            ".a { background: #1d4ed8; color: #fff } :root { accent-color: #1d4ed8 }",
            **ACTION,
        ),
        case("fail", ACT + TICK, ".a { background: #1d4ed8; color: #fff }", **ACTION),
        case("no match", PROSE),
    ],
    "vault.text-colour-strength": [
        case("pass", "<p>Saved</p>", "p { color: #15803d }"),
        case("fail", "<p>Saved</p>", "p { color: #16a34a }"),
        case("no match", "<p>Saved</p>", "p { color: #222 }"),
    ],
    "vault.selection-colour": [
        case("pass", PROSE, "::selection { background: #bfdbfe; color: #111 }"),
        case("fail", PROSE, "::selection { background: #bfdbfe }"),
        case("no match", PROSE),
    ],
    "vault.switch-on": [
        case(
            "pass",
            ACT + '<input type="checkbox" role="switch" class="s" checked>',
            ".a { background: #1d4ed8 } .s { appearance: none; width: 40px; height: 20px; background: #777 } .s:checked { background: #1d4ed8 }",
            **ACTION,
        ),
        case(
            "fail",
            ACT + '<input type="checkbox" role="switch" class="s" checked>',
            ".a { background: #1d4ed8 } .s { appearance: none; width: 40px; height: 20px; background: #777 } .s:checked { background: #7c3aed }",
            **ACTION,
        ),
        case("no match", TICK),
    ],
    "vault.skeleton-colour": [
        case(
            "pass",
            '<div class="k" style="height: 20px; background: #e8e8e8"></div>',
            **parts(skeleton=".k"),
        ),
        case(
            "fail",
            '<div class="k" style="height: 20px; background: #777"></div>',
            **parts(skeleton=".k"),
        ),
        case("no match", PROSE),
    ],
    "vault.status-hue": [
        case(
            "pass",
            '<p class="e">Name is missing</p>',
            ".e { border-left: 4px solid #b91c1c }",
            **parts(status_error=".e"),
        ),
        case(
            "fail",
            '<p class="e">Name is missing</p>',
            ".e { border-left: 4px solid #15803d }",
            **parts(status_error=".e"),
        ),
        case(
            "no match",
            '<p class="i">Check in from 3</p>',
            ".i { border-left: 4px solid #6b7280 }",
            **parts(status_information=".i"),
        ),
        case("no match", PROSE),
    ],
    "vault.gradient-kind": [
        case("pass", painted("linear-gradient(#111, #999)")),
        case("pass", painted("radial-gradient(#fff, #999)")),
        case(
            "fail",
            painted(
                "radial-gradient(at 0 0, #fff, transparent), radial-gradient(at 100% 0, #999, transparent)"
            ),
        ),
        case("fail", painted(f"radial-gradient(#000, transparent), {PICTURE}")),
        case(
            "fail",
            SLOT,
            ".wash { background: radial-gradient(rgb(0 0 0 / 0.5), transparent) }",
        ),
        case("fail", painted("conic-gradient(#111, #999)")),
        case(
            "pass",
            '<div style="width: 80px; height: 80px; border-radius: 50%; background-image: conic-gradient(#111 40%, #ddd 0)"></div>',
        ),
        case(
            "pass",
            '<div role="progressbar" style="width: 80px; height: 80px; background-image: conic-gradient(#111 40%, #ddd 0)"></div>',
        ),
        case(
            "pass",
            '<div class="c" style="height: 80px; background-image: conic-gradient(#111 40%, #ddd 0)"></div>',
            **parts(chart=".c"),
        ),
        case("fail", painted("repeating-linear-gradient(#111 0 4px, #999 4px 8px)")),
        case(
            "pass",
            '<div class="b" style="height: 80px; background-image: repeating-linear-gradient(#111 0 4px, #999 4px 8px)"></div>',
            **parts(brand_fill=".b"),
        ),
        case("no match", PROSE),
    ],
    "vault.gradient-space": [
        case("pass", painted("linear-gradient(in oklab, #36c, #c33)")),
        case("pass", painted("linear-gradient(in oklch longer hue, red, blue)")),
        case("pass", painted("linear-gradient(oklch(0.5 0.2 20), oklch(0.7 0.1 200))")),
        case("pass", painted("linear-gradient(lab(30 40 20), lab(70 -30 -20))")),
        case("no match", painted("linear-gradient(#3366cc, #3065cb)")),
        case("no match", painted("linear-gradient(rgb(0 0 0 / 0.6), transparent)")),
        case("fail", painted("linear-gradient(#36c, #c33)")),
        case("fail", painted("linear-gradient(hsl(200 80% 40%), #fff)")),
        case("fail", painted("linear-gradient(in srgb, #36c, #c33)")),
        case("no match", PROSE),
        case("no match", painted("linear-gradient(#888, #999)")),
        case("no match", painted("linear-gradient(#36c, transparent, #c33)")),
        case("no match", painted("linear-gradient(red 50%, green 50%)")),
        case("fail", painted("linear-gradient(red 20%, green 80%)")),
        case("fail", painted("linear-gradient(red, green)")),
        case(
            "fail",
            painted("linear-gradient(#888, #999), linear-gradient(90deg, red, green)"),
        ),
    ],
    "vault.gradient-text": [
        case("pass", "<h1>Sea</h1>" + painted("linear-gradient(#eee, #ddd)", "Loft")),
        case(
            "fail",
            "<h1>Sea</h1>",
            "h1 { background: linear-gradient(#36c, #c33); -webkit-background-clip: text; color: transparent }",
        ),
        case(
            "fail",
            "<div><b>Sea</b></div>",
            "div { background: linear-gradient(#36c, #c33); background-clip: text; color: transparent }",
        ),
        case(
            "no match",
            "<h1>Sea</h1>",
            "h1 { background: linear-gradient(#36c, #c33); background-clip: text; color: transparent }",
            **parts(brand_fill="h1"),
        ),
        case("no match", "<h1>Sea</h1>"),
    ],
    "vault.gradient-place": [
        case(
            "pass",
            "<section class='h'><h1>Sea</h1></section>",
            ".h { background-image: linear-gradient(#eee, #ddd) }",
            **parts(hero=".h"),
        ),
        case(
            "fail",
            "<form><input></form>",
            "form { background-image: linear-gradient(#eee, #ddd) }",
        ),
        case(
            "fail",
            "<table><tr><td>Loft</td></tr></table>",
            "td { background-image: linear-gradient(#eee, #ddd) }",
        ),
        case(
            "fail",
            '<div role="listbox"><div role="option">Loft</div></div>',
            "[role=listbox] { background-image: linear-gradient(#eee, #ddd) }",
        ),
        case(
            "fail",
            "<div><form><input></form></div>",
            "div { background-image: linear-gradient(#eee, #ddd) }",
        ),
        case(
            "fail",
            "<section class='h'><h1>Sea</h1></section>",
            ".h { background-image: radial-gradient(#eee, #ddd) }",
            **parts(hero=".h"),
        ),
        case(
            "fail",
            "<section class='h'><h1>Sea</h1><div class='g'></div></section>",
            ".g { height: 80px; background-image: radial-gradient(#eee, #ddd) }",
            **parts(hero=".h"),
        ),
        case("fail", "<div>Sea</div>", "div { text-shadow: 0 0 8px #36c }"),
        case("pass", "<h1>Sea</h1>", "h1 { text-shadow: 1px 1px 2px #777 }"),
        case("no match", PROSE),
    ],
}
