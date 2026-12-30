# Spacing and grid

Why a page's spaces, gutters, side margins and columns take the sizes their records give (#791). The source checks behind the records are on design-vault#791: https://github.com/lucmoseley/design-vault-tracker/issues/791#issuecomment-8131827828.

Where a project's rules file and a record here disagree, [source precedence](house-principles.md#source-precedence) decides. How open the page is as a whole is `vault.tone-space`'s, and which space groups what is `vault.grouping`'s.

## Principles

### The spacing scale

Records: `vault.spacing-step`, `vault.spacing-scale`.

- **Why.** A short set of steps makes spaces that mean the same thing the same size, and turns each choice into picking a step. Steps grow further apart as they grow, because 4 px shows between 4 and 8 and is lost between 60 and 64.
- **Trade-off.** Inside a badge or beside a small icon 4 px is too coarse, so 2 and 6 px serve there.
- **Leaving the scale.** The eye judges weight, not boxes, so a measured space can look uneven.
- **Clash.** `vault.optical-alignment` and `vault.optical-icon` say when a correction is owed.

### Spacing by screen width

Record: `vault.spacing-by-width`.

- **Why.** A 60 px space parts two sections on a desktop and takes a tenth of a phone's screen. Small spaces hold parts together at any width, so they stay.
- **Trade-off.** Shrinking too far loses the difference between a gap inside a group and one between groups, so a large space keeps at least half its size.
- **Clash.** `vault.fluid-sizing` sets how a space moves between its two sizes; this record sets the two sizes. `vault.block-space` holds the floor.

### Density as a choice

Record: `vault.density-setting`.

- **Why.** Some people work faster with more on screen and others lose their place or miss small targets, so the person chooses. A layout that turns compact by itself changes under someone who did not ask.
- **Trade-off.** A second density doubles what must be checked; most sites need one, set by `vault.busy-density`.
- **Clash.** `vault.target-size` and `vault.coarse-target` hold in both densities.

### Space between page blocks

Record: `vault.block-space`.

- **Why.** Space is what shows a visitor where one section stops, so it must beat every gap inside the sections.
- **In-line content between blocks.** A button or a line of text there belongs to the block across the smaller space, as nearness groups it; the larger clear space is the one between the blocks. A picture there that spans the screen parts the blocks itself, and the pair is not judged. <!-- ruling:R993-1 -->
- **Trade-off.** Sources give floors and examples, no ceiling: a calm brand page may use several times the floor.
- **Clash.** `vault.heading-space` sets the space around a heading inside a block.

### Rhythm down the page

Record: `vault.space-rhythm`.

- **Why.** Even spacing says the parts weigh the same, which is right for a list and wrong for a whole page; a wider space marks a change and gives a scanning eye somewhere to stop.
- **Trade-off.** Variation with no cause reads as a mistake, so like parts keep one spacing.
- **Clash.** `vault.space-emphasis` judges the one most important part; this record judges the whole length.

### Vertical rhythm and the baseline grid

Records: `vault.vertical-rhythm`, `vault.baseline-grid`.

- **Why.** Text fills most reading pages, so one line of it is a natural unit for the spaces between blocks. Forcing every baseline onto fixed lines costs more than it returns: images, browser text sizes and mixed type sizes all break it, and in one column there is no neighbouring line to compare.
- **Trade-off.** Keeping to the scale puts later lines slightly off the beat. The house takes the scale, as sources call the rhythm a guideline.
- **Clash.** `vault.heading-space` and `vault.list-item-space` own their own spaces.

### Lines level across columns

Record: `vault.column-baselines`.

- **Why.** Side by side, lines that miss each other by a few pixels look like an error.
- **Trade-off.** It rules out a half-line space between paragraphs in columns; a first-line indent with no space keeps the lines level.
- **Clash.** `vault.text-columns` says when text may be set in columns at all.

### Which side carries the space

Record: `vault.margin-direction`.

- **Why.** A space belongs to the pair of blocks, not to either one. Margins on both sides collapse or add up depending on the layout, and a last margin doubles the container's padding.
- **Trade-off.** One `gap` cannot vary, so a heading that needs more space above takes its own margin on the side in use.
- **Clash.** `vault.heading-space` wants more space above a heading than below it, and wins.

### Gaps between like items

Record: `vault.sibling-gap`.

- **Why.** Equal gaps say the items are one set; one odd gap says a new group starts there.
- **Trade-off.** Text links with no box need more space than buttons, because nothing else shows where one ends.
- **Clash.** `vault.gutter-width` sizes the gaps in a grid of cards.

### Padding inside a small component

Record: `vault.control-padding`.

- **Why.** Small parts take small steps, so that they read as one object; sides take more than top and bottom because a line of text already carries space above and below its letters.
- **Trade-off.** The ranges are wide because the systems differ.
- **Clash.** The target records win: a small icon button keeps its padding and grows its hit area.

### Padding inside a box

Record: `vault.box-padding`.

- **Why.** Text close to an edge reads as touching it, and the box stops looking like a container.
- **Trade-off.** Dense working views need the room, so 8 px stands there. The space is measured from the text, since a box can centre its text with no padding set.
- **Clash.** `vault.radius-nesting` reads this padding to set the inner corner.

### Breaking out of the padding

Record: `vault.breakout-margin`.

- **Why.** Padding is the container's promise to its text. Media, dividers and row fills look better meeting the edge, and need the exact padding to do it.
- **Trade-off.** A negative margin breaks silently when the padding changes, so take both from one variable.
- **Clash.** `vault.reflow`: no breakout may make the page scroll sideways.

### How many columns

Record: `vault.grid-columns`.

- **Why.** Twelve divides into halves, thirds, quarters and sixths, so one grid serves many layouts. A site with a few layouts needs only the fractions it uses, as GOV.UK does.
- **Trade-off.** Counts at middle widths differ between systems, so take what the blocks need.
- **Clash.** `vault.content-columns` sets how many cards sit in a row.

### Gutters

Record: `vault.gutter-width`.

- **Why.** A gutter must part two columns and still leave them one grid. Pictures show their own edges and need little; text beside an image needs more.
- **Trade-off.** No source holds an ideal width, so the record checks a range and that one grid keeps one gutter.
- **Clash.** `vault.grouping`: where the gap must show which columns belong together, it sets the gap.

### Gaps between text columns

Record: `vault.text-tracks`.

- **Why.** Text capped at a measure leaves the rest of a wider track empty, and that empty room joins the gutter: the eye reads one gap, wider than the margins that frame the page, and the columns drift apart.
- **Trade-off.** Box edges are measured, not line ends, since ragged ends move with the wording. A card shows where its column ends, so its room reads as inside it.
- **Clash.** `vault.content-width` asks a long page to fill the window: add columns rather than stretch tracks past their text.

### Side margins

Record: `vault.side-margin`.

- **Why.** A margin parts the text from the screen's own edge, as padding parts it from a box's.
- **Trade-off.** On a phone each extra pixel of margin costs the text a pixel twice, so the margin stays near its floor.
- **Clash.** `vault.safe-area` adds a phone's insets, and `vault.content-width` caps the container.

### One grid across the site

Record: `vault.grid-across-pages`.

- **Why.** When the frame holds still, the visitor sees what changed.
- **Trade-off.** A reading page is narrower than a search page, so its text edge may differ; the header and side margins still hold.
- **Clash.** `vault.alignment-lines` judges the lines inside one page.

### A coarse grid

Record: `vault.grid-coarseness`.

- **Why.** Each new split of the width adds an edge for the eye to follow, and a page with many has no visible grid.
- **Trade-off.** The limit of three is the house's: enough for halves, thirds and a wide-and-narrow pair.
- **Clash.** `vault.grid-columns` may give 12 columns; this record limits how many ways a page uses them.

### Ratios

Record: `vault.grid-ratios`.

- **Why.** A ratio gives a place to start and guarantees nothing; the content sets the widths that work.
- **Trade-off.** None known.
- **Clash.** `vault.line-length` decides a text column's width.

### Inside a container

Record: `vault.nested-grid`.

- **Why.** A page's columns are too wide to space a card's contents. They help inside only where parts of neighbouring cards must line up.
- **Trade-off.** `subgrid` ties the card to the grid it sits in, so use it only for that.
- **Clash.** `vault.card-alignment` says when parts must line up.

### How many columns a block spans

Record: `vault.column-span`.

- **Why.** Two thirds of a default page keeps running text near 75 characters, even with nothing beside it.
- **Trade-off.** The empty third can look unfinished; `vault.content-width` caps a page of continuous prose at a narrower container instead.
- **Clash.** `vault.line-length` holds the measure whatever the span.

### The grid beside side navigation

Record: `vault.grid-scope`.

- **Why.** Navigation keeps its width as the window grows and may be closed, so columns that ran under it would shift the content's lines each time.
- **Trade-off.** The main area can be narrow at a wide viewport, so its components key to their container (`vault.breakpoints`).
- **Clash.** `vault.panes-by-width` and `vault.pane-split` say whether the panes show and how wide they are.

### Column units

Record: `vault.column-unit`.

- **Why.** A percentage is a share of the whole width, gaps included, so columns that add up to 100% overflow by the gaps. `fr` shares what the gaps leave.
- **Trade-off.** `1fr` will not go narrower than its content; `minmax(0, 1fr)` will.
- **Clash.** `vault.content-columns` lays grids of like items by the item's minimum width.

### Columns in translation

Record: `vault.translated-column`.

- **Why.** German and Finnish join words that English keeps apart, and a short English label can grow to three times its length.
- **Trade-off.** Sources name no width, so the words themselves set it.
- **Clash.** `vault.content-columns` gives a card's usual minimum; the longest word wins where it is wider. `vault.heading-hyphens` and `vault.hyphens-body` decide where hyphens are on; where they are off, drop a column.

### Units for padding and borders

Record: `vault.padding-unit`.

- **Why.** A reader who enlarges text needs room for it, and side padding that grows as well takes that room away.
- **Trade-off.** The house holds side padding, because it is what narrows the column, and grows the parts sized to text, such as an icon beside its label. <!-- ruling:R791-2 -->
- **Clash.** `vault.fluid-sizing` sets clamps in `rem`; side padding takes the same clamp with `px` bounds.
