# Building a palette

How a brand hue is chosen, how a ramp is laid out, which hues and pairings to avoid, and when a colour is worked out in the browser rather than fixed. The source checks behind the records are on design-vault#787: https://github.com/lucmoseley/design-vault-tracker/issues/787#issuecomment-8125132037.

Where a project's rules file and a record here disagree, [source precedence](house-principles.md#source-precedence) decides. A colour's job, its distance from the others and the client's fixed colours are [brand-palette.md](brand-palette.md)'s; how much colour a tone takes is [tone.md](tone.md)'s; the dark theme is [colour-schemes.md](colour-schemes.md)'s.

## Principles

### The brand hue

Record: `vault.brand-hue`.

- **Why.** A hue taken from the thing itself needs no explaining, and one a rival already leads with makes the two hard to tell apart.
- **Trade-off.** A trade's usual colour is recognised at once: visitors liked green for cleaning firms (NN/g). It costs being remembered as different.
- **Clash.** A colour the client fixed ends the question: `vault.logo-anchors`.

### Palettes that read as machine-made

Record: `vault.reflex-palette`.

- **Why.** Generators reach for these pairings whatever the subject, so a visitor who has seen many reads the page as made without thought.
- **Trade-off.** Both can be right: cream for a bakery, neon for a night club. The brief has to ask for it.
- **Clash.** `vault.ai-look` holds the purple default. The list follows a fashion, so it is reviewed on the same date.

### Yellow as an accent

Record: `vault.yellow-accent`.

- **Why.** Yellow is only yellow while it is light. Darkened enough for text on white, it is brown.
- **Trade-off.** A yellow brand needs a second colour for links and icons on light grounds.
- **Clash.** A fixed logo yellow stays as it is and takes a text-safe partner, by `vault.logo-anchors`.

### Colour across cultures

Record: `vault.colour-culture`.

- **Why.** Most links between colour and feeling are shared across countries, but not all: red means danger in some cultures and something good in others (Apple).
- **Trade-off.** A value per market is one more thing to keep in step, so it is worth it only where a meaning reverses, not for a difference in mood.
- **Clash.** None: `vault.colour-look` already puts each meaning in words or an icon too, which limits the harm of a miss.

### Colours in an illustration

Record: `vault.illustration-colours`.

- **Why.** Art in the palette belongs to the page, and a tint adds depth without a new colour to place.
- **Trade-off.** Atlassian caps its interface art at three colours, which keeps a small drawing clear; a painted scene needs more, so the count is the project's.
- **Clash.** `vault.illustration-detail` decides flat fills and shading.

### Colours a script picks

Record: `vault.random-colours`.

- **Why.** Fully random colours mix muddy with bright. Holding lightness and chroma still makes any set of hues look like one family.
- **Trade-off.** Even spacing loses some of the feel of chance; in a burst of many particles the clumps do not show, so spacing matters only for a few.
- **Clash.** Text on a picked colour, such as initials on an avatar, still meets `vault.contrast`: one fixed lightness lets one text colour pass on all of them.

### Steps in a ramp

Record: `vault.ramp-steps`.

- **Why.** Too few steps send a builder off to invent one; too many leave neighbours no one can tell apart. The eye parts light colours more easily than dark ones, so dark steps need wider gaps.
- **Trade-off.** Published scales run from 5 to 12 steps because they serve every product. One page needs only the steps its parts use.
- **Clash.** `vault.contrast-ladder` sets the contrast a step must reach for its job, and moves the step's lightness where the two differ.

### Hue along a ramp

Record: `vault.ramp-hue`.

- **Why.** A colour held at one hue number does not look like one hue: dark yellow goes olive.
- **Trade-off.** Material holds the hue still, which is simpler to generate and close enough for greens and purples. Yellow to orange is where it shows.
- **Clash.** A fixed logo colour stays on its own hue; the steps around it move.

### Chroma along a ramp

Record: `vault.ramp-chroma`.

- **Why.** Pale steps are grounds and dark steps are text, and neither should shout. The middle is where a fill has to be seen.
- **Trade-off.** A strong tint as a page ground can be a brand's signature; it then belongs to the tone, not the ramp.
- **Clash.** `vault.chroma-ends` holds the ends inside what a screen can show.

### The base step

Record: `vault.ramp-base`.

- **Why.** The button is where the colour is used largest with text on it, so a base that works there makes the rest of the ramp follow.
- **Trade-off.** White text wants a darker base than the brand may like: on most of Radix's base steps white reaches only 3 to 4:1.
- **Clash.** `vault.fill-text` decides the label's colour and its floor. Where a fixed logo colour fails as a button, the button takes a darker step and the logo colour keeps its place.

### Fixed steps or derived ones

Record: `vault.derived-variants`.

- **Why.** Shades made one at a time end as many near-identical blues, and a see-through colour has a different contrast on every ground.
- **Trade-off.** One see-through layer for hover and press saves a step per colour, and a derived ramp is the only way to serve a colour the visitor picks.
- **Clash.** `vault.edge-alpha` keeps its see-through decorative edge, and `vault.text-steps` keeps text solid.

### Colour beyond sRGB

Record: `vault.wide-gamut`.

- **Why.** Many phones can show more vivid colours than sRGB holds. Left to the browser, an out-of-range colour is moved to one nobody chose.
- **Trade-off.** Two values per colour to keep in step, for a gain some screens cannot show. Greys gain nothing.
- **Clash.** `vault.tone-saturation` still sets how vivid the tone may be, so a calm page has no use for it.

### A fixed scheme or a generated one

Record: `vault.generated-scheme`.

- **Why.** A brand is recognised by colours that stay put. A scheme drawn from a cover or a photo makes each page suit its subject and none look like the brand.
- **Trade-off.** Every generated scheme is one nobody has looked at, so contrast has to be checked by rule rather than by eye.
- **Clash.** `vault.imagery-colour` draws single accents from a picture by hand, which is not a generated scheme.

### Colour fonts

Record: `vault.font-palette`.

- **Why.** A colour font arrives in its maker's colours and ignores `color`, so it is off-palette until told otherwise.
- **Trade-off.** Recolouring can flatten shading the maker drew; keep the light-to-dark order of its colours.
- **Clash.** None.

### The palette through colour-blind eyes

Record: `vault.palette-cvd`.

- **Why.** About 1 in 12 men sees some hues as the same. A red and a coral, or a red and a green, can become one brown.
- **Trade-off.** Parting two colours by lightness pulls them away from matching strengths.
- **Clash.** `vault.colour-look` asks for the second cue; this record checks that it does its job once the colour is gone.

### Bright sun and dark rooms

Record: `vault.ambient-light`.

- **Why.** Reflected light adds to every colour on a screen, so contrast falls: worked out for a phone in bright shade, 4.5:1 shows as about 2.6:1 and 12:1 as about 3.7:1. The faintest tints and lines go first.
- **Trade-off.** Stronger edges make a page look heavier at a desk. A page only ever used indoors need not pay for it.
- **Clash.** `vault.body-ink` and `vault.text-on-dark` set the text figures.
