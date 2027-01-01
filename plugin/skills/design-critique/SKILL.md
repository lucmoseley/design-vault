---
name: design-critique
description: The portable design critique for any project's candidate — a page, a component, an artwork or a screenshot — and for a client asset (a photo, logo, live page or text) judged in place, for the question the client asked. Wraps `impeccable critique` where design mode is on, and adds Gestalt by name, conversion and trust, SEO, and a standard for whether anything should change. Holds one gate, the craft gate, which binds every project; a project's own hard bans stay in that project's gate. Use for the fresh critic in a design round, whenever UI work is reviewed, or whenever a client asks what we think of something they already have.
---

# design-critique

This skill holds no brand rules, only the craft gate (§1a), which binds every project, and the [house principles](references/house-principles.md): which choice comes first, which source wins a clash, and how a part's look follows its function. A project's hard bans are that project's gate, which runs first and whose breaches are reported above everything here (Manta's gate is `design-review`). Never restate a project's palette, tokens or component specs. Its rules file owns them. Where a command below starts with a variable rather than a folder, you opened this file by its path: put the installed plugin's folder, the one holding `skills/`, in its place.

## 0. A fresh critic

Run in a subagent given the brief, the brief delta and this round's candidates only: never an earlier round, save the two settled shots of a kept draft the gate check gives for `vault.drafts-kept`, and never the building session's transcript. A critic never sees the same draft twice. The whole-page critic may also open the project glossary the brief names, for `vault.heading-describes`; outside a design round, find it as [the brief's Glossary line](../design-round/SKILL.md#1-the-brief) does.

**Every image seen, before any verdict.** For each candidate, name each render or screenshot you were given and say you saw it, and on a page count its slices at each device against the dispatch's count. Where one is missing, will not open, or was removed from your view ("media removed"), or a count falls short, stop: report which, and judge nothing (design-vault#90 P13).

**The page asked for, or nothing is judged.** Straight after slicing, before a gate check, a critic or a verdict, open the first slice at each device and confirm it shows the page asked for. A bot challenge, a login wall, an error page or a framework's error overlay, a loader that never cleared, or a page that drew nothing, is not it: stop. A critic given such an image stops too, reports what it shows and judges nothing. A cookie or consent banner over the site is judged; a sign-in, error or empty-state page that the brief or the client's question asks about is the page asked for. A stop names the address, the device and what showed instead, then the way on: in a design round, fix the build and slice again; for a live page, another route to the real page, or a public address, a local build or screenshots from its owner. It is no verdict and no pass, and never a finding against the design.

**Every screen-height, at every device.** On a page, judge each question on every slice at every device the dispatch names, never at a size of your own choosing: opening the page yourself, open it at those windows. A finding names the device and the slice. A test of one place, such as the first screen or the footer, takes the slices that show it, at every device.

**Stand-ins are judged for their craft only.** Where the dispatch lists stand-ins, a finding against what one shows is out of scope: leave it out (design-vault#91 S4). The craft done to it is judged: a cut-out's edge, a crop, scaling, a flattened mark (design-vault#169 B10).

**Only the tests the dispatch names**, where it names any. A problem found outside them, such as by a throttled first visit you thought to run, is a build note (§4): never a breach, a recommendation, or a reason against a candidate. So is a build matter, such as font loading or hosting, whichever test finds it, the audit's performance score included (design-vault#91 S8).

**Screenshots no older than the page.** Before judging a web candidate, compare the run time in each screenshot's name with the candidate's last change, which the dispatch gives. Where a screenshot is older, or the dispatch gives no last change, refuse to judge it and say why (design-vault#78).

A **client asset judged in place** — any photo, logo, live page or text the client already has, judged where it is used now — takes the same fresh critic, given the client's question, the asset and where it is used, in place of a brief. §5 holds the rest of that mode.

**Look first, then coarse to fine** (design-vault#258, design-vault#941). Then walk the page in three steps, and list findings and fixes in the same order: the function walk (§0b); then what stands out, the lenses that need the whole page (§2: hierarchy, grouping, how busy each section is, whether the page hangs together, conversion and trust, and fit with the brief and its tone line); then treatment, how the parts are styled, type among them (§2's house records at `treatment` and `value`, and motion). A verdict on a detail never colours the judgement of the whole.

## 0a. The look, before any rule

Whoever dispatches the critic pastes this section at the head of the dispatch (design-vault#829).

> Work in two passes, in this order.
>
> **Pass 1, the look.** Read the brief and every image, and nothing else yet: no skill, no rule or record, no parts map, no other report. Where an image shows not the page the brief asks for but a bot challenge, login wall, error page, loader or blank, stop: say which image and what it shows, and judge nothing. List every design fault you see in each candidate, over its full height at every device: anything a good designer would want fixed for the people who use it. Report a fault you can see even where a script measures it, such as faint text or a small target. Then write the list to the `look.md` path this dispatch gives, or in a message of its own where it gives none: a heading a candidate, one `- ` line a fault, saying where it is and what is wrong.
>
> **Pass 2, the check.** Only then open `design-vault:design-critique` and what this dispatch says to open after the look, and walk each candidate again to add each fault your look missed. Keep every fault from the look, whether or not a rule covers it and whether or not you would recommend an edit, unless the candidate shows you were wrong: then say so beside it. A fault in what a stand-in shows is out of scope.

A script still owns a measurement: give its figure where one ran, and never a figure of your own by eye.

## 0b. The function walk, before beauty

Before §1, name the candidate you like most and walk it first, then the rest, by [the function walk](references/house-principles.md#the-function-walk). Give each candidate one row per part: the part, its function code, its affordance cell, any property it borrows, and its rank by visual weight and its place in reading order beside its rank by task priority. On a page, walk it at each device: one set of rows where nothing differs between them, and where a part's rank, its place in reading order or the count of screens the page runs to does, a row for each device, naming it. Below the rows, list each fault by its question number, taking [what defends a fault](references/house-principles.md#the-function-walk) from the walk. Report a part whose function [no file gives](references/house-principles.md#the-function-codes) as `FIT RISK: function unknown`. On a page, take whether each part can be acted on, what it is nested in and its hit area from its parts map, never from the render: the dispatch names the map, or outside a design round the craft gate's `vault.one-target` run (§1a) makes it. An asset with no part but decoration takes one line saying so.

## 1. The vendored critique, where design mode is on

When the `impeccable` plugin is loaded, check its version against the pin in `${CLAUDE_PLUGIN_ROOT}/skills/design-round/references/impeccable.md`. `impeccable critique` runs its two assessments, A (the design review) and B (the detector and browser evidence), as two isolated subagents. In a design round the building session dispatches them (design-round §4) and gives you each candidate's two reports: merge them as its `critique.md` says under "Generate Combined Critique Report", the first line `Method: dual-agent (A: <id> · B: <id>)` with the two ids the candidate's `impeccable/a.id` and `b.id` hold. Drop each finding the project's `.impeccable/critique/ignore.md` matches, where it has one; persist no snapshot; and end with `Questions skipped: the design round puts its questions to the founder`. Anywhere else, run `impeccable critique <target>` and let it finish on its own terms, its degraded banner included where it cannot start subagents. Include its accessibility-dependent persona whatever its persona table selects. On a page or component, also run `impeccable audit <target>`: its accessibility, performance, responsive and theming scores, and the findings behind them. Report its findings, and the detector's, through that file's house overrides.

When the plugin is not loaded, say so in the report's first line, and run the lenses below alone. **Do not write a substitute for the plugin's critique.** impeccable loads only in a session started with it on: `claude --settings '{"enabledPlugins":{"impeccable@impeccable":true}}'`.

## 1a. The craft gate

In a design round, design-round's gate check answers the craft gate: leave it out, and never open its file. Anywhere else, open [the craft gate](references/craft-gate.md) and answer it question by question.

## 2. The added lenses

**Gestalt, by name.** Walk all seven, and for each one say what you found or that you found nothing: proximity · similarity · closure · continuity · common region · figure/ground · common fate (parts that move or change together, at the same moment, read as one group).

**Motion, by its kind.** Judge each motion by the kind the dispatch gives it (design-round §4), and give it no rule of the other kind:
- **Interface motion** keeps to the project's motion tokens, the durations and easings its rules file sets, and impeccable's `animate`.
- **Brand motion** keeps to the craft gate's motion questions, which the gate check answers in a design round, and design-round's brand-motion easing: ballistic falls, the landings and holds the motion brief picks, its length from the motion brief. A landing the brief does not pick is `vault.flow-script`'s and `vault.flow-code`'s case. A named hold it does not call still or moving passes either way: list it as a question for the founder, with design-round's trade-off for it, never as a breach (design-vault#183 Q4 (A)).
- A motion the dispatch gives no kind takes the kind its part's function code gives (D is brand, any other interface); say so beside it.

WCAG's motion rules, `vault.pause` and reduced motion, bind both kinds.

**Conversion and trust.** The project's copy bans, from the dispatch, win over this lens (design-vault#121 b6): a point below that they ban, such as a risk-reversal guarantee under an urgency ban, is no finding and no recommendation.
- The 5-second test: above the fold, can a reader say what this is, who it is for and why they should care?
- CTA count and the friction budget.
- Risk-reversal microcopy.
- Objection handling.
- Credibility, and who is behind the product. On a small business's or a solo advisor's site, judge it by the `vault.trust-` records in [rules/](rules/), with the reasons in [first-visit trust](references/first-visit-trust.md).

Report absent social proof as a finding. Never fix it by inventing proof: `vault.proof`.

**Tone.** Does each candidate sit where its tone line says? The line is the one the dispatch gives for the candidate, else the brief's Tone. Check it on each scale in [tone](references/tone.md#the-five-scales)'s table. A scale the candidate sits off is a finding: name the choices that put it there and which way to move them, by the table's column of the choices that move it. Too loud costs a visitor more than too quiet ([tone](references/tone.md#the-five-scales), its trade-off), so weigh a candidate louder than its line above one quieter by as much. Where neither the dispatch nor the brief gives a tone line, say so in one line and skip this lens.

**The binding constraints.** Does any one constraint the dispatch lists make the brief's tone or intent unreachable here? Answer once your faults are rated, from the P0s and P1s that go against the tone or the intent: can they all be mended at once with the constraint kept? Try it in the browser with injected CSS, the whole page at every device, at the spacing the tone needs and not the candidate's own.
- **Yes** where every layout you can show that keeps the constraint leaves one of those faults standing, or trades it for a crowded part, a broken order, a split section or a large empty area, and lifting the constraint clears it. Quote the constraint and the brief line it blocks, and give a measurement or a trial render of each: how much room the constraint leaves, and which move toward the tone breaks it. An opinion alone is a No.
- **No** where a candidate or a trial with the constraint kept clears them, or where the constraint stands behind none of them.
- Leave out a constraint the dispatch marks as kept by the founder. Where it lists none, write "none given".

**SEO.** Title and meta description, internal linking, and above all **whether the `h1`'s promise matches what the page actually contains**. Where the gate's scripts have answered whether the tags and headings are there, judge only how good they are; where none has, check that too, with the heading outline. Skip this lens for an asset that is not a page, and say that you skipped it.

**Headings.** For `vault.heading-describes`, look up in the glossary what each section is about before you judge its heading. For each that fails, quote it, say what a visitor would take it to mean, name the glossary's term for the section's subject or write "no entry", and give a replacement. Report it even where the task may not change the page's words.

**The house records.** Run `node ${CLAUDE_PLUGIN_ROOT}/skills/design-round/scripts/gate.js list --asset <class> [--fact <fact>]… --reader whole-page ${CLAUDE_PLUGIN_ROOT}/skills/design-critique/rules [<project gate>]`, with the class and facts the dispatch gives, and the project gate where it gives one in [rules.md](rules.md)'s form, and answer every record it prints by its question, coarse to fine as it orders them, citing its id with each finding. <!-- ruling:R964-1 --> Answer from the question alone: open none of the reference sections this list ends with. The [house principles](references/house-principles.md), [first-visit trust](references/first-visit-trust.md) and [tone](references/tone.md) files still load, for the function walk and the lenses that link them. Never read [rules/](rules/) whole. The function walk (§0b) and the trust lens take many of them in their own order; answer each record once.

**Measure** (`vault.line-length`). Count the characters the page sets; never work them out from a CSS width: `ch` is the width of a zero, most letters are narrower, so `68ch` can set 85 characters, and `ch` grows with the font size. On a page, run `python3 ${CLAUDE_PLUGIN_ROOT}/skills/design-round/scripts/check-measure.py <page> [--date <the round's date>]`. It renders both ends of each width range the page's breakpoints make, and counts what each closed `<details>` holds too. Its report prints the day it showed the page on; give every later run on the same page that day with `--date`, or a page that reads today's date may count different text. Where the dispatch gives a device range, a width outside it is no finding. Report the range it prints for each width; it judges against its default range, 45–75; run it again for each role the page sets with `--max`, and `--min` where the role has a floor, from the range `vault.line-length` gives it, and each line it lists outside that role's range is a finding. Where it names a stylesheet it could not read, it exits 6 and the lens is unjudged, not skipped: take that sheet's `@media` widths from its address or the build's source, and run it again with `--widths` set to both sides of each; where you cannot, report the lens as unjudged, never as a pass. On a screenshot, count three full lines of body text by hand at each width you have. Skip this lens, and say so, for an asset with no running text, or where the script finds no full line of running text.

## 3. No change for the sake of change

This section decides which edits you recommend, never which faults you report: a fault with no edit to recommend is still listed, with its severity (§4).

**An edit needs a real deficiency that you can defend.** For every recommendation, name the deficiency it removes in plain user terms. Write *"the price is read first, so the score never anchors the comparison"*, not *"this would be more balanced"*. If you cannot finish that sentence, drop the recommendation. Do not soften it.

**Every recommendation names who would object, and why, in the asset's real context**: the visitor to that page, the reader of that slot. *"A guest choosing a room cannot see the bed in its only photo"* names one; *"the logo sits off-centre"* names none until you say whom it bothers. Recommend no edit where no one would object, or to a trait every good example of its kind shares: a conference photo shows a lanyard, a dorm photo shows other beds.

- **A project rule is not a deficiency to design around.** Point at the project's rules file and move on.
- **Consistency with an existing surface beats a local improvement.**

## 4. Report

One report, in this order, under the `Judged as` line where the verdict is in place (§5):

1. **What you saw**: each candidate's renders, each marked seen (§0), and the path of the look's list where it went to a file (§0a).
2. **The project's gate**: PASS, or every breach with its file and line. Where the project has no gate, write "no gate". Then **the craft gate**, question by question, by id, or in a design round "answered by the gate check".
3. **The function walk** (§0b): the candidate you liked most, then each candidate's rows, faults and FIT RISKs.
4. **The vendored critique** as it delivered it, unedited and with its own score, or in a design round as you merged its two reports (§1), then the audit the same way; or the line saying design mode is off.
5. **The added lenses**: Gestalt, motion by its kind, conversion and trust, tone, SEO and measure, each named and each answered.
6. **The binding constraints** (§2): `Yes` or `No` on its own line, then for a Yes each constraint, the brief line it blocks and the evidence, and for a No one line saying why; or "none given".
7. **Every fault**, once each, coarse to fine: the look's, then those the check added, each with where it is, its severity and the id of any rule that covers it. Name each fault from the look you dropped, and what showed you were wrong.
8. **Recommendations** (§3), each with the fault it mends and the deficiency it removes. Write "none" where the honest answer is none.
9. **Build notes**: problems found outside the tests in scope (§0), or "none".

Tag every breach, finding and recommendation with impeccable's severity: P0 blocking (the asset cannot do its job), P1 major (it does it with real difficulty, confusion or a wrong impression), P2 minor (a workaround exists, or few would notice), P3 polish. A breach of the project's gate or the craft gate is P0. A candidate showing what a House DNA `never` line names, where neither the brief nor the project's rules file asks for it, is reported at P2 at most and never fails a gate or decides a pick (design-vault#173); the DNA's fabricated-proof line is judged by `vault.proof` instead. Where the project's rules file bans the same thing itself, its rule and its severity hold (design-vault#121 b7).

Save every screenshot, sample and script output the report rests on as a file, and name each path in the report, so the building session can commit them beside it.

Then give the **review strip** the round record carries, as three lines:
- the project's gate and the craft gate, each PASS or FAIL with its breach count ("no gate" where the project has none);
- the critique's score, and the audit's where it ran;
- the top finding in one line.

In a design round of more than one candidate, end with **your leader**: the one candidate you would take forward among those that pass the project's gate and the craft gate and have no P0 from the function walk, with one line of reason, and the runner-up you weighed it against, with why it lost; or "none" where no candidate does.

## 5. A client asset, judged in place

**The `Judged as` line.** Every in-place verdict opens with `Judged as: <asset> in <slot, page, audience>, for <the question asked>.` Judge only against that line. Research, scores or a rubric made for another slot or question is input, never the verdict: write your verdict from the asset in place before you open it, then use it to check a fact, never to add a fault. A score made for another slot backs a point only where the line says so (design-vault#106, design-vault#89 S1, S7). Run the gates and lenses above as far as they bear on that question, and name each one you skip.

**A fresh render.** A verdict on a live page cites slices of that page taken in this session: `python3 ${CLAUDE_PLUGIN_ROOT}/skills/design-round/scripts/page-slices.py <url> --device <WxH> [--device <WxH>]… --out <dir> [--date <the round's date>]`, at the reader's windows where [the Devices line](../design-round/SKILL.md#the-devices-line)'s sources give them, otherwise `1920x945` and `390x664`: windows, not screens (design-vault#197, design-vault#237). Before the verdict or its critic, confirm the slices show [the page asked for](#0-a-fresh-critic). Judge every item a visitor sees on every slice, file quality included.

**A questioned rule.** When the founder questions an output a rule produced, re-check the rule against its source and context, not only the remedy (design-vault#89 S4).

**Two verdicts on one item** — a prose verdict and a score, or two critics: list where they disagree, and settle each before the founder sees either (design-vault#90 P15).

**An untested measure** — one checked only on the cases it was built from — never raises a confidence figure. Write "by eye" where the eye decides (design-vault#90 P3).

**Writing the verdict to the client.** The project's writing-to-the-client file, where it has one, wins over these:
- Answer only what was asked: no fix or question they did not ask for.
- Every verdict carries its reason, and a fault says why it matters to them. Never cut a reason to save length; cut a point instead.
- Name each item by where it sits on the page ("the photo at the top of the homepage", "top row, middle"), never by our ids, dates or events.
- Use the client's words for a fault, not the scoring words: "blurry", not "soft"; never a slot, criterion or score.
