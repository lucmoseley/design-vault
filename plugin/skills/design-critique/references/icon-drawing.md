# How icons are drawn

The source checks behind the records are on design-vault#788: https://github.com/lucmoseley/design-vault-tracker/issues/788#issuecomment-8127575025.

Where a project's rules file and a record here disagree, [source precedence](house-principles.md#source-precedence) decides. Whether an icon belongs at all is [house-principles.md](house-principles.md#icons-earn-their-place)'s; outline against filled, and one icon's stroke across sizes, are [surface-styling.md](surface-styling.md#outline-and-filled-icons)'s.

## Principles

### Icon sizes

Record: `vault.icon-size`.

- **Why.** An icon is drawn on a pixel grid for one size. Scaled to a size in between, its lines land between pixels and blur.
- **Trade-off.** Atlassian starts at 16 px and Material at 24 px, so a tool can go smaller than a page read on a phone. A smaller icon also reads as less important, which Atlassian uses for secondary actions.
- **Clash.** `vault.icon-label-size` picks which of the page's sizes sits beside a given label.

### Icons that grow with text

Record: `vault.icon-text-scale`.

- **Why.** A visitor who enlarges the text needs the icon enlarged too, or the part that carries the meaning stays too small to see.
- **Trade-off.** An icon in em lands on a size its set was not drawn for once the text grows; being seen matters more than being crisp there.
- **Clash.** `vault.text-resize` keeps the enlarged layout whole.

### An icon beside its label

Records: `vault.icon-label-size`, `vault.icon-label-place`.

- **Why.** An icon a little taller than the letters looks the same size as them, since its drawing does not fill its box. Set on the baseline, it looks too high.
- **Trade-off.** Material gives the icon and the text the same size and shifts the icon down. USWDS goes to 1.5 times. The range holds both.
- **Clash.** `vault.optical-icon` wins although it is judged by eye: a lopsided shape centred by measurement can still look off. The sources part on wrapped text: Baymard centres a banner's icon on the whole message, USWDS sets a list's icon against the first line, so the rule splits by part.

### The gap after an avatar

Record: `vault.avatar-gap`.

- **Why.** A large shape needs more air than a small icon before the two read as separate things in one row.
- **Trade-off.** A wide gap in a dense list costs text width on a phone. A small icon beside its label sits closer, at 8 px or less (Atlassian).
- **Clash.** `vault.spacing-step` holds the figure to the project's scale.

### Stroke width

Record: `vault.icon-stroke`.

- **Why.** Published sets agree closely on how the stroke grows with the icon, and their widths sit well beside regular text. Smoothing makes a thinner line fainter than its colour says.
- **Trade-off.** A thin stroke looks refined and is lost first on a poor screen.
- **Clash.** `vault.stroke-weight` keeps strokes thinner than the focus ring, so a 2 px icon needs a ring wider than 2 px.

### Stroke ends and corners

Record: `vault.icon-ends`.

- **Why.** Round and square ends side by side show that icons came from different places. An outline that returns to its start without a closing Z keeps two loose ends there (Comeau).
- **Trade-off.** The systems differ: Atlassian and Material cut ends square for a crisp edge, Lucide rounds them for a softer look. Either is right if it is kept.
- **Clash.** `vault.icon-style` chooses which.

### Detail at small sizes

Record: `vault.icon-detail`.

- **Why.** An icon is seen in a glance and at a few pixels, where close lines merge.
- **Trade-off.** Cut too far, two icons look alike.
- **Clash.** None: `vault.illustration-detail` holds larger drawings.

### Flat and facing front

Record: `vault.icon-view`.

- **Why.** An object seen at an angle takes longer to recognise, more so for some people with cognitive disabilities (Atlassian).
- **Trade-off.** Icons with depth can give a page character. At display size they are illustrations, and this record does not reach them.
- **Clash.** None.

### One set

Record: `vault.icon-set`.

- **Why.** Sets differ in stroke, corners and size in the box, and the eye sees it even when it cannot name it.
- **Trade-off.** No set has everything, so a missing icon has to be drawn.
- **Clash.** `vault.icon-fill` fills the selected item's icon, which is a state and not a second style.

### A style that fits the brand

Record: `vault.icon-style`.

- **Why.** Icons sit beside letters and buttons all over a page, so a mismatch in corners repeats everywhere.
- **Trade-off.** A plain outlined set fits most pages and says least about the brand.
- **Clash.** `vault.shape-family` sets the corners first; the icons follow.

### Drawn icons, not emoji

Record: `vault.icon-source`.

- **Why.** Each device maker draws its own emoji, so the page cannot know what a visitor sees. An emoji also keeps its own colours and ignores the page's stroke.
- **Trade-off.** An emoji costs nothing to load. In a person's own message it is content, and stays.
- **Clash.** `vault.icon-vector` sets the file format, and `vault.list-marker` keeps emoji out of bullets.

### Padding inside the box

Record: `vault.icon-padding`.

- **Why.** A shared margin lets any icon replace another without the layout moving, and stops strokes being clipped at the edge.
- **Trade-off.** Atlassian builds in almost none, which makes gaps exact; Material's 2 px gives room to a shape that needs more weight.
- **Clash.** `vault.icon-optical-centre` may use the margin to shift a drawing.

### Equal size by eye

Record: `vault.icon-keylines`.

- **Why.** A square fills more of its box than a circle of the same width, so drawn equal it looks larger.
- **Trade-off.** The figures are a start; an icon with many lines looks heavier than its outline suggests.
- **Clash.** None.

### Whole pixels

Record: `vault.icon-pixel-grid`.

- **Why.** An edge between two pixels is drawn as two grey ones. Aligned at normal density, it stays aligned at two and three times.
- **Trade-off.** It shows most on ordinary-density desktop screens, and hardly at all on a phone.
- **Clash.** `vault.icon-optical-centre` wins where a part-pixel shift makes the icon look right.

### Colour from the text

Record: `vault.icon-colour`.

- **Why.** An icon that takes its colour from the text follows it through hover, disabled and dark theme with nothing more to set.
- **Trade-off.** It has to be in the page or a sprite; an icon loaded as an image file cannot follow.
- **Clash.** `vault.icon-fill-dark` keeps the icon's form on the dark theme; this record moves its colour.

### Gradients in icons

Record: `vault.icon-gradient`.

- **Why.** At 16 to 24 px a gradient has too few pixels to show and leaves one end of a line faint.
- **Trade-off.** Apple draws gradients in symbols at any size since 2025, and says they look best large.
- **Clash.** `vault.gradient-function` still asks what job the gradient does.

### Levels in an icon

Record: `vault.icon-level`.

- **Why.** Filled steps against empty ones show both the level and how far it could go.
- **Trade-off.** A few steps give a rough reading only.
- **Clash.** A rating is `vault.rating-star`'s.

### Bare or in a tile

Record: `vault.icon-tile`.

- **Why.** An icon drawn for 16 to 24 px looks crude at 64 px, and a tile fills the space without enlarging it.
- **Trade-off.** The tile is a shape to notice, and repeated above every heading it is a mark of a machine-made page (impeccable).
- **Clash.** A filled tile can look like a button: `vault.affordance` decides.

### Badges in a column

Record: `vault.icon-badge-align`.

- **Why.** The eye runs down the column, and an icon pushed aside by its badge breaks the line.
- **Trade-off.** The badge needs room left beside the icon.
- **Clash.** None.

### Icon and label in balance

Record: `vault.icon-prominence`.

- **Why.** An icon is a solid shape beside thin letters, so at the same colour it often looks louder than the words that carry the meaning.
- **Trade-off.** In a bar of familiar tools the icon may lead, and the label only confirms.
- **Clash.** `vault.contrast-ladder` sets no floor for an icon beside its own label, so that icon may be lightened; one that carries meaning alone may not go under its floor.

### Thinner on dark, heavier when active

Record: `vault.icon-grade`.

- **Why.** Light lines on dark look thicker than the same lines dark on light.
- **Trade-off.** Few sets have a grade axis; the rest have only the stroke to change.
- **Clash.** `vault.icon-fill` marks a selected item by its filled form, so the heavier stroke is for icons that have none.

### Centred by eye

Record: `vault.icon-optical-centre`.

- **Why.** The middle of a triangle's box is not the middle of the triangle.
- **Trade-off.** A shift saved in the drawing is right everywhere at once, and wrong everywhere if misjudged.
- **Clash.** `vault.optical-icon` checks the result beside its text.
