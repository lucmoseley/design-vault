# The colour each role takes

The source checks behind the records are on design-vault#789: https://github.com/lucmoseley/design-vault-tracker/issues/789#issuecomment-8128298691.

Where a project's rules file and a record here disagree, [source precedence](house-principles.md#source-precedence) decides. How a ramp is built is [palette-building.md](palette-building.md)'s, and how far two colours must sit apart is [brand-palette.md](brand-palette.md#the-same-colour-or-clearly-different)'s.

## Principles

### Colour as emphasis in text

Record: `vault.text-accent`.

- **Why.** Each extra coloured phrase makes the others weaker, and on the web a coloured phrase reads as a link.
- **Trade-off.** A coloured heading adds brand voice, most of all on a marketing page. It costs contrast, and some of the link colour's meaning.
- **Clash.** `vault.emphasis-cue` keeps an emphasised phrase or a key figure in the colour around it, so the accent goes on a whole line.

### Strength of coloured text

Record: `vault.text-colour-strength`.

- **Why.** Small letters cover few pixels, so a weak hue in them reads as grey. Large letters show the same hue plainly.
- **Trade-off.** A dark step of a bright brand hue looks duller than the brand itself; large text can use the brighter step. Teal holds little chroma when dark, so the floor sits below what the other hues reach. A near-black navy is read as black, and is left out.
- **Clash.** On a dark ground `vault.text-on-dark` moves a status out of the text and into an icon, edge or chip.

### Weight of coloured text

Record: `vault.coloured-text-weight`.

- **Why.** A thin stroke loses contrast on screen, and the hue with it.
- **Trade-off.** A light face looks refined. It keeps that at a large size, where its strokes are wide enough to hold a hue.
- **Clash.** None.

### Colour for categories

Record: `vault.category-colour`.

- **Why.** A fixed colour lets a visitor spot one kind of item in a long list before reading a word.
- **Trade-off.** Every category colour takes attention from the status and action colours. A list of a few items needs none.
- **Clash.** `vault.colour-distance` caps the set: small marks need more distance than large areas, so dots allow fewer categories than filled cards.

### A hue for each status

Record: `vault.status-hue`.

- **Why.** Visitors bring these hues with them, so a green error is misread before its text is.
- **Trade-off.** A brand that is itself red, green or orange sits close to a status. Moving the status inside its band keeps its meaning and parts the two. Tints and text steps are left to the ramp, whose hue drifts as it lightens or darkens.
- **Clash.** `vault.colour-culture` changes a hue for a market that reads it the other way. `vault.yellow-accent` bars a yellow darkened to brown, so a warning icon on white is orange. `vault.ramp-hue` sets the hue of every other step.

### The colour of a badge

Record: `vault.badge-colour`.

- **Why.** Where most labels are grey, a coloured one is seen at once.
- **Trade-off.** Shops use red for sales because it draws the eye. On a page that also shows errors, it makes an offer look like a fault.
- **Clash.** GOV.UK leaves its "Completed" status plain, so that unfinished tasks stand out. `vault.carry-status` asks for a status colour, and wins unless the rules file says otherwise.

### A switch that is on

Record: `vault.switch-on`.

- **Why.** On is the state a visitor checks for, so it takes the colour and off goes without.
- **Trade-off.** Green says "on" to most people whatever the brand. The action colour ties the switch to the other controls.
- **Clash.** `vault.carry-select` needs a cue besides colour, which the handle's place gives.

### Browser-drawn controls

Record: `vault.native-accent`.

- **Why.** One line brings the browser's own controls into the palette and keeps their keyboard and screen reader behaviour. The browser picks a tick to suit the accent, but does not check the accent against the page.
- **Trade-off.** A browser without `accent-color` shows its own blue, which still works.
- **Clash.** `vault.color-scheme` sets the light or dark form of the rest of the control.

### The colour of an icon

Record: `vault.icon-hue`.

- **Why.** An icon and its label are one thing to the visitor. Two colours split them, and suggest a meaning that is not there.
- **Trade-off.** Coloured icons liven up a feature list. There they are illustration, and the direction card can ask for them.
- **Clash.** `vault.icon-colour` sets how the colour reaches the drawing. `vault.icon-prominence` may lighten an icon that outweighs its label.

### Meters and gauges

Record: `vault.meter-colour`.

- **Why.** A bar that changes colour only at a level that matters is a warning. One that always changes is decoration.
- **Trade-off.** A stepped or graded scale shows the whole range at once, and is worth it only where the visitor reads the range itself.
- **Clash.** `vault.icon-level` holds an icon that shows a level.

### Colours in navigation

Record: `vault.nav-colours`.

- **Why.** The current item is found by being the odd one out, which many colours prevent.
- **Trade-off.** A sidebar with many sections can be quicker to scan with coloured icons, at the cost of the current item.
- **Clash.** `vault.carry-navigate` asks for a cue besides colour on the current item.

### Loading skeletons

Record: `vault.skeleton-colour`.

- **Why.** A skeleton should be seen and then forgotten. A strong grey looks like content, and a coloured one like a status.
- **Trade-off.** The faintest greys vanish on a poor screen or in sunlight.
- **Clash.** None: a skeleton is not content, so no contrast floor binds it.

### Scrollbars

Record: `vault.scrollbar-colour`.

- **Why.** The browser's own scrollbar follows the visitor's settings and is the one they know. It looks wrong only where a panel's ground is not the page's.
- **Trade-off.** impeccable themes every scrollbar as a sign of care. A coloured one has to be checked for contrast, and some systems hide it until the visitor scrolls.
- **Clash.** `vault.color-scheme` changes the scrollbar with the scheme at no cost.

### Selected text

Record: `vault.selection-colour`.

- **Why.** A rule that sets the background alone leaves the page's text on it, and coloured text can vanish there.
- **Trade-off.** A strong brand colour is striking for one word and tiring over a paragraph, so the tint is pale.
- **Clash.** Under forced colours the visitor's own selection colours apply (`vault.forced-marks`).
