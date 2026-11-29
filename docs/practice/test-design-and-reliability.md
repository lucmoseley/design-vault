# Practice: test-design-and-reliability
Researched: 2026-11-16

Scope: tests that fail for a cause outside the code under test, when a gate may run such a test again, and what a test compares its result to. Each source has one tier: [standard or field body], [named expert], [survey or curated list] or [unverified]. A tool's own docs earn [standard or field body] only for what that tool does.

## 1. Re-running a failed test
- GitLab CI retries a failed job up to 2 more times. `retry:when` limits the retry to named failure types, such as `runner_system_failure`, and `retry:exit_codes` to named exit codes, such as 137 for a SIGKILL. With neither set, every failure type is retried. [standard or field body] GitLab CI/CD YAML reference, `retry` and `retry:when`.
- pytest-rerunfailures' `--only-rerun` re-runs only failures whose error matches a listed expression; `--rerun-except` is the inverse. [standard or field body] pytest-rerunfailures README.
- Google's TAP re-runs a test only where it is marked flaky or the author asks. [unverified] An unsigned reply on the Google Testing Blog post "Flaky Tests at Google and How We Mitigate Them" (2016-05). It sets no default.
- A test that fails and then passes on a re-run leaves no way to tell a bug from noise, so people stop reacting to red. Quarantine such a test and fix it quickly; do not let a re-run hide it. [named expert] Martin Fowler, "Eradicating Non-Determinism in Tests".

**Default:** none from these sources. This repo's re-run below rests on design-vault#431's measurement. [unverified]

## 2. Admission and re-runs answer different causes
- Admitting fewer jobs while memory is low guards the moment a job starts. Memory that falls after admission, from work the gate does not govern, is outside its reach. [unverified] Derived from design-vault#431's measurement. It sets no default.

## 3. Expected values: written out, or a relation (researched 2026-11-30)
- A brittle test "fails in the face of an unrelated change to production code that does not introduce any real bugs"; "after you write a test, you shouldn't need to touch that test again" unless the behaviour it pins changes. Test through the public API and check the result, not how it was reached; keep test code straight-line. [named expert] Erik Kuefler, *Software Engineering at Google*, ch. 12 "Unit Testing", §Preventing Brittle Tests, §Test State, Not Interactions, §Don't Put Logic in Tests.
- A test that fails when its data changes, though the code did not, has Data Sensitivity: its "result verification logic … make[s] … unreasonable assumptions about what data exists". Fix the verification so it checks only what the case needs. [named expert] Gerard Meszaros, *xUnit Test Patterns*, "Fragile Test", §Cause: Data Sensitivity.
- Where the exact expected output is hard to state, check a relation between the outputs of related inputs instead — a metamorphic relation, "a transformation to a test input" and how "the program output 'morphs'" in reply. A relation states a necessary property, not the whole answer. [named expert] Segura, Fraser, Sanchez and Ruiz-Cortés, "A Survey on Metamorphic Testing", IEEE TSE 42(9), 2016, a survey of the literature; abstract and §2.

**Default:** a test whose subject's output grows with the repo it reads (more files, more readers) pins each rule with a named case — includes X, excludes Y, or a relation between two outputs (subset, equality) — and never a hand-written list of the whole output.

## In this repo
- `test/child.py` re-runs a gate suite's child once when it failed with a wording Playwright gives a renderer's death (`child.CRASHED`, #439) and earlyoom's journal names one of that child's renderers, killed while it lived, and says so on stderr (#431).
- `child.main()` re-runs once, on the same evidence, a test that drives a browser in the suite's own process; every Chromium suite in `test/all.sh` runs its tests through it, which `test/chromium-suites.test.js` pins (#438).
- `test/select-suites.test.js` pins the suite selector's rules by named includes, excludes and subset relations on the live repo, plus a scratch-repo fixture for the lone-bare-word rule, which no live file exercises, each case checked by a mutation of the rule it names (AGENTS.md §Supervision priors); and derives the selections its git-hook cases compare against from `plan()` (#676).
