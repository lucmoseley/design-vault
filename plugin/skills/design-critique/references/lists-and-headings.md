# Lists and headings

What a heading says, how many heading levels a page uses and how they are numbered, how lists are marked, indented and spaced, and what order options come in. The source checks behind the records are on design-vault#790: https://github.com/lucmoseley/design-vault-tracker/issues/790#issuecomment-8129418427; those behind `vault.heading-describes` are on design-vault#780.

Where a project's rules file and a record here disagree, [source precedence](house-principles.md#source-precedence) decides. How large each heading is belongs to [type-scale.md](type-scale.md#each-heading-levels-size), the space above one to [text-presentation.md](text-presentation.md#space-above-a-heading), and a bullet's shape to [text-presentation.md](text-presentation.md#list-markers).

## Principles

### What a heading says

Record: `vault.heading-describes`.

- **Why.** People scan the headings to choose where to read, and a screen reader can list them with no text around them. "The bad-day version", over steps meant for every day, tells the reader to skip them on a good one.
- **Whose word.** On a page the project's own people use, one term for one thing lets them match the heading to the plan, the app and each other. An outsider has never met that term, so their own word tells them more.
- **Trade-off.** A plain label is duller than a clever line. Wit can go in the text beneath.
- **Clash.** `vault.top-tasks` decides which tasks a homepage names and in what order, and this record the wording of the headings over them. `vault.trust-plain-words` caps sentence length and explains technical terms; where an outsider would need a heading's term explained, the plain word goes in the heading and the term in the text. `vault.heading-length` gives way where a shorter heading would mislead. design-critique's SEO lens judges the `h1` against the whole page; a fault both find is reported once, under this record.

### One h1 and no skipped level

Records: `vault.one-h1`, `vault.heading-outline`.

- **Why.** Screen reader users jump from heading to heading, and a missing level leaves them wondering what they passed.
- **Trade-off.** The levels a design wants by size may not be the ones the outline needs, so size is set by style and not by level.
- **Clash.** `vault.heading-role-size` asks that no level is picked for its size. These records check the count and order that result.

### How many heading levels

Record: `vault.heading-levels`.

- **Why.** Readers find their place from the headings, and past three levels they lose track of which one they are in.
- **Trade-off.** A manual or a policy may need a fourth. A contents list then shows the reader the structure that the headings alone no longer can.
- **Clash.** `vault.heading-sizes` needs each level to look different, which gets harder with each one added.

### How long a heading runs

Record: `vault.heading-length`.

- **Why.** People scan headings and read the first words. A long one wraps to four or five lines on a phone, and search results cut a title near 65 characters.
- **Trade-off.** A heading that states a finding needs more words than a label does. The limit leaves room for a short sentence, and gives way where cutting would lose the meaning.
- **Clash.** `vault.trust-plain-words` caps the sentences of task text at 25 words. This record is the tighter of the two for a heading.

### The h1 and the page title

Record: `vault.title-match`.

- **Why.** A visitor picks a page by its title in a tab or a search result. The same words at the top of the page tell them they have arrived.
- **Trade-off.** A title written for search may want words the page does not need. Those can follow the shared part.
- **Clash.** The home page is left out: its title names the site, and its `h1` says what the site offers.

### Numbered headings

Record: `vault.heading-numbering`.

- **Why.** Each tiered number is unique, so "see 2.3" points to one place. A lone "d" or "iv" does not say which section it belongs to.
- **Trade-off.** Letters suit an appendix, which stands apart from the numbered sections. Tiers grow long: past three parts the number is wider than some headings.
- **Clash.** `vault.ai-look` bans section numbers as decoration. Numbers belong only on a page whose sections are cited.

### Automatic numbers

Records: `vault.auto-numbering`, `vault.number-in-html`.

- **Why.** Typed numbers go wrong at the first insertion. A number drawn by `::before` or by a list marker is not in the page's text, so a reader cannot search for it or copy it.
- **Trade-off.** A build step is more to set up than a CSS counter, which suits a number that only decorates.
- **Clash.** `vault.list-markup` bars typed bullets and numbers. A number a build step writes is not typed.

### Headings keep one edge

Record: `vault.heading-indent`.

- **Why.** Headings on one edge can be scanned in a straight line down the page. Stepped ones look scattered.
- **Trade-off.** Indents do show level at a glance in a tree or a contents list, which this record leaves alone, as it does a centred heading.
- **Clash.** `vault.alignment-lines` sets where the shared edge falls.

### Bullets or numbers

Record: `vault.list-type`.

- **Why.** Numbers tell a reader that order matters. In NN/g's tests people given numbered choices thought they had to do them all.
- **Trade-off.** Numbers also let people refer to an item, so a list that will be discussed can earn them without having an order.
- **Clash.** None known.

### The size and colour of a marker

Records: `vault.marker-size`, `vault.marker-colour`.

- **Why.** The marker shows where an item starts, and the item is what the reader came for. A number says something too, so it stays readable.
- **Trade-off.** A step number drawn as a large badge is a feature of its own, which these records leave alone. An accent on bullets adds a little brand to a plain list, and costs some of the accent's force elsewhere.
- **Clash.** `vault.list-marker` sets the marker's shape. `vault.text-accent` limits accent colour in the words themselves.

### Which numbers a list uses

Record: `vault.list-numbering`.

- **Why.** Plain numerals are read fastest and never confused. A nested list in letters is easy to tell from its parent, and tiers name an item on their own.
- **Trade-off.** Letters stop being quick to count past about G, so a long nested list is better in numerals or as a list of its own.
- **Clash.** `vault.number-in-html` holds a cited number in the HTML, tiers included.

### Where a list starts

Record: `vault.list-start`.

- **Why.** Starting again at 1 after a picture or a note tells the reader a new list has begun. Setting it in the HTML keeps the spoken number and the seen one the same.
- **Trade-off.** A countdown builds to its last item, and is slower to refer to.
- **Clash.** None known.

### Styled or plain

Records: `vault.list-style-kept`, `vault.unstyled-list-role`.

- **Why.** In running text, the bullet and indent are what make a list look like one. Many CSS resets remove them everywhere, prose included.
- **Trade-off.** Cards, menus and ruled rows are lists in the code and need no bullets. Safari then stops announcing them as lists, which the role puts back.
- **Clash.** `vault.list-markup` asks for the list elements whatever they look like.

### Where the marker sits

Records: `vault.marker-outside`, `vault.list-indent`.

- **Why.** With the marker outside, every line of an item starts on one edge and the markers stand clear for scanning. An indent narrower than the marker pushes a two-digit number out past the text, or off a phone's screen.
- **Trade-off.** Hanging the markers in the page margin keeps the text on the paragraph's edge, and is the finer setting on a reading page. It needs a margin as wide as the marker, which a phone may not have.
- **Clash.** `vault.alignment-lines` reads the list's own edge, not its markers'.

### Space between items

Record: `vault.list-item-space`.

- **Why.** Once items wrap, the gap has to tell a new item from a new line. The marker does part of that work, so less space is needed than between paragraphs.
- **Trade-off.** Loose lists take more height. Tight one-line items read as one group.
- **Clash.** `vault.spacing-step` rounds the result to the project's scale.

### From an entry to its number

Record: `vault.entry-gap`.

- **Why.** The eye loses its row across a wide gap, and a line of dots makes it walk the whole way. A number close to its entry needs neither.
- **Trade-off.** Prices are easier to compare in one column at the far edge, which is when a rule or a dotted line earns its place.
- **Clash.** `vault.table-align` sets how the numbers line up where the list is a table.

### The order of options

Record: `vault.option-order`.

- **Why.** Sizes in A to Z order are out of sequence, and few visitors know what a designer called a thing. Where they do know the name, as with countries, the alphabet is quickest.
- **Trade-off.** GOV.UK starts from the alphabet because most-picked-first can favour one group of people over another. Atlassian avoids it because the order changes with the language. The record takes GOV.UK's order for names and for groups of people, sorted afresh in each language, and use or logic for the rest.
- **Clash.** `vault.option-sets` groups a long set and promotes the filters that matter. This record orders the options within each group.

### Items under a parent

Record: `vault.child-indent`.

- **Why.** People read an indented item as belonging to the one above it, and items on one edge as equals.
- **Trade-off.** Each step in takes width, which a phone runs out of after two or three.
- **Clash.** `vault.mixed-check` sets the parent checkbox's state when only some of its children are checked.
