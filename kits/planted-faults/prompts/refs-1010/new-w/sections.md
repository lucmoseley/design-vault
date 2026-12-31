# The reference sections the records cite

<!-- design-critique/references/colour-schemes.md#which-themes-the-site-ships -->

### Which themes the site ships

Record: `vault.theme`.

- **Why.** A visitor who set their device to dark or light has already said which they want, and expects a site with both to follow (Apple). Where one theme ships, light reads better for most people with normal vision (NN/g 2020); some people with cloudy eyes, as with a cataract, read dark better.
- **Trade-off.** A second theme doubles the colour work and every contrast check. A dark-only site suits content people watch rather than read, such as a photo or video viewer (Apple).
- **Clash.** The rules file's choice of theme wins. `vault.color-scheme` declares the schemes this record picks.

<!-- design-critique/references/first-visit-trust.md#the-checklist -->

## The checklist

An advisor sells judgement (a consultant, a lawyer); a trade does jobs at an address (a plumber); a consumer practice serves the public by appointment (a clinic). Each item's record says which of them it applies to; report a missing item only there.

| # | Item | Record | Why, and what it costs |
|---|---|---|---|
| 1 | A named, real person and their face | `vault.trust-person` | Visitors read portraits longer than bios and ignore stock people; the humans behind a business bolster trust (NN/g 2010, 2019). The cost is a real photograph to get. |
| 2 | What the practice does, for whom, where | `vault.trust-offer` | A hard-to-find "what the company does" was a main dissatisfaction (NN/g 2019). Saying it plainly narrows who feels addressed. |
| 3 | Qualifications as evidence of work | `vault.trust-credentials` | A development bank picks an individual on relevant qualifications and experience, judged against the job (World Bank, ADB). A list reads as a claim; work shown reads as proof, and takes room. |
| 4 | Publications and talks | `vault.trust-publications` | About three-quarters of decision-makers trust thought leadership over marketing to judge capability (Edelman–LinkedIn 2024, secondary). Old or thin work shown hurts more than none. |
| 5 | Fees, or how the price is set | `vault.trust-fees` | Hidden prices look dubious, and custom work can list representative cases (NN/g 2006, 2016, 2019); UK law asks a provider for its price or method. A stated price can lose a buyer who would have asked. |
| 6 | Location | `vault.trust-location` | A physical location bolsters trust (NN/g 2019; Stanford 2002). A home address is private, so a town or region may stand in. |
| 7 | A contact route on every page | `vault.trust-contact` | Prominent contact information builds trust, at least an email and a phone (NN/g 2016, 2019). Each route shown is one the owner must answer. |
| 8 | An enquiry form, within [the field budget](#the-field-budget) | `vault.trust-form`, `vault.field-budget` | Short forms, with one or two labelled optional fields, are finished more (NN/g 2016; GOV.UK question protocol). Fewer fields mean less to qualify a lead by; [the field budget](#the-field-budget) weighs that. |
| 9 | A privacy note at the form | `vault.trust-privacy` | UK GDPR Art. 13 makes privacy information due when the data is taken (ICO). It adds a line beside the button. |
| 10 | Legal identity | `vault.trust-legal` | UK law makes a provider show its name, legal form, address and register numbers (SI 2009/2999 reg. 8; SI 2002/2013 reg. 6). It adds footer weight. |
| 11 | Task text in short sentences | `vault.trust-plain-words` | GOV.UK splits sentences over 25 words so more people read them first time. A specialist's argument may run longer in the owner's voice. |
| 12 | Identity on every page | `vault.trust-identity` | A visitor from a social post lands deep, so the name and a link home belong on every page (NN/g 2002). It costs header room on each page. |
| 13 | Dates that show the site is current | `vault.trust-current` | A site shown recently reviewed is trusted more (Stanford 2002; NN/g 2016). A visible date that goes stale says the opposite. |
| 14 | Third-party proof | `vault.trust-proof`, `vault.proof` | Being connected to the rest of the web is a trust factor, and readers check a testimonial's author (NN/g 2016, 2019). Only real, checkable proof counts. |

A response-time promise is not an item: no independent source supports one. A booking link has no source either way: the owner decides.

<!-- design-critique/references/first-visit-trust.md#clashes -->

## Clashes

| Clash | Resolution |
|---|---|
| Show fees against a bespoke-quote practice | The law draws the line: `vault.trust-fees`. NN/g's representative prices suit packaged services, not bespoke work. |
| A face against a firm that wants to look bigger | Show the real people. A "we" for one person or a stock team is invented proof (`vault.proof`). |
| Fewer fields against qualifying the lead | [The field budget](#the-field-budget). |
| A credential stated once against making the reader feel the CV | [Feel the CV](#feel-the-cv). |
| A clear way to get in touch against never ending a page on "contact me" | The route is structure, not a sales line: `vault.trust-contact`. |
| Plain English against the owner's long sentences | Split by copy type: `vault.trust-plain-words`. |
| An on-page CV against a PDF CV | Both, as in [feel the CV](#feel-the-cv). |
| A full address the law asks for against a home-based sole trader | The law wins where it applies; a service address may meet it (`vault.trust-location`). |
| Work rows that name bodies against a rule banning named clients | As [feel the CV](#feel-the-cv)'s Clash line. |
| Third-party proof against inventing none | `vault.trust-proof`. |
| A phone number against an owner who travels | `vault.trust-contact`. |

<!-- design-critique/references/first-visit-trust.md#feel-the-cv -->

### Feel the CV

Record: `vault.trust-cv`.

- **Why.** Procurement staff judge relevant experience by project kind and region, against terms of reference (World Bank Procurement Regulations §7.34–7.39), so specifics they can check carry more than size words. A reader who buys on referral or price takes the checklist alone.
- **Trade-off.** Specifics can expose a confidential mandate.
- **Clash.** Rows that name bodies against a rule that bans named clients: the rows name employers and the bodies that publicly asked for or published the work.

<!-- design-critique/references/house-principles.md#every-element-earns-its-place -->

### Every element earns its place

Record: `vault.element-count`.

- **Why.** Every extra element competes with the ones the visitor needs and makes them harder to see (NN/g, heuristic 8). The test is relevance, not minimalism: a rich page that shows only what the task needs passes, and a sparse page that hides something the task needs fails. Text is held to the same test (NN/g, Morkes and Nielsen 1997).
- **Trade-off.** Hiding rarely used features, method notes or history behind a menu, a link or a fold costs the few who need them a step.
- **Clash.** None known.
- **Why no script answers it.** A count of elements or controls has no threshold to meet: the right number follows the page's task, which only a reader of the page judges.

<!-- design-critique/references/lists-and-headings.md#what-a-heading-says -->

### What a heading says

Record: `vault.heading-describes`.

- **Why.** People scan the headings to choose where to read, and a screen reader can list them with no text around them. "The bad-day version", over steps meant for every day, tells the reader to skip them on a good one.
- **Whose word.** On a page the project's own people use, one term for one thing lets them match the heading to the plan, the app and each other. An outsider has never met that term, so their own word tells them more.
- **Trade-off.** A plain label is duller than a clever line. Wit can go in the text beneath.
- **Clash.** `vault.top-tasks` decides which tasks a homepage names and in what order, and this record the wording of the headings over them. `vault.trust-plain-words` caps sentence length and explains technical terms; where an outsider would need a heading's term explained, the plain word goes in the heading and the term in the text. design-critique's SEO lens judges the `h1` against the whole page; a fault both find is reported once, under this record.

<!-- design-round/references/impeccable.md#sources-for-the-rules-the-house-enforces -->

### Sources for the rules the house enforces

The rest of design-vault#119's sample stands, each rule a record citing the outside source that owns it. design-vault#119 cited two of them from memory or second-hand, not re-read: web.dev's rendering and font guidance, and the W3C images tutorial.


- **Type.** `vault.paragraph-break`: a gap and an indent each mark a paragraph, so both together say it twice; a gap costs height, an indent keeps dense text compact.
- **Colour.** `vault.contrast`: below 4.5:1, or 3:1 for large text, many low-vision readers cannot read the text; pale brand colours lose a text role, and no brand rule lowers the floor. `vault.chroma-ends`: near white and black a screen holds little chroma, so a saturated tint or shade clips or shifts hue; the palette's ends read quieter than its middle.
- **Motion.** `vault.motion-duration`: under about 100 ms a change reads as a jump, over 500 ms as a wait, and an exit can be quicker because the visitor has moved on; an authored focal entrance may run longer at the cost of that wait. `vault.motion-easing`: a decelerating curve reads as a thing arriving and settling; an exit or a loop may take another curve. `vault.reduced-motion`: movement can make a visitor with a vestibular disorder ill, and a designed reduced version keeps the meaning that switching motion off loses; it is more work, and as SC 2.3.3 is AAA, a project's rules file may relax it. `vault.motion-properties`: animating width, height, position or margin lays the page out again every frame and stutters, where transform and opacity do not; an effect that needs a layout change must be approximated.
- **Content.** `vault.undo`: a confirmation dialog trains a click-through and still loses the work, where undo lets the visitor recover; it needs the action held back or reversible. `vault.decorative-alt`: a screen reader reads every non-empty alt, so alt on decoration is noise; telling decoration from an image that informs is a judgement, and the second needs its alt.
- **Performance.** `vault.load`, `vault.layout-shift`, `vault.input-delay`, `vault.image-space` and `vault.page-weight`: past web.dev's thresholds most visitors find a page slow or jumpy; heavy hero media and web fonts are what cost them. `vault.font-display`: without `swap` or `optional`, text stays invisible while the font loads; `swap` shows a fallback that then shifts, and `optional` may never show the web font on a slow first visit.
- Heuristics: Nielsen's ten heuristics (NN/g) stand as impeccable `critique` scores them; they are a frame for judging, not one rule.

<!-- design-critique/references/interaction-and-forms.md#data-has-three-more-states -->

### Data has three more states

Record: `vault.data-states`.

- **Why.** An empty box reads as broken: the visitor cannot tell loading from failure from no results (NN/g, Kaplan 2021). A skeleton holds the layout for a short first load, and a progress indicator tells the truth about a long one (Carbon). An empty state is the place to say why and what to do next.
- **Clash.** `vault.carry-status` says how a status looks; this record says which states must exist.

<!-- design-critique/references/interaction-and-forms.md#error-pages-are-plain -->

### Error pages are plain

Records: `vault.error-page`, `vault.missing-page`.

- **Why.** A visitor on an error page is already let down; a code, a joke or red text adds confusion or blame (GOV.UK error page patterns). What they need is what happened, what became of their answers and where to go.
- **Trade-off.** A brand may want personality on a 404; the house keeps wit to low-stakes surfaces, and an error is not one.

<!-- design-critique/references/first-visit-trust.md#the-field-budget -->

### The field budget

Record: `vault.field-budget`.

- **Why.** The question protocol asks only for what the service needs and the asker knows what to do with; for a plain enquiry, the first reply needs no more than who wrote and what they want.
- **Trade-off.** A field cut raises the number of enquiries and lowers what each one says. Where more qualified leads are worth fewer leads is the owner's business fact.
- **Clash.** A wish to qualify the lead gives way to the protocol: the copy and the reply qualify.

<!-- design-critique/references/house-principles.md#the-function-walk -->

### The function walk

For each part, in this order, the whole-page critic answers:

1. its function code: `vault.function-code`;
2. whether a visitor can act on it and whether it looks as if they can: `vault.affordance`. Its cell is perceptible (both), hidden (acts, looks static), false (static, looks actable) or correct rejection (neither); hidden or false is a fault; and whether the Tab key reaches it: `vault.keyboard`;
3. whether a visitor will know the action they want is here: `vault.findable-action`;
4. which properties carry its function, and whether it takes one reserved for another: the carrier records above and `vault.borrowing`;
5. whether each look on the page and the site means one function: `vault.borrowing`;
6. its rank by visual weight, and its place in reading order, each against its rank by task priority, whether each state, rank and warning in it stands out, with one primary action and no button colour past the action colour and the danger hue: `vault.weight-order`, `vault.marks-stand-out`, `vault.top-tasks`, `vault.primary-action`, `vault.action-colour`;
7. whether decoration sits where the visitor works: `vault.decoration-place`;
8. on a surface a visitor taps, whether each target has one action: `vault.one-target`;
9. whether the moment is high-stakes, and its signifiers conventional: `vault.high-stakes`, `vault.brand-layer`;
10. whether the reader needs it, and all the text in it: `vault.element-count`. A fault names the part, quotes the words that could go, and gives the length the brief lists for it, if any; where the brief says the builder may not change those words, it asks for them to be moved, folded or reported, never cut. It is P1 where the padding pushes what the reader needs on every visit off the first screen or hides it, otherwise P2.

- **When.** Every candidate with a part a visitor acts on or reads. A render answers whether a part looks actable; only the DOM or the code answers whether it is (its role and `href`), its hover and focus rules, its hit area and nesting. Where neither is given, answer those Unsure, never from the render.
- **What defends a fault.** A founder ruling, his words or a project file's rule. An Assumption marked inferred never does: where it is the only defence, the fault stands at its own severity, and the finding names that line. A part's listed length defends nothing either, unless a ruling set it. Where an inferred Assumption contradicts the brief's own rank, the rank wins.
- **Trade-off of the rules.** Every actable part looking actable costs a quiet surface some calm: a dimmed field or a borderless control reads cleaner but is found later or not at all (Gaver 1991; NN/g on low contrast). One main action per view lets a visitor find the next step at a glance; a second action of near-equal priority pays, taking a lesser look and being found less, and where two choices are truly equal `vault.primary-action`'s "at most one" lets neither take the main look. Ranking parts by task priority puts information above decoration, which spends a hero image's pull; the brand speaks through the brand layer instead (`vault.brand-layer`).
- **Trade-off of the walk.** One more pass costs critic time, and a critic loses accuracy as checklists are added (#99 V8). A model's "no fault" on questions 4 and 5 is unverified until a seeded test shows it catches a static pill copying a button.
- **Clash.** A false or hidden affordance, a borrowed property, or a primary-action conflict that stops a task is P0, and bars the candidate from leading however it looks. Any other is reported at its severity on design-critique §4's scale.
- **Source.** No source walks a page part by part; the walk is #127 Part D and, for item 10, #883, written by the house. Each question's source is its record's.

<!-- design-critique/references/house-principles.md#top-tasks-first -->

### Top tasks first

Record: `vault.top-tasks`.

- **Why.** Visitors come to a homepage for a few things, and look for a way into each; NN/g found a homepage should give clear starting points for its main one to four tasks, and McGovern that the tasks that matter are often fewer than five. A homepage built around one action leaves the visitor who came for the second thing hunting. On any page, what comes first is seen most.
- **Exceptions.** Steps, warnings and prerequisites go where the act needs them, however rarely they are read: placed later, they reach the reader after the mistake.
- **Trade-off.** Each starting point given a place on the first screen takes weight from the main action; past four or so they flatten into a list of equal links. Ordering by use puts news where a regular reader may miss it.
- **Clash.** `vault.primary-action` wins on weight: the first task is the main action and the rest are quieter entries. Which tasks they are is the brief's, from what visitors ask the client (`design-project` §1, S2).

<!-- design-critique/references/busyness.md#how-busy-for-which-visitor -->

## How busy for which visitor

Record: `vault.busy-density`.

- **Why.** Density is the value a visitor gets over the time and space the interface takes (Ström-Awn), so the right level follows the task. A working tool for repeat, skilled people goes dense: the Shopify admin "is high density by default", and Material makes high density opt-in for "List, tables, and long forms". A page judged at first sight pays for complexity: appeal falls strongly at high complexity and slightly at low (Reinecke et al. 2013).
- **Trade-off.** Too sparse fails too: NN/g found pages "too sparse" (2018) and, on wide screens, content dispersed across viewports, with "a clear preference for a condensed layout" (2023). So screens are counted at each device the brief names: a page as long on a laptop as on a phone, its sides empty, has left the wide window unused; `vault.content-width` sets the floor a script checks. Flat signifiers cost 22% more time and hold only where information density is low (Moran 2017).
- **Clash.** What a visitor tolerates follows age and culture: people over 45 liked low complexity more (Reinecke et al.), and Chinese users preferred "fairly high information density" while still missing features on complex sites (Cheng and Nielsen 2016). The record moves a step only where the brief states the audience. The one-step moves are the house's; neither study measured a step. `vault.tone-space` sets the space between groups by tone and yields to this record on a working view's density.

<!-- design-critique/references/house-principles.md#the-function-codes -->

### The function codes

Record: `vault.function-code`. The codes:

| Code | Function | Examples |
|---|---|---|
| N | Navigate: takes the visitor somewhere | link, nav item, a card that is one link |
| A | Act: does something here | button |
| I | Text input | text field, search box |
| S | Select or filter | checkbox, radio, filter chip, switch, sort |
| T | Status: a state that changes | availability, loading, saved, error |
| R | Read; **R-trust** for proof | heading, body, photo; source line, review count |
| C | Contain or group | card, section, sheet, divider |
| D | Decorate or brand | illustration, ground, the mark |

- **Why per part.** A listing card is a C whose surface is an N, holding R, R-trust, T and its own S and A. A guessed function makes every later judgement on the part a guess too, so the report carries the readings and what each changes, and judges nothing that rests on it.
- **Trade-off.** Coding every part costs critic time, and a model may code parts unreliably from a render; coding the component once costs every clash between its parts.
- **Clash.** ARIA's split wins over a look: a part that takes the visitor somewhere is N even when it looks like a button.

<!-- design-critique/references/house-principles.md#source-precedence -->

### Source precedence

Record: `vault.wcag-aa`.

- **Rule.** Inside one step, a higher level wins. The levels, highest first:
  1. law and WCAG 2.2 AA;
  2. the project's rules file and gate;
  3. domain evidence (Baymard, NN/g, GOV.UK, USWDS);
  4. expert craft ranges;
  5. impeccable's craft rules;
  6. impeccable's "AI look" bans.

  On look (the value system, the brand), the project wins at level 2 as listed. On behaviour (what a part does, how a visitor reaches it), a project rule that departs from level-3 evidence wins only on evidence of its own, recorded in its rules file; without it, the clash goes to the founder.
- **When.** Two rules set one property of one part to different values and neither yields to the other. Between steps, the dependency order decides first.
- **Trade-off.** A project rule may beat better evidence at level 4 on a recorded reason. Asking evidence for a behaviour that departs from level 3 slows a client's own idea down.
- **Clash.** Two rules the levels cannot rank go to the founder: two of one project's rules, at one step or across steps, or two vault rules below level 2 where neither names the other in `yields-to`.
- **Era.** Timeless as an order; the sources named at each level are dated, current; review by 2027-10-14.
- **Source.** `adopt-or-build.md` F5 (#119); the founder's ruling on #103 Q5 (A). The behaviour bar is GOV.UK's (Service Manual, "Making your service look like GOV.UK"; #183 item 2).

<!-- design-critique/references/links.md#what-a-link-says -->

### What a link says

Records: `vault.link-text`, `vault.link-text-unique`.

- **Why.** People scan a page by its links and read their first words. A screen reader can list the links alone, where five entries saying "Read more" tell its user nothing.
- **Trade-off.** WCAG accepts a vague link whose sentence explains it. The record asks for more, because the list of links and the scanning eye both lose the sentence.
- **Clash.** `vault.label-in-name` needs a link's hidden name to contain its visible words, so add to them and do not replace them.

<!-- design-critique/references/links.md#how-many-links -->

### How many links

Records: `vault.link-count`, `vault.page-links`.

- **Why.** Each link is a small decision that breaks the reading.
- **Trade-off.** No source gives a number, for a passage or a page. Two a sentence leaves room for a pair ("terms and privacy policy").
- **Clash.** `vault.related-links` gathers optional reading at the end, which `vault.page-links` leaves alone.

<!-- design-critique/references/house-principles.md#carriers-and-reserved-properties -->

### Carriers and reserved properties

Each function's carriers, and the properties it keeps for itself, are its record's; `vault.borrowing` checks the reserved properties across the page.

| Code | Record | Who commonly borrows its reserved properties |
|---|---|---|
| N | `vault.carry-navigate`, `vault.colour-script` | Headings, labels, status text, emphasis |
| A | `vault.carry-act`, `vault.primary-action` | Static tags, eyebrows in the button's type, decorative pills |
| I | `vault.carry-input`, `vault.control-edges` | Summary boxes, banners that look like a search box but are links |
| S | `vault.carry-select` | Static facts as chips, tinted "best" rows, check-mark amenity lists |
| T | `vault.carry-status` | Brand-tinted availability, decorative pulsing |
| R | `vault.carry-read`, `vault.proof` | Proof styled as a promotion; a paid badge styled as a merit badge |
| C | `vault.carry-contain`, `vault.grouping` | Static cards beside tappable ones of the same look |
| D | `vault.decoration-place`, `vault.brand-layer` | Background art where the visitor works; text inside illustration |

- **Why.** A visitor reads a property as the function they have learnt it carries; a part that borrows one makes a false promise (Gaver 1991), and a functional part dressed as decoration or an ad is skipped (NN/g banner blindness, 2018). Which edges need 3:1: [two border roles](surface-styling.md#two-border-roles).
- **Trade-off.** Every reservation takes a tool from brand expression.
- **Clash.** The [brand-layer line](#the-brand-layer-line) settles it. A brand colour that is also a signifier colour keeps the signifier's meaning.
- **Source.** The table is #127 B7.2's synthesis, confidence 0.8; the reserved column for C and D is inferred from false affordance and banner blindness.

<!-- design-critique/references/brand-palette.md#the-readers-marks-stand-out -->

### The reader's marks stand out

Record: `vault.marks-stand-out`.

- **Why.** A page reads dull when everything on it has the same weight, not when it has few colours.
- **Trade-off.** Each mark made stronger weakens the rest, so what needs nothing from the reader stays plain.
- **Judging it.** Start from the reader's task, not from what already stands out. Say for each mark what sets it apart, or that nothing does. Squint to tell, which blurs the words and leaves the weights: an item due today and one due next week that differ only in what their tags say look the same. "Dull" alone is no finding.
- **Clash.** `vault.weight-order` asks whether the parts rank in the right order; this record asks whether a mark shows at all. `vault.carry-status` decides a status's colour, and `vault.sibling-emphasis` the step that sets one item apart from its equals.

<!-- design-critique/references/tone.md#colour-share -->

## Colour share

Records: `vault.tone-colour-share`, `vault.calm-colour-share`.

- **Why.** Neutrals carry "most backgrounds, text, and shapes" (Atlassian), and USWDS splits the non-neutral colour 60/30/10 with the neutral base usually "the predominant tone". More colour on the surface makes a page more colourful, and saturation raises arousal (below). A small accent share is what makes the accent stand out: the 10% "lifts the subject out from its background" (Rauno, "Novelty", 2026, who offers it as an observation, not a prescription).
- **Trade-off.** A restrained share keeps colour for meaning and action (Dannaway, 2026) and reads calm; a committed or drenched surface gives energy and brand presence and leaves colour less room to signal. The appeal curve peaks at moderate-to-high colourfulness and varies by audience, so the share is set for the audience, not by a fixed number.
- **Why a ceiling.** Colour added only to reach a share marks nothing; what a dull page lacks is [marks that stand out](brand-palette.md#the-readers-marks-stand-out).
- **Framed pages.** A page framed in the one judged counts towards the page's total area and never towards its colour, since it answers to its own brief.
- **Clash.** The House DNA's taste line bans several colours at equal weight with none dominant, which a share that names one leading hue meets. The bands take USWDS's 60/30/10 and impeccable's four strategies with its 30–60% for a committed surface, both convention; matching them to energy is the house's, not measured.

<!-- design-round/references/impeccable.md#struck-or-corrected -->

### Struck or corrected

- **Weight on light text on dark** (`typeset`: "one step more weight"): `vault.type-weight`, with line height left to `vault.type-leading`. The weight step goes, since Material's 2022 grade study and CHI 2023 found no readability need for it, and no source gives a reason to change line height on dark.
- **The eyebrow above a heading** (`craft-floor`: "a ban, not a default"): `vault.ai-look`. GOV.UK sets a caption above a heading to say where the page belongs, so only a decorative eyebrow is an "AI look" default.
- **Stopping a loop offscreen** (`animate`): `vault.pause`. Not enough on its own, since WCAG 2.2 SC 2.2.2 asks for a control on motion that starts by itself and runs over 5 s.
- **Device-width breakpoints** (`adapt`: "Mobile: 320px-767px…", "640, 768, 1024px"): struck, for `vault.breakpoints`, as `adapt`'s own next line says.
- **Ripples as touch feedback** (`adapt`: "ripples, highlights"): `vault.press-state`. The touch feedback stands; the ripple is struck as its form, since it is one design system's pressed-state value and a value comes from the project's value system ([dependency order](../../design-critique/references/house-principles.md#dependency-order), step 4).
- **At most 4 visible options** (`critique`: "≤4 visible options", "8+ items: Overloaded"): struck as a count, for `vault.option-sets`. Short-term memory limits what a visitor holds, not what a grouped list can show.
- **The mode by document type** (`SKILL.md` §Modes: Read is "Docs, articles, guides, help, changelogs"): design-round's [mode test](../SKILL.md#the-mode-test), which sorts by the reader's act. A guide followed step by step is a task.

<!-- design-critique/references/surface-styling.md#dividers-against-space-and-fill -->

### Dividers against space and fill

Records: `vault.dividers`, `vault.grouping`.

- **Why.** A divider only groups, so it needs no 3:1.
- **Trade-off.** Space needs room; a line costs a pixel but adds noise in every gap.
- **Clash.** A border or divider that groups differently from the spacing makes the grouping ambiguous, so the spacing is fixed first rather than a line added to override it.

<!-- design-critique/references/layout-and-data.md#space-marks-the-most-important-part -->

### Space marks the most important part

Record: `vault.space-emphasis`.

- **Why.** Open space around a part sets it apart as its own group, and a part set apart draws the eye (NN/g, Gordon 2021; Harley 2020). Space ranks a part without adding colour or weight.
- **Trade-off.** Space costs room: a dense working view, a table or a dashboard, cannot spare it and ranks by size, weight and tone.
- **Clash.** `vault.weight-order` settles which part leads; this record only says how space serves it.

<!-- design-critique/references/tone.md#symmetry -->

## Symmetry

Record: `vault.tone-symmetry`.

- **Why.** "Asymmetry is dynamic and engaging. It creates a sense of energy and movement. Symmetry is quiet and static" (NN/g, 2020). Symmetric logos raise perceived quality through perceived stability (Wu, PLoS ONE, 2025).
- **Trade-off.** Symmetry reads stable and trustworthy and can read static; asymmetry gives energy and needs balance by weight so it reads as chosen.
- **Clash.** Wu's effect holds only under low mental load and was measured on logos, so on a busy working page symmetry buys less. impeccable lets Persuade and Experience surfaces go asymmetric and keeps Operate and Read predictable (`layout.md`).

<!-- design-critique/references/busyness.md#what-makes-a-page-busy -->

## What makes a page busy

Record: `vault.busy-cues`.

- **Why.** A page looks busy when parts of low value compete with the parts the visitor needs, not when it holds many parts (NN/g, 2021), and a busy-looking page can pass by showing "sufficient information, and only sufficient information". Clutter's usual sources are redundant items, decorative icons, type flourishes, over-detailed or watermark images (NN/g homepage guidelines; Whitenton 2013) and borders, backgrounds and shadows used to group what space should group (Gordon 2021; Polaris). Perceived complexity is predicted (R2 .65, Reinecke et al. 2013, 450 sites) mostly by how much of the page is text and non-text content, how many text groups and how many image areas it holds; colour adds little, and symmetry and balance dropped out of the model. Screenshot metrics explain about half of complexity ratings along three lines: amount, organisation and how well parts stand apart (Miniukovich and De Angeli, abstracts). Rosenholtz's Feature Congestion measures clutter as how hard it is to add an item that still draws the eye. No source sets a value above which a web page is too busy, so the record is judged by eye, by the squint test.
- **Trade-off.** Cutting to look minimal can drop what the task needs; `vault.element-count` keeps the needed parts however busy they look.

<!-- design-critique/references/grounds-and-gradients.md#section-grounds -->

### Section grounds

Record: `vault.section-ground`.

- **Why.** A band of colour is a common region (Palmer 1992), so it groups what sits inside it and splits it from what is outside. That makes it a statement that the function has changed. GOV.UK keeps its strong full-width panel for confirmation and interruption pages and "never" for anything else. Polaris keeps working areas free of bright fills. Butterick lists "layouts built with large blocks of color" among the '90s habits. NN/g found that a full-width line or a large gap can read as the end of the page. A band edge is the same kind of break (an inference), so a sliver of the next section should show past it.
- **Trade-off.** Alternating bands make a long marketing page easy to chunk, but they add no information once every section has one, and each edge risks a false floor.
- **Clash.** How much of the page is in colour at all is `vault.tone-colour-share`'s. A project's own zone rule, such as Manta's loud marketing and calm working zones, sits in its rules file and wins.

<!-- design-critique/references/house-principles.md#the-brand-layer-line -->

### The brand-layer line

Record: `vault.brand-layer`.

- **Why the stakes set the room.** Under stress a visitor relies on what they already know (Norman 2002), so a price, availability, the handover to book, an error or sign-in takes the least novelty; a guide page or a home hero takes the most.
- **Trade-off.** Fully conventional reads as the generic "AI look"; fully expressive costs first-impression trust and usability.
- **Clash.** A brand idea that needs an unusual control keeps that control's core signifier (its label, its button or field shape, a link's underline), which still reads at a glance.

<!-- design-critique/references/surface-styling.md#one-shape-family -->

### One shape family

Record: `vault.shape-family`.

- **Why.** Rounder shapes read softer and sharper ones harder (Bar and Neta 2006), so the rounding carries the brand's tone. Mixed corners at random read as unbalanced (Apple WWDC25).
- **Trade-off.** One fixed family is calm but can feel flat. Material 3 Expressive (2025) is said to invite tension between shapes, but its page could not be read; a brief that wants that tension says so in its rules file.
- **Clash.** The UI transfer from the curvature studies is an inference, not a finding; the brief's tone wins.

<!-- design-critique/references/house-principles.md#expression-by-frequency -->

### Expression by frequency

Records: `vault.motion-frequency`, `vault.delight-frequency`, `vault.motion-frequency-look`.

- **Why.** Frequent parts move briefly or not at all, and expression is kept for the rare moments where it is noticed.
- **Trade-off.** A product kept plain everywhere it is used often can feel flat; its character then rests on the brand layer and the rare moments.
- **Clash.** `vault.high-stakes` and `vault.brand-layer` win: no delight goes on a price, a booking handover or an error. `vault.motion-duration` sets the range for every move; `vault.motion-frequency` keeps frequent parts at its short end.

<!-- design-critique/references/house-principles.md#distinct-from-the-category-leaders -->

### Distinct from the category leaders

Record: `vault.brand-distinct`.

- **Why.** A brand cue that a category leader already owns reminds the visitor of the leader, not of this brand. Romaniuk's research puts uniqueness first: an asset must evoke one brand only.
- **Trade-off.** Avoiding a category's usual colour or style can make a site look like it belongs to another category; the conventional parts of `vault.brand-layer` keep it recognisable.
- **Not carried.** Romaniuk's other measure, fame, is the share of category buyers who name the brand from the asset alone. It needs a survey of buyers, which no critic or script in a round can run.
- **Clash.** `vault.brand-layer` wins: navigation, controls and layout stay conventional even where competitors share them.

<!-- design-critique/references/tone.md#setting-the-direction -->

## Setting the direction

Record: `vault.tone-direction`.

- **Why.** A direction that names its tone lets a critic check "is this as calm as asked" rather than read adjectives. Palette, face and corner shape each move the scales, so one picked without the others pulls the feel apart.
- **Trade-off.** A named style ("quiet luxury", neo-brutalism) carries fifty decisions in two words, and a dated look with them; it is placed on the scales and its motifs taken on purpose, never as the tone itself.
- **Clash.** impeccable's direction step chooses a world and a colour strategy (`new-work.md` §4); the scales say what feel that world must reach, and the brief's tone wins where the two disagree. A product's described behaviour ("calm coaching") does not set the surface's energy (impeccable `new-work.md`).

<!-- design-critique/references/tone.md#mixed-aesthetics -->

## Mixed aesthetics

Record: `vault.tone-mix`.

- **Why.** A deliberate mix of eras, such as bitmap type over a Renaissance painting, "creates a moment of curiosity", useful "for driving first impressions and establishing tone" and not "often in productivity software" (Rauno, "Contrasting Aesthetics", 2024). It works with "authoring intent", and by holding the rest of the part constant.
- **Trade-off.** A mix raises richness and novelty and costs consistency, the same patterns everywhere inside the system (NN/g, consistency and standards). Carbon allows a contrasting type moment where a visitor enters a product and the page "opens up", not inside a card or data table.
- **Clash.** Faces from different periods are mixed with care (Google Fonts Knowledge, pairing), and two faces are the usual limit, each with one role (Butterick). The mix stays in the brand layer: `vault.brand-layer` wins where a mix would touch a signifier.

<!-- design-critique/references/type-scale.md#heading-against-body -->

### Heading against body

Record: `vault.heading-step`.

- **Why.** Size, weight, space or tone can each set a heading apart; Carbon's smallest heading shares its body's size and differs by weight alone. Butterick asks for "the smallest increment necessary to make a visible difference".
- **Trade-off.** A size step costs room and adds a size; a weight step adds noise once many things are bold. Clutter makes any one item harder to find (Rosenholtz 2007), so a step that shows in a sparse section can be lost in a crowded one; no source says how much more it takes.
- **Clash.** `vault.heading-sizes` sets how large each level is; this record only asks that the step be seen.

<!-- design-critique/references/text-presentation.md#ranking-text -->

### Ranking text

Records: `vault.emphasis-cues`, `vault.emphasis-cue`.

- **Why.** Weight and a second text colour rank text without breaking the type scale; size steps add up quickly, so they stay small. Text made both lighter and smaller than body text loses legibility twice. Three levels of contrast are enough for a complex view (NN/g).
- **Trade-off.** Ranking by weight adds visual noise if many things are bold.
- **Clash.** `vault.heading-step` sets the step between a heading and its body, and `vault.text-steps` holds text colour to two readable steps, so the third level of contrast comes from weight or size.

<!-- design-critique/references/typeface-traits.md#one-job-per-face -->

### One job per face

Records: `vault.face-roles`, `vault.face-count`.

- **Why.** A second face works when each face keeps one job, body or headings; a third rarely works, and four almost never (Butterick). Too many faces blur the hierarchy and make an interface look inconsistent (Apple). Code needs a monospace face, because its dense punctuation reads better there. Design systems split the faces the same way: USWDS by role tokens, Atlassian with a brand face for marketing and a plain one for the app.
- **Trade-off.** One family is lighter to load and always consistent; a second face adds voice and file weight.
- **Clash.** `vault.brand-layer` says where expressive display type belongs; this record says how many faces there are and which job each holds.

<!-- design-critique/references/tone.md#typeface-by-tone -->

## Typeface by tone

Record: `vault.tone-face`.

- **Why.** "Different fonts convey different feelings, and you want a font that complements the tone of your text" (Typography Handbook, 2026). Readers "react to it in an emotional way before anything else", so a face is chosen for how it makes readers feel, then for how it works (Google Fonts Knowledge, "Emotive considerations").
- **Trade-off.** A face with a point of view carries the tone in display type; a neutral, readable body face lets it, and system faces suit tools and dashboards (Typography Handbook, 2026; Carbon's productive and expressive type sets). Size, weight and spacing then follow the face (`vault.type-size` and the other typeface-traits records).
- **Clash.** What a face evokes is cultural and moves with time: "these associations can change over time, too" (Google Fonts Knowledge). A subject association alone (books want a serif) is the default impeccable exists to break.

<!-- design-critique/references/typeface-choice.md#the-body-face -->

### The body face

Record: `vault.body-face`.

- **Why.** Serif or sans hardly changes reading speed (Nielsen), and both look equally good on today's screens (Butterick), so tone and use may decide between them. What does hurt is a face drawn for another job: monospace is wide and harder to read, Bodoni is "annoying to read after three words" (Butterick), and most slabs were drawn for headlines.
- **Trade-off.** No face suits everyone: readers were 35% faster in their best font than in their worst, and the best differed from person to person (Wallace 2022).
- **Clash.** `vault.tone-face` picks among the faces this record leaves.

<!-- design-critique/references/typeface-choice.md#odd-letters-and-even-ones -->

### Odd letters and even ones

Record: `vault.letter-variation`.

- **Why.** In a paragraph every letter repeats many times, so one odd "j" or "y" becomes a distraction (Latin). The opposite fault is a face so uniform that it is "numbing to read" (Butterick on Cambria in print).
- **Trade-off.** A plainer face is safer in a paragraph and gives the page less character; a second face for headings can bring it back.
- **Clash.** `vault.glyph-distinct` needs I, l and 1 to differ, and wins.

<!-- design-critique/references/typeface-choice.md#pairing-a-second-face -->

### Pairing a second face

Record: `vault.face-pairing`.

- **Why.** Two faces that nearly match look like a mistake, and two with nothing in common look unplanned. A superfamily or one designer's faces share proportions and spacing, so they fit with little work (Google Fonts Knowledge, Latin, Butterick).
- **Trade-off.** Low contrast between faces is quiet and can be better (Butterick); high contrast is livelier and easier to get wrong. A serif with a sans is the safe start, not a rule. Faces of one period sit together, and faces from periods far apart make the contrast plain (Latin); the same goes for x-heights, which should match or differ widely.
- **Clash.** `vault.face-count` caps the number of faces; one family is often enough.

<!-- design-critique/references/typeface-choice.md#how-good-the-face-is -->

### How good the face is

Record: `vault.face-quality`.

- **Why.** A poor face shows as uneven colour in a paragraph and as missing styles later. Price does not tell: Butterick calls most free fonts poor, says the same of many paid ones, and names good free ones.
- **Trade-off.** A large, complete family costs more to load, though only the files the page uses count.
- **Clash.** `vault.true-faces`, `vault.glyph-coverage` and `vault.font-kerning` each check one part by itself; this record judges the drawing.

<!-- design-critique/references/typeface-choice.md#built-in-kerning -->

### Built-in kerning

Record: `vault.font-kerning`.

- **Why.** CSS can only turn a font's kerning on or off, so a badly kerned font stays that way (Latin). The gaps show most in headings.
- **Trade-off.** Hand-spacing one headline can save a face the brand depends on, but it has to be redone each time the words change.
- **Clash.** `vault.kerning` keeps kerning on; this record judges what it does.

<!-- design-critique/references/typeface-choice.md#common-faces -->

### Common faces

Record: `vault.face-distinct`.

- **Why.** A face people meet everywhere cannot set one brand apart (Butterick, Latin).
- **Trade-off.** Common faces are common partly because they work, and some disabled readers do better with familiar ones (web.dev). So the rule binds only the display face of a page meant to be remembered.
- **Clash.** `vault.ai-look` bans overused faces on every page until its review date, and wins; this record asks more of a brand page.

<!-- design-critique/references/typeface-choice.md#rounded-faces-and-rounded-shapes -->

### Rounded faces and rounded shapes

Record: `vault.rounded-face`.

- **Why.** Letters sit beside corners, so a soft face next to square boxes looks like two designs.
- **Trade-off.** Apple offers rounded variants as "an alternative typographic voice", so a tone that asks for softness is reason enough.
- **Clash.** `vault.shape-family` picks the shapes; the face follows them.

<!-- design-critique/references/typeface-choice.md#where-decorative-faces-go -->

### Where decorative faces go

Record: `vault.decorative-face`.

- **Why.** Scripts and display faces carry detail that closes up at small sizes, and unfamiliar letters slow a reader (Dannaway, web.dev). A few large words can afford it.
- **Trade-off.** They give more character than any text face.
- **Clash.** `vault.high-stakes` keeps them away from a price, a payment or an error.

<!-- design-critique/references/typeface-choice.md#monospace-outside-code -->

### Monospace outside code

Record: `vault.mono-scope`.

- **Why.** Equal widths help when each character counts, as in a case number (USWDS), or when figures are compared down a column. In prose they are harder to read and take more room (Butterick).
- **Trade-off.** A monospaced label can be a brand's chosen voice, and Vercel's Geist publishes such styles. That belongs in the project's rules file.
- **Clash.** `vault.figure-face` tries the text face's own tabular figures first.

<!-- design-critique/references/text-presentation.md#near-black-and-the-house-dna -->

### Near-black and the House DNA

Record: `vault.dna-near-black`.

- **Why.** Anthropic's `frontend-design` counts "tinted near-black (#0B0B0B, #111) standing in for black" as template chrome that turns up whatever the subject (3 Sep 2026). Both values carry no hue, so "tinted" there reads as black lightened, not a hue: the tell is a stock dark nobody chose.
- **Trade-off.** A dark tinted toward the main hue ties the page to its brand, at the cost of one more token to keep in step.
- **Clash.** On a dark ground, and for near-black text, the tint rule wins over House DNA `never` line 5. A near-black ground is one of the neutral greys `vault.text-tint` tints, and `vault.logo-anchors` tints dark grounds toward a logo's hue. The line still catches a near-black standing in for black that nothing chose, a hue-less stock value above all, reported at P2 at most like every DNA miss.

<!-- design-critique/references/tone.md#saturation -->

## Saturation

Record: `vault.tone-saturation`.

- **Why.** Saturation raises arousal ("Arousal = −.31B + .60S"; Valdez and Mehrabian 1994), and "saturated and bright colors were associated with higher arousal" (Wilms and Oberfeld 2018).
- **Trade-off.** High chroma carries energy and draws the eye, so it is spent where attention should go; neon "may distract users" (NN/g, 2025).
- **Clash.** A chroma past the display's gamut is clipped and changes look (jakub.kr), so a loud tone stays inside it. impeccable's 70–85% saturation for quieter is a convention with no source.

<!-- design-critique/references/busyness.md#coloured-boxes -->

## Coloured boxes

Records: `vault.box-fills`, `vault.heading-fill`.

- **Why.** A filled, labelled rectangle reads as a button: "giving headings a background color will make them resemble buttons when they're not", and "Avoid having many colorful boxes of different sizes on a page", since people "have difficulty picking out the clickable elements when similar-looking items compete" (NN/g, Loranger 2015). Polaris keeps vibrant fills for "smaller surface areas" such as buttons and badges, and calls bright or contrasting container colours "a cluttered UI"; a grey ground "visually recedes".
- **Trade-off.** No source gives a count of coloured boxes a page may hold; the record judges competition with the controls, not a number. A marketing hero may take a coloured ground on purpose (`docs/research/surface-styling.md` B5.3); Polaris's lines are admin guidance, so the large-container clause binds working views only.

<!-- design-critique/references/palette-building.md#palettes-that-read-as-machine-made -->

### Palettes that read as machine-made

Record: `vault.reflex-palette`.

- **Why.** Generators reach for these pairings whatever the subject, so a visitor who has seen many reads the page as made without thought.
- **Trade-off.** Both can be right: cream for a bakery, neon for a night club. The brief has to ask for it.
- **Clash.** `vault.ai-look` holds the purple default.

<!-- design-critique/references/palette-building.md#dark-rooms -->

### Dark rooms

Record: `vault.dark-room`.

- **Why.** Eyes used to the dark see a white page as a lamp, and strong colours as stronger still.
- **Trade-off.** An off-white ground gives up a little contrast and the crispness of white in daylight.
- **Clash.** `vault.theme` decides which themes ship, so a project that rules light only takes the softer ground.

<!-- design-critique/references/responsive-viewport.md#viewport-for-the-page-container-for-the-part -->

### Viewport for the page, container for the part

Record: `vault.breakpoints`.

- **Why.** Media queries see the viewport, so they suit the page's structure: panes, navigation form, the page grid (web.dev, Android's size classes). A card or a form row that sits in a wide main column and a narrow sidebar needs to answer to the space it actually has, which only a container query reports (web.dev, Comeau). Breakpoints go where the content breaks, since device sizes change every year (web.dev, MDN, GOV.UK).
- **Trade-off.** A container query needs a sized container (`container-type`), which a parent sized by its content cannot be. A component used in one place only gains nothing from one.
- **Clash.** Yields to `vault.panes-by-width` and `vault.nav-by-width`, which give the structure each window size takes.

<!-- design-critique/references/alignment-and-width.md#the-top-line-of-side-by-side-panes -->

### The top line of side-by-side panes

Record: `vault.pane-top-line`.

- **Why.** Panes set side by side are read as one row, so a pane level with its neighbour's page title reads as belonging to the title, not to the content it describes (Refactoring UI moves a sidebar down to the list's content; Apple HIG titles a split view once, above the whole).
- **Trade-off.** A title spanning both panes takes height from the pane, which may then scroll sooner.
- **Clash.** None.

<!-- design-critique/references/tone.md#white-space -->

## White space

Record: `vault.tone-space`.

- **Why.** Density adds to a page's visual complexity, which people judge within 50 ms and like low (Tuch et al. 2012); past its peak, complexity costs appeal steeply (Reinecke and Gajos 2014). More space reads calmer and more ordered. "Some whitespace has meaning almost as salient as the darker pixels" (Ström-Awn, 2024).
- **Trade-off.** "Too much white space can be perceived as a lack of content and substance, whereas too little can come off as disorganized" (CXL). A working tool for skilled users earns density by the value per screen it gives (Ström-Awn's Bloomberg Terminal); how dense a working view goes is `vault.busy-density`'s ([busyness](busyness.md#how-busy-for-which-visitor)).
- **Clash.** What white space means in advertising comes from 20th-century North American art and rhetoric, and "its meanings are sufficiently different across cultures" (Pracejus, O'Guinn and Olsen 2013), so any reading of it beyond calm and order is cultural. `vault.space-emphasis` places space around the leading part; this record sets the page's total.

<!-- design-critique/references/spacing-and-grid.md#rhythm-down-the-page -->

### Rhythm down the page

Record: `vault.space-rhythm`.

- **Why.** Even spacing says the parts weigh the same, which is right for a list and wrong for a whole page; a wider space marks a change and gives a scanning eye somewhere to stop.
- **Trade-off.** Variation with no cause reads as a mistake, so like parts keep one spacing.
- **Clash.** `vault.space-emphasis` judges the one most important part; this record judges the whole length.

<!-- design-round/references/impeccable.md#the-ai-look-bans-dated-defaults-review-by-14-apr-2027 -->

### The "AI look" bans: dated defaults, review by 14 Apr 2027

The records are `vault.ai-look` and, for neon on near-black and terracotta on cream, `vault.reflex-palette`. These are impeccable's reaction to 2024–2026 model output (design-vault#119 F3), so they sit at precedence level 6. Purple, as a gradient or the default accent, rests on more than impeccable: Hallmark's lint bans the gradient and Krebs's scan of Show HN pages counts it (#400), though impeccable's catalogue dates it to 2022, so it is reviewed with the rest. The rest of the Refuse list keeps impeccable's weight, its light-or-dark row as conditioned above.

A candidate that uses one is reported at P2 at most. It never fails a gate and never decides a pick. At the review date, check each against Anthropic's `frontend-design` list of current AI-made traits, which the House DNA follows, and strike what no longer marks it.

<!-- design-critique/references/platform-defaults.md#dashes -->

### Dashes

Records: `vault.dashes`, `vault.dash-glyphs`.

- **Why.** Hyphen, en dash and em dash each have their own job, and a hyphen standing in for a dash reads as a joined word (Butterick).
- **Trade-off.** Whether a mark joins a range or breaks a sentence is a reading of meaning, so the whole-page critic answers it, not a script; spaced or flush em dashes are a house choice, kept consistent.
- **Clash.** The minus sign is `vault.math-signs`', not a dash.

<!-- design-critique/references/text-presentation.md#emphasis-in-running-text -->

### Emphasis in running text

Records: `vault.prose-emphasis`, `vault.emphasis-share`, `vault.emphasis-form`, `vault.quote-emphasis`.

- **Why.** Bold and italic stand out because they are rare; used often, nothing stands out. A sans serif's italic barely slants, so bold does the job there. Underline belongs to links.
- **Trade-off.** In an interface already full of semibold labels, bold in prose loses some force.
- **Clash.** `vault.link-style` owns the underline. The GOV.UK style guide's A to Z (as read Nov 2026) rules out both cues for emphasis: "Do not use italics", and bold only for interface elements in instructions, "Do not use bold in other situations, for example to emphasise text". Source precedence does not settle it, because GOV.UK sits on both sides: its Design System's font override classes (as read Nov 2026) let bold "emphasise particular words in a transaction". The records keep bold or italic as the cue, as that Design System, Butterick, MDN and USWDS do. They do not require emphasis; they judge its form and amount where it is used, so prose emphasised by structure alone passes, and a project whose rules file adopts the A to Z keeps bold to interface elements in instructions and uses no italic.
- **Quotation marks.** Quotation marks belong to someone else's words, a short work's title, or a term the reader may not know. Butterick and Splunk both rule them out for emphasis, and the Google and GOV.UK lists of what they are for leave emphasis out. The trade-off is the first-mention term, which looks like emphasis. It passes where the term is new to the reader and the quotes drop after first use (GOV.UK). Interface names split: GOV.UK quotes them in non-instructional text, and Splunk never does.

<!-- design-critique/references/text-presentation.md#capitals-on-labels-and-the-house-dna -->

### Capitals on labels and the House DNA

Record: `vault.dna-caps-label`.

- **Why.** Anthropic's `frontend-design` names "using all caps for labels" among the commonest tells of a generated page (3 Sep 2026): capitals reached for by habit, not for the content.
- **Trade-off.** Typographers set short strings in capitals, headers, captions and labels among them, with 5–12% added tracking (Butterick). The reading cost is weaker than assumed: Arditi and Cho (2007) found capitals read faster than mixed case near the acuity limit, and no slower at larger sizes.
- **Clash.** House DNA `never` line 7 against the case research (`docs/research/text-presentation.md` B2.3): a label in capitals that nothing asked for is weighed as the DNA's tell alone, at P2 at most, and one the brief or the rules file asks for passes. Neither is a legibility fault while it stays under one line. Capitals running longer are impeccable's "all-caps body text" finding. `vault.ai-look` decides whether a decorative eyebrow belongs at all, never its case.

<!-- design-critique/references/typeface-traits.md#variable-fonts-and-axes -->

### Variable fonts and axes

Records: `vault.type-axes`, `vault.axis-properties`, `vault.optical-cut`.

- **Why.** A weight-axis variable file weighs about two static weights (measured, #282), so it pays once a page uses three weights, a weight between two named ones, or grade or width. An opsz axis adds 1.5–2.4× more and pays where the face is used at both text and display sizes. Optical sizing is on by default and the browser sets opsz to the used size; setting it by hand is outdated advice (Web Almanac 2024).
- **Trade-off.** A variable file is one request and many styles; at one or two weights it costs bytes. A variable file's default instance may not be 400 (Fira Code ships at 300), so the weight is always set.
- **Clash.** The Typography Handbook makes variable fonts the default whatever the count; the byte measurement does not bear that out at one or two weights. A `font` shorthand resets `font-optical-sizing`, `font-size-adjust` and `font-variation-settings` (MDN), so they are set after it.
- **Separate optical cuts.** An opsz axis makes the cut choice automatic; a static Text or Display cut is the choice only where the family ships no axis, the page does not load it, or a tool cannot drive it (Apple HIG). Each cut has a range its maker designed it for, given as recommended sizes (Type Network) or in the font's STAT table (OpenType). A display cut at body size "tend[s] to break up or clog" (Type Network), while a text cut set large only looks plain, so a doubtful size goes to the text cut. Where the maker states no range, Apple's split at 20 pt (a 17–28 pt band in its variable SF) is the one published line; Typekit warns that fixed screen rules are unlikely to hold, so the maker's range comes first.

<!-- design-critique/references/typeface-traits.md#telling-characters-apart -->

### Telling characters apart

Records: `vault.glyph-distinct`, `vault.zero-distinct`.

- **Why.** Readers with dyslexia and others confuse I, l and 1, and O and 0; in a reference number or code there are no words around them to help.
- **Trade-off.** A slashed zero looks technical in running prose, so it is kept to codes and data.
- **Clash.** None known.

<!-- design-critique/references/type-scale.md#long-headlines -->

### Long headlines

Record: `vault.long-headline`.

- **Why.** Display sizes suit a few words (Wear OS). A full sentence at that size fills the screen and breaks into many short lines, so Red Hat says to "Limit the number of words or choose a smaller heading size", and GOV.UK keeps pages with long headings on its 36 px title rather than its 48.
- **Trade-off.** Cutting the words keeps the impact; a smaller size keeps the words. No source gives a word or line count.
- **Clash.** Yields to `vault.display-step`, which says where display size may appear.
