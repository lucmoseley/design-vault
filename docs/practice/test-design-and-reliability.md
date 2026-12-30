# Practice: test-design-and-reliability
Researched: 2026-11-16

Scope: tests that fail for a cause outside the code under test, when a gate may run such a test again, what a test compares its result to, and which cases a rule that judges pages needs. Each source has one tier: [standard or field body], [named expert], [survey or curated list] or [unverified]. A tool's own docs earn [standard or field body] only for what that tool does.

## 1. Re-running a failed test
- GitLab CI retries a failed job up to 2 more times. `retry:when` limits the retry to named failure types, such as `runner_system_failure`, and `retry:exit_codes` to named exit codes, such as 137 for a SIGKILL. With neither set, every failure type is retried. [standard or field body] GitLab CI/CD YAML reference, `retry` and `retry:when`.
- pytest-rerunfailures' `--only-rerun` re-runs only failures whose error matches a listed expression; `--rerun-except` is the inverse. [standard or field body] pytest-rerunfailures README.
- Google's TAP re-runs a test only where it is marked flaky or the author asks. [unverified] An unsigned reply on the Google Testing Blog post "Flaky Tests at Google and How We Mitigate Them" (2016-05). It sets no default.
- A test that fails and then passes on a re-run leaves no way to tell a bug from noise, so people stop reacting to red. Quarantine such a test and fix it quickly; do not let a re-run hide it. [named expert] Martin Fowler, "Eradicating Non-Determinism in Tests".

**Default:** none from these sources. This repo's re-run below rests on design-vault#431's measurement. [unverified]

## 2. Admission and re-runs answer different causes
- Admitting fewer jobs while memory is low guards the moment a job starts. Memory that falls after admission, from work the gate does not govern, is outside its reach. [unverified] Derived from design-vault#431's measurement. It sets no default.

## 3. Expected values: written out, or a relation
- A brittle test "fails in the face of an unrelated change to production code that does not introduce any real bugs"; "after you write a test, you shouldn't need to touch that test again" unless the behaviour it pins changes. Test through the public API and check the result, not how it was reached; keep test code straight-line. [named expert] Erik Kuefler, *Software Engineering at Google*, ch. 12 "Unit Testing", §Preventing Brittle Tests, §Test State, Not Interactions, §Don't Put Logic in Tests.
- A test that fails when its data changes, though the code did not, has Data Sensitivity. Fix the verification so it checks only what the case needs. [named expert] Gerard Meszaros, *xUnit Test Patterns*, "Fragile Test", §Cause: Data Sensitivity.
- Where the exact expected output is hard to state, check a relation between the outputs of related inputs instead — a metamorphic relation. A relation states a necessary property, not the whole answer. [named expert] Segura, Fraser, Sanchez and Ruiz-Cortés, "A Survey on Metamorphic Testing", IEEE TSE 42(9), 2016, a survey of the literature; abstract and §2.

**Default:** a test whose subject's output grows with the repo it reads (more files, more readers) pins each rule with a named case — includes X, excludes Y, or a relation between two outputs (subset, equality) — and never a hand-written list of the whole output.

## 4. Testing a rule that judges pages
- "Each rule must have one or more examples for passed, failed, and inapplicable outcomes." Examples "do not guarantee that implementations will never produce incorrect results". [standard or field body] W3C, *ACT Rules Format 1.1* (Recommendation, 2026-02-05), §4.9 and §5.
- ESLint's `RuleTester` takes a `valid` and an `invalid` list for each rule, and states no minimum. [standard or field body] ESLint, "Node.js API Reference", `RuleTester`.
- Semgrep marks lines `ruleid`, "for protecting against false negatives", and `ok`, "for protecting against false positives". [standard or field body] Semgrep docs, "Test rules".
- None of the three asks for an example of each condition or exception. One planted fault and one clean page left that gap in `check-style.table`: of 24 records drawn at random, 6 gave a wrong answer on a part of its words that no case tested. Line coverage would have caught none of the faults logged before. [unverified] design-vault#1035's measurement.

**Default:** each rule has a case that passes, one that fails and one it leaves out. This repo adds a case for each exception and accepted alternative its words name, on #1035's measurement. <!-- ruling:R1035-1 -->

## In this repo
- `test/child.py` re-runs a gate suite's child once when it failed with a wording Playwright gives a renderer's death (`crash_exit.RENDERER_DIED`, #439, #984), or the runner's own words for one (`crash_exit.DIED`), and earlyoom's journal names one of that child's renderers, killed while it lived, and says so on stderr (#431).
- `child.main()` re-runs once, on the same evidence, a test that drives a browser in the suite's own process; every Chromium suite in `test/all.sh` runs its tests through it, which `test/chromium-suites.test.js` pins (#438).
- `test/select-suites.test.js` pins the suite selector's rules this way (#676).
