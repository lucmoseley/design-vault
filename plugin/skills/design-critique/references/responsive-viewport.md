# Responsive viewport

Why a page's breakpoints, units and sizes take the form their records give, and how the layout meets orientation, a short viewport, enlarged text, safe areas, the on-screen keyboard, two-screen devices and right-to-left (#782). The source checks behind the records are on design-vault#782: https://github.com/lucmoseley/design-vault-tracker/issues/782#issuecomment-7300038692.

Where a project's rules file and a record here disagree, [source precedence](house-principles.md#source-precedence) decides. What each part becomes as the window narrows is [responsive-structure.md](responsive-structure.md)'s.

## Principles

### Reflow and its exception

Record: `vault.reflow`.

- **Why.** WCAG 1.4.10 asks for content at 320 CSS px, a 1280 px desktop at 400% zoom, with scrolling in one direction only. The house sweeps every width from 320 to 1920 px and 2560 px, because a layout can break between the widths a single check reads.
- **Trade-off.** Content that needs two dimensions to be understood, such as a map, a diagram, a data table or a toolbar kept in view while editing, may scroll both ways inside its own box. The page around it still reflows, and each cell of a table still wraps.
- **Viewport and zoom.** At phone widths the viewport meta must let the page lay out at the device's width and zoom to 200% (1.4.4), and text keeps its content under the user's spacing, which `vault.text-spacing` checks under the overrides.
- **Clash.** None. `vault.table-narrow` decides what a wide table becomes; this record only forbids the page itself scrolling sideways.

### Fluid sizes, stepped structure

Record: `vault.fluid-sizing`.

- **Why.** Type and spacing interpolated between a small and a large viewport look right at every width without a list of breakpoints (Utopia). Structure cannot interpolate: a page has one pane or two, a navigation bar or a menu button, so it steps at breakpoints (web.dev, Comeau).
- **Trade-off.** Fluid sizes in `vw` alone stop text growing under zoom, which `vault.fluid-zoom` guards against.
- **Clash.** Yields to `vault.fluid-type` and `vault.fluid-zoom`, which set the zoom-safe formula.

### Fluid up to a cap

Record: `vault.fluid-width`.

- **Why.** A fixed width suits one screen: it wastes space on a wider one and runs off a narrower one (web.dev). A fluid container with a maximum width takes every screen and keeps lines readable on wide ones (GOV.UK).
- **Trade-off.** A fully liquid page "worsens at the extremes", so the cap is part of the rule; `vault.content-width` sets its value by the page's role.
- **Clash.** Yields to `vault.content-width` for the cap and `vault.reflow` for the floor.

### Viewport for the page, container for the part

Record: `vault.breakpoints`.

- **Why.** Media queries see the viewport, so they suit the page's structure: panes, navigation form, the page grid (web.dev, Android's size classes). A card or a form row that sits in a wide main column and a narrow sidebar needs to answer to the space it actually has, which only a container query reports (web.dev, Comeau). Breakpoints go where the content breaks, since device sizes change every year (web.dev, MDN, GOV.UK).
- **Trade-off.** A container query needs a sized container (`container-type`), which a parent sized by its content cannot be. A component used in one place only gains nothing from one.
- **Clash.** Yields to `vault.panes-by-width` and `vault.nav-by-width`, which give the structure each window size takes.

### Breakpoints in text units

Record: `vault.breakpoint-unit`.

- **Why.** A visitor who doubles the default text size gets twice the text in the same window. With pixel breakpoints the wide layout stays and squeezes that text; with `em` or `rem` breakpoints the narrower layout takes over, which is what the space now suits (Comeau, MDN).
- **Trade-off.** A desktop visitor with enlarged text then sees the phone layout, with its menu button and one column, on a large screen (Comeau); a layout of images, whose content does not grow with text, may break in `px` (web.dev).
- **Clash.** The size-class thresholds `vault.panes-by-width` and `vault.side-pane` give in px are written as `em` breakpoints at the 16 px default: 840 px is `52.5em`, 600 px `37.5em`, 480 px tall `30em`.

### Small screens first

Record: `vault.mobile-first`.

- **Why.** The narrowest layout is usually one column in normal flow, so it costs the least CSS; wider layouts add columns and panes as space allows (MDN, GOV.UK). Writing the desktop first means undoing it, which leaves more rules to break.
- **Trade-off.** A tool used only on large screens may start from its wide layout, but must still reflow by `vault.reflow`.
- **Clash.** None.

### Short viewports

Record: `vault.short-viewport`.

- **Why.** A phone on its side and a desktop at 400% zoom are both short, and a sticky header and footer can leave almost no room to read (WCAG 1.4.10 Understanding). Keeping focus clear of a bar that stays is `vault.scroll-padding`'s. Under 480 px tall, Android's compact height, two panes stop working too (`vault.panes-by-width`).
- **Trade-off.** A bar that turns static scrolls away with its actions; a toggle keeps them a tap away at the cost of one control.
- **Clash.** None.

### Both orientations

Record: `vault.orientation`.

- **Why.** Some visitors cannot turn their device, and a device locked to one orientation by its owner expects every page to follow (WCAG 1.3.4). The page may look different in each orientation; it may not refuse one.
- **Trade-off.** Each orientation needs its own check, and a phone held sideways is short, which `vault.short-viewport` takes up; an orientation essential to the task, such as photographing a cheque, may be required.
- **Clash.** None.

### Enlarged text

Record: `vault.text-resize`.

- **Why.** Visitors enlarge text in three ways: page zoom, which `vault.reflow` sweeps; a larger default text size, which `vault.text-resize` checks; and their own spacing, which `vault.text-spacing` checks (WCAG 1.4.4, 1.4.10, 1.4.12). A layout that passes zoom can still fail a larger default text size, where pixel heights and pixel breakpoints stay put while the text grows.
- **Trade-off.** Boxes must grow with their text rather than hold a fixed pixel height, so a design gives up exact vertical rhythm; captions and images of text are outside 1.4.4.
- **Clash.** None.

### Safe areas

Record: `vault.safe-area`.

- **Why.** With `viewport-fit=cover` the page reaches under a notch, rounded corners and the home indicator, and only the safe-area insets say where content is visible (MDN). On a phone held sideways the notch sits at a side, so all four edges need the inset.
- **Trade-off.** Backgrounds and full-bleed images may run to the edge; that is the reason to set `cover`. Without `cover` the browser keeps the page inside the safe area itself.
- **Clash.** Yields to `vault.bottom-safe-area`, which also clears the browser's bottom toolbar for a control pinned there.

### The on-screen keyboard

Record: `vault.keyboard-open`.

- **Why.** On Android, Chrome 108 and later shrink only the visual viewport when the keyboard opens, and viewport units do not change, so a fixed box sized in `vh` keeps its height and its lower part, often the submit control, sits under the keyboard (Chrome, MDN, Bramus). A bottom sheet with a field needs to move above the keyboard itself (Kowalski).
- **Trade-off.** `interactive-widget=resizes-content` is not supported on iOS, and the VirtualKeyboard API is experimental, so the visual viewport is the path that works everywhere; it lags the keyboard by a moment.
- **Clash.** None.

### Two-screen devices

Record: `vault.screen-segments`.

- **Why.** On a foldable or two-screen device the hinge splits the viewport, and content laid across it is cut or hidden; a two-pane page fits one pane in each segment (web.dev).
- **Trade-off.** The Viewport Segments API is experimental and not Baseline (MDN, web-features), so the segment layout is an addition behind its media query; every other device keeps the width layout.
- **Clash.** Yields to `vault.panes-by-width` where the page has only one pane.

### Right-to-left layout

Record: `vault.rtl-layout`.

- **Why.** In a right-to-left language the whole page reads from the right, so navigation, side panes, rows and progress mirror with the text. Grid, flexbox and logical properties follow the writing direction, so one style sheet serves both (web.dev, MDN, W3C).
- **Trade-off.** Parts fixed in the physical world keep their sides: a media player's controls, a map, a clock (`vault.rtl-fixed-icons`).
- **Clash.** `vault.rtl-sides` writes each element's inline sides; this record writes the order of the layout's parts.

### Full-height sections

Record: `vault.full-height`.

- **Why.** On a phone, `100vh` is the height with the browser's toolbars hidden, so a full-height section runs under them while they show (MDN, Bramus). `svh` is the height with them shown and does not change as they move (MDN, Comeau).
- **Trade-off.** `svh` leaves a gap once the toolbar hides; `dvh` closes it but resizes the section while the visitor scrolls, at a performance cost (MDN). Stability wins for a section; tracking the toolbar is the exception.
- **Clash.** Yields to `vault.bottom-safe-area` for a control pinned at the section's foot.
