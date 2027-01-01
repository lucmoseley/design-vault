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
        case(
            "pass",
            ALL_FOUR,
            MONO + INHERIT,
            title="passes form controls that inherit the page font",
        ),
        case(
            "pass",
            ALL_FOUR,
            MONO + "input, button, select, textarea { font: 16px monospace }",
            title="passes form controls given the page's own font by declaration",
        ),
        case(
            "fail",
            FIELD,
            MONO,
            title="fails a text field left in the browser's control font",
        ),
        case(
            "fail",
            "<button>Go</button>",
            MONO + "button { font-family: inherit }",
            title="fails a button that inherits the typeface but not the text size",
        ),
        case(
            "fail",
            "<button>Go</button>",
            MONO + "button { font-size: 16px }",
            title="fails a button that takes the text size but not the typeface",
        ),
        case(
            "fail",
            '<select aria-label="Room"><option>One</option></select>',
            MONO,
            title="fails a select left in the browser's control font",
        ),
        case(
            "fail",
            '<textarea aria-label="Note"></textarea>',
            MONO,
            title="fails a text area left in the browser's control font",
        ),
        case("no match", PLAIN, title="leaves out a page with no form controls"),
    ],
    "vault.caret-shape": [
        case(
            "pass",
            FIELD + '<textarea aria-label="Note"></textarea>',
            title="passes a text field and a text area with the platform caret",
        ),
        case(
            "fail",
            FIELD,
            "input { caret-shape: block }",
            title="fails a block caret on a text field",
        ),
        case(
            "fail",
            '<textarea aria-label="Note"></textarea>',
            "textarea { caret-shape: bar }",
            title="fails a bar caret set on a text area",
        ),
        case(
            "fail",
            "<div contenteditable>Note</div>",
            "div { caret-shape: underscore }",
            title="fails an underscore caret on an editable region",
        ),
        case(
            "no match",
            '<div contenteditable="false">Note</div>',
            "div { caret-shape: block }",
            title="leaves out a region marked as not editable #1037",
        ),
        case(
            "no match",
            '<input type="checkbox" aria-label="Sea">',
            "body { caret-shape: block }",
            title="leaves out a checkbox, which takes no typed text #1037",
        ),
        case(
            "no match",
            PLAIN,
            "body { caret-shape: block }",
            title="leaves out a page with nothing to type into",
        ),
    ],
    "vault.textarea-resize": [
        case(
            "pass",
            '<textarea aria-label="Note"></textarea>',
            title="passes a text area at the browser's default resize",
        ),
        case(
            "pass",
            '<textarea aria-label="Note"></textarea>',
            "textarea { resize: vertical }",
            title="passes a text area resizable vertically",
        ),
        case(
            "pass",
            '<textarea aria-label="Note"></textarea>',
            "textarea { resize: block }",
            title="passes a text area resizable in the block direction",
        ),
        case(
            "fail",
            '<textarea aria-label="Note"></textarea>',
            "textarea { resize: none }",
            title="fails a text area that cannot be resized",
        ),
        case(
            "fail",
            '<textarea aria-label="Note"></textarea>',
            "textarea { resize: horizontal }",
            title="fails a text area resizable only horizontally",
        ),
        case(
            "fail",
            '<textarea aria-label="Note"></textarea>',
            "textarea { resize: inline }",
            title="fails a text area resizable only in the inline direction #1037",
        ),
        case(
            "fail",
            EDITOR,
            "div { height: 60px; overflow: auto }",
            title="fails a declared multiline box of fixed height with no resize #1037",
        ),
        case(
            "pass",
            EDITOR,
            "div { height: 60px; overflow: auto; resize: vertical }",
            title="passes a declared multiline box of fixed height resizable vertically #1037",
        ),
        case(
            "no match",
            '<textarea aria-label="Note"></textarea>',
            "textarea { field-sizing: content; resize: none }",
            title="leaves out a text area that grows with its text",
        ),
        case(
            "no match",
            EDITOR,
            title="leaves out a declared multiline box with no declared height",
        ),
        case("no match", FIELD, title="leaves out a single-line text field"),
    ],
    "vault.touch-action": [
        case(
            "pass",
            "<button>Go</button>",
            "button { touch-action: manipulation }",
            title="passes a button set to manipulation itself",
        ),
        case(
            "pass",
            "<button>Go</button>",
            "html { touch-action: manipulation }",
            title="passes a button covered by manipulation on the page root #1037",
        ),
        case(
            "pass",
            "<button>Go</button>",
            "body { touch-action: manipulation }",
            title="passes a button covered by manipulation on the body #1037",
        ),
        case(
            "fail",
            "<button>Go</button>",
            title="fails a button with no manipulation anywhere above it",
        ),
        case(
            "fail",
            "<button>Go</button>",
            "button { touch-action: pan-x pan-y }",
            title="fails a button that allows panning but not pinch zoom",
        ),
        case(
            "fail",
            "<details><summary>More</summary>Sea</details>",
            title="fails a disclosure summary without manipulation #1037",
        ),
        case(
            "fail",
            '<div role="tab">Rooms</div>',
            title="fails a tab without manipulation #1037",
        ),
        case(
            "no match",
            '<input type="range" aria-label="Price">',
            "input { touch-action: pan-y }",
            title="leaves out a slider that handles its own drag #1037",
        ),
        case(
            "no match",
            '<canvas width="50" height="50"></canvas>',
            "canvas { touch-action: none } body { touch-action: auto }",
            title="leaves out a canvas that takes over its own gestures #1037",
        ),
        case(
            "fail",
            PLAIN,
            "body { touch-action: none }",
            title="fails a body that blocks every touch gesture",
        ),
        case(
            "fail",
            PLAIN,
            "html { touch-action: pan-y }",
            title="fails a page root limited to vertical panning",
        ),
        case(
            "fail",
            PLAIN,
            "body { touch-action: pan-x pan-y }",
            title="fails a body that pans both ways but cannot pinch zoom #1037",
        ),
        case(
            "fail",
            "<main><p>Sea</p></main>",
            "main { touch-action: none }",
            title="fails a main region that blocks every touch gesture #1037",
        ),
        case(
            "fail",
            "<article><p>Sea</p></article>",
            "article { touch-action: pan-x }",
            title="fails an article limited to horizontal panning #1037",
        ),
        case(
            "pass",
            PLAIN,
            "body { touch-action: pan-y pinch-zoom }",
            title="passes a body limited to one pan direction that keeps pinch zoom",
        ),
        case(
            "no match",
            PLAIN,
            title="leaves out a page with no controls and no touch-action set #1037",
        ),
    ],
    "vault.border-width": [
        case(
            "pass",
            "<p>a</p><hr><p>b</p>",
            title="passes the browser's default 1px rule",
        ),
        case(
            "pass",
            "<p>a</p><hr><p>b</p>",
            "hr { border: 0; border-top: 1px solid #ccc }",
            title="passes a 1px rule drawn as a top border",
        ),
        case(
            "pass",
            "<p>a</p><hr><p>b</p>",
            "hr { border: 0; border-bottom: 1px solid #ccc }",
            title="passes a 1px rule drawn as a bottom border #1037",
        ),
        case(
            "pass",
            "<p>a</p><hr><p>b</p>",
            "hr { border: 0; height: 1px; background: #ccc }",
            title="passes a 1px rule drawn by its height #1037",
        ),
        case(
            "fail",
            "<p>a</p><hr><p>b</p>",
            "hr { border: 0; border-top: 2px solid #ccc }",
            title="fails a 2px rule between paragraphs drawn as a top border",
        ),
        case(
            "fail",
            "<p>a</p><hr><p>b</p>",
            "hr { border: 0; border-bottom: 3px solid #ccc }",
            title="fails a 3px rule drawn as a bottom border",
        ),
        case(
            "fail",
            "<p>a</p><hr><p>b</p>",
            "hr { border: 0; height: 4px; background: #ccc }",
            title="fails a 4px rule drawn by its height",
        ),
        case(
            "pass",
            BOX + "<hr>" + BOX,
            ".a { border: 1px solid #000 } hr { border: 0; border-top: 2px solid }",
            title="passes a 2px divider between two bordered boxes",
        ),
        case(
            "fail",
            BOX,
            ".a { border: 3px solid #000 }",
            title="fails a 3px border round a box",
        ),
        case(
            "fail",
            BOX + BOX,
            ".a { border-bottom: 3px solid #ccc }",
            title="fails a 3px bottom divider on a box #1037",
        ),
        case(
            "fail",
            BOX,
            ".a { border: 3px dashed #000 }",
            title="fails a 3px dashed border #1037",
        ),
        case(
            "no match",
            BOX,
            ".a { border: 4px solid transparent }",
            title="leaves out a transparent border #1037",
        ),
        case(
            "pass",
            FIELD,
            "input { border: 2px solid #000 }",
            title="passes a 2px control edge",
        ),
        case(
            "fail",
            FIELD,
            "input { border: 3px solid #000 }",
            title="fails a 3px control edge",
        ),
        case(
            "fail",
            FIELD,
            "input { border: 0 solid; border-bottom: 4px solid #000 }",
            title="fails a 4px underline edge on a text field",
        ),
        case(
            "pass",
            '<a href="/a" aria-current="page" class="a">Rooms</a>',
            ".a { border-bottom: 2px solid #06c }",
            title="passes a 2px underline marking the current page #1037",
        ),
        case(
            "pass",
            '<div role="tab" aria-selected="true" class="a">Rooms</div>',
            ".a { border: 2px solid #06c }",
            title="passes a 2px border marking the selected tab #1037",
        ),
        case(
            "fail",
            '<div role="tab" aria-selected="true" class="a">Rooms</div>',
            ".a { border: 5px solid #06c }",
            title="fails a 5px border on the selected tab #1037",
        ),
        case("no match", PLAIN, title="leaves out a page with no border or rule"),
    ],
    "vault.border-style": [
        case(
            "pass",
            BOX,
            ".a { border: 1px solid }",
            title="passes a single solid border",
        ),
        case(
            "pass",
            ALL_FOUR + "<p>a</p>",
            title="passes form controls that keep the browser's own border styles #1037",
        ),
        case("fail", BOX, ".a { border: 3px double }", title="fails a double border"),
        case("fail", BOX, ".a { border: 3px groove }", title="fails a groove border"),
        case("fail", BOX, ".a { border: 3px ridge }", title="fails a ridge border"),
        case("fail", BOX, ".a { border: 3px inset }", title="fails an inset border"),
        case("fail", BOX, ".a { border: 3px outset }", title="fails an outset border"),
        case(
            "fail",
            BOX,
            ".a { border-left: 3px double }",
            title="fails a double line on the left side alone #1037",
        ),
        case(
            "fail",
            BOX,
            ".a { border-right: 3px ridge }",
            title="fails a ridge line on the right side alone #1037",
        ),
        case(
            "fail",
            FIELD,
            "input { border: 2px inset #999 }",
            title="fails an inset border declared on a text field",
        ),
        case(
            "fail",
            "<table><tr><td>One</td></tr></table>",
            "td { border-top: 3px double }",
            title="fails a double line on a table cell #1037",
        ),
        case(
            "fail",
            BOX,
            ".a { border: 1px dashed }",
            title="fails a dashed line drawn all round a box",
        ),
        case(
            "pass",
            BOX,
            ".a { border-top: 1px dashed }",
            title="passes a dashed rule on the top side #1037",
        ),
        case(
            "pass",
            BOX,
            ".a { border-bottom: 1px dotted }",
            title="passes a dotted rule on the bottom side",
        ),
        case(
            "pass",
            BOX,
            ".a { border-left: 1px dashed }",
            title="passes a dashed rule on the left side",
        ),
        case("no match", "", title="leaves out an empty page"),
    ],
    "vault.border-image": [
        case(
            "pass",
            BOX,
            ".a { border: 4px solid; border-image: linear-gradient(red, blue) 1 }",
            title="passes a gradient border round a square box with a plain style behind it",
        ),
        case(
            "pass",
            BOX,
            ".a { border-bottom: 4px solid; border-image: linear-gradient(red, blue) 1 }",
            title="passes a gradient border on the bottom side of a square box #1037",
        ),
        case(
            "fail",
            BOX,
            ".a { border-width: 4px; border-image: linear-gradient(red, blue) 1 }",
            title="fails a border image with no plain border style behind it",
        ),
        case(
            "fail",
            BOX,
            ".a { border: 4px solid; border-radius: 8px; border-image: linear-gradient(red, blue) 1 }",
            title="fails a border image on a rounded box #1037",
        ),
        case(
            "fail",
            FIELD,
            "input { border: 2px solid; border-image: linear-gradient(red, blue) 1 }",
            title="fails a border image on a text field's edge",
        ),
        case(
            "fail",
            '<div role="button" class="a">Go</div>',
            ".a { border: 2px solid; border-image: linear-gradient(red, blue) 1 }",
            title="fails a border image on the edge of an element with the button role #1037",
        ),
        case(
            "pass",
            BOX,
            ".a { border: 2px solid transparent; border-radius: 8px; background: linear-gradient(#fff, #fff) padding-box,"
            " linear-gradient(red, blue) border-box }",
            title="passes a rounded gradient edge layered over a transparent plain border #1037",
        ),
        case(
            "fail",
            BOX,
            ".a { padding: 2px; border-radius: 8px; background: linear-gradient(#fff, #fff) padding-box,"
            " linear-gradient(red, blue) border-box }",
            title="fails a layered gradient edge with no plain border behind it #1037",
        ),
        case(
            "fail",
            FIELD,
            "input { border: 2px solid transparent; background: linear-gradient(#fff, #fff) padding-box,"
            " linear-gradient(red, blue) border-box }",
            title="fails a layered gradient edge on a text field #1037",
        ),
        case(
            "no match",
            PLAIN,
            title="leaves out a page with no image or gradient border",
        ),
    ],
    "vault.edge-alpha": [
        case(
            "pass",
            FIELD,
            "input { border: 1px solid #767676 }",
            title="passes a solid control edge",
        ),
        case("pass", FIELD, title="passes the browser's default control edge"),
        case(
            "pass",
            FIELD,
            "input { border: 1px solid rgba(0, 0, 0, 0.6) }",
            title="passes a translucent control edge that still clears 3:1 #1037",
        ),
        case(
            "fail",
            FIELD,
            "input { border: 1px solid rgba(0, 0, 0, 0.2) }",
            title="fails a translucent control edge under 3:1",
        ),
        case(
            "fail",
            '<div style="background: #333"><input aria-label="Name"></div>',
            "input { border: 1px solid rgba(0, 0, 0, 0.6); background: transparent }",
            title="fails a translucent control edge that loses 3:1 on a dark ground",
        ),
        case(
            "fail",
            '<div role="tab" aria-selected="true" class="a">Rooms</div>',
            ".a { border-bottom: 0; border-top: 2px solid rgba(0, 0, 0, 0.2) }",
            title="fails a faint translucent edge marking the selected tab #1037",
        ),
        case(
            "no match",
            BOX,
            ".a { border: 1px solid rgba(0, 0, 0, 0.1) }",
            title="leaves out a faint decorative border on a box",
        ),
        case("no match", PLAIN, title="leaves out a page with no edges"),
    ],
    "vault.heading-rule": [
        case("pass", "<h2>Rooms</h2>", title="passes a heading with no rule"),
        case(
            "pass",
            "<h2>Rooms</h2>",
            "h2 { border-top: 1px solid }",
            title="passes a rule above a heading",
        ),
        case(
            "pass",
            "<h2>Rooms</h2>",
            "h2 { border: 0 solid }",
            title="passes a heading whose border has no width #1037",
        ),
        case(
            "no match",
            "<h2>Rooms</h2>",
            "h2 { border: 1px solid; text-align: center }",
            title="leaves out a centred heading boxed on every side #1037",
        ),
        case(
            "no match",
            "<h2>Rooms</h2>",
            "h2 { border-bottom: 4px solid transparent }",
            title="leaves out a transparent border below a heading #1037",
        ),
        case(
            "fail",
            "<h2>Rooms</h2>",
            "h2 { border-bottom: 1px solid }",
            title="fails a border below a heading",
        ),
        case(
            "fail",
            "<h2>Rooms</h2>",
            "h2 { border-top: 1px solid; border-bottom: 1px solid; text-align: center }",
            title="fails a border below a centred heading even with one above it",
        ),
        case(
            "fail",
            "<h2>Rooms</h2><hr><p>Sea</p>",
            title="fails a divider straight after a heading #1037",
        ),
        case(
            "pass",
            "<hr><h2>Rooms</h2><hr><p>Sea</p>",
            "h2 { text-align: center }",
            title="passes dividers on both sides of a centred heading",
        ),
        case("no match", PLAIN, title="leaves out a page with no heading"),
    ],
    "vault.side-accent": [
        case(
            "pass",
            BOX,
            ".a { border: 3px solid }",
            title="passes a wide border equal on every side",
        ),
        case(
            "no match",
            BOX,
            ".a { border-left: 1px solid }",
            title="leaves out a 1px side border",
        ),
        case(
            "fail",
            BOX,
            ".a { border-left: 4px solid }",
            title="fails a 4px left border on a plain box",
        ),
        case(
            "fail",
            BOX,
            ".a { border-right: 4px solid }",
            title="fails a 4px right border on a plain box",
        ),
        case(
            "no match",
            "<blockquote>Sea</blockquote>",
            "blockquote { border-left: 4px solid }",
            title="leaves out a side border on a quote",
        ),
        case(
            "no match",
            "<aside>Sea</aside>",
            "aside { border-left: 4px solid }",
            title="leaves out a side border on an aside",
        ),
        case(
            "no match",
            '<div role="alert" class="a">Full</div>',
            ".a { border-left: 4px solid }",
            title="leaves out a side border on an alert",
        ),
        case(
            "no match",
            '<div role="note" class="a">Full</div>',
            ".a { border-left: 4px solid }",
            title="leaves out a side border on a note",
        ),
        case(
            "no match",
            "<pre>a = 1</pre>",
            "pre { border-left: 4px solid }",
            title="leaves out a side border on a preformatted example #1037",
        ),
        case(
            "no match",
            "<figure>Sea</figure>",
            "figure { border-left: 4px solid }",
            title="leaves out a side border on a figure #1037",
        ),
        case(
            "no match",
            '<nav><a class="a" href="/a" aria-current="page">Rooms</a></nav>',
            ".a { border-left: 4px solid }",
            title="leaves out a side border on the current navigation link",
        ),
        case(
            "no match",
            '<nav><ul><li class="a"><a href="/a" aria-current="page">Rooms</a></li></ul></nav>',
            ".a { border-left: 4px solid }",
            title="leaves out a side border on the list item holding the current link #1037",
        ),
        case(
            "fail",
            '<nav><a class="a" href="/a" aria-current="false">Rooms</a></nav>',
            ".a { border-left: 4px solid }",
            title="fails a side border on a navigation link marked not current #1037",
        ),
        case("no match", "", title="leaves out an empty page"),
    ],
    "vault.radius-scale": [
        case(
            "pass",
            '<button>Go</button><div class="card">Loft</div>',
            "button { border-radius: 6px } .card { border-radius: 8px }",
            **CARD,
            title="passes a card rounded more than the controls",
        ),
        case(
            "fail",
            "<p class=a>a</p><p class=b>b</p><p class=c>c</p><p class=d>d</p><p class=e>e</p><p class=f>f</p>",
            "p { height: 60px } "
            + "".join(
                f".{n} {{ border-radius: {r}px }} "
                for n, r in zip("abcdef", (2, 4, 6, 8, 12, 16), strict=True)
            ),
            title="fails six radius steps on one page",
        ),
        case(
            "fail",
            '<button>Go</button><div class="card">Loft</div>',
            "button { border-radius: 8px } .card { border-radius: 4px }",
            **CARD,
            title="fails a card rounded less than a button",
        ),
        case(
            "fail",
            '<div class="card">Loft</div><dialog open>Book</dialog>',
            ".card { border-radius: 8px } dialog { border-radius: 4px }",
            **CARD,
            title="fails a dialog rounded less than a card",
        ),
        case(
            "fail",
            "<button>Go</button><dialog open>Book</dialog>",
            "button { border-radius: 8px } dialog { border-radius: 4px }",
            title="fails a dialog rounded less than a button #1037",
        ),
        case(
            "fail",
            '<button>Go</button><div role="menu">Sort</div>',
            "button { border-radius: 8px } div { border-radius: 4px }",
            title="fails a menu rounded less than a button #1037",
        ),
        case(
            "fail",
            '<button>Go</button><span class="tag">New</span>',
            "button { border-radius: 4px } .tag { border-radius: 8px }",
            **RADII,
            title="fails a tag rounded more than a button",
        ),
        case(
            "fail",
            '<button>Go</button><input type="checkbox" aria-label="Sea">',
            "button { border-radius: 4px } input { appearance: none; width: 20px; height: 20px; border: 1px solid; border-radius: 8px }",
            title="fails a checkbox rounded more than a button #1037",
        ),
        case(
            "pass",
            '<input type="checkbox" aria-label="Sea"><button>Go</button><span class="tag">New</span>',
            "button { border-radius: 6px } .tag { border-radius: 4px }",
            **RADII,
            title="passes a checkbox and a tag rounded less than the controls #1037",
        ),
        case(
            "pass",
            '<button>Go</button><div class="card">Loft</div>',
            "button { border-radius: 999px } .card { border-radius: 8px }",
            **CARD,
            title="passes a capsule button rounded more than a card",
        ),
        case("no match", PLAIN, title="leaves out a page with no rounded corners"),
    ],
    "vault.shadow-form": [
        case(
            "pass",
            BOX,
            ".a { box-shadow: 0 2px 4px rgba(20, 30, 60, 0.2) }",
            title="passes a shadow cast downward",
        ),
        case(
            "pass",
            BOX,
            ".a { box-shadow: 1px 4px 8px rgba(20, 30, 60, 0.2), 0 1px 2px rgba(20, 30, 60, 0.2) }",
            title="passes two shadow layers that both lean down and the same way",
        ),
        case(
            "pass",
            BOX,
            ".a { box-shadow: 0 0 0 3px #06c }",
            title="passes a focus-style ring with no offset or blur",
        ),
        case(
            "fail",
            BOX,
            ".a { box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.2) }",
            title="fails an inset shadow",
        ),
        case(
            "fail",
            BOX,
            ".a { box-shadow: 0 0 8px rgba(0, 0, 0, 0.2) }",
            title="fails a blurred glow with no offset",
        ),
        case(
            "fail",
            BOX,
            ".a { box-shadow: 0 -4px 8px rgba(0, 0, 0, 0.2) }",
            title="fails a shadow cast upward #1037",
        ),
        case(
            "fail",
            BOX,
            ".a { box-shadow: 8px 2px 8px rgba(0, 0, 0, 0.2) }",
            title="fails a shadow cast more rightward than down #1037",
        ),
        case(
            "fail",
            BOX,
            ".a { box-shadow: -4px 0 8px rgba(0, 0, 0, 0.2) }",
            title="fails a shadow cast sideways to the left #1037",
        ),
        case(
            "fail",
            BOX,
            ".a { box-shadow: 4px 4px 8px rgba(0, 0, 0, 0.2) }",
            title="fails a shadow offset as far across as down #1037",
        ),
        case("no match", "", title="leaves out an empty page"),
    ],
    "vault.surface-shadow": [
        case("pass", PLAIN, title="passes a page where nothing casts a shadow"),
        case(
            "fail",
            BOX,
            ".a { box-shadow: 0 2px 4px #0003 }",
            title="fails a shadow on a static box",
        ),
        *(
            case(
                "no match",
                body,
                ".a { box-shadow: 0 2px 4px #0003 }",
                title=f"leaves out a shadow on a floating or pressable part: {part}",
            )
            for part, body in (
                ("open dialog", '<dialog open class="a">Book</dialog>'),
                ("alert dialog #1037", '<div role="alertdialog" class="a">Book</div>'),
                ("menu", '<div role="menu" class="a">Sort</div>'),
                ("tooltip", '<div role="tooltip" class="a">Sea</div>'),
                ("alert", '<div role="alert" class="a">Full</div>'),
                ("popover", '<div popover class="a" style="display: block">Sea</div>'),
                ("list box", '<div role="listbox" class="a">Sort</div>'),
                ("button", '<button class="a">Go</button>'),
                ("submit input #1037", '<input type="submit" class="a" value="Go">'),
                (
                    "element with the button role #1037",
                    '<div role="button" class="a">Go</div>',
                ),
                ("link", '<a href="/a" class="a">Rooms</a>'),
                (
                    "sticky header",
                    '<header class="a" style="position: sticky; top: 0">Sea</header>',
                ),
                (
                    "fixed header",
                    '<header class="a" style="position: fixed; top: 0">Sea</header>',
                ),
            )
        ),
        case("no match", "", title="leaves out an empty page"),
    ],
    "vault.card-treatment": [
        case(
            "pass",
            ONE_SET,
            ".card { border: 1px solid #ccc; box-shadow: 0 1px 2px #0003 }",
            **CARD,
            title="passes cards in one set that share an edge and a shadow",
        ),
        case(
            "fail",
            ONE_SET,
            ".card { border: 1px solid #ccc } .b { border: 4px solid red }",
            **CARD,
            title="fails one card in a set with a heavier border in another colour #1037",
        ),
        case(
            "fail",
            ONE_SET,
            ".card { border: 1px solid #ccc } .b { border-width: 4px }",
            **CARD,
            title="fails one card in a set with a wider border #1037",
        ),
        case(
            "fail",
            ONE_SET,
            ".card { border: 1px solid #ccc } .b { border-color: red }",
            **CARD,
            title="fails one card in a set with another border colour #1037",
        ),
        case(
            "fail",
            ONE_SET,
            ".card { border: 1px solid #ccc } .b { border-left: 4px solid #ccc }",
            **CARD,
            title="fails one card in a set with a wider left border #1037",
        ),
        case(
            "fail",
            ONE_SET,
            ".card { border: 1px solid #ccc } .b { border: 0 }",
            **CARD,
            title="fails one card in a set with no border",
        ),
        case(
            "fail",
            ONE_SET,
            ".b { box-shadow: 0 1px 2px #0003 }",
            **CARD,
            title="fails one card in a set that alone casts a shadow",
        ),
        case(
            "pass",
            '<div><div class="card">Loft</div></div><div><div class="card b">Attic</div></div>',
            ".card { border: 1px solid #ccc } .b { border: 4px solid red }",
            **CARD,
            title="passes differing cards that sit in separate wrappers",
        ),
        case(
            "pass",
            ONE_SET,
            ".b { color: #06c }",
            **CARD,
            title="passes cards in one set that differ only in text colour",
        ),
        case(
            "pass",
            '<div><div class="card">Loft</div><div class="card b" aria-selected="true">Attic</div></div>',
            ".card { border: 1px solid #ccc } .b { border: 2px solid #06c }",
            **CARD,
            title="passes a selected card edged unlike its resting neighbour",
        ),
        case(
            "no match",
            CARDS.replace("card", "row"),
            **CARD,
            title="leaves out a page with no declared cards",
        ),
    ],
    "vault.border-shadow": [
        case(
            "no match",
            BOX,
            ".a { border: 1px solid #ccc }",
            title="leaves out a hairline border with no shadow",
        ),
        case(
            "no match",
            BOX,
            ".a { box-shadow: 0 8px 48px #0003 }",
            title="leaves out a wide soft shadow with no border #1059",
        ),
        case(
            "pass",
            BOX,
            ".a { border: 1px solid transparent; box-shadow: 0 8px 48px #0003 }",
            title="passes a transparent hairline under a wide soft shadow #1059",
        ),
        case(
            "no match",
            BOX,
            ".a { border: 0 solid; box-shadow: 0 8px 48px #0003 }",
            title="leaves out a border of no width under a wide soft shadow #1059",
        ),
        case(
            "no match",
            BOX,
            ".a { border: 1px solid #ccc; box-shadow: 0 0 0 3px #06c }",
            title="leaves out a hairline border with a focus-style ring #1037",
        ),
        case(
            "no match",
            BOX,
            ".a { border: 1px solid #000; box-shadow: 4px 4px 0 #000 }",
            title="leaves out a hairline border with a hard offset shadow #1037",
        ),
        case(
            "no match",
            BOX,
            ".a { border: 4px solid #000; box-shadow: 0 8px 48px #0003 }",
            title="leaves out a border over hairline width under a wide soft shadow #1059",
        ),
        case(
            "fail",
            BOX,
            ".a { border: 1px solid #ccc; box-shadow: 0 8px 48px #0003 }",
            title="fails a resting box with a hairline border and a wide soft shadow #1059",
        ),
        case(
            "no match",
            '<dialog open class="a">Book</dialog>',
            ".a { border: 1px solid #ccc; box-shadow: 0 8px 48px #0003 }",
            title="leaves out a floating dialog with a border and a wide soft shadow #1059",
        ),
        *(
            case(
                want,
                BOX,
                f".a {{ border: 1px solid #ccc; box-shadow: {shadow} }}",
                title=f"{title} #1059",
            )
            for want, shadow, title in (
                (
                    "fail",
                    "0 8px 32px rgb(0 0 0 / 0.12)",
                    "fails a border beside a shadow at the least blur and alpha that count",
                ),
                (
                    "fail",
                    "0 1px 2px #0002, 0 8px 40px #0003",
                    "fails a border beside a second shadow layer that is wide and soft",
                ),
                (
                    "no match",
                    "0 4px 31px #0003",
                    "leaves out a bordered box whose shadow blur is under 32px",
                ),
                (
                    "no match",
                    "0 8px 40px -12px #0003",
                    "leaves out a bordered box whose negative spread cuts the blur under 32px",
                ),
                (
                    "no match",
                    "0 8px 48px rgb(0 0 0 / 0.1)",
                    "leaves out a bordered box whose shadow alpha is under 0.12",
                ),
                (
                    "no match",
                    "inset 0 8px 48px #0003",
                    "leaves out a bordered box whose wide shadow is inset",
                ),
            )
        ),
        case("no match", PLAIN, title="leaves out a page with no border or shadow"),
    ],
    "vault.dark-raise": [
        *(
            case(
                "pass",
                body,
                DARK + ".a { background: #222; color: #eee }",
                title=f"passes a surface lighter than its dark ground: {part}",
            )
            for part, body in (
                ("open dialog", '<dialog open class="a">Book</dialog>'),
                ("menu", '<div role="menu" class="a">Sort</div>'),
                ("list box", '<div role="listbox" class="a">Sort</div>'),
                (
                    "element with the dialog role",
                    '<div role="dialog" class="a">Book</div>',
                ),
                ("popover", '<div popover class="a" style="display: block">Sea</div>'),
            )
        ),
        case(
            "fail",
            '<div role="menu" class="a">Sort</div>',
            DARK,
            title="fails a menu with no lighter surface than its dark ground",
        ),
        case(
            "fail",
            '<dialog open class="a">Book</dialog>',
            DARK + ".a { background: #000; color: #eee }",
            title="fails a dialog drawn darker than its dark ground",
        ),
        case(
            "fail",
            '<div role="menu" class="a">Sort</div>',
            "@media (prefers-color-scheme: dark) { " + DARK + "}",
            title="fails an unraised menu on a ground that is dark only in dark mode #1037",
        ),
        case(
            "no match",
            '<div role="menu" class="a">Sort</div>',
            title="leaves out a menu on a light ground",
        ),
        case("no match", PLAIN, DARK, title="leaves out a dark page with no overlay"),
    ],
    "vault.image-edge": [
        case(
            "pass",
            PHOTO,
            HAIRLINE,
            **IMAGE,
            title="passes an inset dark hairline at low alpha on a light ground",
        ),
        case(
            "pass",
            PHOTO,
            DARK
            + ".ph { outline: 1px solid rgba(255, 255, 255, 0.1); outline-offset: -1px }",
            **IMAGE,
            title="passes an inset light hairline at low alpha on a dark ground",
        ),
        case("fail", PHOTO, "", **IMAGE, title="fails a photo with no outline"),
        case(
            "fail",
            PHOTO,
            ".ph { outline: 1px solid rgba(0, 0, 0, 0.1) }",
            **IMAGE,
            title="fails a hairline drawn without the inset offset",
        ),
        case(
            "fail",
            PHOTO,
            ".ph { outline: 1px solid rgba(0, 0, 0, 0.5); outline-offset: -1px }",
            **IMAGE,
            title="fails a hairline at too strong an alpha",
        ),
        case(
            "fail",
            PHOTO,
            ".ph { outline: 4px solid rgba(0, 0, 0, 0.1); outline-offset: -1px }",
            **IMAGE,
            title="fails an outline 4px wide #1037",
        ),
        case(
            "fail",
            PHOTO,
            ".ph { outline-color: rgba(0, 0, 0, 0.1); outline-offset: -1px }",
            **IMAGE,
            title="fails an outline with a colour but no line style #1037",
        ),
        case(
            "fail",
            PHOTO,
            ".ph { forced-color-adjust: none; outline: 1px solid rgba(0, 0, 0, 0.1); outline-offset: -1px }",
            **IMAGE,
            title="fails a hairline kept translucent in a high-contrast theme #1037",
        ),
        case(
            "fail",
            PHOTO,
            DARK + HAIRLINE,
            **IMAGE,
            title="fails a dark hairline on a dark ground #1037",
        ),
        case(
            "fail",
            PHOTO,
            ".ph { outline: 1px solid rgba(255, 255, 255, 0.1); outline-offset: -1px }",
            **IMAGE,
            title="fails a light hairline on a light ground #1037",
        ),
        case(
            "no match", PHOTO, title="leaves out a photo not declared as an image part"
        ),
    ],
}
