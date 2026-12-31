# Alignment and width

Why text lines, columns and containers take the widths and alignments their records give (#285). The source checks behind the records are `docs/research/alignment-width.md` in the design vault.

Where a project's rules file and a record here disagree, [source precedence](house-principles.md#source-precedence) decides. A dated record is reviewed a year after writing, or sooner when browsers change the behaviour it rests on.

## Principles

### Line length by role

Record: `vault.line-length`.

- **Why.** Very long lines tire readers and make the next line hard to find; very short ones break the reading rhythm (Baymard 2022). The 45–75 range was set for a single column of a serif text face at text size (Bringhurst), so other roles take their own: columns narrower (40–50), large text shorter, since it fills the width with fewer characters (USWDS), and short passages are read too briefly for the range to matter (USWDS). The count is of characters as set, so a wide or narrow face is already in it; line height rises with the count by `vault.type-leading`.
- **Trade-off.** A narrow phone column often falls short of 45 characters at a readable size; a short line beats sideways scrolling (Typography Handbook 2026), so the floor lifts there.
- **Clash.** Butterick allows 45–90 and WCAG's AAA ceiling is 80; the house holds body text to 45–75, inside both. Baymard's 50–75 starts higher because it takes the low edge of Emil Ruder's 50–60 optimum and reports no test of its own for a minimum, while a check needs the shortest acceptable line, which Bringhurst and USWDS put at 45. Typography Handbook wants captions at 35–50 where USWDS lets them run longer; the house sets only WCAG's 80 ceiling on them, and its three-line bound for a short passage follows USWDS's "captions of fewer than three lines" loosely. Butterick keeps the range on small screens by scaling size and width together; the house leaves size to `vault.type-size` and lets the phone line run short. `vault.content-width` asks a long page of like items to fill a wide window: the range caps each column, so the page meets both with more columns, never with one narrow layout.

### Cap the measure in a font-relative unit

Record: `vault.measure-unit`.

- **Why.** A cap in rem, em or ex follows the visitor's text size; a px width does not, and a fixed width breaks zoom (Every Layout). `ch` is the width of a zero, wider than most letters: the unit is fine, but the number must come from counting the set characters.
- **Trade-off.** One em or ex value counts differently in each face, so a face change means re-measuring.
- **Clash.** Every Layout, web.dev and Baymard write the cap in `ch`, Butterick rejects `ch` and USWDS uses `ex`; the house allows any font-relative unit, `ch` included, and trusts only the count.

### Ragged, not justified

Record: `vault.text-align`.

- **Why.** Browsers justify by stretching word spaces line by line, which opens rivers of white that slow readers, those with some cognitive disabilities most (WCAG 2.2 F88); good justification needs hyphenation the web does unevenly (Butterick, Rutter). Narrow columns and sans faces look best ragged (Bringhurst).
- **Trade-off.** A ragged edge looks less formal than a justified block, which some editorial brands want.
- **Clash.** Butterick calls justification "personal preference"; GOV.UK, USWDS and WCAG 1.4.8 all set ragged text on the web, so the house does, and a project that wants a justified block names it in its rules file.

### Where justification is allowed

Record: `vault.justify-space`.

- **Why.** In a language that spaces its words, space added between letters changes the texture line by line, which looks worse than wider word spaces (Butterick); `inter-character` is for languages like Japanese (MDN).
- **Trade-off.** `text-justify` is not Baseline, so a browser may ignore it; `auto` already justifies between words for English.
- **Clash.** None known.

### Centre only short text

Record: `vault.centred-text`.

- **Why.** A centred block has two ragged edges, so each line starts somewhere new and the eye hunts for it (Latin, Dannaway); centred blocks are also hard to align with the rest of the page (Butterick).
- **Trade-off.** Centring a short block gives a hero or empty state symmetry and a calm, formal look.
- **Clash.** None known.

### One alignment a section

Record: `vault.alignment-count`.

- **Why.** Each alignment adds an edge the eye must follow, and mixed alignments in one section look messy (Dannaway; impeccable distill). Left alignment gives the eye one fixed start (USWDS).
- **Trade-off.** A section with one centred heading over left text reads as two edges; the count allows it where the centred block is short.
- **Clash.** `vault.table-align`'s right-aligned numbers and `vault.centred-text`'s short centred blocks are content calling for a second alignment.

### Text in columns

Record: `vault.text-columns`.

- **Why.** A web page has no bottom edge, so a column that runs past the screen makes the reader scroll down, back up and down again (Butterick). A heading inside multi-column text that does not span sits at the top of one column and heads only that column's text. A newspaper's headline covers all the text below it, so a wide story takes a wide headline (Harrower), and the multicol spec's examples span their `h2` the same way.
- **Trade-off.** Short lists of links or a short block fit one screen, and columns use a wide screen's room there. Harrower's sidesaddle head sits beside a short boxed story instead, to fit a shallow space. A spanner late in the block can leave too little text to make columns after it (MDN).
- **Clash.** None known.

### Margins set the measure

Record: `vault.side-indent`.

- **Why.** The column's width sets the base line length; indenting every paragraph to shorten lines spends the indent, which then cannot set a quotation apart (Butterick).
- **Trade-off.** An indented block is shorter than the body, so the body must run long enough that the block's lines stay in range.
- **Clash.** `vault.line-length` sets the range the indented block keeps.

### Content width by role

Record: `vault.content-width`.

- **Why.** Uncapped content on a wide screen stretches text lines and pulls related parts apart (Atlassian). A page of continuous prose caps narrower to hold the line length; dashboards and directories need more room; a board or canvas needs all of it (Atlassian). Footer bands at one width read as one footer (USWDS). An empty state's text sits on six grid columns, or four in a narrow container (Atlassian).
- **Why a floor.** A long page costs the reader scrolling, and a condensed layout keeps related content in one view (NN/g, 2023). Prose cannot use the width, since its lines would run too long, but a list, steps, a reference or repeated blocks can: in grid columns, or beside an index or pane. A list set in CSS text columns taller than the screen makes the reader scroll back up (`vault.text-columns`). The floor is the founder's ruling (health-and-fitness#959); no source read gives a pixel figure for it, so it takes the default page's.
- **Trade-off.** A cap leaves empty sides on a very wide screen; a page of wide data may need the cap raised, as GOV.UK allows.
- **Clash.** The house takes the range of design systems' values, not one system's number. NN/g argues against stretched content as well as sparse: fill the width with more columns, not wider gaps or longer lines. A project's rules file may set its own.

### Capped blocks sit centred

Record: `vault.capped-centre`.

- **Why.** Centring splits a wide screen's spare room evenly, so the content stays where the eye lands, not pushed to one side (web.dev, Apple HIG).
- **Trade-off.** None beyond `vault.content-width`'s empty sides.
- **Clash.** A text column inside the container is placed by `vault.alignment-lines`, left or centred.

### Alignment lines between sections

Records: `vault.alignment-lines`, `vault.alignment-break`, `vault.alignment-lines-look`.

- **Why.** The eye follows a line and groups what sits on it (good continuation, Wagemans et al. 2012). A grid gives every section the same lines, so text, cards and images relate across the page; content in a gutter breaks them (Atlassian, NN/g). That the main text edge repeats from section to section is the house's reading of NN/g's "keep alignment consistent"; no source read states it for sections. A card's visible edge is a line the eye follows too, so the card may sit on the shared line in place of its text. A box that starts at the screen's edge shows no edge there, so only its text can. Small parts (buttons, icons) sit by their spacing, not the grid (Atlassian).
- **Trade-off.** A strict grid can feel rigid; a break (a full-bleed header, a centred hero) draws the eye, which is why it needs a reason. No outside source decides whether a measure-capped text column in a wide section sits on the left grid line or centred; GOV.UK sets it left in two thirds, Atlassian centres a block of 8–12 columns. Either passes if the choice repeats from section to section.
- **Clash.** One 2023 preprint (Zelchenko et al.) finds aligned arrays of icons hurt location recall; it concerns object arrays, not text edges, and is not peer-reviewed.

### Optical alignment

Records: `vault.optical-alignment`, `vault.optical-icon`.

- **Why.** The eye aligns what it sees, not the boxes: a padded column's text starts inside its box, and an icon's shape rarely fills its frame (Krehel).
- **Trade-off.** A script reads only the padded column's text offset; an icon's balance is by eye, so `vault.optical-icon` is judged by eye, on the render.
- **Clash.** None: `vault.alignment-lines` places top-level containers on the grid, and this record aligns the content inside them.

### The top line of side-by-side panes

Record: `vault.pane-top-line`.

- **Why.** Panes set side by side are read as one row, so a pane level with its neighbour's page title reads as belonging to the title, not to the content it describes (Refactoring UI moves a sidebar down to the list's content; Apple HIG titles a split view once, above the whole).
- **Trade-off.** A title spanning both panes takes height from the pane, which may then scroll sooner.
- **Clash.** None.

### Table alignment

Record: `vault.table-align`.

- **Why.** Right-aligned numbers at one precision put units under units, so magnitude can be compared down a column (Rutter, GOV.UK); `vault.figures` gives them the tabular figures that keep digits in line. Text reads best from a fixed left edge, in a table as anywhere. A heading aligned as its data sits over it. USWDS gives no right alignment to figures nobody adds up, such as a phone number or a date. A dash, N/A or label standing where a number would be sits at the numbers' edge, so the column keeps one edge; a house reading.
- **Trade-off.** Decimal alignment has no dependable CSS yet (Rutter); padding values to one precision does the same job.
- **Clash.** Butterick allows a heading aligned against its data where it looks better, and right-aligns invoice numbers; the house follows Rutter, GOV.UK and MDN for headings, and leaves IDs to the project.

### Table width

Record: `vault.table-width`.

- **Why.** A table is scanned down columns, not read along lines, so the prose line length does not bind it (Rutter). A column is sized by its data (Rutter), so a block set beside a table that makes its cells wrap takes room the data needed; calling that wrap a fault is a house reading. No source limits row height, so none is set. On a narrow screen, number tables read best scrolled sideways and directory lists stacked (USWDS).
- **Trade-off.** A sideways scroll hides columns; keeping columns few avoids it (USWDS). The block that sat beside the table goes above or below it, pushing one of the two down.
- **Clash.** `vault.reflow` forbids page-level sideways scroll, so the table scrolls inside its own box.

### A value at the end of a row

Record: `vault.row-value-alignment`.

- **Why.** Aligned items read as related (Apple, Layout), so a value about the whole row sits with the arrow, and a value about one line sits on that line's baseline.
- **Trade-off.** Two alignments in one list is less uniform than one, and telling which line a value belongs to takes judgement.
- **Clash.** Primer's ActionList sets these marks at the top; the house, like Flutter's ListTile, centres them up to two lines.
