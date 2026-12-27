# Colour schemes

Why a site ships the themes it does, how a dark palette is derived, and how the page answers more contrast, forced colours, a greyscale screen and the browser's own toolbar (#783). The source checks behind the records are on design-vault#783: https://github.com/lucmoseley/design-vault-tracker/issues/783#issuecomment-8117714838.

Where a project's rules file and a record here disagree, [source precedence](house-principles.md#source-precedence) decides. How dark a ground is and how bright its text are [text-presentation.md](text-presentation.md)'s; contrast by role is [edges-and-contrast.md](edges-and-contrast.md)'s.

## Principles

### Which themes the site ships

Record: `vault.theme`.

- **Why.** A visitor who set their device to dark or light has already said which they want, and expects a site with both to follow (Apple). Where one theme ships, light reads better for most people with normal vision (NN/g 2020); some people with cloudy eyes, as with a cataract, read dark better.
- **Trade-off.** A second theme doubles the colour work and every contrast check. A dark-only site suits content people watch rather than read, such as a photo or video viewer (Apple). USWDS says light text on dark works well for all, but names no study.
- **Clash.** The rules file's choice of theme wins. `vault.color-scheme` declares the schemes this record picks.

### Deriving the dark palette

Record: `vault.dark-palette`.

- **Why.** A colour picked for a white ground is too dark on a near-black one: at L* 40 an accent has about 6:1 on white and under 3:1 on a near-black ground, where L* 80 has about 11:1. Material moves each role to its own tone rather than flipping the page, because a flipped page turns photos and hues over too.
- **Trade-off.** A lighter accent looks paler than the brand colour. A brand fill may keep its light value in dark where its text and its edge still hold their contrast. A generated ramp is sound when each step is solved for its contrast on the dark ground (Strom-Awn), not mirrored.
- **Clash.** Grounds and body text are `vault.dark-ground`'s and `vault.text-on-dark`'s, raised surfaces `vault.dark-elevation`'s, and a logo colour stays fixed by `vault.logo-anchors`.

### A theme switch

Record: `vault.theme-switch`.

- **Why.** The system setting already answers for most visitors, and a second setting on the site is one more to keep in step (Apple). A site people use daily or read at length earns one, because some want it dark whatever their device says (NN/g). Without a System choice, a visitor who tries the switch cannot get back to following their device.
- **Trade-off.** Setting the choice before the first paint takes a small blocking script in the head. WCAG 1.4.8 (AAA) and USWDS go further and let readers pick their own text and background colours; the browser gives that, and `vault.colour-pair` keeps it working.
- **Clash.** A high-contrast switch is no way round the floor: `vault.contrast` holds in the default theme.

### A part with its own scheme

Record: `vault.section-scheme`.

- **Why.** Setting `color-scheme` on the part switches its form controls, scrollbars and `light-dark()` colours together; a dark background alone leaves light browser-drawn controls on it. A component that carries fixed colours into a tinted or dark part looks pasted on (Comeau).
- **Trade-off.** Each part held to one scheme overrides the visitor's choice there. A component can read its ground through inherited custom properties everywhere; container style queries do it with less markup, but only since May 2026.
- **Clash.** `vault.theme` decides the page; this record only lets a part differ.

### More contrast on request

Record: `vault.more-contrast`.

- **Why.** People who turn on Increase Contrast need more than the floor, and faint secondary text and thin edges are what they lose first.
- **Trade-off.** One more set of token values per theme to keep and check. A Windows contrast theme can match `prefers-contrast: more` as well, where forced colours already replace the page's own; add `and (forced-colors: none)` where a rule should miss it (web.dev). `prefers-contrast: less` is left alone: some readers need low contrast, but no source gives a value.
- **Clash.** `vault.theme-contrast` measures how far each part rises; this record asks that it rises at all. `vault.glass` turns its layers solid.

### Forced colours

Record: `vault.forced-colours`.

- **Why.** A Windows contrast theme replaces the page's colours with the visitor's few. Text and borders are repainted, so most of a page survives; what is drawn by a background is not. The usual loss is an icon made by masking a coloured box, which leaves a button with nothing on it.
- **Trade-off.** Charts and swatches need their own colours, so they may opt out, and must then be readable on a light and a dark ground by themselves. MDN warns against a separate design: fix what disappears and leave the rest to the visitor's theme.
- **Clash.** Control edges and focus rings are `vault.forced-colours-edge`'s, `vault.forced-colour-edges`'s and `vault.ring-outline`'s.

### Greyscale screens

Record: `vault.greyscale`.

- **Why.** An e-reader's browser shows no hue, and neither does a printout or a phone set to greyscale. Red and green of equal lightness become one grey.
- **Trade-off.** Two colours 3:1 apart leave less room for a soft palette; a word or shape beside the colour leaves the palette free. A `monochrome` style sheet is one more palette for very few visitors, and does not reach a colour phone set to greyscale.
- **Clash.** Links in text are `vault.colour-script`'s, chart marks against their ground `vault.chart-contrast`'s.

### The browser toolbar

Records: `vault.toolbar-colour`, `vault.toolbar-change`.

- **Why.** On a phone the toolbar and status bar touch the page, so a mismatched colour draws a hard band across the top. Chrome for Android takes the `theme-color` element; Safari 26 ignores it outside installed apps and takes the colour of the root or of a bar fixed at the edge. The colour is the browser's frame around every page, so a change there is felt more than the same change in the page (web.dev).
- **Trade-off.** Safari can only read a solid colour, so a translucent sticky bar needs a solid `background-color` it may not show. Following a full-page overlay hides the seam above it, but the colour cannot fade, so it steps while the overlay fades (Kowalski).
- **Clash.** None.
