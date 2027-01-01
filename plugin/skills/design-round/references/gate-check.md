# The gate check

design-round §4 answers every gate question this way (design-vault#170). `gate.js` is `${CLAUDE_PLUGIN_ROOT}/skills/design-round/scripts/gate.js`; §7 gives the answers files' form. `look.py`, beside it, is the settle critic's view tool (§4): `zoom`, `scrub`, `measure` and `pixels`, with `--hover`, `--click` and `--key` on `zoom` and `measure` for a state the page shows only once driven, and `--scheme dark` on `zoom`, `scrub` and `measure` for its dark theme. Everything this check writes goes in the round folder's `gate/`. In a round of one, each "reveal" below is [the look request](one-candidate.md#the-look-request), and §6's blind view does not apply.

## 1. The list

Declare the asset's class and facts, then join the vault's gate and the project's, the file the library records as `projects.<key>.gate`, where it has one:

`node gate.js list --asset <class> [--fact <fact>]… ${CLAUDE_PLUGIN_ROOT}/skills/design-critique/rules [<project gate>] > gate/list.txt`

Its clash section waits for the reveal (§6).

## 2. Script and code questions, once, before any critic

On every candidate, answer each question in the list's script and code section, once. A script question takes the script its record's `script` field names, run as [the craft gate](../../design-critique/references/craft-gate.md) or [rules.md](../../design-critique/rules.md#how-the-records-are-answered) says: its answer is that script's last run before the critics (design-round §1c). A script that exits 6 naming a web face that never loaded has answered nothing, and the candidate is at fault: make the face load or, where it cannot, name in its place the face the page should draw, then run the script again. <!-- ruling:R926-1 --> A code question is answered by reading the code. Keep each script's output and exit code in `<candidate>/`. Write every answer to `gate/answered.json`, keyed by candidate name: `pass`, `fail` or `cannot measure`, each with one line of evidence naming the output's path and exit code. A `fail` also carries `"fault"`: one line saying where the fault is and what is wrong, with no script, path or rule id in it, for the plain critic's matcher (§4a). A sweep's exit code answers no one record: take each record's answer from the run's own file, `layout.json`'s `answers`, `records` and `text` or `style.json`'s findings, and name the key. A `fail` is a fault (§5). `check-flow.py`'s exit 1 on interface moves alone is a pass (the craft gate). Where `vault.one-target` is on the list, its answer is the finish run of `parts-map.py <candidate page> --date <the round's date> --out <candidate>/parts`, and for `vault.load`, of `check-load.py <candidate page>`: for each, exit 0 is pass, 1 fail, any other cannot measure. Any `check-frames.py` exit but 0 or 1, its 6 for a page it cannot check among them, answers `vault.end-frame`, or `vault.drafts-kept` for that draft, `cannot measure`, as does a draft with no `hashes.json`.

Then make the critics' list:

`node gate.js list --asset <class> [--fact <fact>]… --look --answered gate/answered.json <gate files> > gate/look.txt`

**Over 20 look questions, passes of at most 20** (design-vault#225, #414). Where `gate/look.txt` has more than 20, it prints them cut into numbered passes: the function-and-role passes first, then the treatment-and-value passes, each in stage then area order, cut at a stage's edge or else an area's where it can. Each pass goes to its own fresh critic: every function-and-role pass runs §3's gate critic at once, each on `gate/look-<n>.txt`, made with `--pass <n>`, its files named `-<n>` before the extension (`gate/critic-a-<n>.json`, `gate/tally-<n>.txt`), then §4 and §5 over their faults; once their fixes land, make `gate/look.txt` again with the re-run `gate/answered.json` and run the treatment-and-value passes it prints the same way. A pass's number holds for the answers file it was listed with, so each `tally` takes the same `--pass` and `--answered` as its list. A treatment-and-value pass still runs where its fixes leave 20 questions or fewer. The other critics in §3 run once, not once a pass.

**The look renders** (design-vault#228). `look-renders.py`, beside `gate.js`, makes the renders two look questions name. Where `vault.contacts-look` is on `gate/look.txt`, run `python3 look-renders.py contacts <candidate page> --date <the round's date> --contact <name>=<selector>@<x>,<y>… --out <candidate>/look/contacts`, one `--contact` for each contact your `vault.contacts-code` answer lists, at the point where its two sides meet, in that element's own coordinates. Where `vault.curves-look` is on it, run `python3 look-renders.py bends <candidate page> --date <the round's date> --out <candidate>/look/bends`, and again on each SVG file the page draws through an `<img>` or a CSS `url()`. A curve CSS or a canvas draws has no path data: shoot its tightest bend by eye with `look.py zoom --scale 8`, at the `--width` and `--height` the bends report prints, into `<candidate>/look/by-eye/sheet-<k>.png`. For a web surface, run each once per device on the brief's Devices line, with `--width <W> --height <H>`, into `contacts-<W>x<H>` and `bends-<W>x<H>`. Exit 6 names what could not be rendered, a contact on no element or path data `check-curves.js` cannot read: fix it and run again. On a page that cannot be rendered frame by frame, exit 6 prints the route by hand, `look.py zoom` at the window it names, at each contact at `--scale` 1, 2 and 3, each shot magnified 4× with Pillow's `Image.NEAREST`, and at each bend at `--scale 8`; those show the settled page only, so say in the round record that its key frames went unshown. Where a candidate has no contact, or `bends` prints that the question does not apply, write one line saying so for the critics.

**The settled shots** (design-vault#613), for a question `check-frames.py` could not measure. Each is `python3 look.py zoom <page> --date <the round's date> --clip <box> --scale <n> --after <ms> --out <file>`, `--after` the motion brief's longest length plus 1000 ms, a guess, unmeasured, at how late a build starts after load, so the build has ended. For `vault.end-frame`, shoot the box of the element `check-frames.py last --at` named, as `look.py measure --at <a point inside it> --after <the same ms>` prints it, at `--scale` 1 and 4, into `<candidate>/look/settled/end-<n>x.png`, and the mark and wordmark SVGs `check-frames.py last` was given, drawn as it draws them: write `<candidate>/look/settled/asset.html`, each SVG as an `<img>` placed over that box on the ground behind it, and shoot it with the same clip and scales into `asset-<n>x.png`. For `vault.drafts-kept`, shoot each such draft's first screen, `--clip 0,0,1920,633 --scale 1`, `--date` the date its own round record names where it names one, into `<candidate>/look/settled/<draft>.png`, beside the `settled.png` its round kept (design-round's "Where candidates live"); for a draft whose round kept none, tell the critics so, and they answer Unsure. A still shows the settled page only, so the round record says the frames before it went unshown.

## 3. The dispatches

Dispatch every critic at once. The gate critics and the plain critic are confined children that a script runs; each other is a fresh subagent, on design-round §4's critics' model. Each but the plain one is given what design-round §4 gives a critic: the brief, the brief delta, this round's candidates only, the stand-in list. No critic sees another's answers.

**The page's slices** (design-round §4). On a web surface, every critic below, impeccable's two assessments included, gets each candidate's slices, and the dispatch lists the devices and each candidate's slice count at each. A critic that opens the page opens it at those windows.

**The reduced version's slices.** On a web surface with motion, make each candidate's `slices-reduced/` (design-round §4). Only the whole-page and plain critics get them: `gate/whole-page.md` lists each image under its `slices.json`'s `show` as the reduced version of the page, to answer `vault.reduced-motion`.

**What the gate critic is asked.** Its look questions are those whose answer rests on a file or state the whole-page critic is not shown, or is needed part by part: the records answered by `look`. <!-- ruling:R1014-1 -->

**The gate critic's examples** (design-vault#193): run `node ~/design-vault/critic-examples.js --project <key> --asset <class> --brief <brief file> > gate/critic-examples.txt`. Where it exits 0 and the file comes out empty there are none; on any other exit, fix what it names and run it again.

**One gate critic a pass.** <!-- ruling:R963-1 --> It sees only its own folder (design-vault#962). Before the script runs, write these into the round folder:

- `gate/plain-round.json`, as the plain critic below takes it.
- `gate/gate-round.json`, whose form `python3 ~/design-vault/gate-critics.py --help` prints: the brief, the brief delta, design-round §4's motion kinds, the copy bans, the project's rules files, the examples as `critic-examples.js` printed them, each candidate's page, the round's date ([design-round §1c](../SKILL.md#1c-the-building-session)), under `not_made` each question whose input a candidate has nothing for, with §2's line saying why, and under `by_hand` each question on something the stills and the page's markup at load cannot show: a form, dialog, time limit or shake control that a script makes or the markup does not mark as one, a sheet's resting heights, or, for a project's own question, a motion `contact-sheet.py` refuses.
- `<candidate>/exempt.txt`, where `vault.chart-carried` is on the list: each candidate's exempt chart marks from its `access.json`, subject and detail as written, being every `exempt` entry of the `vault.chart-contrast` answer and each of the `vault.theme-contrast` answer whose detail ends `(vault.chart-contrast)`, or `none`.
- `<candidate>/hidden-text.txt`, where `vault.text-spacing-reveal` is on the list: each text `check-layout.py --text spacing` lists for it, or `none`.
- `<candidate>/shots/`, on a page with states its slices do not show (a menu open, a step done, a fold open, an error): a shot of each at the brief's devices, listed in `gate/plain-round.json`.
- `<candidate>/look/settled/`, where §2 made settled shots: each `end-*.png` and `asset-*.png`, and each draft's settled shot beside the one its round kept, the tag in its name.

Then, in the background beside the other dispatches, once for each pass: `python3 ~/design-vault/gate-critics.py <round folder> --pass <n>`, with no `--pass` where the list is one pass. It makes each page's markup facts and state shots, gives the critic what the pass's questions need, and exits 1 before it runs where an input is missing, naming it: make it, or give the reason under `not_made`, and run it again. It writes `gate/critic-a-<n>.json`. A candidate whose own sheets pass 30 has `contacts` run again with `--times 0,end`, and the round record names the key frames that went unshown.

**A question that needs the page driven stays with a subagent.** <!-- ruling:R963-1 --> The script writes to `gate/hand-<n>.txt` each question on a sign-in, form, dialog, time limit or shake control a page has, each `by_hand` names, and each its table of inputs does not hold, such as a script question no script could measure. Dispatch one fresh subagent on it, given [the gate critic's prompt](gate-critic-prompt.md), the inputs it names by their paths, the candidate's page to open, `gate/critic-examples.txt`, and its answers path, `gate/critic-a-<n>-hand.json`. Comma-join it with the confined critic's file in the tally (§4).

**impeccable's two assessments**, where the round runs impeccable (design-round §0). `impeccable critique` requires its Assessment A (the design review) and Assessment B (the detector and browser evidence) to run as isolated subagents. For each candidate, dispatch two fresh subagents at once, neither seeing the other's output: one runs Assessment A and one Assessment B, each as the pinned impeccable's `reference/critique.md` gives it under its own heading, on the candidate's page at the brief's devices, and writes what that heading says to return, with the Write tool, to `<candidate>/impeccable/a.md` or `b.md`. A hook writes the subagent's id beside it, in `a.id` or `b.id`; where one is missing, dispatch a fresh assessment. Neither gets the brief's critic examples or another critic's report. Give the whole-page critic both reports and both `.id` files, typing no id into its dispatch. `git commit` is refused while a merged report lacks either assessment report or its Method line holds anything but two ids, matching the `.id` files where they are there.

**Assessment B's detector** (design-vault#838): B's dispatch replaces critique.md's CLI scan and overlay flow, forbids B to start `live-server` or any other server, and gives this command, run once per candidate at each of the brief's devices:

```
python3 ${CLAUDE_PLUGIN_ROOT}/skills/design-round/scripts/detect-page.py --impeccable "<impeccable's skill base>" --viewport <width>x<height> "<the candidate's page>"
```

The page is the candidate's preview link where it is served, else its file's path. Its JSON is B's browser finding, at the page as it loads, and is read at exit 0 too, which can carry advisories; exit 2 means primary findings, and exit 1 that the page was not scanned, which B reports with the reason. Never run impeccable's `detect` on a file's path instead: that static scan can miss a page's custom properties and report contrast against white.

**One whole-page critic** looks first, then runs design-critique without its gates (design-vault#941). <!-- ruling:R964-1 --> Its dispatch opens with the two passes in [design-critique §0a](../../design-critique/SKILL.md#0a-the-look-before-any-rule), pasted as they stand, then gives the brief, the brief delta, the candidates' images and slice counts, each moving candidate's contact sheets (`<candidate>/sheet/`, [design-round §4](../SKILL.md#4-judging) makes them), the stand-in list, and `gate/look.md` as the path for its list (`gate/look-recheck-<n>.md` on a re-check). Everything else it is owed (the asset class and facts; on a page, the round's date, the device range and each candidate's `parts/parts.json`; tone lines, motion kinds, for brand art the ruled palette with its hex values and any headline area's place and cap height, copy bans, the binding constraints, the DNA line, the Client values, a project gate, impeccable's reports) goes in `gate/whole-page.md`, which the dispatch says to open only once the list is written. When it reports, read its list beside the report: where the file is missing or empty, or a fault in it is neither reported nor named as dropped, or the report's binding-constraints line is missing, dispatch a fresh one. A Yes on that line takes [a constraint that blocks the tone](../SKILL.md#a-constraint-that-blocks-the-tone). Until design-round §4's "Re-checks stop" ends the fixes, land what the report recommends, and mend every fault it lists, recommended or not, save a clash (§5). <!-- ruling:R1016-1 --> It merges impeccable's two assessments into its critique (design-critique §1), runs impeccable's audit and the lenses, and, in a round of more than one candidate, names its leader, by design-critique §4's bar, and the runner-up it beat. Where its leader keeps a fault after §5, its runner-up leads if it has none, or else the round has no critic leader; the reveal says which. It is asked the same clash question, and its report quotes both rules of each clash it names.

**A critic that stopped** on [a page not asked for](../../design-critique/SKILL.md#0-a-fresh-critic) takes that section's way on: dispatch no fresh critic on the same images, whatever its report lacks.

**The findings file.** The whole-page critic's dispatch also asks for every fault in the report, the minor ones included, as JSON: `{ "findings": { <candidate>: [{ "where", "fault", "severity": "P0" | "P1" | "P2" | "P3" }] } }`, with an empty list for a candidate with none. The critic writes it to `gate/whole-page-findings.json`, on this first pass only.

**One plain critic a candidate** (design-vault#943), on its first critic pass and never on a re-check. A script runs it, not a subagent. Write `gate/plain-round.json`, whose form `python3 ~/design-vault/plain-critic.py --help` prints: `brief` is two lines, what the asset is, then who uses it and on what screen, with no rule, direction or ticket in it; each candidate lists every image the whole-page critic gets, each `slices.json` standing for its folder's images, and where `slices-reduced/` is among them, `brief`'s first line says its images show the page as a reduced-motion visitor sees it. Then, in the background beside the other dispatches: `python3 ~/design-vault/plain-critic.py run <round folder>`. With no vault on this machine, clone `lucmoseley/design-vault` to `~/design-vault` first.

## 4. The tally

`node gate.js tally --asset <class> [--fact <fact>]… --answered gate/answered.json --critic gate/critic-a.json [--parts <candidate>=<candidate>/parts/parts.json]… <gate files> > gate/tally.txt`, with one `--parts` for each candidate where `vault.affordance` is on the list. A hand file (§3) is comma-joined to the one `--critic`: `--critic gate/critic-a-1.json,gate/critic-a-1-hand.json`.

Exit 1 means an answers file breaks the form, each fault printed. Fix your own. Delete a confined critic's and run §3's script again; for a subagent's, dispatch a fresh one in its place. Each candidate's question comes out as:

- **pass**: the critic's Yes, or a script or code pass; any minor case prints under it;
- **fault**: a script or code fail; fix it (§5);
- **overruled**: a miss on a vault question that a recorded answer keeps the project's rule against ([rules.md](../../design-critique/rules.md), `source`); nothing to fix or settle;
- **for a settle critic**: the critic's No or Unsure. <!-- ruling:R963-1 -->

While any question or part is for a settle critic, the tally prints its report and exits 3.

**The settle step** (design-vault#169 Q1 (A)). For each question for a settle critic, dispatch one fresh critic, all at once, given only that question's wording, the candidate, the gate critic's answer and evidence from `gate/tally.txt`, the candidate's slices, `look.py` and, for `vault.chart-carried`, the candidate's `exempt.txt`. Where the whole-page critic's function walk finds a P0 under a function question the tally passes, that question gets a settle critic too, with the walk's row beside the critic's answer. The prompt:

> Settle this one question for this candidate by looking closer: zoom, scrub or measure with look.py, never by weighing the answer you were given. Reach a hovered, opened or focused state with `--hover <selector>`, `--click <selector>` and `--key <key>` on its zoom and measure, run in the order given, and the dark theme with `--scheme dark`. Answer Yes, No or Unsure with one line of evidence naming what you zoomed, scrubbed or measured, and where. Answer Unsure only where looking closer still cannot settle it. Write `{ "answers": { <candidate>: { <question id>: { "answer", "evidence" } } } }` to `<path>`.

On a page, the prompt goes on `Pass --date <the round's date> to every look.py call.` Where the question judges motion, it ends `Pass --width <W> --height <H> to every look.py call.`, naming the motion window design-round §4 gives (1920x945 unless the project records its own). For any other question on a web surface, it ends `Pass --width <W> --height <H> to every look.py zoom and measure call, for each device in turn: <the devices>. Yes only where it holds at every one.`

Under `vault.affordance`, each part whose look disagrees with the parts map, and each Unsure part, is for a settle critic: it answers each, and `unlisted` where the gate critic named a part off the key, as §7 gives. A look that agrees with the map passes. <!-- ruling:R963-1 --> Each writes `gate/settle-<n>.json`. Then run the tally again with one `--settle gate/settle-<n>.json` for each, into `gate/tally.txt`: Yes passes, No is a fault, and only Unsure goes to the founder. Keep the `For the round log:` line this tally prints, for design-round §3 step 5; over several passes, add their counts together. <!-- ruling:R963-1 -->

## 4a. What only the plain critic found

Once every critic of the first pass has answered, §2's later passes and the settle critics included:

1. **Match.** `python3 ~/design-vault/plain-critic.py match <round folder>` writes the faults only the plain critic named to `gate/plain-only.json`: those its grouping leaves with no vault finding and no vault finding names in full. Never decide a match yourself, or edit what it wrote but for each `outcome`.
2. **Fix or decline each one in this round**, as any other critic's finding.
3. **Give each its `outcome`** in `gate/plain-only.json` after design-round §4's last edit: `fixed`; `not-there`, where the page does not show it; or `declined`, for any other reason, one left open included. A `declined` one also takes its row by [design-round §4](../SKILL.md#4-judging).
4. **Log.** In [a worktree of the vault](../SKILL.md#the-vaults-logs), `python3 plain-critic.py log <round folder>` adds one row a candidate to `data/plain-critic-log.jsonl`, also where nothing was plain-only. Commit it and land it there; the round record need not wait for the landing. It prints the round-record line for [the round record](../SKILL.md#the-round-record).
5. **Report each `VAULT FAILURE` line it prints**: comment it, with the round's ticket and the report's link, on the open `lucmoseley/design-vault-tracker` ticket titled "Faults only the plain critic finds in rounds", and file that ticket where none is open.

## 5. Fix and re-check

Fix each fault. **A clash a critic names is never fixed by the building session**, however plain the fix looks: it goes to the reveal, save [a constraint that blocks the tone](../SKILL.md#a-constraint-that-blocks-the-tone).

**Keep the before renders** (design-vault#320). Before a pass's first fix, copy `gate/answered.json` to `gate/before-<n>.json`, `<n>` counting the re-checks, and, for each candidate the pass fixes, every folder of renders §3's critics got, and any `exempt.txt`, into `<candidate>/before-<n>/`. After each fix, re-run that candidate's code questions and the script questions whose scripts the finish list `--since` the fix's base commit names (design-round §1c step 4), and update `gate/answered.json`. A script or code fault is gone only where its re-run passes.

**Then the by-eye edit** (design-round §1c step 5), once for each re-check, on each candidate this pass fixed that step 5 gives one. It waits only for the fixes this re-check will judge, never for §2's later passes. After it, answer the code questions again and update `gate/answered.json`.

Where the candidate has an `exempt.txt`, write that again from the last re-run. Then make each of its renders again, into its own folder, as it was first made, the round's date included:

- `layout/`, by the sweep (design-round §4);
- `slices/`, by `page-slices.py`, at the same devices, and `slices-reduced/`, by `page-slices.py --reduced-motion`;
- `sheet/`, by `contact-sheet.py`;
- `shots/`, each of §3's state shots again, and `hidden-text.txt`, from the re-run `check-layout.py --text spacing`;
- `facts/`, or `facts-<n>/` by the pass that asked, by `critic-facts.py <page> --date <the round's date> --out <candidate>/facts-<n>`;
- `parts/`, by `parts-map.py`;
- `look/`, by `look-renders.py`, its `--contact` points from the re-run `vault.contacts-code` answer, and by §2's by-eye zooms and settled shots.

Where the fix added or removed a part, mend `not_made` and `by_hand` in `gate/gate-round.json` before §3's script runs again.

**Three fresh critics re-check** (design-vault#193). Once a pass's fixes and by-eye edits land, run `python3 ~/design-vault/gate-critics.py <round folder> --recheck <n> --fault <candidate>:<id>…`, one `--fault` for each fault fixed. Three confined children answer at once, each getting every fixed candidate before and after, and each writes `gate/recheck-<n>-a.json`, `-b` or `-c` (§7).

**A fault that needs the page driven stays with a subagent.** The script writes each to `gate/hand-recheck-<n>.txt`, its name too taking `-again` below. Dispatch three fresh subagents on it, each given the file, the candidate's page to open before the fix (from the fix's base commit) and after, and its answers path, `gate/recheck-<n>-a-hand.json`, `-b` or `-c`, answering only those faults. Comma-join each with its letter's file: `--critic gate/recheck-<n>-a.json,gate/recheck-<n>-a-hand.json`.

A `vault.affordance` fault also takes `--note <file>`: that fault's lines from `gate/tally.txt`, then one line for each part a `hidden`, `false`, `dead` or off-the-key line names, and each part only on the new key: whether a visitor can act on it now, which you read from both parts maps, matching parts by text and place.

Then:

`node gate.js recheck --asset <class> [--fact <fact>]… --before gate/before-<n>.json --answered gate/answered.json --fault <candidate>:<id>… --critic gate/recheck-<n>-a.json --critic gate/recheck-<n>-b.json --critic gate/recheck-<n>-c.json [--parts <candidate>=<candidate>/parts/parts.json --before-parts <candidate>=<candidate>/before-<n>/parts/parts.json]… <gate files> > gate/recheck-<n>.txt`, with one `--parts`, the re-run map, and one `--before-parts` for each fixed candidate where `vault.affordance` is on the list. A link the re-run map marks dead keeps a `vault.affordance` fault whatever the critics answer.

A split re-check answer goes to a settle critic as in §4, given both renders, and the recheck runs again with each `--settle gate/recheck-<n>-settle-<m>.json`. A fault clears only on Yes to both its questions, three Yes or a settle critic's, or on its re-run's pass and Yes to `others`, and only where no script or code question that passed in `gate/before-<n>.json` fails now and, for a fault but `vault.affordance`'s, no link is dead in the re-run parts map that was not in `<candidate>/before-<n>/parts/parts.json`. Exit 1 is a broken file, as in §4. Every other fault prints `stop, for the reveal or the look request` with the stop signals it met.

**A question the by-eye edit made worse, not a fix, is no stop signal**, though `recheck` prints it as one. Undo that part of the edit and commit, re-run and make the renders again as after a fix, then run this re-check's critics once more with `--again`, outside the count: `<n>` stays, and each new file's name adds `-again`, such as `gate/recheck-<n>-again-a.json`.

**Stop fixing a fault on the first stop signal.** The fault goes to the reveal:

1. the fix breaks another question: No to `others`, a script or code question that passed now fails, or, for a fault but `vault.affordance`'s, a link the re-run parts map marks dead was not dead before;
2. the same question fails again after a fix aimed at it: its re-run fails, or No that it is gone;
3. the critics split on either question and the settle critic is Unsure;
4. a clash is named that quotes the rule the fault breaks.

**design-round §4's "Re-checks stop" rule still bounds the loop.** Every gate fault is a P0, save one a stop signal has sent to the reveal. The whole-page critic's findings are fixed and re-checked as design-round §4 says, on the same count.

## 5a. A fault he named

**Before he is shown a page again, a blind reader is asked whether each fault he named in it is gone** (design-vault#1013), in a round, after the look request or after his yes. Run it after the candidate's last edit ([design-round §4](../SKILL.md#4-judging)), on every candidate he will be shown that was built from a page he named a fault on.

Write `gate/named.json` beside `gate/plain-round.json`; `python3 ~/design-vault/gate-critics.py --help` prints its form. `fault` states the fault with nothing about who raised it. `before` is the folder with the renders of the page he saw, such as the last round's candidate, which this reader sees though no critic of the round does; where the fix edits that same candidate, copy its renders to `<candidate>/named-before/` before the first fix. A spacing fault, such as cramped or too spread out, gives the opposite fault in `opposite`; any other gives null. Make the candidate's renders again as §5 lists, then run `python3 ~/design-vault/gate-critics.py <round folder> --named 1`.

A fault it reads as not confirmed gone is fixed again, with §5's script and code re-runs and new renders and no critic pass, then checked with `--named 2`, and after one more fix `--named 3`. A fault still not confirmed then is fixed no more: he is shown the page with that fault, in his words, after `Not confirmed gone:`.

## 6. The blind view and the reveal

**The blind view** carries two things from this check: each fault §5a did not confirm gone, and that a candidate with a fault left after §5 keeps the `can't lead: fails <gate>` tag of design-round §3 step 2. `<gate>` is the vault gate or the project's gate, whichever owns a question it fails. No settle critic's question, Unsure, clash, tally or count reaches the founder before his pick, save [a constraint that blocks the tone](../SKILL.md#a-constraint-that-blocks-the-tone).

**At the reveal** (design-round §3 step 4), the round record gives these beside the gate each belongs to, under the question's number and id:

- each fault left, with its register row's id ([design-round §4](../SKILL.md#4-judging)), why it was not fixed and the stop signal or the cap that ended its fixing;
- each founder question, with every critic's answer and evidence, the settle critic's included, from `gate/tally.txt` or `gate/recheck-<n>.txt`;
- each minor case the tally reports, which the round does not fix;
- each clash a critic named, the whole-page critic's included, quoting both rules; a clash that touches no question on the list goes under the gate list as a whole;
- each clash in `gate/list.txt`, settled by precedence or for the founder, with the evidence it prints.

**Record his answer to each clash `gate/list.txt` put to him with its evidence, the turn he gives it**, in the project's gate file. An answer that keeps the project's rule, his or the client's, goes in that question's `source` as [rules.md](../../design-critique/rules.md) gives it; one that drops it changes or deletes the question.

The review strip's first line gives each gate's PASS or FAIL with its fault count, and how many questions are for the founder.

## 7. The answers files

Every answers file is JSON, `{ "answers": { <candidate>: { <question id>: { "answer", "evidence" } } } }`. The building session's answers are `pass`, `fail` or `cannot measure`. A gate critic's are `yes`, `no` or `unsure`, and its file adds `"clashes": [{ "candidate": <name or null>, "quotes": [<rule>, <rule>] }]`, empty where it named none.

A gate critic's answer to `vault.affordance` is `{ "parts": { <part id>: { "answer", "evidence" } }, "unlisted": [<a part off the key that looks actable>] }`: one Yes, No or Unsure for each part on the candidate's parts map, `parts.json` from parts-map.py, given to the tally as `--parts <candidate>=<file>`.

A re-check critic's file is `{ "answers": { <candidate>: { <fault id>: { "answer", "evidence" }, "others": { "answer", "evidence" } } } }`, answered Yes, No or Unsure. Yes to a fault id says the fault is gone; Yes to `others` says the change left every other question on the critics' list no worse. It answers each fault id whose re-run cannot measure it, or that is a look question, and `others` for each candidate fixed; nothing else.

A settle critic's file is the gate critic's form with no clashes, answering only the questions sent to it: Yes passes, No is a fault, Unsure goes to the founder. Under `vault.affordance` it answers each part sent to it under `parts`, and, where a critic named a part off the key, `"unlisted": { "answer", "evidence" }` to "Does any part off the key look as if a visitor can act on it?", where Yes is a false part. A tally's settle file may also answer a look question its critic passed. Once any `--settle` is given, every question and part sent to a settle critic must be answered.

`gate.js` exits 0 when every file passes (`list` with clashes too, `tally` and `recheck` whatever their verdicts, save a tally still awaiting a settle critic, which exits 3), 1 with one or more faults, each printed as file:line, or file: for an answers file, and 2 on bad usage or an unreadable file.
