# The recall kit

Pages with known faults, and the script that scores the vault's critics on them against a blind plain critic (#828, under the map #827).

## The set

| Part | Faults | Pages | Held in |
|---|---|---|---|
| `luc`: what Luc caught by eye on a page a round had passed | one or more a complaint | the version he judged | the private tracker |
| `luc-unreviewed`: what he caught on a page with no earlier round on record | the same | the same | the private tracker |
| `hcb`: what professional judges named in the Human Creativity Benchmark | 51 | 6 landing pages, 6 desktop app screens | here |
| `plain13`: the high and medium findings of the 13 Dec 2026 plain-critic run, scored only where a second reader agrees | 72 before that reader | 6 of the health pages | the private tracker |

This repo is public and the health app is not. Its pages are fetched by commit from the `health-and-fitness` clone, and its page list and faults from the comments `pages.json` names on the private tracker. The tool writes both to the main checkout's gitignored `private/recall/` or the work folder; only the fault ids are committed here.

- `pages.json`: each public page's id, brief and screen; `private`, where the other half is; `judges`, how many HCB judges read each page.
- `key.json`: the HCB faults.
- `hcb/<page>/`: the page's HTML, and `shots/`, its full height at 1440 × 900 a slice, frozen on 27 Dec 2026. Where a pane scrolls inside a page, its last shots show that pane scrolled down.

The HCB sample was drawn at random (seed 828) from the mockup-stage landing pages and app screens, one a prompt, before any critic ran. Left out: faults with the brief or the prompt's wording, verdicts naming no part or property, and faults a still of the page cannot show.

## Adding a case

Each fault Luc names on a page, a `rejected` web-surface row of `data/corrections-log.jsonl`, becomes a case in the turn it is logged, without a question to him. Whatever the project, his cases go on the private tracker:

1. Find the version he judged: its commit, on `main` or a pushed tag, the window he saw it in and the day it showed. Where the set already holds that version, reuse its page id. Where it also holds the fault, go to step 4.
2. Post a comment on lucmoseley/design-vault-tracker#828 with one json block of `pages` and `key`, in the shape of [the last one](https://github.com/lucmoseley/design-vault-tracker/issues/828#issuecomment-8140584316), taking the next free `h` number for a new page. A page's `repo` is its clone's folder name, and `click`, where the fault shows only after one, the selector to click before the shots. A fault's `source` is `luc` where a round had passed the page, else `luc-unreviewed`; `what` and `where` say no more than his words do, `words` quotes them, and `ticket` is null where he spoke in session.
3. Add the comment's id and its fault ids to `private.comments` in `pages.json`. Run `recall.py private`, then `recall.py packets --pages <id>`, and check that the shots show the fault.
4. List the fault ids in the row's `case`. Where no page can be rendered, such as a brief line he reworded, `case` is `none: ` and why.

## Running it

Run the modes in the order `python3 kits/recall/tools/recall.py --help` lists them, after the canary:

```sh
node calibration-critic.js --canary --model claude-opus-5-6 --out .claude/tmp/recall/canary.json
python3 kits/recall/tools/recall.py critics --critics P=4,W,T,G --jobs 5
```

The work folder is swept 24 hours after its last write, so tally before then. Each test of a changed vault takes its own `RECALL_WORK`: the vault's rules are cut from this checkout on the first run and kept there. `CRITIC_MODEL` and `JUDGE_MODEL` set the models; keep the judge another version than the critics (`docs/practice/llm-evaluation.md`).

## The regression run

The vault's critics must find at least what one plain critic finds, so what they read is scored again whenever it changes, at most once a day.

- **When it is due.** `python3 kits/recall/tools/recall.py due` hashes what each vault critic is given: its model, its prompt and the rule files cut for it. It prints `recall run due` where a hash is not the last one a `results-*.json` records under `digests`, and none was scored that day. A script, a log or a gallery entry reaches no critic, so changing one makes nothing due. A score of some of the pages, or without the private half, records no hash.
- **Where it shows.** Every session start in this repo runs it with `--file`, which also files one ticket for the run where none is open. It speaks only where the checkout holds `main`'s critic text, and blocks nothing.
- **What it fails on.** Fewer faults worth fixing a page than one plain run, or clearly fewer than the last scored vault: an exact sign-flip test over pages, p < 0.05. `tally` then files an urgent ticket under #827 with the commits to what critics read since the last scored one. A score of some of the vault's critics files nothing.
- **What it can see.** Two runs detect a change of about 0.43 faults worth fixing a page. A pass does not show that one record did no harm: taking out every rule record moved the score by only 0.27.

To run it, on `main` as it stands, in a new `RECALL_WORK`:

1. Run `private` and `packets`, then the canary above.
2. Run `stored`. It lays the last scored replies into the work folder and prints the `--critics` to give every later mode. A critic whose text changed runs twice more, as `W`, beside its last replies, `last-W`. An unchanged critic with fewer than two stored runs is run up to two. The plain critic runs again only where its own prompt or model changed.
3. Run `critics` to `real` in order, then `tally --out kits/recall/results-<ticket>.json`.
4. Commit the results file, and post `regression` and `spent` from it on the run's ticket.

`tally` keeps every critic's replies as `replies-<ticket>.json` in the main checkout's gitignored `private/recall/`, where the next run's `stored` reads them. They quote private pages, so they are never committed. A page added since the last run is scored now, and joins the test against the last vault from the next run.

## The critics

Each runs in a confined child that holds one page's shots, a two-line brief naming the page and its user, and its own rules. None sees an issue, a commit or a known fault.

- `P`, plain: no vault rule, asked for every fault a good designer would fix. Its prompt, `prompts/P.md`, is also the one a design round's plain critic runs on (`plain-critic.py`, #943), so an edit moves both. Never add a fault a round's plain critic alone found to the `luc` or `hcb` faults: a key made from its output favours it (`docs/practice/llm-evaluation.md`).
- `W` and `T`, the vault's whole-page and type critics, with today's rules and a parts map. Their prompts are the planted-fault kit's (`WM.md` and `TM.md` in `kits/planted-faults/prompts/`), so a change to the critic steps in `design-critique/SKILL.md` moves no score until those carry it.
  `W` looks first: it writes out its list of faults before it opens a rule, and a run whose transcript shows another order is refused and run again (`look_first.py` in that kit's `tools/`), as with every prompt that asks for that list.
- `G`, the vault's gate questions, one critic a pass. A round sends three and takes two votes, so `G` here names more than a round's gate would.
- `O`, the whole-page critic that opened the rules first and was told to drop what it could not defend, and `A` to `F`, the variants of it that found which part hid faults (#829). Their prompts are frozen in `prompts/` as they were scored, so an edit to `W`'s moves only `W`:

| Variant | `O`, but |
|---|---|
| `A` | no rule records |
| `B` | `A`, with no parts map and no paragraph leaving measured faults to the scripts |
| `C` | the lenses alone |
| `D` | no "No change for the sake of change" paragraph |
| `E` | `C` without that paragraph |
| `F` | the plain critic's task first, then the rules to add what the look missed; none of `O`'s three steps, severity scale, scripts paragraph or "No change" paragraph |

- `K`, the look-first critic that read the records' reasons too (#941), and `H` to `J`, `K` with a smaller rule load (#826). Their prompts are frozen too:

| Variant | `K`, but |
|---|---|
| `I` | no `sections.md`, the records' reasons: `W`'s prompt and load today |
| `H` | `records.md` its only rule file, and no tone lens |
| `J` | no rule file and no tone lens: after the look, a second walk by the same three steps |

A round also gives its critics the project's rules, the direction, the tone line, phone renders, critic examples, impeccable's assessments, the answers of the check scripts, and a drawn parts key on which `vault.affordance` is answered part by part. This kit tests none of those.

## Reading the score

- **Recall** is by source, at two levels: `full`, where fixing what the finding says would fix the known fault, and `full or part`. A match counts where two of three scorers give it.
- **`P x4`** is the plain critic run four times with its findings pooled, the fair rival where the vault costs several times one plain run.
- **`P+W`** is one plain run with that critic beside it, their findings pooled; `P x2` is its fair rival.
- **`plain13` favours the plain critic**, which made that list, so it never stands alone.
- **HCB judges differ**, so read a critic's agreement with one judge beside `one other judge`, how often a second judge of the same page named the same fault.
- **`sign-flip p over pages`** takes each page as one item, all its versions together.
- **`fix`, `minor` and `absent`** are a model reader's opinion of each finding. `second reader on the known faults` shows how often that reader calls a fault Luc or a judge named `absent`. Use the counts to compare critics, not as how many faults are true.

`results-828.json` is the first score, of 27 Dec 2026: `P=4,W,T,G`, critics on `claude-opus-5-6`, scorers and readers on `claude-sonnet-5-6`. `results-829.json` scores the variants: `P`, `O` (named `W` there) and `A` to `F`, two runs each, in one pool on the same models. `results-941.json` scores `W`, looking first, against `P` and `O`, two runs each, in one pool. `results-826.json` scores `H`, `I`, `J` and `T`, two runs each, in one pool with `results-941.json`'s runs of `P` and `W` (`K` here) and `results-828.json`'s run of `G`. `results-961.json` scores `W` as it stands, against `K` and `P`, two runs each, in one pool with `results-941.json`'s runs of `P` and `W` (`K` here). `results-944.json` is the vault as it stands, `W`, `T` and `G`, against `P`, two runs each, in one pool: the score the next regression run is held to. The `h` ids are the private pages'.

## Attribution

`hcb/` and `key.json` derive from the Human Creativity Benchmark (Hopkins, Nulty, Minetti, Pakki and Singh, 2026), by [Contra Labs](https://contralabs.com/), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The pages are unchanged; the faults are our one-line readings of the judges' comments.
