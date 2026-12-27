# Type scale

Why text sizes come from one scale, how large each heading is, and how sizes answer the screen, the container and the visitor's own settings (#784). The source checks behind the records are on design-vault#784: https://github.com/lucmoseley/design-vault-tracker/issues/784#issuecomment-8123168576.

Where a project's rules file and a record here disagree, [source precedence](house-principles.md#source-precedence) decides: a project's own scale replaces every number below. Body and small-print floors are [typeface-traits.md](typeface-traits.md#size-from-x-height)'s; ranking text by weight and colour is [text-presentation.md](text-presentation.md#ranking-text)'s.

## Principles

### One scale and its ratio

Record: `vault.type-scale`.

- **Why.** A small set of related sizes keeps every step easy to see and stops sizes being picked one at a time (Rutter after Bringhurst). The ratio follows the page's job: a tool or a reading page needs calm steps, a landing page more contrast (Imperavi, impeccable). A phone has little room for large steps, so its ratio is lower (Utopia, web.dev). Below the base a full step soon reaches unreadable text, so small sizes step down more slowly (web.dev).
- **Trade-off.** No study picks a ratio. Butterick calls it irrelevant: "When your headings look right, they are right." GOV.UK's and Carbon's scales keep no fixed ratio, so a project's published scale passes as it is. Matching a ratio to a reading page, and how far the small sizes step, are the house's choices. The ratio is where a scale starts; round each size, then move any that looks wrong.
- **Clash.** `vault.text-style-count` checks that the page's text stays on the scale.

### How many sizes

Record: `vault.size-count`.

- **Why.** Each extra size is one more level to read: "The fewer sizes you use, the clearer the structure" (Latin). Nine sizes "should be sufficient for most project needs" (USWDS).
- **Trade-off.** No study sets a count. NN/g's three sizes and impeccable's three or four are stricter, but three heading levels, body and small print, GOV.UK's long page, already make five. USWDS lets a project go past nine "as needed", so a project's own scale wins.
- **Clash.** `vault.text-style-count` counts combinations of face, size, weight and colour; this record counts sizes alone.

### Heading against body

Record: `vault.heading-step`.

- **Why.** Size, weight, space or tone can each set a heading apart; Carbon's smallest heading shares its body's size and differs by weight alone. Butterick asks for "the smallest increment necessary to make a visible difference".
- **Trade-off.** A size step costs room and adds a size; a weight step adds noise once many things are bold. Clutter makes any one item harder to find (Rosenholtz 2007), so a step that shows in a sparse section can be lost in a crowded one; no source says how much more it takes.
- **Clash.** `vault.heading-sizes` sets how large each level is; this record only asks that the step be seen.

### Each heading level's size

Record: `vault.heading-sizes`.

- **Why.** Readers take the order of sections from the order of sizes, so levels must differ and never reverse, and no heading goes under its text's size (Atlassian, CMS). Twice the body is enough for a page people read or work in (Atlassian; GOV.UK's 36 on 19 px).
- **Trade-off.** A long page with many sections may open larger, at about 2.5 times (GOV.UK's 48 on 19 px). Butterick holds that no heading needs double, while Carbon's fixed headings and the Typography Handbook pass three times, so the check covers the order of levels and leaves the title's size a target.
- **Clash.** `vault.display-step` owns a hero's or banner's display line, which this record leaves out.

### Heading level and heading size

Record: `vault.heading-role-size`.

- **Why.** The level tells a screen reader how the page is built; the size tells the eye what matters. A level picked for its size breaks the outline for people who hear it (Latin, web.dev). A style class of its own lets each be right (GOV.UK, CMS).
- **Trade-off.** A size that departs from its level's usual one weakens the visible outline, so GOV.UK allows it "in rare cases".
- **Clash.** `vault.heading-markup` decides what is a heading at all.

### Long headlines

Record: `vault.long-headline`.

- **Why.** Display sizes suit a few words (Wear OS). A full sentence at that size fills the screen and breaks into many short lines, so Red Hat says to "Limit the number of words or choose a smaller heading size", and GOV.UK keeps pages with long headings on its 36 px title rather than its 48.
- **Trade-off.** Cutting the words keeps the impact; a smaller size keeps the words. No source gives a word or line count, so the test is whether it reads as a sentence.
- **Clash.** Yields to `vault.display-step`, which says where display size may appear.

### Display size and where it belongs

Record: `vault.display-step`.

- **Why.** Very large type gets its force from being rare and from open space. Carbon keeps display styles out of containers, for home pages and page headers or banners; GOV.UK's largest point is for "exceptional circumstances".
- **Trade-off.** It takes the room the first screen could give to an answer or an action, so a tool or a service page rarely gains from it.
- **Clash.** Yields to `vault.brand-layer`, which says where expression belongs, and to `vault.emphasis-cues` for a key figure in a tile.

### The largest size and the span

Records: `vault.size-ceiling`, `vault.size-span`.

- **Why.** Reading slows above about 96 px (MDN), and reading at full speed holds over about a tenfold range of print size (Legge and Bigelow 2011). A visitor who zooms until the small print is readable enlarges the headline as well, so a wide span makes one of the two hard to read (MDN).
- **Trade-off.** MDN names no source for its 96 px, and Carbon's largest display style reaches 156 px on the widest screens, so a single word or numeral is outside both checks. Holding the page to ten times its smallest text is the house's reading of a range measured for one text at a time.
- **Clash.** `vault.type-floor` sets the small end and `vault.fluid-zoom` the growth of any one size.

### Font sizes in relative units

Record: `vault.font-unit`.

- **Why.** A size in `px` ignores the default text size a visitor set in the browser (Comeau, web.dev). `rem` follows it and, unlike `em`, does not compound through nested parts (MDN).
- **Trade-off.** Page zoom enlarges `px` too, so a `px` page can pass WCAG 1.4.4 and still ignore the visitor's setting.
- **Clash.** `vault.fluid-type` and `vault.fluid-zoom` own any size that changes with the viewport.

### The root size

Record: `vault.root-size`.

- **Why.** The root size is what every `rem` is measured from. At 100% it is the visitor's own setting (Latin, USWDS). The 62.5% trick makes sums easy but shrinks any third-party part or browser extension that expects 1rem to be readable (Comeau).
- **Trade-off.** Raising the root lifts every size at once, but multiplies a setting the visitor already raised. A `clamp()` bounded in the visitor's own size avoids that (web.dev); on the root, `rem` and `em` both mean that size.
- **Clash.** Yields to `vault.fluid-type` for the form of a fluid root and to `vault.fluid-zoom` for its bounds.

### Body size across widths

Record: `vault.body-width-size`.

- **Why.** A desktop screen sits farther away than a phone, which is the case for larger text there (web.dev), but the change stays small: GOV.UK keeps 19 px on both, web.dev's demo and Latin grow it by an eighth, the Typography Handbook by a quarter.
- **Trade-off.** Larger body text lengthens the page and moves the measure, which `vault.line-length` then has to hold. web.dev's older course doubles the size between narrow and wide; the quarter limit is the house's, taken from the other four.
- **Clash.** `vault.type-size` sets the smallest size; this record sets only the growth.

### Headings on a phone

Record: `vault.heading-narrow`.

- **Why.** A desktop title on a phone fits one or two words a line. The larger the heading, the more it comes down: GOV.UK takes 80 px to 53, 48 to 32, 36 to 27, 24 to 21, and leaves 19 alone.
- **Trade-off.** Headings end up nearer the body's size, so weight and space carry more of the step (`vault.heading-step`). Atlassian and Carbon's product pages keep one fixed set at every width, since their headings start small; a tool may do the same.
- **Clash.** Yields to `vault.fluid-zoom` for how far a size may grow.

### Type sized by its container

Record: `vault.container-type`.

- **Why.** A card's title that suits a wide column is too big in a sidebar, and only the container knows which it is in (MDN, web.dev).
- **Trade-off.** Sizes then differ between copies of one component, "at the cost of page-wide consistency", and zoom works less well (web.dev). web.dev's demo grows body text this way by a quarter, the same limit `vault.body-width-size` sets for the viewport.
- **Clash.** Yields to `vault.fluid-type` and `vault.fluid-zoom` for the zoom-safe form.

### Text that does not fit

Record: `vault.text-fit`.

- **Why.** A size says what a text is, so shrinking one label to fit makes it look less important than its neighbours. Butterick: "Better to change your text to suit the point size than vice versa." Material's density setting makes a component shorter and sets no font size.
- **Trade-off.** Wrapping or a wider box costs room, which a dense tool may not have; a tool may take the dense size for every such part, not for the one that overflows. Atlassian's small heading styles for places "where space is limited" work that way: the component takes the style, whatever its text.
- **Clash.** Yields to `vault.table-text-narrow` for a table on a phone and `vault.long-headline` for a headline.

### One body size throughout

Record: `vault.same-body-size`.

- **Why.** Readers settle into one size, and a change they cannot explain reads as a change of importance. Butterick calls a size that changes between slides "annoying", "even if there's only one line of text on screen".
- **Trade-off.** A slide or page with little on it looks empty. Space, an image or a larger heading fills it better than larger body text.
- **Clash.** Yields to `vault.body-width-size`, which lets the size change with the screen, and to `vault.container-type`, which lets it follow a reused component's container; otherwise this record holds it across pages at one screen width.
