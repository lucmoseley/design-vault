# Motion and access

What motion does for a visitor who asks for less of it, when it must stop, and why a page works without it (#786). The source checks behind the records are on design-vault#786: https://github.com/lucmoseley/design-vault-tracker/issues/786#issuecomment-8125135613.

Where a project's rules file and a record here disagree, [source precedence](house-principles.md#source-precedence) decides. How long and how often a part moves is `vault.motion-duration`'s and `vault.motion-frequency`'s; which motion may start by itself is [`vault.motion-purpose`](house-principles.md#motion-that-starts-by-itself)'s; the flash limit is [`vault.flash-limit`](platform-defaults.md#flashing-stays-below-three-a-second)'s.

## Principles

### The form reduced motion takes

Record: `vault.reduced-form`.

- **Why.** Movement, scaling, spinning and animated blur can set off dizziness and nausea; a change of colour or opacity moves nothing, so WCAG leaves it out of motion animation. Removing every animation can leave the page harder to follow, so a move that says something becomes a fade (Apple).
- **Trade-off.** Freiberg leaves small hover and press moves running, as none is large. The house reduces them too, since no source gives a size that is safe for everyone. Atlassian keeps its spinner turning; a filling bar or changing text says the same without the spin, and without the pulse `vault.carry-status` rules out.
- **Clash.** `vault.reduced-motion` asks for a reduced version; this record says which. `vault.parallax` yields to that request, so its image stays still; a released part settles with no bounce.

### Motion is added to a still page

Record: `vault.motion-base`.

- **Why.** A page styled still first is whole before any motion is added, and a browser or screen that never matches the query gets the whole page.
- **Trade-off.** web.dev would go further and keep motion off until the visitor asks for it. We expect few to look for that switch, so the brand's motion would go unseen; the system setting already speaks for those it harms.
- **Clash.** `vault.slow-update` puts motion inside `(update: fast)`: join the two, `@media (update: fast) and (prefers-reduced-motion: no-preference)`. The reduced form of a move is written in the still base. A visitor who turns motion on with `vault.motion-switch`'s control gets it, whatever the system setting says.

### One switch for a page with much motion

Record: `vault.motion-switch`.

- **Why.** The system setting has a different name on each platform (web.dev), and a visitor may want calm on this page alone. Pausing five things one at a time is work for the visitor who can least bear them.
- **Trade-off.** One more control in the page's chrome, and state to keep. A page with one looping video needs only that video's own control.
- **Clash.** `vault.pause` still holds for each motion over 5 s; one switch that stops them all meets it.

### Motion is never the only messenger

Record: `vault.motion-not-alone`.

- **Why.** A visitor may have motion off, look away while it plays, or use a screen reader. A shake alone does not say a password was wrong.
- **Trade-off.** The still cue can make the motion look redundant; then the motion is what goes.
- **Clash.** None known. `vault.colour-look` asks the same of colour.

### Feedback never waits for motion

Records: `vault.feedback-first`, `vault.focus-first`.

- **Why.** A visitor who sees nothing after pressing a button presses it again. A screen-reader user whose focus moves only after the entrance is left behind for its whole length (Atlassian).
- **Trade-off.** An error cannot take its turn in a staggered reveal. It may still fade in, so long as the fade starts at once.
- **Clash.** `vault.motion-duration` sets how long its entrance runs.

### Nobody waits for motion

Records: `vault.motion-no-wait`, `vault.motion-turns-back`.

- **Why.** The second time through, an animation that must finish is only a delay (Apple). A page turned in a book can be turned back halfway (Freiberg).
- **Trade-off.** Moves that can turn back need transitions or springs rather than fixed keyframes, which restart from the beginning.
- **Clash.** `vault.drag-release` settles a part let go after a drag. `vault.load` times the page's main content; an intro does not extend it.

### Rapid motion runs at low contrast

Record: `vault.flicker-contrast`.

- **Why.** The seizure risk of a flicker rises with the swing between its light and dark, and is higher for saturated red. Lower contrast is the one change that leaves the effect in place.
- **Trade-off.** WCAG passes a small flicker at any contrast. The house asks for the low swing at every size, because a visitor who zooms in makes a small one large.
- **Clash.** `vault.flash-limit` is the hard limit. Text keeps `vault.contrast`, so text does not flicker.

### Loops end

Record: `vault.loop-end`.

- **Why.** A loop beside text goes on pulling the eye after it has made its point, most of all for people with attention disorders. Ending within 5 s also keeps it clear of WCAG 2.2.2.
- **Trade-off.** An ambient brand loop needs the brief's word, and then a pause control.
- **Clash.** `vault.motion-purpose` says what a self-starting motion may point at, and `vault.pause` gives an endless one its control.

### How a loop repeats

Record: `vault.loop-seam`.

- **Why.** A jump from the last frame to the first is the most visible moment of a loop, and it was not designed.
- **Trade-off.** Back and forth doubles the time before the move repeats, and looks wrong on anything with a direction: water does not flow back up.
- **Clash.** `vault.clip-loop` settles a generated clip, whose first and last frames are one still.

### No self-scrolling strip

Record: `vault.marquee`.

- **Why.** Moving items read as adverts, and slow readers lose each one before they finish it (NN/g). A logo or review is proof only if it is read.
- **Trade-off.** A still row holds fewer logos in the same height. Show the strongest and link to the rest.
- **Clash.** A carousel that advances frame by frame is `vault.carousel-timing`'s. A strip the brief names still takes `vault.pause`'s control.

### Content shows without its entrance

Record: `vault.entrance-visible`.

- **Why.** Content hidden until script reveals it is lost when the script fails, and people who scroll into the gap take the page as finished (NN/g 2023).
- **Trade-off.** The hidden start must be set before the first paint, or the part shows, vanishes and enters. `@starting-style`, a CSS animation with a backwards fill, or a class a small script in the head adds, each does it.
- **Clash.** The still base is `vault.motion-base`'s; this record checks that nothing in it is hidden.
