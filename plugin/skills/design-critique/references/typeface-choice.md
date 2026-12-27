# Choosing typefaces

How the body face and a second face are chosen, when a web font is worth its cost, and how it loads (#785). The source checks behind the records are on design-vault#785: https://github.com/lucmoseley/design-vault-tracker/issues/785#issuecomment-8124001360.

Where a project's rules file and a record here disagree, [source precedence](house-principles.md#source-precedence) decides: a face the project has named stands. How many faces and which job each holds is [typeface-traits.md](typeface-traits.md#one-job-per-face)'s; the feel a face gives is [tone.md](tone.md#typeface-by-tone)'s.

## Principles

### The body face

Record: `vault.body-face`.

- **Why.** Serif or sans hardly changes reading speed (Nielsen), and both look equally good on today's screens (Butterick), so tone and use may decide between them. What does hurt is a face drawn for another job: monospace is wide and harder to read, Bodoni is "annoying to read after three words" (Butterick), and most slabs were drawn for headlines.
- **Trade-off.** No face suits everyone: readers were 35% faster in their best font than in their worst, and the best differed from person to person (Wallace 2022). A sans is the safe choice for an interface; a serif gives long reading a bookish voice.
- **Clash.** `vault.tone-face` picks among the faces this record leaves. Latin notes that faces of Bodoni's kind were made for long texts in books; the record follows Butterick.

### Odd letters and even ones

Record: `vault.letter-variation`.

- **Why.** In a paragraph every letter repeats many times, so one odd "j" or "y" becomes a distraction (Latin). The opposite fault is a face so uniform that it is "numbing to read" (Butterick on Cambria in print).
- **Trade-off.** A plainer face is safer in a paragraph and gives the page less character; a second face for headings can bring it back.
- **Clash.** `vault.glyph-distinct` needs I, l and 1 to differ, and wins.

### Which face first

Record: `vault.face-order`.

- **Why.** The first face limits the second, so the one with the harder job goes first. That is usually body text, which fills most of the page (Butterick, Typography Handbook).
- **Trade-off.** On a short page built round a headline, starting from the body face leads to a safe headline. Latin chose the heading face first there.
- **Clash.** None.

### Pairing a second face

Record: `vault.face-pairing`.

- **Why.** Two faces that nearly match look like a mistake, and two with nothing in common look unplanned. A superfamily or one designer's faces share proportions and spacing, so they fit with little work (Google Fonts Knowledge, Latin, Butterick).
- **Trade-off.** Low contrast between faces is quiet and can be better (Butterick); high contrast is livelier and easier to get wrong. A serif with a sans is the safe start, not a rule. Faces of one period sit together, and faces from periods far apart make the contrast plain (Latin); the same goes for x-heights, which should match or differ widely.
- **Clash.** `vault.face-count` caps the number of faces; one family is often enough.

### How good the face is

Record: `vault.face-quality`.

- **Why.** A poor face shows as uneven colour in a paragraph and as missing styles later. Price does not tell: Butterick calls most free fonts poor, says the same of many paid ones, and names good free ones.
- **Trade-off.** A large, complete family costs more to load, though only the files the page uses count.
- **Clash.** `vault.true-faces`, `vault.glyph-coverage` and `vault.font-kerning` each check one part by itself; this record judges the drawing.

### Built-in kerning

Record: `vault.font-kerning`.

- **Why.** CSS can only turn a font's kerning on or off, so a badly kerned font stays that way (Latin). The gaps show most in headings.
- **Trade-off.** Hand-spacing one headline can save a face the brand depends on, but it has to be redone each time the words change.
- **Clash.** `vault.kerning` keeps kerning on; this record judges what it does.

### Common faces

Record: `vault.face-distinct`.

- **Why.** A face people meet everywhere cannot set one brand apart (Butterick, Latin). Code generators also fall back on a few faces, Inter above all (Anthropic 2025).
- **Trade-off.** Common faces are common partly because they work, and some disabled readers do better with familiar ones (web.dev). So the rule binds only the display face of a page meant to be remembered.
- **Clash.** `vault.ai-look` bans overused faces on every page until its review date, and wins; this record asks more of a brand page.

### System or web font

Record: `vault.font-source`.

- **Why.** A system face costs no download and feels native, which suits tools and services (Typography Handbook, web.dev). A web font buys a voice, and one look on every device. A typical file is about 35 KB and one in ten is over 115 KB (Web Almanac 2025), so each needs a job.
- **Trade-off.** System text looks different on each platform, so a design system may name its own interface face, as USWDS does with Public Sans. Butterick and Google Fonts call system faces a compromise, a view about character rather than reading.
- **Clash.** `vault.ai-look` wins on an overused face, and `vault.glyph-distinct` where the system face draws I and l alike.

### Rounded faces and rounded shapes

Record: `vault.rounded-face`.

- **Why.** Letters sit beside corners, so a soft face next to square boxes looks like two designs. Apple draws rounded variants for this match.
- **Trade-off.** Apple also offers them as "an alternative typographic voice", so a tone that asks for softness is reason enough.
- **Clash.** `vault.shape-family` picks the shapes; the face follows them.

### Where decorative faces go

Record: `vault.decorative-face`.

- **Why.** Scripts and display faces carry detail that closes up at small sizes, and unfamiliar letters slow a reader (Dannaway, web.dev). A few large words can afford it.
- **Trade-off.** They give more character than any text face. No source gives a smallest size, so the record goes by the text's role.
- **Clash.** `vault.high-stakes` keeps them away from a price, a payment or an error.

### Monospace outside code

Record: `vault.mono-scope`.

- **Why.** Equal widths help when each character counts, as in a case number (USWDS), or when figures are compared down a column. In prose they are harder to read and take more room (Butterick).
- **Trade-off.** A monospaced label can be a brand's chosen voice, and Vercel's Geist publishes such styles. That belongs in the project's rules file.
- **Clash.** `vault.figure-face` tries the text face's own tabular figures first.

### A wordmark people can read

Record: `vault.wordmark-legible`.

- **Why.** A name nobody can read is a name nobody remembers: NN/g saw hotel names in hard scripts forgotten wherever they stood on the page.
- **Trade-off.** The evidence is one observation without figures, and a script can suit a logo (Google Fonts Knowledge). The test is whether a stranger can read it, not the style.
- **Clash.** `vault.logo-unchanged` protects a logo the client already has.

### While a web font loads

Record: `vault.font-loading`.

- **Why.** `swap` always shows the chosen face but may shift the text; `optional` never shifts it but may leave the first visit in the fallback (web.dev). Which loss matters depends on what the face is for.
- **Trade-off.** Sources split on body text: web.dev says `optional`, the Typography Handbook and Latin `swap`. A fallback with matched metrics makes `swap` shift little, and a preload lets an `optional` face arrive in time (Typography Handbook).
- **Clash.** `vault.font-display` allows only these two values; `vault.font-preload` says which files may be preloaded.

### Preloading

Record: `vault.font-preload`.

- **Why.** The browser finds a font only after reading the style sheet, so a preload brings the first view's face sooner. Every extra one takes bandwidth from the rest of the page (web.dev).
- **Trade-off.** Putting the `@font-face` rules in the page's `<head>` also gets fonts found early and never fetches one the page does not use (web.dev).
- **Clash.** `vault.load` judges the page's speed as a whole.
