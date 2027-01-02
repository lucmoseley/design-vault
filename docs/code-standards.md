# Code standards — design-vault's local file

This repo's own choices beside the workflow-core plugin's standards base, `docs/code-standards-base.md` under the plugin root (workflow-core#947).

## Route rows and risk paths

| Path | Code kind |
|---|---|
| `app.js` | library, composition root: the library page's entry point, which loads the library by `fetch` or a script tag, keeps the selection, project and preferences in `localStorage`, writes the clipboard and the address bar, and hands what to show and copy to `view.js` and `search.js` (#381) |
| `specimens.js` | library: the style guide's static specimen table |
| `search.js` | library: the search box's rule, shared by the page and its tests (#27, #42) |
| `view.js` | library: what the page shows and copies, shared by the page and its tests (#84) |
| `server.py` | program: the read-only local server |
| `ledger-stop-numbers.py` | program: the coverage ledger's stop numbers per area, run by hand at a re-scan (#352) |
| `data/vault-data.js` | library: a static data table derived from `data/gallery.json` and `data/styles.json` by `node bundle.js`, so a fault in it is fixed in `bundle.js` (#32) |
| `plugin/review-page/review.js` | library: the shared review page's logic: checking the data file and the feedback boxes (#120) |
| `plugin/hooks/round-record.mts` | library: what the two round-record hooks share (#986) |
| `git-read.js` | library: git run for the programs that judge a commit from the index or HEAD, under one read cap (#141) |
| `repo-markdown.js` | library: the one parser of a project's `<path> in <owner>/<repo>` file reference, for validate.js and ledger-upkeep.js (#569) |
| `log-gate.js` | library: what the round, corrections, plain-critic and calibration logs' gates share, reading a log from git and their command line; the row reader, round-tag patterns, shape checks and strict flag parser the calibration scripts and critic examples use (#166, #168, #556) |
| `plugin/skills/design-project/scripts/colour_space.py` | library: the colour maths every check shares (#644) |
| `plugin/skills/design-round/scripts/access-pixels.py` | library: the pixel maths check-access.py measures its screenshots with, and the choice of a text's worst reading over the points an endless loop is held at (#198, #772) |
| `plugin/skills/design-round/scripts/box-edge.py` | library: whether a box's own paint shows its left edge on the rendered page, for check-layout.py's text-edge check (#937) |
| `plugin/skills/design-round/scripts/access-answers.py` | library: check-access.py's questions, and how each width's findings merge into one answer per question (#214) |
| `plugin/skills/design-round/scripts/access-keys.py` | library: check-access.py's keyboard and focus questions read from its Tab walk and from keys and mouse presses on a page of their own (#315) |
| `plugin/skills/design-round/scripts/access-pointer.py` | library: check-access.py's --pointer question, read from pages it opens under each pointer in the browser it is handed (#317) |
| `plugin/skills/design-round/scripts/access-schemes.py` | library: check-access.py's --schemes questions: the dark palette, the answer to more contrast, and what still shows under forced colours (#938) |
| `plugin/skills/design-round/scripts/access-offview.py` | library: the off-view reading check-access.py, access-contrast.py and access-schemes.py share: stepping the scrollers, putting them back, and reporting what was not reached (#1129) |
| `plugin/skills/design-round/scripts/access-page.py` | library: the page-side prelude the access checks send before their own page code — the constants declared to the page and the helpers in CUE_JS, and the hold that stills every endless loop at each phase (#641, #772) |
| `plugin/skills/design-round/scripts/access-boxes.py` | library: the boxes of generated `::before` and `::after` content, read from Chromium's DevTools for check-access.py's contrast question and access-schemes.py's icons (#189) |
| `plugin/skills/design-round/scripts/access-contrast.py` | library: check-access.py's contrast questions past text and field edges, with their table's parser (#316) |
| `plugin/skills/design-round/scripts/text-checks.py` | library: check-text.py's checks, its table and word lists, and how each load's findings merge into one answer per record, split out so its tests call what the program calls (#314) |
| `plugin/skills/design-round/scripts/fail_open.py` | library: the core's `fail_open` and `expected` reporters, held in the plugin, which ships without the core (#380) |
| `scripts/lib/fail_open.py` | library: the core's `fail_open` reporter, written by the migration walk beside `scripts/browse.py`, which imports it (#862) |
| `plugin/skills/design-round/scripts/crash_exit.py` | library: every check-*.py's guard, set before anything it imports or loads, which exits 2 with its traceback on stderr for an exception the check does not handle, and 3 naming the install line for a package `requirements.txt` pins that is missing or broken (#543, #649); also what Playwright raises once a page's renderer dies, for `runner.py` and `test/child.py` (#984) |
| `plugin/skills/design-round/scripts/browser_room.py` | library: restarts a hand-run script once through workflow-core's `queue-run.js --browser`, before it opens a browser or prints, so the run waits for memory; it runs at once where the launcher started it, under `test/all.sh`, and, saying so on stderr, where the working folder's project has no launcher that takes `--browser` (#923) |
| `plugin/skills/design-round/scripts/siblings.py` | library: loads a design-round script's siblings once per process, cached by real path, so every caller shares one copy of each error class (#558); holds numpy to one thread, so each program imports it before numpy or scipy (#974) |
| `plugin/skills/design-round/scripts/progress.py` | library: the one stderr line a design-round check prints per unit of work it finishes (#834) |
| `plugin/skills/design-round/scripts/rule-table.py` | library: the rule tables' line reader, `ID \| CHECK [\| VALUE]` grammar and per-record answers, for the family scripts (#413) |
| `plugin/skills/design-round/scripts/answers-file.py` | library: the family scripts' answers file, cleared with the earlier run's other output before the browser starts and written `url` and `run_at` first after it (#594) |
| `plugin/skills/design-round/scripts/probe.py` | program: runs one table, reading a page's DOM and computed style against it at check-layout.py's widths, one finding per record id; also a library that reads a table for the family scripts (#300) |
| `plugin/skills/design-round/scripts/layout-records.py` | library: the record checks check-layout.py --records runs at each width and on its own loads, and how the sweep's widths give each record one answer, its values read from `check-layout.table` (#311) |
| `plugin/skills/design-round/scripts/layout-loads.py` | library: the --records checks check-layout.py runs in views of their own (a short window, a notched phone, right to left) or across the sweep's widths (the main container's width) (#795) |
| `plugin/skills/design-round/scripts/layout-spacing.py` | library: check-layout.py's --records checks of a page's spaces, padding, gutters, side margins, columns and translated words (#957) |
| `plugin/skills/design-round/scripts/page-icons.py` | library: which of a page's elements are interface icons, how large and with what shapes each is drawn, and the text beside it, for check-dom.py, and for check-layout.py's checks that icons grow with their labels and sit evenly in their buttons and badges (#947) |
| `plugin/skills/design-round/scripts/motion-access.py` | library: the probes and faults of check-flow.py's still-base, loop and entrance records, and the scroll through a page they share (#945) |
| `plugin/skills/design-round/scripts/motion-records.py` | library: the record checks check-flow.py --records runs, the probes it injects and how each record's checks give it one answer, its values read from `check-flow.table` (#318) |
| `plugin/skills/design-round/scripts/type-sizes.py` | library: reads the size, weight and place of the text a page draws, and judges the `type sizes` lines of check-style.py's table; gives check-cross.py each page's and slide's body size (#795) |
| `plugin/skills/design-round/scripts/check-cross.py` | program: answers the records that compare pages, its values read from `check-cross.table`; also a library that opens every page of a site and walks each flow (#306) |
| `plugin/skills/design-round/scripts/check-dom.py` | program: answers the records on counts, attributes, presence and head tags, its values read from `check-dom.table`; also a library that loads a page and writes the DOM facts probe.py has no read for onto it (#310) |
| `plugin/skills/design-round/scripts/check-load.py` | program: answers the records on the font, image, stylesheet and script files a page fetches, on the space its images and videos reserve and on the bytes it transfers, its values read from `check-load.table`, and times LCP, layout shift and input delay; also a library that loads a page once and reads every such file (#170, #313) |
| `plugin/skills/design-round/scripts/shift-window.py` | library: the largest session window of a page's layout shifts, for check-load.py (#804) |
| `plugin/skills/design-round/scripts/sheets.py` | library: parses a stylesheet from another site whose rules a page script may not read, and each sheet it imports, with the browser's own CSS parser, fetching any whose body the caller does not hold, for check-load.py's @font-face rules and check-measure.py's breakpoints (#687); gives probe.py the text of a file page's linked sheet (#850); reads every sheet a page holds through DevTools, for check-state.py and conditions.py's failed faces; adds a check's own rules to a page, whatever its style policy (#939) |
| `plugin/skills/design-round/scripts/font-file.py` | library: the font tables check-load.py reads (cmap, GSUB, GPOS, fvar, name, OS/2) from sfnt, WOFF and WOFF2 files, with no font library (#313) |
| `plugin/skills/design-round/scripts/spend-log.py` | library: reads a round's spend log and finds a candidate's line in it, for check-render.py and check-clip.py (#336) |
| `plugin/skills/design-round/scripts/check-markup.py` | program: answers the markup records `check-markup.table` maps to axe rule ids; also a library that runs the vendored axe-core in a page, for check-state.py's driven states too (#307, #312) |
| `plugin/skills/design-round/scripts/look-renders.py` | program: renders vault.contacts-look's and vault.curves-look's sheets; also a library of the contact crops check-seams.py measures (#228, #341) |
| `plugin/skills/design-round/scripts/critic-facts.py` | program: a page's markup facts and its controls' hover and focus shots, for gate critics with no browser; `gate-critics.py` runs it (#962) |
| `plugin/skills/design-round/scripts/check-state.py` | program: drives a page into the states a visitor reaches, by hover, press, keys, forms, overlays and the clock, and answers the records `check-state.table` maps to its checks (#312) |
| `plugin/skills/design-round/scripts/detect-page.py` | program: runs the pinned impeccable's browser detector on a candidate's path or preview link for Assessment B, and prints no findings where the page was not scanned (#838) |
| `plugin/skills/design-round/scripts/stepped.py` | library: plays a page for check-flow.py frame by frame on Chromium's virtual time, with the launch flags that needs, holds the script that moves a stopped clock on under a busy-wait, and is the one place a page's clock is set, for check-state.py and parts-map.py too (#1095, #1127, #1130) |
| `plugin/skills/design-round/scripts/runner.py` | library: launches Chromium for every design-round script, opens each forced-colours context in a second browser launched with them on, so a shot past the viewport keeps them (#984), draws a `font-display: optional` or `fallback` web face however late it loads (#865), shifts the date of every page a dated launch opens, leaving its timers and animation frames real, save where the caller steps the page's own clock from that date (#928), watches for a call that would never return, and maps each failure to exits 3 to 7 with its message (#640); owns the plugin's one pip install line, `PIP_INSTALL`, that every script's missing-package hint prints (#598) |
| `plugin/skills/design-round/scripts/proc_tree.py` | library: reads the process tree from /proc for runner.py's call watch (#741) |
| `plugin/skills/design-round/scripts/page-slices.py` | program: shoots a page as its reader scrolls it, one window-high slice after another at each device, for every critic (#778) |
| `plugin/skills/design-round/scripts/page-shot.py` | library: captures a page's full height, or a region of it, in tiles and stitches them, so a long page never runs Chromium out of memory (#836); retakes a screenshot Chromium refuses to capture (#136) |
| `plugin/skills/design-round/scripts/conditions.py` | library: the viewer the checks open pages as — the screen sizes, the device at a width, the load, the settle, and the width sweep with its gating rule and `--devices` and `--widths` options — and a page opened under forced colours, a colour scheme, print, a locale, right-to-left, a pointer type or blocked requests, takes each check's `--date` (#928), and refuses a page whose web face never loaded (#865), with the sweep's span read from `sweep-span.json`, which gate.js shares (#304, #643, #835); holds the length past which a page never ends, and the walk of a page's elements that enters its shadow roots, for page-slices.py and scroll-reveal.py (#929) |
| `plugin/skills/design-round/scripts/page-reading.py` | library: the JavaScript the checks run in a page to name an element, tell whether it is drawn or clipped, and watch its motion (#1000) |
| `plugin/skills/design-round/scripts/scroll-reveal.py` | library: scrolls a page that watches its scrolling through once, so what a scroll reveals is drawn when it is read, and opens, loads or scrolls a page for probe.py, check-style.py, the access, text and layout checks, check-dom.py, check-measure.py, parts-map.py and face-profile.py, returning with it the text the read still misses, and holds the rule by which such text stops a pass in check-layout.py, check-dom.py and parts-map.py (#929, #1034, #1052, #1068, #1076) |
| `plugin/skills/design-round/scripts/drive-overlay.py` | library: finds a page's menus, dialogs and popovers and opens and closes them by click, keyboard and Escape, for the family scripts (#303) |
| `plugin/skills/design-round/scripts/drive-details.py` | library: opens each closed `<details>` a person could, nested ones and `name` groups included, and puts them back, for check-measure.py (#870), check-access.py, parts-map.py and check-layout.py (#927); holds the test for what a closed one hides, for access-page.py and parts-map.py too (#869) |
| `plugin/skills/design-round/scripts/drive-form.py` | library: fills a form with valid or planted invalid values, submits it, and reads the page once it settles, for the family scripts (#302) |
| `plugin/skills/design-round/scripts/drive-pointer.py` | library: hovers, presses, clicks, drags and wheel-scrolls a page with the mouse and returns once it settles, taps one by touch, or at once from a drag told not to wait, and drops keyboard focus, for the family scripts (#301) |
| `plugin/skills/design-round/scripts/fall-motion.js` | library: the fall and settle maths fall.js prints, split out so its tests call what the program calls (#187) |
| `plugin/skills/design-round/scripts/higgsfield-client.js` | library, risk path: higgsfield.js's command line, settings and render client, split out so its tests call what the program calls (#187) |
| `plugin/skills/design-round/scripts/higgsfield-api.js` | library, risk path: the one request that carries the Higgsfield key, refused off api.higgsfield.ai, and its retry, for higgsfield-client.js (#588) |
| `plugin/skills/design-round/scripts/gate-form.js` | library: the gate question form gate.js reads and checks, and the asset vocabulary corrections-log.js and critic-examples.js share with it (#187) |
| `plugin/skills/design-round/scripts/pid-alive.mts` | library, risk path: whether a pid is alive, the core's `pidAlive` held in the plugin, which ships without the core, for higgsfield-client.js, plugin-deps.js and ingest.js (#1028) |
| `plugin/skills/design-round/scripts/change-kinds.js` | library: sorts a page's changes since a commit into the kinds of change each finish check reads, for gate.js's re-check list (#837) |
| `plugin/skills/design-round/scripts/check-flow.py` | program: measures whether a candidate's motion keeps one pace or jolts between long pauses (#60) |
| `plugin/skills/design-round/scripts/flow-pace.py` | library: the pace maths check-flow.py reports — its samples, morphs, pauses, jolts, jumps and speed steps, and when a page's status has settled — split out so its tests call what the program calls, with the thresholds it shares with fall-motion.js read from `flow-pace.json` (#556) |
| `plugin/skills/design-round/scripts/check-layout.py` | program: loads a page at every width for sideways scroll, cut-off text and overlaps (#78) |
| `plugin/skills/design-round/scripts/check-measure.py` | program: renders both ends of each width range a page's media queries set and reads its line lengths, those in a closed `<details>` included; also a library of the line-length probe check-layout.py runs (#86, #122) |
| `plugin/skills/design-round/scripts/check-frames.py` | program: proves a motion candidate's frames; also a library that opens a candidate, reads its timeline and seeks it to a time (#67) |
| `plugin/skills/design-round/scripts/face-profile.py` | program: writes the x-height, width and weight a page's text settings draw at; also a library of that profile, for access-contrast.py (#282) |
| `plugin/skills/design-round/scripts/look.py` | program: a gate critic's view tools, to zoom into a page, scrub its motion and measure a part or two pixels; also a library of the width look-renders.py renders at (#170) |
| `plugin/skills/design-round/scripts/gate.js` | program: checks the gate files and lists, tallies and rechecks a round's gate questions |
| `plugin/skills/design-round/scripts/check-access.py` | program: measures a web candidate against the access rule records a script answers, WCAG 2.2 AA among them (#163) |
| `plugin/skills/design-round/scripts/check-clip.py` | program: checks a generated clip's length against the motion brief's range, and its loop request against its spend-log line (#336) |
| `plugin/skills/design-round/scripts/check-logo.py` | program: holds the logo a page or artboard draws to the client's lockup file, unchanged and on a ground it reads against (#330) |
| `plugin/skills/design-round/scripts/check-overlay.py` | program: measures how far a candidate's mark strays from its source, for vault.curves-script's trace half (#73) |
| `plugin/skills/design-round/scripts/check-render.py` | program: checks a render's size against its model's largest output at its aspect, read from its spend-log line, and a transparent brief's render for a painted checkerboard (#328) |
| `plugin/skills/design-round/scripts/check-seams.py` | program: measures the ground showing along every contact check-curves.js lists (#341) |
| `plugin/skills/design-round/scripts/check-style.py` | program: answers the rule records whose answer is a computed style, an authored declaration or a font face's descriptor, through probe.py, or the sizes text is drawn at, through type-sizes.py (#309, #795) |
| `plugin/skills/design-round/scripts/check-text.py` | program: reads a rendered page's words, characters, case and number and date formats against the records `check-text.table` names (#314) |
| `plugin/skills/design-round/scripts/contact-sheet.py` | program: tiles a motion candidate's frames from time zero to its build's end at phone and desktop size (#71) |
| `plugin/skills/design-round/scripts/cutout.py` | program: cuts a render's subject off its plain key-coloured background into a PNG (#56) |
| `plugin/skills/design-round/scripts/parts-map.py` | program: maps from the DOM which parts of a web candidate a visitor can act on, for the function records (#162) |
| `plugin/skills/design-round/scripts/video-sheet.py` | program: tiles a reference clip's frames for a technique study (#112) |
| `plugin/skills/design-round/scripts/check-curves.js` | program: finds curves drawn as chains of straight lines, corners and kinks in an SVG or saved page, and lists its bends and contacts (lucmoseley/mmm-infra#16) |
| `plugin/skills/design-round/scripts/client.js` | program: reads a project's rules file for the client its `Client:` line names (#114) |
| `plugin/skills/design-round/scripts/fall.js` | program: prints a fall, a settle or a check of a motion table against real gravity (#68) |
| `plugin/skills/design-round/scripts/higgsfield.js` | program, risk path: renders brand-art and video candidates (#18) |
| `plugin/review-page/page.js` | library, composition root: the review page's entry point, which reads `items.json` by `fetch`, opens the artifact store through `window.claude`, and hands every rule on checking and saving answers to review.js (#120, #381) |
| `kits/planted-faults/tools/look_first.py` | library: reads from a critic's transcript what it did before writing its list of faults, for `runner.py` (#941) and the recall kit's `recall.py` (#826) |
| `kits/planted-faults/tools/*.py` | program: the planted-fault kit's research scripts, run by hand for a test of a critic's load; `runner.py` and `score.py` are also imported by the scripts beside them (#238), and `runner.py` by `kits/recall/tools/recall.py` (#828) |
| `kits/recall/tools/recall.py` | program: the recall kit's script, run by hand to score the vault's critics against a blind plain critic on known faults (#828), and at session start to say when a run is due (#944); also imported by `critic_round.py` (#943, #962) |
| `kits/recall/tools/scoring.py` | library: the recall kit's sums and reply checks, which `recall.py` and `plain-critic.py` call and its tests import (#828) |
| `kits/recall/tools/regression.py` | library: which critics changed since the recall set was last scored, and the tickets for a due run and a failed one, for `recall.py` (#944) |
| `plain-critic.py` | program: a design round's blind plain critic, the blind matcher that finds what only it caught, and the log row; it imports `recall.py` for the plain prompt, the group and match steps and the confined child (#943) |
| `gate-critics.py` | program: a design round's gate, re-check and named-fault critics as confined children, its folder filled with what its questions need and refused where an input is missing (#962) |
| `gate_inputs.py` | library: the page facts, for `gate-critics.py` (#962) |
| `gate_needs.py` | library: each gate question's input, for `gate-critics.py` and the planted-fault kit (#962, #793) |
| `critic_round.py` | library: a round's file, its images and its children's folders, for `plain-critic.py` and `gate-critics.py` (#962) |
| `confined-child.json` | data: the flags every confined child runs under, for `calibration-critic.js` and `runner.py` (#962) |

**Risk paths.** `plugin/skills/design-round/scripts/higgsfield.js` and `plugin/skills/design-round/scripts/higgsfield-client.js`, the client it runs, with `plugin/skills/design-round/scripts/higgsfield-api.js`, the client's keyed request, spend money: they call Higgsfield's pay-per-request API under `HIGGSFIELD_ROUND_CEILING_USD` and hold `HIGGSFIELD_API_KEY`. `plugin/skills/design-round/scripts/pid-alive.mts`, the client's round-lock probe, guards that spend.

## Local rules

**§LG1 · Python file names (workflow-core#1252).** A Python file run or loaded by path takes a kebab-case name, as its JS siblings do: a program, its test `test/<program>.test.py`, and a hand-run harness under `test/load/`. None is imported by module name (tests load their subject through `siblings.load`; a private `spec_from_file_location` load is only for a fresh copy per test, a file no script loads back, or `siblings.py` in its own test, marked `# #<issue>` on the line above it, or above the one-line top-level `def` it opens, which `test/siblings.test.py` checks), so workflow-core#1252's reason for snake_case, that a hyphenated module cannot be imported, does not reach them. A module imported by name takes snake_case.

## §W — what tooling already enforces

The gates `.husky/pre-commit.local` adds to the floor. Each refuses the commit on any fault its checker prints.

| Gate | Refuses | Staged paths that arm it |
|---|---|---|
| `node validate.js --staged` | a library that is not a well-formed schema v3 one: an unknown keyword, group, verdict, project, style or collection, a duplicate id, a missing image or still (#1) | `data/gallery.json`, `data/styles.json`, anything under `images/` |
| `node bundle.js --staged` | a `data/vault-data.js` missing from the index or not matching the staged JSON (#32) | `data/gallery.json`, `data/styles.json`, `data/vault-data.js` |
| `node round-log.js --staged` | a malformed row, or a row that changes one HEAD holds beyond adding its `final_pick`, `rejections` or `on_weakest` (#95) | `data/round-log.jsonl` |
| `node plain-critic-log.mts --staged` | a malformed row, a second row for a round's candidate, or any change to or removal of a row HEAD holds (#943) | `data/plain-critic-log.jsonl` |
| `node corrections-log.js --staged` | a malformed row, a rejected web-surface row with no case in the recall set (#910), or a row that changes one HEAD holds beyond answering its pending ruling or adding a missing case (#166) | `data/corrections-log.jsonl` |
| `node calibration-log.js --staged` | a malformed row, a run whose figures disagree with the disagreements listed under them, or any change to or removal of a row HEAD holds (#168) | `data/calibration-log.jsonl` |

CI runs for the queue lander alone: `.github/workflows/workflow-core-lander.yml` runs every suite on a batch branch before `main` moves, and `workflow-core-named-rerun.yml` reruns named files.
