from style_cases import case

PLAIN = "<p>Quiet rooms by the sea.</p>"
MONO = "body { font: 16px monospace }"
INHERIT = "input, button, select, textarea { font: inherit }"
FIELD = '<input aria-label="Name">'
ALL_FOUR = (
    '<input aria-label="Name"><button>Go</button>'
    '<select aria-label="Room"><option>One</option></select><textarea aria-label="Note"></textarea>'
)
EDITOR = '<div role="textbox" aria-multiline="true" aria-label="Note">Hello</div>'
CARDS = '<ul><li class="card">Loft</li><li class="card">Attic</li></ul>'
ONE_SET = '<div><div class="card a">Loft</div><div class="card b">Attic</div></div>'
CARD = {"parts": {"card": ".card"}}
RADII = {"parts": {"card": ".card", "tag": ".tag"}}
PHOTO = (
    '<img class="ph" alt="Sea" width="80" height="60" src="data:image/gif;base64,'
    'R0lGODlhAQABAIAAAP///wAAACH5BAEAAAAALAAAAAABAAEAAAICRAEAOw==">'
)
IMAGE = {"parts": {"image": ".ph"}}
HAIRLINE = ".ph { outline: 1px solid rgba(0, 0, 0, 0.1); outline-offset: -1px }"
DARK = "body { background: #111; color: #eee } "
BOX = '<div class="a">Loft</div>'

CASES = {
    "vault.control-font": [
        case("pass", ALL_FOUR, MONO + INHERIT),
        case(
            "pass",
            ALL_FOUR,
            MONO + "input, button, select, textarea { font: 16px monospace }",
        ),
        case("fail", FIELD, MONO),
        case("fail", "<button>Go</button>", MONO + "button { font-family: inherit }"),
        case("fail", "<button>Go</button>", MONO + "button { font-size: 16px }"),
        case("fail", '<select aria-label="Room"><option>One</option></select>', MONO),
        case("fail", '<textarea aria-label="Note"></textarea>', MONO),
        case("no match", PLAIN),
    ],
    "vault.caret-shape": [
        case("pass", FIELD + '<textarea aria-label="Note"></textarea>'),
        case("fail", FIELD, "input { caret-shape: block }"),
        case(
            "fail",
            '<textarea aria-label="Note"></textarea>',
            "textarea { caret-shape: bar }",
        ),
        case(
            "fail", "<div contenteditable>Note</div>", "div { caret-shape: underscore }"
        ),
        case(
            "no match",
            '<div contenteditable="false">Note</div>',
            "div { caret-shape: block }",
        ),
        case(
            "no match",
            '<input type="checkbox" aria-label="Sea">',
            "body { caret-shape: block }",
        ),
        case("no match", PLAIN, "body { caret-shape: block }"),
    ],
    "vault.textarea-resize": [
        case("pass", '<textarea aria-label="Note"></textarea>'),
        case(
            "pass",
            '<textarea aria-label="Note"></textarea>',
            "textarea { resize: vertical }",
        ),
        case(
            "pass",
            '<textarea aria-label="Note"></textarea>',
            "textarea { resize: block }",
        ),
        case(
            "fail",
            '<textarea aria-label="Note"></textarea>',
            "textarea { resize: none }",
        ),
        case(
            "fail",
            '<textarea aria-label="Note"></textarea>',
            "textarea { resize: horizontal }",
        ),
        case(
            "fail",
            '<textarea aria-label="Note"></textarea>',
            "textarea { resize: inline }",
        ),
        case("fail", EDITOR, "div { height: 60px; overflow: auto }"),
        case("pass", EDITOR, "div { height: 60px; overflow: auto; resize: vertical }"),
        case(
            "no match",
            '<textarea aria-label="Note"></textarea>',
            "textarea { field-sizing: content; resize: none }",
        ),
        case("no match", EDITOR),
        case("no match", FIELD),
    ],
    "vault.touch-action": [
        case("pass", "<button>Go</button>", "button { touch-action: manipulation }"),
        case("pass", "<button>Go</button>", "html { touch-action: manipulation }"),
        case("pass", "<button>Go</button>", "body { touch-action: manipulation }"),
        case("fail", "<button>Go</button>"),
        case("fail", "<button>Go</button>", "button { touch-action: pan-x pan-y }"),
        case("fail", "<details><summary>More</summary>Sea</details>"),
        case("fail", '<div role="tab">Rooms</div>'),
        case(
            "no match",
            '<input type="range" aria-label="Price">',
            "input { touch-action: pan-y }",
        ),
        case(
            "no match",
            '<canvas width="50" height="50"></canvas>',
            "canvas { touch-action: none } body { touch-action: auto }",
        ),
        case("fail", PLAIN, "body { touch-action: none }"),
        case("fail", PLAIN, "html { touch-action: pan-y }"),
        case("fail", PLAIN, "body { touch-action: pan-x pan-y }"),
        case("fail", "<main><p>Sea</p></main>", "main { touch-action: none }"),
        case(
            "fail", "<article><p>Sea</p></article>", "article { touch-action: pan-x }"
        ),
        case("pass", PLAIN, "body { touch-action: pan-y pinch-zoom }"),
        case("no match", PLAIN),
    ],
    "vault.border-width": [
        case("pass", "<p>a</p><hr><p>b</p>"),
        case(
            "pass",
            "<p>a</p><hr><p>b</p>",
            "hr { border: 0; border-top: 1px solid #ccc }",
        ),
        case(
            "pass",
            "<p>a</p><hr><p>b</p>",
            "hr { border: 0; border-bottom: 1px solid #ccc }",
        ),
        case(
            "pass",
            "<p>a</p><hr><p>b</p>",
            "hr { border: 0; height: 1px; background: #ccc }",
        ),
        case(
            "fail",
            "<p>a</p><hr><p>b</p>",
            "hr { border: 0; border-top: 2px solid #ccc }",
        ),
        case(
            "fail",
            "<p>a</p><hr><p>b</p>",
            "hr { border: 0; border-bottom: 3px solid #ccc }",
        ),
        case(
            "fail",
            "<p>a</p><hr><p>b</p>",
            "hr { border: 0; height: 4px; background: #ccc }",
        ),
        case(
            "pass",
            BOX + "<hr>" + BOX,
            ".a { border: 1px solid #000 } hr { border: 0; border-top: 2px solid }",
        ),
        case("fail", BOX, ".a { border: 3px solid #000 }"),
        case("fail", BOX + BOX, ".a { border-bottom: 3px solid #ccc }"),
        case("fail", BOX, ".a { border: 3px dashed #000 }"),
        case("no match", BOX, ".a { border: 4px solid transparent }"),
        case("pass", FIELD, "input { border: 2px solid #000 }"),
        case("fail", FIELD, "input { border: 3px solid #000 }"),
        case("fail", FIELD, "input { border: 0 solid; border-bottom: 4px solid #000 }"),
        case(
            "pass",
            '<a href="/a" aria-current="page" class="a">Rooms</a>',
            ".a { border-bottom: 2px solid #06c }",
        ),
        case(
            "pass",
            '<div role="tab" aria-selected="true" class="a">Rooms</div>',
            ".a { border: 2px solid #06c }",
        ),
        case(
            "fail",
            '<div role="tab" aria-selected="true" class="a">Rooms</div>',
            ".a { border: 5px solid #06c }",
        ),
        case("no match", PLAIN),
    ],
    "vault.border-style": [
        case("pass", BOX, ".a { border: 1px solid }"),
        case("pass", ALL_FOUR + "<p>a</p>"),
        case("fail", BOX, ".a { border: 3px double }"),
        case("fail", BOX, ".a { border: 3px groove }"),
        case("fail", BOX, ".a { border: 3px ridge }"),
        case("fail", BOX, ".a { border: 3px inset }"),
        case("fail", BOX, ".a { border: 3px outset }"),
        case("fail", BOX, ".a { border-left: 3px double }"),
        case("fail", BOX, ".a { border-right: 3px ridge }"),
        case("fail", FIELD, "input { border: 2px inset #999 }"),
        case(
            "fail",
            "<table><tr><td>One</td></tr></table>",
            "td { border-top: 3px double }",
        ),
        case("fail", BOX, ".a { border: 1px dashed }"),
        case("pass", BOX, ".a { border-top: 1px dashed }"),
        case("pass", BOX, ".a { border-bottom: 1px dotted }"),
        case("pass", BOX, ".a { border-left: 1px dashed }"),
        case("no match", ""),
    ],
    "vault.border-image": [
        case(
            "pass",
            BOX,
            ".a { border: 4px solid; border-image: linear-gradient(red, blue) 1 }",
        ),
        case(
            "pass",
            BOX,
            ".a { border-bottom: 4px solid; border-image: linear-gradient(red, blue) 1 }",
        ),
        case(
            "fail",
            BOX,
            ".a { border-width: 4px; border-image: linear-gradient(red, blue) 1 }",
        ),
        case(
            "fail",
            BOX,
            ".a { border: 4px solid; border-radius: 8px; border-image: linear-gradient(red, blue) 1 }",
        ),
        case(
            "fail",
            FIELD,
            "input { border: 2px solid; border-image: linear-gradient(red, blue) 1 }",
        ),
        case(
            "fail",
            '<div role="button" class="a">Go</div>',
            ".a { border: 2px solid; border-image: linear-gradient(red, blue) 1 }",
        ),
        case(
            "pass",
            BOX,
            ".a { border: 2px solid transparent; border-radius: 8px; background: linear-gradient(#fff, #fff) padding-box,"
            " linear-gradient(red, blue) border-box }",
        ),
        case(
            "fail",
            BOX,
            ".a { padding: 2px; border-radius: 8px; background: linear-gradient(#fff, #fff) padding-box,"
            " linear-gradient(red, blue) border-box }",
        ),
        case(
            "fail",
            FIELD,
            "input { border: 2px solid transparent; background: linear-gradient(#fff, #fff) padding-box,"
            " linear-gradient(red, blue) border-box }",
        ),
        case("no match", PLAIN),
    ],
    "vault.edge-alpha": [
        case("pass", FIELD, "input { border: 1px solid #767676 }"),
        case("pass", FIELD),
        case("pass", FIELD, "input { border: 1px solid rgba(0, 0, 0, 0.6) }"),
        case("fail", FIELD, "input { border: 1px solid rgba(0, 0, 0, 0.2) }"),
        case(
            "fail",
            '<div style="background: #333"><input aria-label="Name"></div>',
            "input { border: 1px solid rgba(0, 0, 0, 0.6); background: transparent }",
        ),
        case(
            "fail",
            '<div role="tab" aria-selected="true" class="a">Rooms</div>',
            ".a { border-bottom: 0; border-top: 2px solid rgba(0, 0, 0, 0.2) }",
        ),
        case("no match", BOX, ".a { border: 1px solid rgba(0, 0, 0, 0.1) }"),
        case("no match", PLAIN),
    ],
    "vault.heading-rule": [
        case("pass", "<h2>Rooms</h2>"),
        case("pass", "<h2>Rooms</h2>", "h2 { border-top: 1px solid }"),
        case("pass", "<h2>Rooms</h2>", "h2 { border: 0 solid }"),
        case(
            "no match", "<h2>Rooms</h2>", "h2 { border: 1px solid; text-align: center }"
        ),
        case(
            "no match", "<h2>Rooms</h2>", "h2 { border-bottom: 4px solid transparent }"
        ),
        case("fail", "<h2>Rooms</h2>", "h2 { border-bottom: 1px solid }"),
        case(
            "fail",
            "<h2>Rooms</h2>",
            "h2 { border-top: 1px solid; border-bottom: 1px solid; text-align: center }",
        ),
        case("fail", "<h2>Rooms</h2><hr><p>Sea</p>"),
        case("pass", "<hr><h2>Rooms</h2><hr><p>Sea</p>", "h2 { text-align: center }"),
        case("no match", PLAIN),
    ],
    "vault.side-accent": [
        case("pass", BOX, ".a { border: 3px solid }"),
        case("no match", BOX, ".a { border-left: 1px solid }"),
        case("fail", BOX, ".a { border-left: 4px solid }"),
        case("fail", BOX, ".a { border-right: 4px solid }"),
        case(
            "no match",
            "<blockquote>Sea</blockquote>",
            "blockquote { border-left: 4px solid }",
        ),
        case("no match", "<aside>Sea</aside>", "aside { border-left: 4px solid }"),
        case(
            "no match",
            '<div role="alert" class="a">Full</div>',
            ".a { border-left: 4px solid }",
        ),
        case(
            "no match",
            '<div role="note" class="a">Full</div>',
            ".a { border-left: 4px solid }",
        ),
        case("no match", "<pre>a = 1</pre>", "pre { border-left: 4px solid }"),
        case("no match", "<figure>Sea</figure>", "figure { border-left: 4px solid }"),
        case(
            "no match",
            '<nav><a class="a" href="/a" aria-current="page">Rooms</a></nav>',
            ".a { border-left: 4px solid }",
        ),
        case(
            "no match",
            '<nav><ul><li class="a"><a href="/a" aria-current="page">Rooms</a></li></ul></nav>',
            ".a { border-left: 4px solid }",
        ),
        case(
            "fail",
            '<nav><a class="a" href="/a" aria-current="false">Rooms</a></nav>',
            ".a { border-left: 4px solid }",
        ),
        case("no match", ""),
    ],
    "vault.radius-scale": [
        case(
            "pass",
            '<button>Go</button><div class="card">Loft</div>',
            "button { border-radius: 6px } .card { border-radius: 8px }",
            **CARD,
        ),
        case(
            "fail",
            "<p class=a>a</p><p class=b>b</p><p class=c>c</p><p class=d>d</p><p class=e>e</p><p class=f>f</p>",
            "p { height: 60px } "
            + "".join(
                f".{n} {{ border-radius: {r}px }} "
                for n, r in zip("abcdef", (2, 4, 6, 8, 12, 16), strict=True)
            ),
        ),
        case(
            "fail",
            '<button>Go</button><div class="card">Loft</div>',
            "button { border-radius: 8px } .card { border-radius: 4px }",
            **CARD,
        ),
        case(
            "fail",
            '<div class="card">Loft</div><dialog open>Book</dialog>',
            ".card { border-radius: 8px } dialog { border-radius: 4px }",
            **CARD,
        ),
        case(
            "fail",
            "<button>Go</button><dialog open>Book</dialog>",
            "button { border-radius: 8px } dialog { border-radius: 4px }",
        ),
        case(
            "fail",
            '<button>Go</button><div role="menu">Sort</div>',
            "button { border-radius: 8px } div { border-radius: 4px }",
        ),
        case(
            "fail",
            '<button>Go</button><span class="tag">New</span>',
            "button { border-radius: 4px } .tag { border-radius: 8px }",
            **RADII,
        ),
        case(
            "fail",
            '<button>Go</button><input type="checkbox" aria-label="Sea">',
            "button { border-radius: 4px } input { appearance: none; width: 20px; height: 20px; border: 1px solid; border-radius: 8px }",
        ),
        case(
            "pass",
            '<input type="checkbox" aria-label="Sea"><button>Go</button><span class="tag">New</span>',
            "button { border-radius: 6px } .tag { border-radius: 4px }",
            **RADII,
        ),
        case(
            "pass",
            '<button>Go</button><div class="card">Loft</div>',
            "button { border-radius: 999px } .card { border-radius: 8px }",
            **CARD,
        ),
        case("no match", PLAIN),
    ],
    "vault.shadow-form": [
        case("pass", BOX, ".a { box-shadow: 0 2px 4px rgba(20, 30, 60, 0.2) }"),
        case(
            "pass",
            BOX,
            ".a { box-shadow: 1px 4px 8px rgba(20, 30, 60, 0.2), 0 1px 2px rgba(20, 30, 60, 0.2) }",
        ),
        case("pass", BOX, ".a { box-shadow: 0 0 0 3px #06c }"),
        case("fail", BOX, ".a { box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.2) }"),
        case("fail", BOX, ".a { box-shadow: 0 0 8px rgba(0, 0, 0, 0.2) }"),
        case("fail", BOX, ".a { box-shadow: 0 -4px 8px rgba(0, 0, 0, 0.2) }"),
        case("fail", BOX, ".a { box-shadow: 8px 2px 8px rgba(0, 0, 0, 0.2) }"),
        case("fail", BOX, ".a { box-shadow: -4px 0 8px rgba(0, 0, 0, 0.2) }"),
        case("fail", BOX, ".a { box-shadow: 4px 4px 8px rgba(0, 0, 0, 0.2) }"),
        case("no match", ""),
    ],
    "vault.surface-shadow": [
        case("pass", PLAIN),
        case("fail", BOX, ".a { box-shadow: 0 2px 4px #0003 }"),
        *(
            case("no match", body, ".a { box-shadow: 0 2px 4px #0003 }")
            for body in (
                '<dialog open class="a">Book</dialog>',
                '<div role="alertdialog" class="a">Book</div>',
                '<div role="menu" class="a">Sort</div>',
                '<div role="tooltip" class="a">Sea</div>',
                '<div role="alert" class="a">Full</div>',
                '<div popover class="a" style="display: block">Sea</div>',
                '<div role="listbox" class="a">Sort</div>',
                '<button class="a">Go</button>',
                '<input type="submit" class="a" value="Go">',
                '<div role="button" class="a">Go</div>',
                '<a href="/a" class="a">Rooms</a>',
                '<header class="a" style="position: sticky; top: 0">Sea</header>',
                '<header class="a" style="position: fixed; top: 0">Sea</header>',
            )
        ),
        case("no match", ""),
    ],
    "vault.card-treatment": [
        case(
            "pass",
            ONE_SET,
            ".card { border: 1px solid #ccc; box-shadow: 0 1px 2px #0003 }",
            **CARD,
        ),
        case(
            "fail",
            ONE_SET,
            ".card { border: 1px solid #ccc } .b { border: 4px solid red }",
            **CARD,
        ),
        case(
            "fail",
            ONE_SET,
            ".card { border: 1px solid #ccc } .b { border-width: 4px }",
            **CARD,
        ),
        case(
            "fail",
            ONE_SET,
            ".card { border: 1px solid #ccc } .b { border-color: red }",
            **CARD,
        ),
        case(
            "fail",
            ONE_SET,
            ".card { border: 1px solid #ccc } .b { border-left: 4px solid #ccc }",
            **CARD,
        ),
        case(
            "fail", ONE_SET, ".card { border: 1px solid #ccc } .b { border: 0 }", **CARD
        ),
        case("fail", ONE_SET, ".b { box-shadow: 0 1px 2px #0003 }", **CARD),
        case(
            "pass",
            '<div><div class="card">Loft</div></div><div><div class="card b">Attic</div></div>',
            ".card { border: 1px solid #ccc } .b { border: 4px solid red }",
            **CARD,
        ),
        case("pass", ONE_SET, ".b { color: #06c }", **CARD),
        case(
            "pass",
            '<div><div class="card">Loft</div><div class="card b" aria-selected="true">Attic</div></div>',
            ".card { border: 1px solid #ccc } .b { border: 2px solid #06c }",
            **CARD,
        ),
        case("no match", CARDS.replace("card", "row"), **CARD),
    ],
    "vault.border-shadow": [
        case("no match", BOX, ".a { border: 1px solid #ccc }"),
        case("no match", BOX, ".a { box-shadow: 0 8px 48px #0003 }"),
        case(
            "pass",
            BOX,
            ".a { border: 1px solid transparent; box-shadow: 0 8px 48px #0003 }",
        ),
        case("no match", BOX, ".a { border: 0 solid; box-shadow: 0 8px 48px #0003 }"),
        case(
            "no match", BOX, ".a { border: 1px solid #ccc; box-shadow: 0 0 0 3px #06c }"
        ),
        case(
            "no match", BOX, ".a { border: 1px solid #000; box-shadow: 4px 4px 0 #000 }"
        ),
        case(
            "no match",
            BOX,
            ".a { border: 4px solid #000; box-shadow: 0 8px 48px #0003 }",
        ),
        case(
            "fail", BOX, ".a { border: 1px solid #ccc; box-shadow: 0 8px 48px #0003 }"
        ),
        case(
            "no match",
            '<dialog open class="a">Book</dialog>',
            ".a { border: 1px solid #ccc; box-shadow: 0 8px 48px #0003 }",
        ),
        *(
            case(want, BOX, f".a {{ border: 1px solid #ccc; box-shadow: {shadow} }}")
            for want, shadow in (
                ("fail", "0 8px 32px rgb(0 0 0 / 0.12)"),
                ("fail", "0 1px 2px #0002, 0 8px 40px #0003"),
                ("no match", "0 4px 31px #0003"),
                ("no match", "0 8px 40px -12px #0003"),
                ("no match", "0 8px 48px rgb(0 0 0 / 0.1)"),
                ("no match", "inset 0 8px 48px #0003"),
            )
        ),
        case("no match", PLAIN),
    ],
    "vault.dark-raise": [
        *(
            case("pass", body, DARK + ".a { background: #222; color: #eee }")
            for body in (
                '<dialog open class="a">Book</dialog>',
                '<div role="menu" class="a">Sort</div>',
                '<div role="listbox" class="a">Sort</div>',
                '<div role="dialog" class="a">Book</div>',
                '<div popover class="a" style="display: block">Sea</div>',
            )
        ),
        case("fail", '<div role="menu" class="a">Sort</div>', DARK),
        case(
            "fail",
            '<dialog open class="a">Book</dialog>',
            DARK + ".a { background: #000; color: #eee }",
        ),
        case(
            "fail",
            '<div role="menu" class="a">Sort</div>',
            "@media (prefers-color-scheme: dark) { " + DARK + "}",
        ),
        case("no match", '<div role="menu" class="a">Sort</div>'),
        case("no match", PLAIN, DARK),
    ],
    "vault.image-edge": [
        case("pass", PHOTO, HAIRLINE, **IMAGE),
        case(
            "pass",
            PHOTO,
            DARK
            + ".ph { outline: 1px solid rgba(255, 255, 255, 0.1); outline-offset: -1px }",
            **IMAGE,
        ),
        case("fail", PHOTO, "", **IMAGE),
        case("fail", PHOTO, ".ph { outline: 1px solid rgba(0, 0, 0, 0.1) }", **IMAGE),
        case(
            "fail",
            PHOTO,
            ".ph { outline: 1px solid rgba(0, 0, 0, 0.5); outline-offset: -1px }",
            **IMAGE,
        ),
        case(
            "fail",
            PHOTO,
            ".ph { outline: 4px solid rgba(0, 0, 0, 0.1); outline-offset: -1px }",
            **IMAGE,
        ),
        case(
            "fail",
            PHOTO,
            ".ph { outline-color: rgba(0, 0, 0, 0.1); outline-offset: -1px }",
            **IMAGE,
        ),
        case(
            "fail",
            PHOTO,
            ".ph { forced-color-adjust: none; outline: 1px solid rgba(0, 0, 0, 0.1); outline-offset: -1px }",
            **IMAGE,
        ),
        case("fail", PHOTO, DARK + HAIRLINE, **IMAGE),
        case(
            "fail",
            PHOTO,
            ".ph { outline: 1px solid rgba(255, 255, 255, 0.1); outline-offset: -1px }",
            **IMAGE,
        ),
        case("no match", PHOTO),
    ],
}
