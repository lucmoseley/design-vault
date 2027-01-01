# Rule records: layout

Where things sit on the page: reflow across widths and the first screen. The form is [rules.md](../rules.md)'s.

### vault.reflow
- applies-when: web-surface; the page at every width
- question: At every width, is there no sideways scroll, no text cut off at the screen's edge or partly clipped by a box with overflow hidden, save a cut an ellipsis or line clamp marks, a carousel or snap track, or a link or control that may show it, and no text crossing other text or an image's edge or hidden under an image, and at phone widths does the viewport meta let a phone lay the page out at its own width and zoom it to 200%, save a fault the brief chose and names?
- answered-by: script
- writes: reflow
- yields-to: none
- source: WCAG 2.2 success criteria 1.4.10 Reflow, content at 320 px wide with no scrolling both ways and no loss, and 1.4.12 Text Spacing, no loss of content; the sweep holds every width from 320 to 1920 px, and 2560 px (design-vault#197), or the device range the project states (#835), to them, stricter than 1.4.10's one width, by design-vault#78's option (A), and does not apply 1.4.12's spacing overrides (design-vault#183, #218); the viewport meta is judged as a phone reads it, for 1.4.10's 320 px, and its zoom limit by 1.4.4 Resize Text as W3C ACT rule b4f0c3 tests it, user-scalable=no or a maximum-scale under 2 failing (design-vault#229); 1.4.10 excepts "parts of the content which require two-dimensional layout for usage or meaning" (maps, diagrams, data tables, toolbars kept in view; Understanding updated 4 Oct 2026), which may scroll inside their own box; MDN, Responsive design, "The viewport meta tag" (as read Oct 2026): without `width=device-width` a phone lays the page out about 980 px wide and shows it zoomed out; strength: WCAG 2.2 AA
- era: timeless
- owner: vault
- stage: value
- script: check-layout.py
- reasons: design-critique/references/responsive-viewport.md#reflow-and-its-exception
- ledger: IMG-129, IMG-131, LAY-42, LAY-63, LAY-64, LAY-65, PAG-49, PAG-151, TXL-27, TYS-53
- status: live

### vault.layout
- applies-when: web-surface and has-cta; the call to action the brief names, at every width
- question: At every width, is the call to action the brief names wholly on the first screen?
- answered-by: script
- writes: first screen
- yields-to: level 2
- source: NN/g, "Scrolling and Attention" (2018); the width sweep is design-vault#78's, whose option (A) the founder accepted on the agent's recommendation; a call to action below the first screen at phone heights stays a failure, his ruling on design-vault#169 Q2 (A); strength: accepted agent recommendation, on NN/g, and founder ruling for phone heights
- era: timeless
- owner: vault
- stage: role
- target: Place the brief's call to action wholly on the first screen at every width.
- script: check-layout.py --cta <selector>
- reasons: design-critique/SKILL.md#2-the-added-lenses
- ledger: BTN-30, FRM-32, LAY-94, PAG-1, PAG-44, PAG-46
- status: live

### vault.weight-order
- applies-when: web-surface; every part of each view
- question: Ranked by visual weight at a squint, do the parts fall in the order of their task priority for this page?
- answered-by: whole-page
- writes: visual weight order
- yields-to: vault.primary-action
- source: Apple HIG and GOV.UK Button, on prominence by task priority; NN/g, "Imagery in Visual Design", on ranking images that inform above decorative ones; strength: design-system guidance
- era: timeless
- owner: vault
- stage: role
- target: Give each part visual weight in the order of its task priority for the page, the main action heaviest.
- reasons: design-critique/references/house-principles.md#the-function-walk
- ledger: BTN-16, BTN-17, IMG-120, NEW3-75, PAG-68, TXL-90, TYF-68
- status: live

### vault.grouping
- applies-when: any; every group of related content
- question: Is related content grouped by space first, then a fill step, then a border, never by a shadow, with every border or divider grouping the parts as the spacing already does?
- answered-by: whole-page
- writes: grouping
- yields-to: none
- source: Gestalt proximity and common region, Wagemans et al. 2012, Palmer 1992; Polaris and Atlassian; strength: published research and design-system guidance
- era: timeless
- owner: vault
- stage: role
- target: Group by space first; add a fill step or a border only where space is short; never group with a shadow; where a line and the spacing disagree, fix the spacing.
- reasons: design-critique/references/surface-styling.md#dividers-against-space-and-fill
- ledger: FRM-5, FRM-6, IMG-122, LAY-6, SUR-8, SUR-10, SUR-39, SUR-40, SUR-42, SUR-76, SUR-77
- status: live

### vault.spacing-step
- applies-when: web-surface; every space, padding and gap
- question: Does every space, padding and gap, a negative one read without its sign, come from the project's spacing scale, on a 4 px step over 8 px and a 2 px step up to it?
- answered-by: script
- writes: spacing step
- yields-to: level 2
- source: Atlassian Design System, "Spacing", Material 3, "Spacing", Carbon, "Spacing", and USWDS, "Spacing units" (each as read Dec 2026): an 8 px base with a 4 px step, and 2 px or 6 px for the smallest spaces, Material's 10 and 14 px the one departure; strength: design-system guidance
- era: dated 2027-12-01
- owner: vault
- stage: value
- inputs: each padding, margin and gap the page's CSS sets; the script holds each to the step, not to the project's own scale, and leaves an `auto` margin out
- output: a multiple of 4 px over 8 px, of 2 px up to it
- script: check-style.py <page> --out <dir> [--parts <declaration>]
- reasons: design-critique/references/spacing-and-grid.md#the-spacing-scale
- ledger: LAY-1, OTH-11
- status: live

### vault.breakpoints
- applies-when: web-surface; every breakpoint, and every component placed in containers of more than one width
- question: Is the page's structure (pane count, navigation form, column count of the page grid) keyed to the viewport width by media queries, each component that sits in containers of different widths keyed to its own container by container queries, and each breakpoint set at the width where its content stops fitting?
- answered-by: whole-page
- writes: breakpoints
- yields-to: vault.panes-by-width, vault.nav-by-width, level 2
- source: web.dev Learn Design, "Micro layouts" (as read Dec 2026): "You can use media queries for the page layout and container queries for the components within the page"; "Media queries": breakpoints "based on your content rather than popular device sizes"; MDN, Media query fundamentals (modified 4 Sep 2026): "change the design at the size where the content starts to break"; Comeau, "Container Queries Unleashed" (27 Jan 2025): media queries "control the "top-level" layout", hard-coded component breakpoints "extremely fragile"; Android Developers, "Use window size classes" (as read Dec 2026): size classes for "high-level application layout decisions"; GOV.UK Design System, Layout: "Design for different screen sizes rather than specific devices"; web-features: container size queries Baseline widely available since 2025-08-14; strength: platform and design-system guidance
- era: dated 2027-12-01
- owner: vault
- stage: treatment
- target: Key page structure to the viewport with media queries and each reused component to its container with container queries, with every breakpoint where the content breaks.
- reasons: design-critique/references/responsive-viewport.md#viewport-for-the-page-container-for-the-part
- ledger: LAY-37, LAY-53, LAY-54, NEW2-73
- status: live

### vault.space-emphasis
- applies-when: web-surface; each view's most important part, as the function walk ranks it
- question: Does each view's most important part have more open space around it than the parts near it, the space adding to its size, weight and tone, save in a dense working view where those alone carry its rank?
- answered-by: whole-page
- writes: space around the most important part
- yields-to: vault.weight-order
- source: NN/g, Gordon, "Visual Hierarchy in UX: Definition" (2021): "Consider emphasizing the most important aspect of your design by giving it more space"; NN/g, Harley, "Proximity Principle in Visual Design" (2020), whitespace that makes a search box stand out; strength: domain evidence
- era: timeless
- owner: vault
- stage: role
- target: Give each view's most important part more open space than its neighbours, on top of its size, weight and tone; in a dense working view let those carry it.
- reasons: design-critique/references/layout-and-data.md#space-marks-the-most-important-part
- ledger: LAY-9
- status: live

### vault.visual-order
- applies-when: web-surface; every part a visitor reads or tabs to, at desktop and phone width
- question: Do the parts a visitor reads or tabs to appear in their source order, with no `order`, grid placement, `row-reverse`, absolute position or positive `tabindex` moving one out of its sequence?
- answered-by: script
- writes: visual order
- yields-to: none
- source: WCAG 2.2 success criteria 1.3.2 Meaningful Sequence (failure F1, technique C27, "Making the DOM order match the visual order") and 2.4.3 Focus Order (failure F44); MDN, Flexbox, "Ordering flex items" (as read Oct 2026): `order` leaves the tab order in source order; strength: WCAG 2.2 A
- era: timeless
- owner: vault
- stage: function
- target: Write the source in the order a visitor reads and tabs; move parts by changing the source, never by `order`, grid placement, reversed rows or a positive `tabindex`.
- script: check-access.py <page> --out <dir>
- reasons: design-critique/references/layout-and-data.md#source-order-is-visual-order
- ledger: PAG-4
- status: live

### vault.safe-centre
- applies-when: web-surface; centred content that can grow wider or taller than its box: a flex or grid row centring a fixed-size item at narrow widths
- question: Where centred content can outgrow its box, is it centred with `safe`, so the overflow falls past the end and none is cut off out of scroll reach at the start?
- answered-by: script
- writes: overflow alignment
- yields-to: none
- source: MDN, Box alignment, "Overflow alignment" (as read Oct 2026): `safe` aligns to start when the item overflows, "to avoid data loss"; measured on design-vault#278 (docs/research/layout-data-defaults.md): in Chromium 149 a 300 px item centred in a 200 px scrolling flex row began at −50 px, out of scroll reach, and at 0 with `safe center`; strength: web platform documentation and a measurement
- era: dated 2027-10-16
- owner: vault
- stage: treatment
- target: Centre content that may outgrow its box with `safe center`, never plain `center`.
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/layout-and-data.md#safe-centring
- ledger: LAY-83
- status: live

### vault.scroller-input
- applies-when: web-surface; every horizontal scroller: a carousel, a row of cards, a wide table's scrolling box
- question: Is each horizontal scroller built on the browser's own overflow scrolling, with no script cancelling its wheel or touch events, so a trackpad's sideways swipe and Shift with a mouse wheel both move it, and does a carousel show its previous and next controls inside it for a mouse with only a vertical wheel?
- answered-by: script
- writes: scroller input
- yields-to: none
- source: measured on design-vault#278 (docs/research/layout-data-defaults.md): in Chromium 149 an `overflow-x: auto` row moved 200 px for a sideways wheel delta and for Shift with a vertical one, not at all for a plain vertical one, and not at all for any once a `wheel` listener called `preventDefault`, Firefox and Safari unmeasured; NN/g, Pernice, "Carousel Usability" (2013, reviewed Aug 2026): "Ensure that navigation controls appear inside the carousel"; strength: a measurement, and domain evidence for the controls
- era: dated 2027-10-16
- owner: vault
- stage: treatment
- target: Build a horizontal scroller on `overflow-x: auto` and never cancel its wheel or touch events; give a carousel previous and next controls inside it.
- script: check-state.py, its wheel line
- reasons: design-critique/references/layout-and-data.md#horizontal-scrollers
- ledger: NEW3-32
- status: live

### vault.one-site
- applies-when: web-surface; the whole site
- question: Does the site serve one responsive page on one URL to every device, with no separate mobile site or user-agent redirect?
- answered-by: script
- writes: site per device
- yields-to: level 2
- source: Google Search Central, "Mobile site and mobile-first indexing best practices" (updated 10 Dec 2025, as read Oct 2026): "Google recommends Responsive Web Design because it's the easiest design pattern to implement and maintain"; web.dev Learn Design, "Separate sites" (2021): a mobile subdomain means "two separate codebases and designs" and "there's no clear line between mobile and not-mobile"; strength: platform guidance
- era: timeless
- owner: vault
- stage: function
- target: Build one responsive site on one URL for every device; no m-dot subdomain and no redirect by user agent.
- script: check-cross.py <home page>
- reasons: design-critique/references/layout-and-data.md#one-site
- ledger: LAY-66
- status: live

### vault.false-floor
- applies-when: web-surface; a page longer than one screen, at every width
- question: Does the first screen show the visitor that more lies below, by content cut off at its foot or a part of the next section in view, rather than ending on a full-height band that looks finished?
- answered-by: script
- writes: fold cue
- yields-to: none
- source: NN/g, Fessenden, "Scrolling and Attention" (15 Apr 2018, as read Oct 2026): "Beware of false floors, which are increasingly common with modern minimalist designs" and "Include signifiers (such as cut-off text) to tell people that there is content below the fold"; Apple HIG Scroll views (as read Oct 2026): "displaying partial content at the edge of a view indicates that there's more content in that direction"; strength: domain evidence
- era: timeless
- owner: vault
- stage: role
- target: Let the first screen end mid-content, with the next section's top or cut-off text in view, at every width; never size a hero to end exactly at the screen's foot with nothing below it showing.
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/layout-and-data.md#no-false-floor
- ledger: LAY-93
- status: live

### vault.native-scroll
- applies-when: web-surface; every page and scroll container
- question: Does the page keep the browser's own scroll speed and direction, with no script that cancels wheel, touch or key scrolling to drive the page itself?
- answered-by: script
- writes: scroll rate
- yields-to: none
- source: NN/g, Paul, "Scrolljacking 101" (6 Aug 2023, as read Oct 2026): scrolljacking "changes the speed and, sometimes, the direction of scrolling", "Users expect a consistent scroll rate", and it "leads to more user pain than benefits"; Apple HIG Scroll views (as read Oct 2026): "Support default scrolling gestures and keyboard shortcuts"; strength: domain evidence
- era: timeless
- owner: vault
- stage: function
- target: Leave scrolling to the browser: no smooth-scroll library, no `wheel` or `touchmove` handler that calls `preventDefault()` to move the page, no scroll that changes direction; animate content on scroll only by scroll-driven animation that leaves the rate alone.
- script: check-flow.py <page> --out <dir> --records [--parts <declaration>]
- reasons: design-critique/references/page-behaviour.md#native-scrolling
- ledger: LAY-116
- status: live

### vault.top-tasks
- applies-when: web-surface; every page
- question: In reading order, does the page open on what its reader needs on every visit, the rest following by how often it is needed and one-off parts (a changelog, news, history) last, where steps done in sequence keep their sequence, a warning or prerequisite needed before acting sits directly before the act it covers, or first at its shortest where it covers the whole page, and a page visitors open for the news itself has news as its task; does a change that affects today's use show inside the part it changes; and does a homepage give a clear starting point for each of the visitor's main tasks, about one to four, ranked by prominence and named in the visitor's words, rather than one action alone where visitors come for several?
- answered-by: whole-page
- writes: page task order
- yields-to: vault.primary-action, level 2
- source: NN/g, Nielsen, "Top 10 Guidelines for Homepage Usability" (2002), guideline 4: "clear starting points for the main 1–4 tasks they'll undertake when visiting your site"; McGovern, "What Really Matters: Focusing on Top Tasks", A List Apart (2015): top tasks are "usually less than 10, often less than five"; HHS/GSA, Research-Based Web Design & Usability Guidelines, 6:3 (archived 2004): "Important information should appear higher on the page"; FAA Human Factors Design Standard (2003), 8.8.3.2.2, on query screens: "The most frequently used information should be located in the upper left portion of a screen", and 8.2.9.5, on lists, ordered by "frequency of use, related functionality, or the normal sequence of user actions"; Google developer style guide, Notices, on prerequisites: "Information like this should precede the step"; applying the FAA's rules to a web page, and putting one-off parts last, are the house's inference from frequency of use; strength: published guidance and human-factors standards, with a house inference
- era: timeless
- owner: vault
- stage: function
- target: Open each page on what its reader needs on every visit, then the rest by how often it is needed, one-off parts such as a changelog last, unless visitors come for the news itself. Keep steps in sequence; put a warning just ahead of the act it covers, or at the top in its shortest form where it covers everything below; mark a change that matters today on the part it alters. On the homepage give each of the visitor's top tasks, one to four, a clear starting point in their words, the first as the main action and the rest quieter.
- reasons: design-critique/references/house-principles.md#top-tasks-first
- ledger: PAG-1, PAG-56
- status: live

### vault.content-width
- applies-when: web-surface; the page's content container, and each container whose width a role below sets
- question: At wide viewports, is each content container capped at the maximum width its role gives: a reading page's about 864 px, a default page's about 1020–1300 px, a canvas or board uncapped, stacked footer bands one shared width, an empty state's text 304–464 px; and does a page of mostly like items or blocks that scrolls past one screen fill at least the default page's 1020 px, whatever its role, a canvas alone exempt?
- answered-by: script
- writes: content width
- yields-to: level 2
- source: Atlassian Design System, "Grid" (as read Oct 2026): "Fixed-wide has a maximum width of 1296px (including margins). Use this as the default", for "Dashboards, directories, search results"; "Fixed-narrow has a maximum width of 864px (including margins). Use this for long-form content such as blogs and articles"; fluid, "No maximum", for "Kanban boards, whiteboards", and "Use sparingly"; GOV.UK Design System, "Layout": "The default maximum page width is 1020px", main content "always be in a two-thirds column"; USWDS layout grid (updated Nov 2024): `grid-container` "maximum width of desktop (1024px)"; USWDS identifier (updated Nov 2024): "Use the same max-width as your site footer"; Atlassian, Empty state usage (as read Oct 2026): text "464px", narrow "304px"; NN/g, "The Negative Impact of Mobile-First Web Design on Desktop" (13 Oct 2023): "Long pages require users to scroll more and thus increase the interaction cost"; NN/g, "Scrolling and Attention" (15 Apr 2018): designers "did not leverage the larger screens"; Android Developers, "Canonical layouts" (as read Dec 2026), a feed's grid and list-detail at expanded width; the filled floor is the founder's ruling (health-and-fitness#959), its number the design systems' default page width; strength: design-system guidance and the founder's ruling
- era: dated 2027-10-19
- owner: vault
- stage: role
- inputs: the container's role (reading page, default page or app view, canvas or board, footer band, empty state), the viewport width, whether most of the main text sits in like items or blocks (a list, steps, a reference, repeated cards or sections of one structure; not a table, whose width `vault.table-width` sets), whether the page scrolls past one screen
- output: reading page (continuous prose: articles, blogs, long-form docs): 864 px at most, margins included, or the main text in a two-thirds column (2/3) of a wider page; default page (dashboard, directory, search results, any page of mostly like items, and any page no other role names): 1020–1300 px, margins included; a page of mostly like items, in a window wider than 1020 px and longer than one screen, unless the brief calls it a canvas: the items and what sits beside them, a side index or pane included, span at least 1020 px, margins included, or the window less its gutters; canvas or board: no cap; each stacked footer band (footer, identifier, sub-footer): the site footer's one max-width; empty state text: 464 px, or 304 px in a container narrower than 464 px
- target: Cap each container by its role: about 864 px for a page of continuous prose, 1020–1300 px for the default page, none for a canvas; fill at least 1020 px of a wide window with a long page of like items, in grid columns or beside an index or pane; give every footer band the footer's one max-width and an empty state's text 464 px (304 px in a narrow container).
- script: check-layout.py <page> --out <dir> --records --parts <declaration> [--brief page=<reading, default or canvas>]
- reasons: design-critique/references/alignment-and-width.md#content-width-by-role
- ledger: LAY-43, LAY-45, LAY-49
- status: live

### vault.capped-centre
- applies-when: web-surface; the page's width-capped content container, the one `vault.content-width` caps, in a wider viewport; not a text column inside it, which `vault.alignment-lines` places
- question: Where the viewport is wider than a capped container, does the container sit centred, its left and right gaps equal?
- answered-by: script
- writes: capped container placement
- yields-to: level 2
- source: Atlassian Design System, "Grid" (as read Oct 2026): "Fixed grids have a maximum width and sit centered in the main content area"; USWDS layout grid (updated Nov 2024): "grid-container centers the container"; govuk-frontend `_width-container.scss` (main, read Oct 2026): "just centre the content", `margin-left: auto`, `margin-right: auto`; MDN, Box alignment in block layout (modified Nov 2025): auto side margins "push a block into the center"; Apple HIG, Layout (updated Sep 2026), for visionOS windows: "keep content horizontally centered at very large sizes"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: role
- target: Centre each capped container with `margin-inline: auto`.
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/alignment-and-width.md#capped-blocks-sit-centred
- ledger: LAY-44
- status: live

### vault.alignment-lines
- applies-when: web-surface; every top-level content container (text block, card, image, table, form) in a CSS grid of the main content area, and each section's main text edge; a container placed without a CSS grid is `vault.alignment-lines-look`'s
- question: Does each top-level content container in the main content's CSS grid start and end on one of its column lines, never in a gutter or margin, with the main text edge on one line in every section of a column but a full-bleed part (header, hero, image band) or a centred section, sections set side by side each keeping their own column's line, and text in a filled, bordered or shadowed box keeping the line by its own edge or by the box's left edge where that can be seen, a box edge at the screen's edge never counting?
- answered-by: script
- writes: grid alignment
- yields-to: level 2
- source: Atlassian Design System, "Grid" (as read Oct 2026): "align content containers to the grid columns. Examples include cards, images, text blocks, tables, and forms", "Only top-level containers need to align to the grid", "Small elements, like buttons and icons, do not need to align", "Don't allow content to overflow into gutters or margins"; NN/g, "Why Does a Design Look Good?" (2021, modified Nov 2025): "keep alignment consistent across your different pages and elements. Any alignment inconsistencies should be purposeful"; Wagemans et al. 2012, Psychological Bulletin 138(6), good continuation and parallelism among the classical grouping principles; Butterick, Practical Typography, "Grids": "Not everything needs to go on the grid", "the eye must always be the final judge"; the main text edge repeating between sections is the house's reading of NN/g's consistency line, which no source read states for sections; strength: design-system guidance on a peer-reviewed grouping principle, with a house application
- era: timeless
- owner: vault
- stage: treatment
- target: Lay the main content on one column grid: each text block, card, image, table and form starts and ends on its column lines, and the main text edge, or the edge of the card that holds the text, stays on one line through every section of a column. Where text stops short of its column's end, `vault.text-tracks` sizes the track.
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/alignment-and-width.md#alignment-lines-between-sections
- ledger: LAY-24, LAY-32
- status: live

### vault.alignment-lines-look
- applies-when: web-surface; every top-level content container (text block, card, image, table, form) in the main content area that no CSS grid places
- question: Where the main content is laid on columns with no CSS grid, does each top-level content container start and end on a shared column line, never in a gutter or margin?
- answered-by: look
- writes: grid alignment without a CSS grid
- yields-to: vault.alignment-lines, level 2
- source: Atlassian Design System, "Grid" (as read Oct 2026): "align content containers to the grid columns. Examples include cards, images, text blocks, tables, and forms", "Only top-level containers need to align to the grid", "Don't allow content to overflow into gutters or margins"; Butterick, Practical Typography, "Grids": "the eye must always be the final judge"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Where the page's columns come from flex, widths or margins rather than a CSS grid, start and end each top-level container on one of those shared column lines.
- reasons: design-critique/references/alignment-and-width.md#alignment-lines-between-sections
- ledger: LAY-24, LAY-32
- status: live

### vault.alignment-break
- applies-when: web-surface; a full-bleed part or centred section among sections that share the page's alignment lines
- question: Does each part or section that leaves the page's shared alignment lines show why it does: it leads the page, sets one block apart, or is an image band?
- answered-by: builder
- writes: grid break
- yields-to: vault.alignment-lines
- source: NN/g, "Using Grids in Interface Designs" (2022, modified Jun 2025): "It is okay to break the grid every so often, as long as you have a valid reason for it", and "Breaking the grid produces a chaotic browsing experience"; NN/g, "Why Does a Design Look Good?" (2021, modified Nov 2025): "Any alignment inconsistencies should be purposeful"; Atlassian Design System, "Grid" (as read Oct 2026): headers "may break out of the grid to span across the page"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Break the page's alignment lines only where the break carries meaning: the leading part, a block set apart, an image band.
- reasons: design-critique/references/alignment-and-width.md#alignment-lines-between-sections
- ledger: LAY-24
- status: live

### vault.optical-alignment
- applies-when: web-surface; text inside an unpainted padded column beside an unpadded one; not an icon beside text, which `vault.optical-icon` judges
- question: Where a padded column's text sits beside an unpadded neighbour's, is the text aligned with the neighbour's text, not the column's box with its box?
- answered-by: script
- writes: optical alignment
- yields-to: level 2
- source: Krehel, "Optical Alignment" (jakub.kr, archived Oct 2025): "there are instances where it just looks off. When that happens, it is best to align items optically instead", less padding on a button's icon side; Butterick, Practical Typography, "Grids": "the eye must always be the final judge"; impeccable 4.5.0, layout.md: "Make optical corrections only after inspecting the rendered result"; strength: expert craft range
- era: timeless
- owner: vault
- stage: treatment
- target: Line up a padded column's text with its neighbour's text, not its box with the neighbour's box.
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/alignment-and-width.md#optical-alignment
- ledger: LAY-88
- status: live

### vault.row-value-alignment
- applies-when: web-surface; every list row that sets a value at its right-hand side
- question: Does each right-hand value line up with what it describes: one about the whole row sharing the vertical alignment of the row's other right-hand marks, such as its arrow (centred in one-line and two-line rows, at the top in longer ones), and one paired with a single line sitting on that line's baseline?
- answered-by: whole-page
- writes: row value alignment
- yields-to: level 2
- source: Flutter `ListTileTitleAlignment.threeLine`, trailing marks centred unless the tile has three lines; Apple Human Interface Guidelines, Layout, "People assume that aligned items are related to each other"; W3C CSS Inline Layout 3 on matching alphabetic baselines; the founder's question of 22 Dec 2026 (#991); strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Give a right-hand value about the whole row the arrow's vertical alignment (centred in rows of one or two lines, top in longer ones), and set one paired with a single line on that line's baseline.
- reasons: design-critique/references/alignment-and-width.md#a-value-at-the-end-of-a-row
- ledger: none
- status: live

### vault.pane-top-line
- applies-when: web-surface; panes, or sections of a page grid, side by side; not an app's navigation rail, and not the rows inside sibling cards, which `vault.card-alignment` judges
- question: Where panes or page-grid sections sit side by side, does each start on a shared top line with the content it goes with, a page title that serves both spanning the two above them, so that none starts level with such a title inside its neighbour while that content starts lower, a heading that labels only its own column being no such title?
- answered-by: whole-page
- writes: pane top edge
- yields-to: level 2
- source: Wathan and Schoger, Refactoring UI, "Redesigning Laravel.io" (Oct 2017), a sidebar button aligned to the top of a padded list's box "feels a bit 'off'", moved down to the list's content; Apple HIG, Split views (updated Jun 2025), under tvOS, an analogue: "Display a single title above a split view, helping people understand the content as a whole"; Atlassian Design System, "Grid" (as read Oct 2026): headers "may break out of the grid to span across the page"; strength: expert craft range
- era: timeless
- owner: vault
- stage: treatment
- target: Set a title that serves both panes across the two above them, and start each pane on the top line of the content it belongs to.
- reasons: design-critique/references/alignment-and-width.md#the-top-line-of-side-by-side-panes
- ledger: LAY-194
- status: live

### vault.optical-icon
- applies-when: web-surface; an icon beside text: in a button, a link, a list item or a label
- question: Does each icon beside text look aligned with it, its drawn shape centred on the text's line and balanced in its box, the padding on a button's icon side trimmed, rather than aligned by its box alone?
- answered-by: builder
- writes: optical alignment of icons
- yields-to: vault.optical-alignment, level 2
- source: Krehel, "Optical Alignment" (jakub.kr, archived Oct 2025): "there are instances where it just looks off. When that happens, it is best to align items optically instead", less padding on a button's icon side; Butterick, Practical Typography, "Grids": "the eye must always be the final judge"; impeccable 4.5.0, layout.md: "Make optical corrections only after inspecting the rendered result"; strength: expert craft range
- era: timeless
- owner: vault
- stage: treatment
- target: Trim the padding on a button's icon side and fix an icon's drawn offset in the SVG so it sits centred on its text; check it on the render.
- parts: icon
- reasons: design-critique/references/alignment-and-width.md#optical-alignment
- ledger: LAY-88
- status: live

### vault.tone-space
- applies-when: any; the whole asset, every view, against the tone the brief or direction card states in its tone line
- question: Does the amount of white space match the stated energy and order, more for a calmer or more ordered tone and less for a louder one, without so much that the page looks empty of content or so little that it looks disorganised, with a working view's information density left to vault.busy-density?
- answered-by: whole-page
- writes: amount of white space
- yields-to: vault.space-emphasis, vault.brand-layer, vault.busy-density, level 2
- source: Tuch et al. 2012, IJHCS 70(11), low complexity liked within 50 ms; Reinecke and Gajos, CHI 2014, complexity's cost past its peak; CXL, "Visual hierarchy" (updated Dec 2022), too much and too little white space; Ström-Awn, "UI density" (20 May 2024); Pracejus, O'Guinn and Olsen 2013, IJRM 30(3), white space meanings differing across cultures; strength: published research and expert guidance
- era: timeless
- owner: vault
- stage: treatment
- inputs: the stated energy (calm, middle, loud); the stated order (ordered, middle, rich); the visitor mode (operate or read, persuade or experience)
- output: the more open of the energy and order positions wins: calm or ordered, generous space between groups and around the leading part; loud or rich, tighter space and more parts a screen; middle, between; every tone stops short of a page that looks empty of content
- target: Give a calmer or more ordered tone more white space and a louder one less.
- reasons: design-critique/references/tone.md#white-space
- ledger: LAY-4
- status: live

### vault.tone-symmetry
- applies-when: any; the layout of each view and of each text block, against the tone the brief or direction card states in its tone line
- question: Does the layout's symmetry match the stated tone, symmetric for a stable, quiet one and asymmetric for an energetic one, with any asymmetry balanced by weight and plain enough to read as chosen?
- answered-by: whole-page
- writes: symmetry
- yields-to: vault.brand-layer, level 2
- source: NN/g, "5 Principles of Visual Design in UX" (Mar 2020), asymmetry dynamic and symmetry "quiet and static"; Wu 2025, PLoS ONE 20(1) e0317229, symmetric logos raising perceived quality through stability under low load; Butterick, Practical Typography, "Page margins", asymmetry made obvious; strength: published research and expert guidance
- era: timeless
- owner: vault
- stage: role
- target: Lay a stable, quiet tone out symmetrically and an energetic one asymmetrically, balancing an asymmetric layout by weight and making its offset plainly deliberate.
- reasons: design-critique/references/tone.md#symmetry
- ledger: LAY-27
- status: live

### vault.panes-by-width
- applies-when: web-surface; the page's top-level regions (header, navigation, main content, supporting or detail panes, footer) at each width the round renders
- question: As the window narrows, does the page restructure its regions rather than show a scaled-down copy of its wide layout, with the side-by-side panes its window allows: one pane under 840 px wide or under 480 px tall (a list or its detail, the main content with its supporting pane moved by `vault.side-pane`), and up to two from 840 px, the main pane about 70% and a supporting pane about 30%?
- answered-by: script
- writes: pane count and region placement by width
- yields-to: vault.reflow, level 2
- source: Android Developers, "Use window size classes" (as read Nov 2026; no page date): compact "width < 600dp", medium "600dp ≤ width < 840dp", expanded "840dp ≤ width < 1200dp"; "Use window size classes to make high-level application layout decisions"; compact height "height < 480dp", "99.78% of phones in landscape"; a landscape phone's "window height is compact, in which case two pane layouts are not practical"; Android Developers, "Adaptive apps" overview (as read Nov 2026): "On compact and medium window size classes, apps display a single pane", two panes in expanded; "Canonical layouts" (as read Nov 2026): list-detail "Medium- and compact-width displays show either the list or the detail"; supporting pane "For expanded width, give 70% of the space to the main content, 30% to the supporting content"; Apple HIG, Layout (updated 9 Sep 2026): "Determine layout based on size classes, not device type or orientation"; Apple HIG, Split views (updated 9 Jun 2025): "it's difficult to display multiple panes without wrapping or truncating the content"; web.dev Learn Design, "Macro layouts" (as read Nov 2026): header, main and footer in that order, `main` alone made a two-column grid at a breakpoint; GOV.UK Design System, Header (as read Nov 2026; changed Jun 2026): "You must use the GOV.UK header component at the top of every page"; GOV.UK Design System, Footer (as read Nov 2026; changed Feb 2026): "Use the footer at the bottom of every page of your service"; Carbon, UI shell header (updated 2 Oct 2026): "The header spans the full width of the viewport and is the topmost element in the browser window", "The header is persistent throughout the product experience"; Material 3, App bars (as read Nov 2026): "It should always span 100% of the window width", "Avoid changing the position or shape of the container"; strength: platform and design-system guidance
- era: dated 2027-11-13
- owner: vault
- stage: role
- inputs: viewport width, viewport height, the page's pattern (list-detail, main with supporting pane, single pane), each pane's minimum content width, whether the main pane holds mostly like items
- output: width < 840 px or height < 480 px: one pane; list-detail shows the list, then the detail in its place; main with supporting pane shows the main pane and hands the supporting pane to `vault.side-pane`; width ≥ 840 px and height ≥ 480 px: list-detail shows both side by side, main with supporting pane splits about 70/30, each only where both panes keep their minimum content width, else one pane; a single-pane page keeps one pane at every width, its like items set in grid columns inside that pane where `vault.content-width` asks for the width; at every width the header spans the top and the footer the bottom, the panes between them, save an app's header that is its navigation's side rail or bottom bar, which `vault.nav-by-width` places
- target: Restructure by window width: one pane under 840 px wide or 480 px tall, two side by side from 840 px (main about 70%, supporting about 30%), never a zoomed-out copy of the wide layout.
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/responsive-structure.md#panes-by-window-width
- ledger: LAY-38, LAY-59, PAG-28
- status: live
### vault.header-footer-place
- applies-when: web-surface; the site header and site footer at each width the round renders
- question: At every width, does the site header span the window across the top of the page and the site footer close its bottom, with the main content and any panes between them, neither moved to a side or into the middle, save that where this candidate is drawn, by its card or its own part of the brief, as one sheet, pad or panel, the header may sit inside its top edge, and a style tile with no footer among the parts it is to build needs none?
- answered-by: builder
- writes: header and footer position
- yields-to: vault.panes-by-width, vault.nav-wide, vault.footer-narrow, level 2
- source: GOV.UK Design System, Header (as read Nov 2026; changed Jun 2026): "You must use the GOV.UK header component at the top of every page"; GOV.UK Design System, Footer (as read Nov 2026; changed Feb 2026): "Use the footer at the bottom of every page of your service"; Carbon, UI shell header (updated 2 Oct 2026): "The header spans the full width of the viewport and is the topmost element in the browser window", "The header is persistent throughout the product experience"; Material 3, App bars (as read Nov 2026): "It should always span 100% of the window width", "Avoid changing the position or shape of the container"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: role
- target: Keep the site header full width across the top and the site footer at the bottom at every width, the content between them; change what they hold by width, never where they sit. A design drawn as a sheet, pad or panel may hold its header inside that top edge; a style tile needs a footer only where its parts name one.
- reasons: design-critique/references/responsive-structure.md#panes-by-window-width
- ledger: LAY-38
- status: live

### vault.pane-split
- applies-when: web-surface; a page whose main and supporting panes sit side by side, at each width from 840 px the round renders
- question: Where two panes sit side by side, does the main pane take about 70% and the supporting pane about 30%, and does each keep its minimum content width, the page showing one pane wherever both cannot?
- answered-by: builder
- writes: pane split
- yields-to: vault.panes-by-width, level 2
- source: Android Developers, "Canonical layouts" (as read Nov 2026): supporting pane "For expanded width, give 70% of the space to the main content, 30% to the supporting content"; Apple HIG, Split views (updated 9 Jun 2025): "it's difficult to display multiple panes without wrapping or truncating the content"; strength: platform guidance
- era: dated 2027-11-13
- owner: vault
- stage: role
- target: Split side-by-side panes about 70/30, main first, and fall to one pane wherever either would drop below its minimum content width.
- reasons: design-critique/references/responsive-structure.md#panes-by-window-width
- ledger: PAG-28
- status: live

### vault.content-columns
- applies-when: web-surface; every grid of like items (cards, tiles, a feed, a product or category grid); not the page's main and side columns, which `vault.panes-by-width` and `vault.pane-split` place
- question: Does each grid of like items take as many columns as fit its items' minimum width, fluidly or by breakpoints set where its content breaks, falling to one column of cards at phone width and two of category tiles, one where two would cut a tile's label?
- answered-by: script
- writes: content column count by width
- yields-to: level 2
- source: MDN, CSS grid layout, "As many columns as will fit" (modified 20 Jul 2026): "create as many columns as will fit into the container", `repeat(auto-fit, minmax(230px, 1fr))`; web.dev Learn Design, "Macro layouts" (as read Nov 2026): "You might not always need to use a media query", cards via `repeat(auto-fill, minmax(15em, 1fr))`; "This single column default ordering is what smaller screens will get"; Android Developers, "Canonical layouts", Feed (as read Nov 2026): "The grid then displays as many columns as can fit in the available space", `GridCells.Adaptive(minSize = 180.dp)`; MDN, Media queries (modified 4 Sep 2026): mobile first, "a simple single column of content", "change the design at the size where the content starts to break"; Baymard, "Ecommerce Category Page" (17 Apr 2026): "Subcategory tiles adapt to a two-column or single-column layout", "On mobile, a large desktop tile grid will typically reflow to two columns"; one column where two would cut a tile's label is the house's; strength: platform guidance and domain evidence
- era: dated 2027-11-13
- owner: vault
- stage: role
- inputs: the container's width, the item kind, the item's minimum width, the gap
- output: columns = max(1, floor((container width + gap) ÷ (item minimum width + gap))); item minimum width: a card about 15em, a feed tile about 180 px, unless the project sets its own; category or subcategory tiles at phone width (under 600 px): 2 columns, or 1 where 2 would cut a tile's label
- target: Lay item grids out with `repeat(auto-fill, minmax(<item min>, 1fr))` or breakpoints where the content breaks: one column of cards and two of category tiles on a phone. Columns of running text capped at a measure take `vault.text-tracks`, not `1fr`.
- script: check-layout.py <page> --out <dir> --records --parts <declaration>
- reasons: design-critique/references/responsive-structure.md#columns-by-width
- ledger: LAY-37, LAY-60, LAY-61
- status: live

### vault.side-pane
- applies-when: web-surface; each supporting or side pane (filters, details, a table of contents, a tool panel) at a width `vault.panes-by-width` gives one pane
- question: Where a side pane no longer fits beside the main content, does it move below the main content or into a sheet or overlay opened by a labelled control, rather than being squeezed beside the main content or dropped with no way to reach it?
- answered-by: script
- writes: side pane behaviour at narrow widths
- yields-to: vault.nav-by-width, level 2
- source: Android Developers, "Canonical layouts", Supporting pane (as read Nov 2026): "For compact-width displays, place the supporting content below the main content or inside a bottom sheet"; it "can be initially hidden in a bottom or side sheet accessible by means of a control such as a menu or button"; Atlassian Design System, Layout usage (as read Nov 2026): "On small viewports (1024px and below), the panel becomes an overlay"; Apple HIG, Split views (updated 9 Jun 2025): "ensure that it's possible to navigate between the various panes in a logical way"; strength: platform and design-system guidance
- era: dated 2027-11-13
- owner: vault
- stage: role
- target: When a side pane cannot sit beside the main content, put it below the main content if it is read in flow, or in a sheet or overlay behind a labelled button if it is a tool.
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/responsive-structure.md#side-panes-move-below-or-into-a-sheet
- ledger: LAY-62, PAG-2
- status: live

### vault.stack-order
- applies-when: web-surface; the page at each width where it falls to one column, at phone width and at 200% text
- question: When the page falls to one column, do its parts come in the page's priority order (the brief's ranking of the visitor's tasks, the main content before its supporting pane), with no group's members pushed apart by the stacking?
- answered-by: look
- writes: one-column part order
- yields-to: vault.side-pane, vault.visual-order, level 2
- source: Sparkbox, "Content Priority Guide" (dated 11-11-13, read as 13 Nov 2011 or 11 Nov 2013; as read Nov 2026): it "puts them all in their priority order using only text", saying nothing of small screens, so taking its order as the one-column order is the house's; web.dev Learn Design, "Macro layouts" (as read Nov 2026): "This single column default ordering is what smaller screens will get"; MDN, Media queries (modified 4 Sep 2026): "order your source well and you will have a readable layout by default"; NN/g, "Proximity Principle in Visual Design" (2 Aug 2020): groupings "may change as they adapt to varying screen sizes", stacking "can push elements farther apart, destroying grouping relationships"; Apple HIG, Typography (16 Dec 2025): "keep primary elements toward the top of a view even when the font size is very large"; strength: expert and platform guidance, with a house link from priority to stacking order
- era: timeless
- owner: vault
- stage: function
- target: Write the source in the page's priority order, main content before its supporting pane, so the one-column page reads in that order and each group stays together.
- reasons: design-critique/references/responsive-structure.md#one-column-order
- ledger: PAG-2
- status: live

### vault.component-swap
- applies-when: web-surface; each part that changes component as the window narrows or widens
- question: Where a part changes component with width, is it swapped only for one doing the same job with the same items in the same order: a bottom navigation bar for a rail, tabs for stacked sections, a wide table for stacked rows, a side pane for a sheet?
- answered-by: builder
- writes: component swap by width
- yields-to: vault.popover-sheet, vault.nav-by-width, vault.tabs-narrow, vault.table-narrow, vault.side-pane, level 2
- source: Android Developers, "Adaptive apps" overview (as read Nov 2026): "adaptive apps replace layout components and show or hide content", "a bottom navigation bar, but on large screens, a navigation rail"; GOV.UK Design System, Tabs (changed Aug 2024): on small screens the tabbed content shows "on a single page, in order from first to last"; the same items in the same order is the house's (#208's research question 8); strength: platform guidance with a house condition
- era: dated 2027-11-13
- owner: vault
- stage: role
- target: Swap a part for another only where both do the same job: a bottom bar for a rail, tabs for stacked sections, a popover for a sheet; keep the same items and the same order.
- reasons: design-critique/references/responsive-structure.md#swap-parts-only-for-the-same-job
- ledger: LAY-67
- status: live

### vault.row-wrap
- applies-when: web-surface; every row of inline items (tags, chips, links, metadata items, buttons other than a button group) that may not fit one line
- question: Does each row of inline items that cannot fit one line wrap onto new lines, never overflowing its container or squeezing items below their content's width, save a row `vault.nav-strip` or `vault.scroller-input` makes a one-line scroller?
- answered-by: script
- writes: inline row wrapping
- yields-to: vault.nav-strip, vault.button-group-stack, level 2
- source: MDN, Flexbox, "Wrapping" (modified 14 Jul 2026): without it "your flexbox children will overflow their container, breaking the layout"; with `flex-wrap: wrap` "Any overflow is moved down to the next line"; web.dev Learn CSS, Flexbox (as read Nov 2026): "The initial value of the `flex-wrap` property is `nowrap`"; strength: platform documentation
- era: timeless
- owner: vault
- stage: treatment
- target: Give every row of inline items `flex-wrap: wrap` (or a wrapping grid), so items drop to a new line rather than overflow or shrink.
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/responsive-structure.md#rows-wrap
- ledger: NEW3-72
- status: live

### vault.label-value-stack
- applies-when: web-surface; every label beside its value (a definition or metadata list, a key-value row, a price beside its label) and every text beside a secondary item (an icon, a timestamp)
- question: Where a label sits beside its value, or text beside a secondary item, does the value or item move below the label when the container is narrower than both need or the text is enlarged to 200%, rather than either being cut off or overlapping?
- answered-by: script
- writes: inline or stacked label-value layout
- yields-to: level 2
- source: Josh W. Comeau, "Container Queries Unleashed" (27 Jan 2025): "show the key/value pairs in a single row. Otherwise, the values should move to a new line", by `@container (min-width: 19rem)`; Apple HIG, Typography, Supporting Dynamic Type (16 Dec 2025): inline items "can crowd text and cause truncation or overlapping", "consider using a stacked layout where text appears above secondary items"; WCAG 2.2 SC 1.4.4 Resize Text, 200% with no loss of content; strength: expert and platform guidance, on WCAG 2.2 AA's no-loss floor
- era: timeless
- owner: vault
- stage: treatment
- target: Let a value drop below its label by a container query (or a wrapping flex row) once the pair no longer fits one line or the text is enlarged.
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/responsive-structure.md#label-and-value-stack
- ledger: NEW3-70
- status: live

### vault.popover-sheet
- applies-when: web-surface; each popover, and each menu opened as a popover, at widths under 600 px
- question: Under 600 px wide, does each popover, a menu opened as one included, open as a bottom or full-screen sheet rather than a floating box?
- answered-by: script
- writes: popover form at compact widths
- yields-to: level 2
- source: Apple HIG, Popovers, iOS and iPadOS (as read Nov 2026): "Avoid displaying popovers in compact views", "Reserve popovers for wide views", "presenting information in a full-screen modal view like a sheet"; impeccable 4.5.0 adapt.md:48: "Bottom sheets instead of dropdowns", the one source read that names menus; Android Developers, "Use window size classes" (as read Nov 2026): compact "width < 600dp", the bound the house gives Apple's "compact views"; Material 3's menu guidance renders by script alone and was not read; strength: platform guidance, with a house width bound
- era: dated 2027-11-13
- owner: vault
- stage: role
- target: Under 600 px, open popovers and popover menus as a bottom or full-screen sheet.
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/responsive-structure.md#popovers-become-sheets
- ledger: LAY-68
- status: live

### vault.grid-ornament
- applies-when: web-surface; every visible page frame, column rule, grid line or crosshair mark
- question: Is each visible page frame, grid line or crosshair mark either one called for by this candidate's direction card, the brief's request for this candidate or the project's rules file, or else the site's own signature, drawn in vault.border-roles' decorative edge and held at one position on every page rather than a default ornament or the broadsheet-hairline look; and is it kept off working areas, save a ground so asked for that lies beneath them?
- answered-by: builder
- writes: grid ornament
- yields-to: vault.brand-layer, vault.ai-look, vault.decoration-place, level 2
- source: Rauno Freiberg, "What will you ship?" (the Vercel homepage, October 2023), "showing a literal frame on every page", "a consistent grid position across all pages", crosshairs "to help guide the eye at certain points"; impeccable 4.5.0 `new-work.md`, generated interfaces clustering on "broadsheet-editorial hairlines", and engine 0.1.11 rule codex-grid-background; strength: expert writing and impeccable "AI look" ban
- era: dated 2027-11-13
- owner: vault
- stage: treatment
- target: Draw a page frame, grid lines or crosshairs only where the direction card, the brief or the rules file asks for them, or else as the site's signature move, in the decorative edge vault.border-roles sets and at the same position on every page; keep any off working areas, save a ground so asked for lying beneath them.
- reasons: design-critique/references/grounds-and-gradients.md#page-frames-and-grid-marks
- ledger: LAY-34
- status: live

### vault.busy-cues
- applies-when: any; the whole asset, every view
- question: Does the squint test still show the primary part, the secondary part and the main groups in order, with no clutter source (a redundant link or item, a decorative icon or type flourish, an over-detailed or watermark image) beside them, few text groups and image areas for what the view must say, and borders, backgrounds and shadows used sparingly rather than to make up for weak spacing?
- answered-by: whole-page
- writes: visual complexity
- yields-to: vault.element-count, vault.busy-density, level 2
- source: Reinecke et al., CHI 2013, 450 sites and 548 people, perceived complexity R2 .65 from non-text area (β .515), text area (.407), text groups (.344) and image areas (.193), colour .079, symmetry and balance pruned; NN/g, Fessenden, "Aesthetic and Minimalist Design" (2021), "Every extra unit of information … competes"; NN/g, Nielsen, homepage guidelines 18, 46, 58 and 59 (2001), redundant items, decorative icons, detailed and watermark images "clutter the page"; NN/g, Whitenton, "Minimize Cognitive Load" (2013), "meaningless typography flourishes"; NN/g, Gordon, "Visual Hierarchy in UX" (2021), borders or backgrounds "can create visual clutter, so use them sparingly"; Polaris, Creating depth (2024), overused shadows "look cluttered"; impeccable 4.5.0 layout.md, the squint test (as read Nov 2026); strength: published research and expert guidance
- era: timeless
- owner: vault
- stage: role
- target: Cut what does not help the visitor's task, group by space before boxes, keep borders, fills and shadows few, and check that the squint test still shows the lead, the second part and the groups.
- reasons: design-critique/references/busyness.md#what-makes-a-page-busy
- ledger: LAY-5
- status: live

### vault.busy-density
- applies-when: web-surface; the whole page, every view, against its visitor mode and audience
- question: Does each view carry as much information per screen as its visitor mode and audience need, dense for a working view of lists, tables or long forms used by repeat, skilled people, lower in complexity for a page judged at first sight, and never so sparse, by a count of the screens it runs to at each device the brief names, that content spreads across many screens, a wide render runs to about as many screens as the phone one with its sides empty, or a gap looks like the end of the page?
- answered-by: whole-page
- writes: information density
- yields-to: vault.element-count, vault.top-tasks, level 2
- source: Polaris, Density (2024), "The admin is high density by default", low density for "focused editing interfaces"; @material/density 14.0.0 README, high density "when it improves the user experience", for "List, tables, and long forms"; Ström-Awn, "UI density" (undated page, as read Nov 2026), value over time and space; Reinecke et al., CHI 2013, appeal falls strongly at high complexity and slightly at low, and people over 45 like low complexity more; NN/g, Flaherty, Neusesser and Chitale, "content dispersion" (13 Oct 2023), "a clear preference for a condensed layout"; NN/g, Fessenden, "Scrolling and Attention" (2018), 57% of viewing time above the fold and pages "too sparse"; NN/g, Moran (2017), flat signifiers only at low information density; NN/g, Cheng and Nielsen (2016, 12 users), Chinese users prefer "fairly high information density"; web.dev, Learn Accessibility, "Why" (as read Nov 2026), "Busy interfaces" and "big walls of words with little whitespace" as cognitive barriers; the one-step moves for age and culture are the house's; strength: design-system guidance and published research
- era: dated 2027-11-13
- owner: vault
- stage: function
- inputs: the visitor mode (operate, persuade or experience, read); whether the view serves repeat, skilled people; the content type (list, table, long form, editing view, marketing section, long text); the audience's age and culture where the brief states them; the signifier strength (strong edges and fills, or flat); the number of screens the page runs to at each device the brief names, and whether a wide window's sides are empty
- output: operate with repeat, skilled people and a list, table or long form: high density, one density held within a component, sections parted by dividers or muted surfaces; operate on a focused editing view: low density, larger targets; persuade or experience: low to moderate complexity, the priority content and main action in the first screen; read: text in paragraphs with white space and nothing competing beside it; an audience stated as over 45 moves one step lower and one whose culture prefers dense pages may go one step higher; flat signifiers only at low density; screens counted at each device the brief names, page height over window height: a wide render about as many screens long as the phone one, with empty sides, is too sparse
- target: Set each view's density by its visitor mode: dense and steady for repeat users of lists, tables and long forms, lower for a page judged at first sight, and never so sparse that the content scatters across screens: use a wide window's sides to make the page shorter than on a phone.
- reasons: design-critique/references/busyness.md#how-busy-for-which-visitor
- ledger: LAY-5
- status: live

### vault.fluid-sizing
- applies-when: web-surface; the page's type sizes, spacing and gaps between the narrowest and widest width the round renders
- question: Do type sizes and spacing grow smoothly between a smallest and a largest viewport, each a `clamp()` of `rem` bounds, while the page's structure (panes, columns, navigation form) changes only at breakpoints?
- answered-by: builder
- writes: sizing between breakpoints
- yields-to: vault.spacing-step, vault.fluid-type, vault.fluid-zoom, vault.body-width-size, vault.heading-narrow, vault.padding-unit, vault.spacing-by-width, level 2
- source: Utopia (Gilyead, "Designing with fluid type scales", 1 Feb 2020; utopia.fyi as read Dec 2026): "Elegantly scale type and space without breakpoints", a scale at a small and a large viewport interpolated between; web.dev Learn Design, Intro (as read Dec 2026): a liquid layout "worsens at the extremes", and media queries supply structure; Comeau, "Container Queries Unleashed" (27 Jan 2025): "Fluid design is wonderful, but it really only works in a narrow set of circumstances", media queries for the top-level layout; strength: expert guidance
- era: dated 2027-12-01
- owner: vault
- stage: treatment
- inputs: each type or space step's size at the narrowest and the widest viewport, in `rem`, and those two viewport widths
- output: a spacing or type step of `clamp(<narrow size>, <c>rem + <d>vw, <wide size>)`, `c` and `d` chosen so the step meets its narrow size at the narrow width and its wide size at the wide width; a font size takes vault.fluid-zoom's ceiling as well
- target: Scale type and spacing fluidly with `clamp()` between a smallest and a largest viewport, bounds in `rem`, a space's bounds on the spacing scale and reached at the narrowest and widest widths the round renders, and change panes, columns and navigation only at breakpoints.
- reasons: design-critique/references/responsive-viewport.md#fluid-sizes-stepped-structure
- ledger: LAY-29
- status: live

### vault.fluid-width
- applies-when: web-surface; the page's main width container at every width below its maximum
- question: Below its maximum width, does the page's main container fill the viewport less its side margins, its width set in `%`, `fr`, `auto` or by `max-width` alone, never a fixed width that leaves space unused on a wide screen or runs off a narrow one?
- answered-by: script
- writes: page width model
- yields-to: vault.reflow, vault.content-width, level 2
- source: web.dev Learn Design, Intro (as read Dec 2026): a fixed width "only looks good at that specific width", wider screens get "wasted space", on narrow ones "your content won't fit horizontally"; GOV.UK Design System, Layout (as read Dec 2026): "The default maximum page width is 1020px, but you can make it wider if your content requires it", the width container sets "the maximum width of the content"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: role
- target: Let the main container take the viewport's width less its margins, capped by a `max-width`, never a fixed width.
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/responsive-viewport.md#fluid-up-to-a-cap
- ledger: LAY-42
- status: live

### vault.breakpoint-unit
- applies-when: web-surface; every width or height media query and container query on a page laid out around text
- question: Is every breakpoint of a text layout written in `em` or `rem`, never in `px`, save a breakpoint for content that is mostly images?
- answered-by: script
- writes: breakpoint unit
- yields-to: level 2
- source: Comeau, "The Surprising Truth About Pixels and Accessibility" (updated 15 May 2025): with a pixel media query and a doubled default text size "the sidebar takes up most of the window"; "I recommend using rems for media queries"; MDN, Media query fundamentals (modified 4 Sep 2026): "We'll use em units, as this will mean that if the user has increased their text size, the breakpoint will happen at a similar line-length"; web.dev Learn Design, "Media queries" (as read Dec 2026): for text "a relative unit that's based on text size, like em or ch", "If your content is mostly image-based, pixels might make the most sense"; strength: expert guidance
- era: dated 2027-12-01
- owner: vault
- stage: treatment
- target: Write breakpoints in `em` or `rem` (`@media (width >= 40em)`), keeping `px` only for a layout of images.
- script: check-style.py <page> --out <dir>
- reasons: design-critique/references/responsive-viewport.md#breakpoints-in-text-units
- ledger: LAY-55
- status: live

### vault.mobile-first
- applies-when: web-surface; the page's style sheets
- question: Are the base styles the narrowest layout, usually one column in source order, with wider layouts added by `min-width` (or `width >=`) queries rather than a desktop layout undone by `max-width` queries, save a tool the brief says is used only on wide screens?
- answered-by: code
- writes: base layout direction
- yields-to: level 2
- source: GOV.UK Design System, Layout (as read Dec 2026): "Design for small screens first, starting with a single-column layout"; MDN, Media query fundamentals (modified 4 Sep 2026): "start with the smallest view and add layout as the viewport becomes larger … mobile first responsive design and is quite often the best approach", the smallest view "quite often a simple single column of content"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Write the one-column phone layout as the base styles and add columns and panes with `min-width` queries.
- reasons: design-critique/references/responsive-viewport.md#small-screens-first
- ledger: LAY-58
- status: live

### vault.short-viewport
- applies-when: web-surface; every fixed or sticky header, footer, toolbar and banner, at a viewport under 480 px tall (a phone on its side, a desktop zoomed to 400%)
- question: In a viewport under 480 px tall, does each fixed or sticky bar turn static or let the visitor hide it, leaving the content room to read?
- answered-by: script
- writes: fixed and sticky bars at short heights
- yields-to: vault.scroll-padding, level 2
- source: WCAG 2.2 Understanding 1.4.10 Reflow (updated 4 Oct 2026): sticky content "can make reading content difficult if not impossible"; "It is strongly suggested that at smaller viewport sizes that such components are modified to have static positioning, or their display can be toggled by the user", advice beside the success criterion rather than its requirement; Android Developers, "Use window size classes" (as read Dec 2026): compact height "height < 480dp", phones in landscape; strength: W3C guidance
- era: dated 2027-12-01
- owner: vault
- stage: treatment
- target: Under 480 px tall, make fixed and sticky bars static or collapsible.
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/responsive-viewport.md#short-viewports
- ledger: LAY-56
- status: live

### vault.orientation
- applies-when: web-surface; the page in portrait and in landscape on a phone and a tablet
- question: Does the page work in both portrait and landscape, with no orientation lock, no CSS rotation of the page by orientation and no message asking the visitor to turn the device, save where one orientation is essential (a cheque photo, a piano keyboard)?
- answered-by: script
- writes: orientation support
- yields-to: none
- source: WCAG 2.2 SC 1.3.4 Orientation and its Understanding (updated 1 Oct 2025): content "does not restrict its view and operation to a single display orientation … unless a specific display orientation is essential"; essential "a bank check, a piano application, slides for a projector or television, or virtual reality content"; failures F97 (locking the orientation) and F100 ("showing a message asking to reorient device"); test rule "Orientation of the page is not restricted using CSS transforms"; MDN, ScreenOrientation.lock() (modified 3 Nov 2025): locking "only enabled on mobile devices, and when the browser context is full screen"; strength: WCAG 2.2 AA
- era: timeless
- owner: vault
- stage: value
- script: check-dom.py <page> --out <dir>
- reasons: design-critique/references/responsive-viewport.md#both-orientations
- ledger: LAY-57
- status: live

### vault.text-resize
- applies-when: web-surface; all text and controls, with the browser's default text size raised to 200% and the page not zoomed
- question: With only the text enlarged to 200%, is every text and control still shown whole, none truncated, overlapping other content or pushed out of reach, save captions and images of text?
- answered-by: script
- writes: layout under text-only enlargement
- yields-to: level 2
- source: WCAG 2.2 SC 1.4.4 Resize Text and its Understanding (updated 6 Sep 2026): text "up to 200 percent without loss of content or functionality", by "at least one text scaling mechanism", among them "text-only resizing" and "a size for rendered text"; loss is words "truncated" or text that will "overlap with other content"; Comeau, "The Surprising Truth About Pixels and Accessibility" (updated 15 May 2025): a pixel font size "will no longer be affected by the user's chosen default font size"; 1.4.4 is met by any one mechanism, so holding every one, text-only resizing included, is the house's choice; strength: expert guidance
- era: timeless
- owner: vault
- stage: value
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/responsive-viewport.md#enlarged-text
- ledger: LAY-63
- status: live

### vault.screen-segments
- applies-when: web-surface; a page or app view whose content splits naturally into two panes (list and detail, map and results), shown on a foldable or two-screen device
- question: Where the viewport has two segments, does the layout put one pane in each segment, sized by the `viewport-segment-*` variables so nothing sits under the hinge, while a one-segment device gets the ordinary width layout?
- answered-by: builder
- writes: layout across screen segments
- yields-to: vault.panes-by-width, level 2
- source: web.dev Learn Design, "Screen configurations" (as read Dec 2026): a vertical hinge splits content "into two side-by-side panels", "set the first column to be the width of the first screen and the second column to be the width of the second screen", the feature "an experimental proposal"; MDN, Viewport Segments API (modified 12 Nov 2026): "Experimental", "not Baseline", `horizontal-viewport-segments` and `vertical-viewport-segments`; MDN, env() (modified 10 Nov 2026): viewport-segment-* defined "only … when the viewport is made up of two or more segments"; web-features: viewport segments not Baseline (Chrome and Edge 138); strength: platform documentation
- era: dated 2027-12-01
- owner: vault
- stage: treatment
- target: Behind `@media (horizontal-viewport-segments: 2)`, place one pane per segment sized by `env(viewport-segment-width 0 0)` and `env(viewport-segment-left 1 0)`; leave every other device on the width layout.
- reasons: design-critique/references/responsive-viewport.md#two-screen-devices
- ledger: LAY-77
- status: live

### vault.safe-area
- applies-when: web-surface; every page that sets `viewport-fit=cover`, its content and controls at each edge, on a phone in portrait and landscape
- question: Where the page sets `viewport-fit=cover`, is all text and every control kept inside the safe area, padded on each edge by `env(safe-area-inset-top)`, `-right`, `-bottom` and `-left` (with a fallback), while only backgrounds and full-bleed images run under the notch and corners?
- answered-by: script
- writes: edge insets for the safe area
- yields-to: vault.bottom-safe-area, level 2
- source: MDN, env() (modified 10 Nov 2026): safe-area-inset-* is "The safe distance from the top, right, bottom, or left inset edge of the viewport … without risking it being cut off by the shape of a non‑rectangular display"; MDN, viewport meta (modified 23 Sep 2026): with `viewport-fit=cover` "It's highly recommended to use the safe area inset variables to ensure that important content doesn't end up outside the display"; web.dev Learn Design, "Screen configurations" (as read Dec 2026): with the four insets the page "will take up the entire viewport and safely pad the document", with a fallback "in case the environment variable doesn't exist"; strength: platform documentation
- era: dated 2027-12-01
- owner: vault
- stage: treatment
- target: With `viewport-fit=cover`, pad content and controls on every edge by `max(<own padding>, env(safe-area-inset-<edge>))`, letting only backgrounds and full-bleed images reach the screen's edges.
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/responsive-viewport.md#safe-areas
- ledger: LAY-78
- status: live

### vault.keyboard-open
- applies-when: web-surface; every form, text field and bottom-pinned panel a visitor types into on a phone
- question: Does the code keep each text field out of any fixed-position box sized in `vh` or `lvh`, and move each bottom-pinned panel or sheet that holds a field by the visual viewport's resize event, or set `interactive-widget=resizes-content`, so the keyboard cannot cover the field or its submit control?
- answered-by: code
- writes: layout with the on-screen keyboard open
- yields-to: level 2
- source: Chrome for Developers, "Prepare for viewport resize behavior changes" (Chrome 108, Oct 2022): the keyboard resizes "only the Visual Viewport", and `interactive-widget=resizes-content` opts back in, not on iOS; MDN, viewport meta (modified 23 Sep 2026): `resizes-visual` is the default, `resizes-content` resizes the viewport and with it "the computed size of viewport units"; web.dev, "The large, small, and dynamic viewports" (2022): the keyboard "does not affect the size of the viewport units"; Kowalski, "Building a drawer component": the keyboard pushes a drawer up, "potentially hiding some important content", fixed with the Visual Viewport API; MDN, VirtualKeyboard API (modified 6 Nov 2025): experimental, limited availability; strength: platform documentation
- era: dated 2027-12-01
- owner: vault
- stage: treatment
- parts: form, textbox, bottom-sheet
- target: Keep a focused field and its submit visible above the keyboard: no field inside a fixed `vh` box, and move a bottom panel with a field by `visualViewport` resize (or set `interactive-widget=resizes-content`).
- reasons: design-critique/references/responsive-viewport.md#the-on-screen-keyboard
- ledger: LAY-79
- status: live

### vault.rtl-layout
- applies-when: web-surface; every page shown in a right-to-left language, rendered with `dir="rtl"`
- question: In the right-to-left render, does the whole layout mirror, navigation and the logo at the right, side panes and their toggles swapped, rows of items, steps and progress running right to left, in the same page and style sheet as the left-to-right render?
- answered-by: script
- writes: layout direction
- yields-to: vault.rtl-fixed-icons, level 2
- source: web.dev Learn Design, Internationalization (as read Dec 2026): "If the writing mode changes, CSS written with logical properties will update accordingly", "you can use the same stylesheet for translations", "grid and flexbox use logical properties by default", test with `dir` on `html`; MDN, Logical properties basic concepts (modified 7 Nov 2025): mappings "very useful for sites that get translated into languages with a different writing mode"; web-features: logical properties Baseline widely available since 2024-03-20; strength: platform documentation
- era: timeless
- owner: vault
- stage: treatment
- target: Lay out in flex and grid in source order with logical properties, so `dir="rtl"` mirrors navigation, panes, rows and progress without a second style sheet.
- script: check-layout.py <page> --out <dir> --records [--parts <declaration>]
- reasons: design-critique/references/responsive-viewport.md#right-to-left-layout
- ledger: LAY-80
- status: live

### vault.full-height
- applies-when: web-surface; every section sized to the viewport's height (a full-screen hero, a splash, an app shell) on mobile browsers
- question: Is each full-height section's height or minimum height set in `svh` or `dvh`, never `100vh` or `100lvh`?
- answered-by: script
- writes: full-height section height unit
- yields-to: vault.bottom-safe-area, level 2
- source: MDN, `<length>` (modified 8 Jul 2026): small units "are fixed, and therefore stable", dynamic units "can cause the content to resize while a user is scrolling a page … a performance hit", "all default viewport units (vh, vw, etc.) are equivalent to their large viewport counterparts", "the small viewport-percentage units are "safer" to use in general"; web.dev, "The large, small, and dynamic viewports" (2022): "elements sized to be 100vh tall will bleed out of the viewport"; Comeau, "The Height Enigma" (updated 3 Dec 2025): svh "similar to vh but without the funky behaviour on mobile browsers"; web-features: small, large and dynamic viewport units Baseline widely available since 2025-06-05; strength: platform documentation
- era: dated 2027-12-01
- owner: vault
- stage: treatment
- parts: hero
- target: Size a full-height section with `min-height: 100svh`, using `dvh` only for a part that must follow the toolbar, never `vh` or `lvh`.
- script: check-style.py <page> --out <dir>
- reasons: design-critique/references/responsive-viewport.md#full-height-sections
- ledger: LAY-122
- status: live

### vault.spacing-scale
- applies-when: web-surface; the project's spacing scale, before any space is set
- question: Is the spacing scale a short, named set built on 8 px, with 4 px between for detail and 2 and 6 px inside small components alone, its steps growing further apart as they grow, and does a space leave it only to correct what the eye sees as uneven?
- answered-by: builder
- writes: the set of spacing steps
- yields-to: vault.spacing-step, level 2
- source: Atlassian Design System, "Spacing" (as read Dec 2026): 8 px base, 2 to 80 px, "Optical adjustments require using the spacing scale units and visual intuition"; Material 3, "Spacing" (as read Dec 2026): "measured on an 8dp scale", with nested 2, 4 and 6dp; USWDS, "Spacing units" (as read Dec 2026): "based on multiples of 8px, with additional tokens for small sizes"; Dannaway, "14 logic-driven UI design tips" (as read Dec 2026): "your spacing options should grow by larger amounts as they get bigger"; GOV.UK steps by 5 px instead; strength: design-system guidance
- era: dated 2027-12-01
- owner: vault
- stage: treatment
- inputs: the project's own scale, where its rules file gives one
- output: the project's own scale; else 2, 4, 6, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80 px, and 96 px or more for page sections
- target: Take every space from the scale in `output`; keep 2 and 6 px inside small components; correct a visible imbalance with `transform` or `position`, by the smallest amount that does, and leave the space on the scale.
- reasons: design-critique/references/spacing-and-grid.md#the-spacing-scale
- ledger: LAY-1
- status: live

### vault.spacing-by-width
- applies-when: web-surface; each vertical space of 40 px or more between or inside page blocks at desktop width, compared with the same space at phone width; not a page margin or a grid gutter
- question: At phone width, is each vertical space that measures 40 px or more at desktop width set smaller, at about half to four fifths of its desktop size?
- answered-by: script
- writes: large spaces by viewport width
- yields-to: vault.block-space, vault.full-height, level 2
- source: GOV.UK Design System, "Spacing" (as read Dec 2026): steps to 15 px "stays the same for all screen sizes" and the larger shrink on small screens, 40 to 25, 50 to 30 and 60 to 40 px; Material 3, "Grids & spacing", Spacing (as read Dec 2026): "Desktop layouts can use more generous spacing than mobile layouts"; strength: design-system guidance
- era: dated 2027-12-01
- owner: vault
- stage: treatment
- inputs: the space at desktop width
- output: 0.5 to 0.8 of the desktop size on a phone, on the scale
- target: Shrink large vertical spaces on a phone, by `output`.
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/spacing-and-grid.md#spacing-by-screen-width
- ledger: LAY-2
- status: live

### vault.density-setting
- applies-when: web-surface; an app or tool that offers more than one density
- question: Does compact density apply only once the person chooses it, never by screen width alone, and never to menus, alerts, dialogs or the density control itself?
- answered-by: builder
- writes: density setting
- yields-to: vault.busy-density, vault.target-size, vault.coarse-target, level 2
- source: Material 3, "Grids & spacing", Density (as read Dec 2026): "Density shouldn't automatically change across breakpoints or orientation unless a person changes it", "People should be able to opt in to dense layouts and components", no added density in menus, snackbars or dialogs; Cloudscape, "Content density" (as read Dec 2026): "Always provide comfortable mode", and compact not applied "to individual pages or standalone components" save one that offers it, such as a table; strength: design-system guidance
- era: dated 2027-12-01
- owner: vault
- stage: treatment
- target: Open at default density, make compact the person's saved choice, and keep menus, alerts, dialogs and the control that switches it at default size.
- reasons: design-critique/references/spacing-and-grid.md#density-as-a-choice
- ledger: LAY-3
- status: live

### vault.block-space
- applies-when: web-surface; the vertical space between page-level blocks stacked down a page (header and main content, one section and the next), a filled band's own padding counted as its space; not cards or panes in a grid, which `vault.gutter-width` spaces
- question: Is the vertical space above the main content and between stacked page-level blocks at least the floor `output` gives, and larger than the usual space between groups inside those blocks?
- answered-by: script
- writes: vertical space between page blocks
- yields-to: vault.tone-space, vault.space-emphasis, level 2
- source: Atlassian Design System, "Spacing" (as read Dec 2026): 32 to 80 px for "layout elements", such as "spacing between top of page and header"; GOV.UK Frontend, main wrapper (as read Dec 2026): 40 px above and below the main content, 20 px on a phone; Dannaway, "14 logic-driven UI design tips" (as read Dec 2026): small spacing innermost, and "gradually increase the spacing between rectangles as you move outwards"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- inputs: viewport width; the view's density; the usual space between groups inside the blocks
- output: floor 32 px at 1024 px wide and over, 24 px from 600 to 1023 px and at any wider width in a dense working view, 20 px on a phone, and in every case more than the space between groups inside; no ceiling
- target: Separate stacked page-level blocks by at least the floor in `output`, and by more than the groups inside them.
- script: check-layout.py <page> --out <dir> --records [--brief density=<dense or open>]
- reasons: design-critique/references/spacing-and-grid.md#space-between-page-blocks
- ledger: LAY-7
- status: live

### vault.space-rhythm
- applies-when: web-surface; a page longer than one screen made of more than one kind of block; not one long list, table or form
- question: Down the page, do like parts repeat one spacing while the space changes where the content does, wider at a new section or around a key part, so the page reads neither as one even interval from top to bottom nor as spaces with no pattern?
- answered-by: whole-page
- writes: spacing variation down the page
- yields-to: vault.grouping, vault.space-emphasis, vault.tone-space, vault.sibling-gap, vault.block-space, level 2
- source: Atlassian Design System, "Spacing", "Introduce visual rhythm" (as read Dec 2026): similar spacing "creates a predictable rhythm", and "Variation creates points of attention and contrast between objects on the page and improves scannability"; NN/g, "The Layer-Cake Pattern of Scanning Content on the Web" (2019), chunks and spaced subheadings found by scanning; impeccable 4.5.0, layout.md: "Create rhythm through deliberate contrast between tight and generous intervals"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Repeat one spacing for like parts, and widen it where a section starts or a key part needs notice.
- reasons: design-critique/references/spacing-and-grid.md#rhythm-down-the-page
- ledger: LAY-8
- status: live

### vault.vertical-rhythm
- applies-when: web-surface; the spaces between blocks of running text on a reading page
- question: Do the spaces between blocks of running text follow from the body text's line height, as `output` gives?
- answered-by: builder
- writes: base of vertical text spacing
- yields-to: vault.spacing-step, vault.heading-space, vault.list-item-space, vault.column-baselines, level 2
- source: Rutter after Bringhurst, webtypography.net 2.2.2 (as read Dec 2026): "Add and delete vertical space in measured intervals"; Pickering and Bell, Every Layout, "The Stack" (as read Dec 2026): "The vertical spacing of your design should be based on your standard line-height"; The Typography Handbook (as read Dec 2026): "vertical rhythm is a guideline, not a rule. It does not need to be pixel perfect"; MDN, `lh` and `rlh` units, Baseline since Nov 2023; strength: expert guidance
- era: dated 2027-12-01
- owner: vault
- stage: treatment
- inputs: body font size; body line height
- output: one line = body font size × body line height; each space between text blocks = a step of the spacing scale between 0.5 and 2 lines
- target: Set each space between blocks of running text to the step of the scale that `output` allows.
- reasons: design-critique/references/spacing-and-grid.md#vertical-rhythm-and-the-baseline-grid
- ledger: LAY-10
- status: live

### vault.baseline-grid
- applies-when: web-surface; every page's text
- question: Is the text free of a page-wide baseline grid, with no offset, height or padding added only to land its baselines on fixed lines?
- answered-by: builder
- writes: baseline grid
- yields-to: vault.column-baselines, level 2
- source: Butterick, Practical Typography, "Grids" (as read Dec 2026): in book or website layouts "baseline grids impose too much rigidity (and too much work) for too little benefit"; Cloudscape, "Spacing" (as read Dec 2026): a soft grid "is more closely aligned to how websites are built"; Material 3, "Applying type" (as read Dec 2026): web text is placed by its line box, "The vertical position of the text isn't controlled directly"; strength: expert guidance
- era: dated 2027-12-01
- owner: vault
- stage: treatment
- target: Space text by its line boxes and the spacing scale; add nothing only to land baselines on a page-wide grid.
- reasons: design-critique/references/spacing-and-grid.md#vertical-rhythm-and-the-baseline-grid
- ledger: LAY-11
- status: live

### vault.column-baselines
- applies-when: web-surface; running text of one size set in CSS columns side by side
- question: Do the lines of text sit level across the columns, with every space between paragraphs either none or a whole number of lines?
- answered-by: script
- writes: text lines across columns
- yields-to: vault.text-columns, level 2
- source: Butterick, Practical Typography, "Columns" (as read Dec 2026): "columns look neatest when the rows of text are aligned vertically between columns", so "any space between paragraphs works out to a whole multiple of the line spacing"; strength: expert guidance
- era: timeless
- owner: vault
- stage: treatment
- target: In running text set in columns, make every space between paragraphs none, or a whole number of lines where that lands on the spacing scale.
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/spacing-and-grid.md#lines-level-across-columns
- ledger: LAY-12
- status: live

### vault.margin-direction
- applies-when: web-surface; blocks stacked in normal flow or in a flex or grid column
- question: Is the space between stacked blocks set once, by the parent's `gap` or by a margin on one side of each block, the same side throughout, with none adding to a padded box's own padding at its first or last edge?
- answered-by: builder
- writes: which side carries the space between blocks
- yields-to: vault.heading-space, level 2
- source: Pickering and Bell, Every Layout, "The Stack" (as read Dec 2026): "margin is really a property of the relationship between two proximate elements", and a last child's margin "combines with the parent's padding to produce double the intended space"; Material 3, "Spacing" (as read Dec 2026): "Define padding and gaps on the parent container", "Avoid defining margins on child elements"; Carbon, "Spacing" (as read Dec 2026), its Stack lets components "not use margin"; The Typography Handbook (as read Dec 2026): "Apply margins in a single direction"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Let the parent set the space between stacked blocks, by `gap` or `> * + *`; where blocks carry margins, use one side throughout and clear the one at the container's edge.
- reasons: design-critique/references/spacing-and-grid.md#which-side-carries-the-space
- ledger: LAY-13
- status: live

### vault.sibling-gap
- applies-when: web-surface; three or more like items in one row or stack (buttons, tags, chips, nav links, media rows); not a text list, a grid of cards, joined items such as a segmented control, or a set split on purpose into groups
- question: Do like items in one row or stack sit at one equal gap?
- answered-by: script
- writes: gap between like items
- yields-to: vault.list-item-space, vault.grouping, vault.target-size, level 2
- source: Atlassian Design System, "Spacing" (as read Dec 2026): "a table or list of items should be spaced consistently to create the sense of a cohesive unit", 0 to 8 px between repeating small elements and 12 to 24 px "between items in less densely packed or larger components"; Material 3, "Grids & spacing", Spacing (as read Dec 2026): "Similar elements should have the same spacing and sizing in a layout to show they're related"; MDN, "Handling whitespace" (as read Dec 2026), a line break between inline-blocks adds a space no one set; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- inputs: what the items are
- output: small controls, tags and chips: 4 to 16 px; larger items with their own media or two lines of text: 12 to 32 px; text links in a row with no box: 16 to 40 px
- target: Set one gap for like items in a row or stack with the parent's `gap`, sized by `output`, never by the white space between inline blocks.
- script: check-layout.py <page> --out <dir> --records [--parts <declaration>]
- reasons: design-critique/references/spacing-and-grid.md#gaps-between-like-items
- ledger: LAY-17
- status: live

### vault.control-padding
- applies-when: web-surface; the inside of each small component that shows a fill or a border: badge, tag, chip, icon button, text field, table cell; not a text button
- question: Does each small component keep the padding and inner gap `output` gives for its kind, measured from its content to its visible edge?
- answered-by: script
- writes: padding and inner gap of a small component
- yields-to: vault.target-size, vault.coarse-target, level 2
- source: Atlassian Design System, "Spacing" (as read Dec 2026): 0 to 8 px for "small and compact pieces of UI", badges, icon buttons, table cells and inputs among them; Carbon, Tag and Data table styles (as read Dec 2026): a tag's sides 8 or 12 px and its icon gap 4 px, a cell's sides 16 px; Material 3, "Spacing" (as read Dec 2026): the search field's 8 px gaps; GOV.UK Frontend, table (as read Dec 2026): 10 px above and below a cell; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- inputs: the component's kind
- output: badge, tag, chip: sides 4 to 12 px, top and bottom 0 to 8 px; icon button: 4 to 12 px all round; text field: sides 4 to 16 px; table cell: sides 4 to 20 px, or 0 at the outer edge of a table with no outer border, top and bottom 4 to 16 px; the gap between an icon and its label inside any of them: 4 to 8 px
- target: Give each badge, tag, chip, icon button, field and cell the padding and inner gap in `output`.
- script: check-layout.py <page> --out <dir> --records [--parts <declaration>]
- reasons: design-critique/references/spacing-and-grid.md#padding-inside-a-small-component
- ledger: LAY-18
- status: live

### vault.box-padding
- applies-when: web-surface; each bordered or filled box larger than a control that holds text (card, panel, callout, dialog, toolbar), measured from its text to its visible edge; not an image, table, list row or divider set flush on purpose, or a full-width band
- question: Does text in each bordered or filled box keep at least 12 px from the box's edge, or 8 px in a dense working view?
- answered-by: script
- writes: padding inside a box
- yields-to: vault.control-padding, level 2
- source: impeccable 4.5.0, cramped-padding: "at least 8px (ideally 12–16px) of space inside bordered, outlined, or colored containers"; Carbon, Tile style (as read Dec 2026): 16 px on every side; Material 3, Toolbars (as read Dec 2026): "a minimum of 16dp padding on the leading and trailing edge"; Atlassian Design System, "Spacing" (as read Dec 2026): 12 to 24 px for "larger and less dense pieces of UI"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- inputs: the box's kind; the view's density
- output: any box in a dense working view: 8 to 16 px; elsewhere, compact box (callout, popover, toolbar): 12 to 16 px; card or panel: 16 to 24 px; dialog or page-wide panel: 24 to 48 px; one value for boxes of one kind
- target: Pad each box by its kind, from `output`, and every box of one kind alike.
- script: check-layout.py <page> --out <dir> --records [--parts <declaration>] [--brief density=<dense or open>]
- reasons: design-critique/references/spacing-and-grid.md#padding-inside-a-box
- ledger: LAY-19
- status: live

### vault.breakout-margin
- applies-when: web-surface; every negative margin, save one that hides text for screen readers alone or overlaps two borders
- question: Does each negative margin do one of four jobs: carry an image, table, divider or row fill through its container's padding by exactly that padding, cancel a grid's own gutters, overlap parts drawn as a stack, or line a control's visible content up with the text beside it, never moving running text past the container's edge?
- answered-by: code
- writes: negative space
- yields-to: vault.reflow, level 2
- source: Atlassian Design System, "Spacing", "Negative values" (as read Dec 2026): "useful for breaking out of a container's padding or for overlapping elements"; GOV.UK Frontend, grid row (as read Dec 2026): negative side margins that cancel the columns' gutters; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Use negative space only to bleed media, tables, dividers or fills by the container's exact padding, to cancel gutters, to overlap a stack, or to line a control's content up with text; keep running text inside the padding.
- reasons: design-critique/references/spacing-and-grid.md#breaking-out-of-the-padding
- ledger: LAY-20
- status: live

### vault.grid-columns
- applies-when: web-surface; a page whose main content is laid on a column grid
- question: Does the main content's column grid take the count `output` gives for the viewport, its columns widening between breakpoints while their number changes only at them?
- answered-by: builder
- writes: grid column count
- yields-to: vault.panes-by-width, vault.content-columns, vault.breakpoints, level 2
- source: Atlassian Design System, "Grid" (as read Dec 2026): 2 columns under 480 px, 6 to 1023 px, 12 from 1024 px; USWDS, "Layout grid" (as read Dec 2026): "based on a 12-column system", stacked at narrow widths; Material 3, "Grids" (as read Dec 2026): "As the size increases, column count, width, and spacing change as well"; GOV.UK Design System, "Layout" (as read Dec 2026): halves, thirds and quarters with no count, "starting with a single-column layout"; strength: design-system guidance
- era: dated 2027-12-01
- owner: vault
- stage: role
- inputs: viewport width; how many layouts the site has
- output: a site of a few page layouts: named fractions alone (halves, thirds, quarters), one column on a phone; a site or app of many layouts: 12 columns from 1024 px, or 16 where blocks need finer splits, 6 to 12 from 600 px, 2 or 4 under it
- target: Take the grid's column count from `output`, changing it only at breakpoints, and stack blocks full width on a phone.
- reasons: design-critique/references/spacing-and-grid.md#how-many-columns
- ledger: LAY-21
- status: live

### vault.text-tracks
- applies-when: web-surface; each row of side-by-side columns whose content is mainly wrapping text, at every width; not boxes with a visible edge, columns of links that never wrap, tables, pictures, or text beside an image or a pane; a row in a sideways scroller, CSS multi-column text, a subgrid's tracks, and an icon drawn by a CSS pseudo-element (unless it sits in a line of the text or is a character on an empty element) are not read; a native list marker (`::marker`: bullet, number, string or picture, and a summary's triangle) is read where it shows, and one that is clear or blank is not
- question: In each row of text columns, is the gap from the last thing drawn in one column (text, icon, picture, box or list marker) to the first in the next no wider than the page's side margin, and is each column's track no wider than its measure plus its indent?
- answered-by: script
- writes: text column track width
- yields-to: level 2
- source: the margin limit is the founder's ruling (health-and-fitness#1011), which covers both the gap and the track and no source read sets: Material Design 2, "Responsive layout grid" (read Dec 2026), "gutter and margin widths can be different from each other"; IBM Carbon, "2x Grid" (25 Sep 2026), sizes both and orders neither; strength: the founder's ruling
- era: timeless
- owner: vault
- stage: treatment
- inputs: viewport width; each column's text box, capped by its measure, not its longest line; its indent; each column's icons, pictures, boxes and list markers; the margin from the viewport's edge to the first thing drawn in the row
- output: gap between two columns' text boxes, or an icon, picture, box or list marker past them, ≤ side margin; track width ≤ measure + indent + the column's own end padding and border
- target: Size text columns to their text: pack the tracks to the measure plus indent (`repeat(auto-fit, minmax(min(100%, <measure>), max-content))` or fixed tracks, centred), add a column where one fits, or give the spare room to the outer margins; a long page of like items still fills the window, as `vault.content-width` asks.
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/spacing-and-grid.md#gaps-between-text-columns
- ledger: LAY-22
- status: live

### vault.gutter-width
- applies-when: web-surface; the horizontal space between columns of a grid, and between regions set side by side; not items joined on purpose with no gap
- question: Is the space between columns one width across each grid at each viewport, within the range `output` gives?
- answered-by: script
- writes: gutter width
- yields-to: vault.grouping, level 2
- source: Atlassian Design System, "Grid" (as read Dec 2026): gutters 12 px, 16 px from 1024 px; USWDS, "Layout grid" (as read Dec 2026): 16 px, 32 px at desktop; Material 3, "Breakpoints" (as read Dec 2026): 24dp between panes; GOV.UK Frontend (as read Dec 2026): 30 px; strength: design-system guidance
- era: dated 2027-12-01
- owner: vault
- stage: treatment
- inputs: viewport width; what sits either side
- output: columns of like items: 8 to 24 px on a phone, 12 to 32 px from 600 px; a grid of pictures alone: from 2 px; page regions or unlike blocks side by side, such as text beside an image: 12 to 80 px
- target: Set one gutter per grid with `gap`, from `output`, wider where unlike blocks meet than between like items; columns of running text also meet `vault.text-tracks`.
- script: check-layout.py <page> --out <dir> --records [--parts <declaration>]
- reasons: design-critique/references/spacing-and-grid.md#gutters
- ledger: LAY-22
- status: live

### vault.side-margin
- applies-when: web-surface; the space from the text and controls of the page's header, main content and footer to the viewport's left and right edges; not side navigation, a full-bleed image, a band's fill or a row that scrolls sideways
- question: Do that text and those controls keep at least 15 px from each side of the viewport, and at least 24 px from 1024 px wide?
- answered-by: script
- writes: page side margin
- yields-to: vault.safe-area, vault.content-width, level 2
- source: Material 3, "Breakpoints" (as read Dec 2026): 16dp under 600dp, 24dp above; Atlassian Design System, "Grid" (as read Dec 2026): 16 px, 32 px from 1024 px; USWDS, "Layout grid" (as read Dec 2026): 16 px, 32 px at desktop; GOV.UK Frontend, `$govuk-gutter-half` (as read Dec 2026): 15 px on a phone; impeccable 4.5.0, body-text-viewport-edge: "at least 16px (ideally 24-32px)"; strength: design-system guidance
- era: dated 2027-12-01
- owner: vault
- stage: treatment
- inputs: viewport width; the container's maximum width
- output: under 600 px: 15 to 24 px; 600 to 1023 px: 16 to 32 px; from 1024 px: 24 px or more; past the container's maximum width: whatever centring leaves
- target: Pad the page's container on both sides by `output`, letting only images, band fills and sideways scrollers reach the edge.
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/spacing-and-grid.md#side-margins
- ledger: LAY-23
- status: live

### vault.grid-across-pages
- applies-when: web-surface; a candidate of two or more pages of one site, seen at the same width
- question: At one width, do the header, the side margins and the content's left edge sit in the same place on every page, save where a page's role gives it another container width?
- answered-by: builder
- writes: grid position across pages
- yields-to: vault.content-width, vault.alignment-break, level 2
- source: Freiberg, "What will you ship?" (rauno.me, as read Dec 2026): "Having a consistent grid position across all pages as a user navigates through helps the user see what content swaps out"; Material 3, "Grids & spacing", Spacing (as read Dec 2026): "Carousel images, categories, and titles should appear in a consistent location across pages"; NN/g, "Why Does a Design Look Good?" (2021, modified Nov 2025): "keep alignment consistent across different pages and elements"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Share one container, side margin and header position across the site's pages, changing the container only by a page's role.
- reasons: design-critique/references/spacing-and-grid.md#one-grid-across-the-site
- ledger: LAY-25
- status: live

### vault.grid-coarseness
- applies-when: web-surface; the main content of a page at desktop width, laid in columns
- question: Do the page's side-by-side blocks use at most three different splits of the width, such as halves, thirds, and two thirds with one third, a split and its mirror counting once?
- answered-by: builder
- writes: number of column splits
- yields-to: vault.content-columns, vault.pane-split, level 2
- source: Butterick, Practical Typography, "Grids" (as read Dec 2026): "A coarser, simpler grid encourages more consistency, because there are fewer ways to align items. A complicated grid, by contrast, might as well be no grid at all"; the limit of three is the house's; strength: expert guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Build a page from at most three splits of the width, reusing one before adding another.
- reasons: design-critique/references/spacing-and-grid.md#a-coarse-grid
- ledger: LAY-26
- status: live

### vault.grid-ratios
- applies-when: web-surface; column widths and margins whose proportions are being chosen
- question: Are column and margin proportions set by the content and judged by eye, a mathematical ratio such as the golden section serving at most as a starting point?
- answered-by: builder
- writes: basis of the grid's proportions
- yields-to: level 2
- source: Butterick, Practical Typography, "Grids" (as read Dec 2026): "if you want to use mathematical ratios to set up your grid, fine. But these ratios don't guarantee a good layout on their own. Rely on your eyes, not your calculator"; strength: expert guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Set proportions from the content and the line length, starting from a ratio if it helps and dropping it wherever the render looks wrong.
- reasons: design-critique/references/spacing-and-grid.md#ratios
- ledger: LAY-28
- status: live

### vault.nested-grid
- applies-when: web-surface; the contents of each card, panel or other container placed on the page's grid
- question: Are a container's contents spaced by its own padding and the spacing scale, with the page's column lines carried inside only where parts must line up across containers?
- answered-by: code
- writes: grid inside a container
- yields-to: vault.card-alignment, level 2
- source: Atlassian Design System, "Grid" (as read Dec 2026): "Only top-level containers need to align to the grid. Use space tokens for the elements inside them", though "you can also apply an internal grid"; web.dev, "CSS subgrid" (2023), a page's grid shared with its descendants, Baseline since Sep 2023; strength: design-system guidance
- era: dated 2027-12-01
- owner: vault
- stage: treatment
- target: Space a container's contents by its own padding and the scale; use `subgrid` only where parts must line up across containers.
- reasons: design-critique/references/spacing-and-grid.md#inside-a-container
- ledger: LAY-30
- status: live

### vault.column-span
- applies-when: web-surface; each top-level block of the main content at 1024 px wide and over
- question: Does each block span the columns `output` gives for what it holds, running text and forms at most two thirds of a default-width page, as `vault.content-width` names it?
- answered-by: script
- writes: columns a block spans
- yields-to: vault.line-length, vault.content-width, vault.pane-split, vault.content-columns, level 2
- source: GOV.UK Design System, "Layout" (as read Dec 2026): "Your main content should always be in a two-thirds column even if you're not using a corresponding one-third column"; Atlassian Design System, "Grid" (as read Dec 2026): content aligned "across any number of columns required"; strength: design-system guidance
- era: timeless
- owner: vault
- stage: role
- inputs: what the block holds; the container's width
- output: running text or a form: up to two thirds (8 of 12); a supporting column: a quarter to a third (3 or 4 of 12); one of a set of like items: an equal share; a table, chart, map, image or band: any span to full width
- target: Span each block by what it holds, from `output`.
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/spacing-and-grid.md#how-many-columns-a-block-spans
- ledger: LAY-31
- status: live

### vault.grid-scope
- applies-when: web-surface; an app page with side navigation or a side panel beside its main area
- question: Does the column grid cover the main area alone, the side navigation and panel keeping widths of their own outside it?
- answered-by: code
- writes: what the column grid covers
- yields-to: vault.panes-by-width, vault.pane-split, level 2
- source: Atlassian Design System, "Grid" (as read Dec 2026): "Span only the main content area. Exclude the side nav and panel"; Material 3, "Grids" (as read Dec 2026), bars and rails placed first, then panes in the main region; strength: design-system guidance
- era: timeless
- owner: vault
- stage: treatment
- target: Lay the column grid on the main area alone and give side navigation and panels their own widths outside it.
- reasons: design-critique/references/spacing-and-grid.md#the-grid-beside-side-navigation
- ledger: LAY-33
- status: live

### vault.column-unit
- applies-when: web-surface; every set of side-by-side columns spaced by `gap`; not columns spaced by their own padding
- question: Are columns that share the width sized in `fr` or by flex growth, a column whose content has a natural width in a length or `auto`, and none in percentages that add up to 100% beside a `gap`?
- answered-by: builder
- writes: column width unit
- yields-to: vault.content-columns, level 2
- source: Comeau, "An Interactive Guide to CSS Grid" (as read Dec 2026): "percentages are calculated using the total grid area", so with a gap "the columns have no choice but to spill beyond the container"; MDN, "CSS grid layout" (as read Dec 2026): "The fr unit distributes available space, not all space"; strength: platform documentation
- era: timeless
- owner: vault
- stage: treatment
- target: Share width between columns in `fr`, as `minmax(0, 1fr)` where long content could widen one, and size a side column in `rem` or `auto`.
- reasons: design-critique/references/spacing-and-grid.md#column-units
- ledger: LAY-35
- status: live

### vault.translated-column
- applies-when: web-surface; each text column, card and label box on a page served in more than one language
- question: In every language the page is served in, does each text column hold its longest word whole, or break it only where its language allows, at a hyphen where the language uses one?
- answered-by: script
- writes: narrowest text column across languages
- yields-to: vault.content-columns, vault.reflow, vault.heading-hyphens, vault.hyphens-body, level 2
- source: web.dev, Learn Design, "Internationalization" (as read Dec 2026): "Some languages, like German, have long words in common usage. Your interface needs to adapt to these words so avoid designing narrow columns. You can also use CSS to introduce hyphens"; W3C, "Text size in translation" (as read Dec 2026): "avoid small fixed-width containers or tight squeezes"; strength: standards body guidance
- era: timeless
- owner: vault
- stage: treatment
- inputs: the longest word in each language at the column's font size
- output: narrowest column = the longest word's width in any language served; below that, `hyphens: auto` with the right `lang`, or fewer columns
- target: Size the narrowest text column to `output`, test it with the longest language, and drop a column before a word breaks without a hyphen.
- script: check-layout.py <page> --out <dir> --records
- reasons: design-critique/references/spacing-and-grid.md#columns-in-translation
- ledger: LAY-52
- status: live

### vault.padding-unit
- applies-when: web-surface; the borders, side padding and parts sized to text (an icon beside a label, a control's height) of every container, at a default text size of 100% and 200%
- question: When the reader's default text size grows, do borders and side padding keep their size while parts sized to the text grow with it?
- answered-by: builder
- writes: unit of padding and borders
- yields-to: vault.text-resize, vault.list-indent, level 2
- source: Material 3, "Applying spacing" (as read Dec 2026): "When text is scaled up to 200%, the same spacing should be preserved by default"; Comeau, "The Surprising Truth About Pixels and Accessibility" (as read Dec 2026): `rem` side padding is "reducing the amount of usable space, further restricting how many words can fit on each line"; Atlassian and USWDS ship their spacing in `rem`; strength: design-system guidance
- era: dated 2027-12-01
- owner: vault
- stage: treatment
- target: Set borders and side padding in `px`, and parts sized to the text in `rem` or `em`.
- reasons: design-critique/references/spacing-and-grid.md#units-for-padding-and-borders
- ledger: NEW2-43
- status: live
