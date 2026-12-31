# The planted-fault kit

The candidate pages, critic prompts, runner and blinded scorers that #224's critic-shape test built (`docs/research/critic-shape-test.md`). #212 Q8 (A) ships a change in what a critic loads only after a planted-fault test of the old load against the new one, 3 runs each, and this kit is what each such test runs on (#238).

## What it holds

- `fixtures/`: 18 candidate pages. Six are planted copies (`r2-v1p`, `r2-v3p`, `r2-v5p`, `r2-v7p`, `manta-home-p`, `manta-canggu-p`), each with 5 faults, one of each kind: function, global, type, colour-surface and treatment. Eight are clean: round-1 v1, v2, v3 and v5, round-2 v1 and v7, Manta's `manta-rank`, and `plot-c`, an invented ferry's page with a chart and a grouped table. Four are the gate critic's planted copies of clean pages (`r1-v5g`, `r2-v7g`, `manta-rank-g`, `plot-g`), with 34 look faults and one script plant between them. #415's 14 are each one a record it held asks about and no then-live look question does, over all four stages, ten areas and every pass of the held list. #711's 2 were planted for the two has-motion look records and show only in the motion sheets: sparkles twinkling by the headline on load, for `vault.motion-purpose`, and a bouncing progress bar on every load, for `vault.motion-frequency-look`. #793's 15 are each one a staged record of tier 2's first batch asks about and no live look question names. Two of them a live question may still fail by its wording: `v5g-marquee` by `vault.motion-purpose` and `v5g-accent` by `vault.borrowing`, so read their gain against the old load's own result on each. #884's 3 are `plot-g`'s, one each for `vault.axis-range`, `vault.column-format` and `vault.grouped-rows`. #720's script plant is a nav menu that opens from the keyboard over 450 ms, for `vault.motion-frequency`, which `check-flow.py --records` answers.
- `fixtures/pane-top-line/`: `vault.pane-top-line`'s cases, unscored in `key.json`: `fault.html` holds two panes that fail it, `passes.html` panes that pass, `none.html` pages it does not match (#822).
- `fixtures/key.json`: every planted fault. The gate critic's carry `"set": "gate"`, the held record each breaks, and its stage and area; a script plant carries `"set": "script"` and the `subject` its script names it by. The critic tests score only the rest.
- `packets/`: each candidate's `brief.md` and `parts.txt` as #224's critics read them, and `meta.json`, the neutral ids (`c01`…`c18`), personas and each page's facts: `has-cta` on all, `has-motion` on the twelve MMM pages, which move on load.
- `prompts/`: `WM.md` is the vault's whole-page critic today, a whole prompt closed by `common-tail.md`; `kits/recall/tools/recall.py` runs it too, so an edit to either moves its scores. `WO.md`, whole as well, is the whole-page critic before #941, and `TT1.md` a critic of type alone, as #268 and #292 ran it. `test/fixtures/look-first/transcript.jsonl` is the recall kit's `runs/r1/W/p07` transcript of 2026-12-28, its tool results cut to `x` and its text to 160 characters; cut a new one the same way from any `W` run. `common-head.md` and `common-tail.md` wrap every other critic prompt. The critics are `W`, `W2` and `W3` (whole-page), `T-*` (topic), and `C1`–`C3` plus `fixer.md` (the chain). `refs/` holds the rule files as #224 loaded them. `gate-415/`, `gate-711/`, `gate-710/`, `gate-712/`, `gate-720/`, `gate-793/`, `gate-884/` and `gate-971/` the look lists it answers, frozen.
- `tools/`: `runner.py` and `score.py` (below), `snap.py` (the whole-page overview), `parts-txt.py`, `misses.py` and `extras.py` (readouts), and `look_first.py` (what a look-first critic's transcript shows it did out of order). `plants.py` and `build-packets.py` record how the fixtures and briefs were made. They read sources the kit does not keep. `gate-plants.py` makes the gate critic's copies from the kit's own clean pages, and reruns.
- `baseline-224/runs/`: every #224 critic's and scorer's parsed reply. The chain's fixed-page renders are not kept.
- `results-224.json`: #224's tally. `score.py tally` over `baseline-224/runs/` reproduces it exactly.
- `canary-224.json`: the confinement canary, held on Claude Code 2.1.300.

## The private half

The plant key (`fixtures/key.json`, `tools/plants.py`, `tools/gate-plants.py`), the founder's verdicts B1–B10 and the scorer prompts (`tools/score.py`), and each scorer's id map (`*.ids.json`) never enter a critic's or a scorer's folder. Each child runs confined to its own folder, `<work>/runs/…`. A critic sees only renders, `parts.txt`, `brief.md` and its rules, never the fixture HTML, whose comments name each plant. The chain's fixer gets the HTML with those comments stripped.

#224 kept each scorer's id map inside the scorer's folder, so its clean-page judges could see which critic made each finding.

## Running a test

`runner.py packets` shoots each page with `page-slices.py` at 1920x945 and 390x664, the Devices line's defaults, and a critic gets every image `slices.json` lists under `show`. Runs made on shots cut any other way, #941's and earlier, are no baseline for a new test: run the old load again beside the new one.

Everything a run writes goes to the work folder: `$KIT_WORK`, or `.claude/tmp/planted-faults/`, which the scratch sweep clears 24 hours after the last write. Tally before then. `runner.py critics` and `chain` and the scorers refuse to start until `<work>/canary.json` held on the installed Claude Code. `--critics` names the critics that ran (default: all 11 and the chain). It needs the `claude` CLI, and Python with Playwright, Chromium and Pillow. `CRITIC_MODEL` picks the model (default `claude-opus-5-6`).

```sh
node calibration-critic.js --canary --model claude-opus-5-6 --out .claude/tmp/planted-faults/canary.json
python3 kits/planted-faults/tools/runner.py packets                                      # render the packets
python3 kits/planted-faults/tools/runner.py critics --runs 1,2,3 --critics W,T-type      # resumable; stops at a usage limit
python3 kits/planted-faults/tools/runner.py chain --runs 1,2,3                           # shape 4 only
python3 kits/planted-faults/tools/score.py match --critics W,T-type   # 3 text-only scorers per page and run: which findings name each known fault
python3 kits/planted-faults/tools/score.py judge --critics W,T-type   # 2 scorers per clean page, run and version: real, invented or out of scope
python3 kits/planted-faults/tools/score.py third --critics W,T-type   # a third scorer, only where the two split
python3 kits/planted-faults/tools/score.py tally --critics W,T-type   # the numbers of every shape those critics make, to <work>/results.json
python3 kits/planted-faults/tools/runner.py usage    # tokens per child
```

To test a load change, add the new load as a critic: a prompt in `prompts/<name>.md` (or an existing one named in `PROMPT` in `runner.py`), and its rule files' folder in `REFS`, with `None` in `RULES`. Add both loads to `SHAPES` in `score.py`, and name every critic they use in each `--critics`. Run both loads, then score and tally. Refresh `prompts/refs/` from the plugin's references first where the old load is today's rules rather than #224's.

#268's loads were cut from the rule store with `tools/store-refs.py`, the old one from the skills before the change (73ad55a), the new ones from after it, then compared with `--critics W0,W1,TT1`:

```sh
python3 kits/planted-faults/tools/store-refs.py <skills before> whole-page kits/planted-faults/prompts/refs-268/old
python3 kits/planted-faults/tools/store-refs.py <skills after> whole-page kits/planted-faults/prompts/refs-268/new-w
python3 kits/planted-faults/tools/store-refs.py <skills after> type kits/planted-faults/prompts/refs-268/new-t
```

#292 (tier 0 made live) set its old load, `WL` and TT1, as W1 with today's `house-principles.md` in `refs-292/old-w`, and cut the new one, `WS` and `TS`, from the store with tier 0's records flipped to `live`, then compared with `--critics TT1,WL,WS,TS`:

```sh
python3 kits/planted-faults/tools/store-refs.py <#292's skills> whole-page kits/planted-faults/prompts/refs-292/new-w
python3 kits/planted-faults/tools/store-refs.py <#292's skills> type kits/planted-faults/prompts/refs-292/new-t
```

Then copy `house-principles.md` and `first-visit-trust.md` from `plugin/skills/design-critique/references/`, and `prompts/refs/lenses.md`, into `new-w`.

#293 (tier 1 made live) took #292's new load, `WS` and `TS`, as its old one. It cut `WT` into `refs-293/new-w` the same way, from a copy of `plugin/skills` with tier 1's whole-page records flipped to `live`, with the same three whole files beside it. The type cut did not change, so `TS` serves both loads. Compared with `--critics WS,WT,TS`.

#294 (the tone line) took `WT` and `TS` as its old load. Its new one reads `brief-tone.md`, which `runner.py packets` writes beside each `brief.md` from `packets/tone-294.json`: a tone line in the dispatch, and for a round's brief a Tone range and one on every direction card. `refs-294/new-w` was cut from #293's store (d22ce0e) with #294's record wording applied, with `tone.md` and the same three whole files beside it. `WN` ran the first lens, which walks every scale and failed the recall bar. `WO` runs the lens that ships, naming only the scales a candidate sits off; `TN` is `TS` on the new briefs. Compared with `--critics WT,TS,WO,TN` in a work folder of its own, since a match scorer keeps the findings it first saw.

#502 (`vault.visible-nav` answered by script) tested a single record leaving the whole-page load, so the type load and the tone briefs serve both sides. `refs-502/old-w` is the `whole-page` cut with the record answered by the whole-page critic, `refs-502/new-w` the same cut with it answered by script (as #311 left it), the two differing by that record alone. Each holds today's `house-principles.md`, `first-visit-trust.md` and `tone.md`, and `prompts/refs/lenses.md`. `WV0` and `WV1` run under `WO`'s prompt and briefs. Compared with `--critics WV0,WV1`. #515 added runs 4–6 of both in a fresh work folder (`--runs 4,5,6` on every tool) and pooled them with #502's.

#941 (look first, then the rules) tested the whole-page prompt alone: `WB` runs `WO.md` and `WM` runs `WM.md`, both on #294's briefs and on `refs-941/w`, one cut of the store with the same whole files beside it. `WM` reads no `sections.md`, which `results-941.json`'s did (#961): score it again before comparing. `WM` writes out its list of faults before it opens a rule; `tools/look_first.py` reads the order from each transcript, and `runner.py` refuses a run that broke it and runs it again. Compared with `--critics WB,WM` on `claude-opus-5-6`; `results-941.json` holds the tally.

#972 (tier 2 batch 1's whole-page records) ran `WQ0` and `WQ1`, both under `WM.md`'s prompt and #294's briefs. `refs-972/old` is the `whole-page` cut with the 17 records staged, `refs-972/new-w` the cut with them live and `vault.face-roles` naming `vault.mono-scope`, each with today's `house-principles.md`, `first-visit-trust.md`, `tone.md` and `prompts/refs/lenses.md`. Compared with `--critics WQ0,WQ1`; `results-972.json` holds the tally.

#1014 (does the whole-page critic catch the gate critic's own plants?) ran `WE0` and `WE1` on #294's briefs, scored on the gate plants. `WE0` is `WM.md` on `refs-1014/today`, the `whole-page` cut with `has-cta` and `has-motion` and the same whole files. `WE1` is `WG.md`, which adds a last pass over the gate's look questions, on `refs-1014/with-gate`: the same files and `gate-questions.md`, the 117 questions `gate.js list --look` gave. Both get a moving page's two motion sheets, as `M-old` does. Compared with `--critics WE0,WE1 --cands r1-v5g,r2-v7g,manta-rank-g,plot-g` in a work folder of its own; `WE1` also ran once on the pages with the other 30 plants and on four clean pages. `results-1014.json` holds both tallies and, for the three clean pages the judge saw, `WE1`'s findings split by whether they name one of the 117. The judge gets no motion sheets, so it can call a fault seen only in motion invented. `plot-c` was not judged.

#1016 (which look questions stay the gate critic's) ran `WE0` again on `refs-1014/today`, which the same cut from the store as #1016 left it reproduces byte for byte, against the bar of 32 of the 34 gate plants on the mean of three runs. `results-1016.json` holds the tally: 32, 30 and 32 of 34, a mean of 31.3, under the bar; #1014's runs on the same files scored 33, 31 and 33.

#1010 (`vault.pane-top-line` answered by the whole-page critic) ran `WP0` and `WP1`, both under `WM.md`'s prompt and #294's briefs. `refs-1010/old` is the `whole-page` cut with the record left to the builder, `refs-1010/new-w` the cut with it live and answered by `whole-page`, each with the same whole files beside it. Compared with `--critics WP0,WP1` on the 13 pages #972 ran, then runs 4–6 of both on the six planted pages (`--runs 4,5,6` on every tool) in a fresh work folder; `results-1010.json` holds both tallies.

On #224's runs, a whole-page critic child took about 130k tokens, cache reads included, a topic critic 83k–103k, a judge 84k and a match scorer 32k.

## Testing the gate critic

#415 built this to measure #271's question: do the held gate records catch more once live? Its plants run through the vault's own `gate-critics.py`, three times a dispatch, as repeats `a`, `b` and `c`, <!-- ruling:R963-1 -->  so the kit tests the prompt, inputs and checks a round uses: `runner.py gate` writes each dispatch as a round folder in `rounds/`, at most 6 of one project's candidates and 30 sheets, no two of them copies of one page, and files each critic's answers under `runs/`. The kit makes no contact or curve sheets and runs no contrast or text-spacing check, and gives those questions a not-made reason under both loads alike. Each load in `runner.py`'s `GATE` names its frozen lists' folder, its `gate.js` flags and the facts it was cut with, and runs on every candidate whose facts in `meta.json` hold all of its own. `G-old` is #415's list cut from the store's live records, 10 questions in one pass; `G-new` adds the held records with `--staged`, 70 questions in 4 passes. Both were cut with `has-cta` alone, so they never asked a has-motion record, and are frozen in `prompts/gate-415/`. `M-old` and `M-new` (#711) are cut with `has-cta` and `has-motion` from the store after #416, `M-new` adding the two staged has-motion records with `--staged`: 70 and 72 questions in 4 passes, identical in passes 1 and 2. They run on the twelve moving pages, and each critic also gets each candidate's `sheet/`, `contact-sheet.py`'s frames from load at desktop and phone size, as a round's motion questions get them. The kit cannot give them the playing page that production does. `F-old` and `F-new` (#720) are `M-old` and `M-new` cut again from the store after #720 reworded `vault.motion-frequency-look`, with `vault.motion-purpose` live in both, so they differ only in that record, in pass 4. `G-710` (#710) is `G-new` cut again from the store after #710 reworded `vault.sibling-emphasis`, `vault.grid-ornament` and `vault.text-case`, the lists otherwise `G-new`'s; #710 ran it with `--passes G-710:2,G-710:4`, the two passes that hold those three. `G-712` (#712) is `G-710` cut again after #712 split `vault.filter-place` into `vault.filter-bar`, `vault.filter-panel` and `vault.filter-drawer`; #712 ran it with `--passes G-712:2`, the pass that holds them. `B1-old` and `B1-new` (#793) test tier 2's first batch: `B1-old` is the live list, 74 questions in 4 passes, and `B1-new`, marked `staged_only`, holds alone the staged records no script is still owed for, 40 questions in 3 passes, so the new load is both together and the old load's children serve both sides. Those left out wait on their scripts. `D-old` and `D-new` (#884) are `B1-old` and `B1-new` cut again with the three data-display records staged. Both are cut with `has-cta` and `has-motion` and, marked `every_page`, run on every candidate, with a motion sheet only for a page that moves. `gate-lists --loads <loads>` cuts only the loads named.

A gate load asks only the questions of its frozen list that `gate-critics.py` still gives an input, so to reproduce a run made before #1016, run the kit and the vault at the commit that run was made on.

The kit runs no settle critic. A question is a finding where most of a pass's critics answer No, its wording and their evidence what the scorers read; `score.py --runs 1a,1b,1c` scores each of run 1's critics alone, as three repeats. Under `vault.affordance` a part is a finding where most critics agree on its look and the look disagrees with whether the parts map found it actable, or where its link goes nowhere. A question `gate-critics.py` leaves to a subagent that drives the page goes unasked: the rest of the dispatch's answers are filed, the run names it, and the tally leaves its plant out of that load's recall. The match scorers take the gate set and the critic set's faults; the founder's verdicts are not scored, since no gate question asks after them.

`gate-plants.py` copies each gate page from its clean source with its plants applied, and writes the copy's packet (the source's `brief.md`, and `parts.txt` read afresh by parts-map.py), its id, source and facts in `meta.json`, and its faults as `key.json`'s `gate` set, replacing the gate set there and leaving the critic set. Unlike `plants.py`, it leaves no comment in the page naming a plant. Each fault gives its id; the record it breaks, with that record's stage and area in the store; `lists`, the frozen lists' folder of the test it was made for; what it is in plain words, for the scorer; and its `edits` (old to new, each old found exactly once), `css` (joined in one `<style>` before `</head>`) and `font` (a stylesheet `<link>`). A script plant names no lists: it gives `"set": "script"` and its `subject`. It exits where a record is not in the store under that stage and area, a look plant's record is not a question its test's new load asks and old load does not, or a script plant's record has no line in `check-flow.table`.

`runner.py scripts` runs `check-flow.py --records` on each script plant's page and its clean source, by a table of only the plants' records' lines, once per run, into `runs/r<k>/script/<page>/`. It prints each plant as caught in a run where a fault on its record names its subject, and each page's other faults on that record by run, and writes `scripts.json`.

```sh
python3 kits/planted-faults/tools/gate-plants.py                 # only after changing a plant: the copies, packets, ids and key's gate set
python3 kits/planted-faults/tools/runner.py gate-lists --loads M-old,M-new   # only to re-cut those loads' frozen lists from the store
python3 kits/planted-faults/tools/runner.py packets              # renders the gate pages' packets beside the rest
python3 kits/planted-faults/tools/runner.py gate --runs 1,2,3 --loads M-old,M-new --passes M-old:3,M-old:4,M-new:3,M-new:4   # resumable; the motion sheets are made on first use
python3 kits/planted-faults/tools/runner.py scripts --runs 1,2,3   # the script plants, no critic
M=r1-v1,r1-v2,r1-v3,r1-v5,r1-v5g,r2-v1,r2-v1p,r2-v3p,r2-v5p,r2-v7,r2-v7g,r2-v7p
P=M-old:3,M-old:4,M-new:3,M-new:4
python3 kits/planted-faults/tools/score.py match --critics M-old,M-new --cands $M --passes $P
python3 kits/planted-faults/tools/score.py judge --critics M-old,M-new --cands $M --passes $P
python3 kits/planted-faults/tools/score.py third --critics M-old,M-new --cands $M --passes $P
python3 kits/planted-faults/tools/score.py tally --critics M-old,M-new --cands $M --passes $P   # recall on the gate set by stage and by the test each plant was made for, on the critic set by kind, invented on clean pages
```

Run it in a work folder of its own, `KIT_WORK=<folder>` with `canary.json` copied in: the scorers refuse a folder another test left with other findings. `--loads`, `--passes` (`G-new:3,G-new:4`; a load it does not name runs every pass) and `--cands` (names or ids) cut a run down; give `score.py` the same `--runs`, `--passes` and `--cands` (names) as the run. `score.py` refuses a candidate a named load does not run on. A gate reply missing an answer is retried once, and each rejected attempt's transcript stays in its folder as `transcript-<attempt>.jsonl`. #711 ran only the passes the two loads differ in, 3 runs × 2 loads × 2 passes × 3 critics × 5 dispatches, 180 gate children. #793's critics took about 300k tokens each on its first pass, the slices being more images than #415's shots. #415's full run was 3 runs × (1 + 4 passes) × 3 critics × 7 dispatches, 315 gate children of about 150–170k tokens each on #415's two-candidate dry run, then 27 match scorers per run and 2–3 judges per clean page and run.

