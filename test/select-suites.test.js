// full-sweep-only: #917
"use strict";
require("./no-git-env");
// #348 #457
const { VAULT_ALL_SUITES, WFC_GATE_SEAT, WFC_MERGE_PARENTS, ...HAND_ENV } = process.env;
const assert = require("node:assert/strict");
const { execFileSync, spawnSync } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { after, test } = require("node:test");

const ROOT = path.join(__dirname, "..");
const SECONDS = require("./suite-seconds.json");
const { idleMachine } = require("./idle-machine");
const { allShEnv, buildScratchVault } = require("./scratch-vault");
const { keyOf } = require("./suite-key.js");
const { plan, planSides } = require("./select-suites.js");
const SCRIPTS = "plugin/skills/design-round/scripts";
const allSh = (args, { cwd, env } = {}) => spawnSync("bash", [path.join(cwd ?? ROOT, "test", "all.sh"), ...args],
  { cwd, encoding: "utf8", env: { ...HAND_ENV, ...env } });
const parseRuns = (text) => text.split("\n").filter((l) => l.startsWith("RUN ")).map((l) => l.slice(4));

const byHand = allSh(["--plan"]);
const SUITES = parseRuns(byHand.stdout);
const NODE = SUITES.find((s) => s.startsWith("node "));
const ALL_SH = fs.readFileSync(path.join(ROOT, "test", "all.sh"), "utf8");
const ran = (staged) => {
  const p = plan(SUITES, staged);
  return p.all ? SUITES : p.suites.filter((s) => !s.why).map((s) => s.suite);
};

const FAST = [NODE, "bash test/design-round-pointer.test.sh"];
const runsFor = (script) => ran([`${SCRIPTS}/${script}`]);
const READING = runsFor("page-reading.py");
const SHEET = runsFor("contact-sheet.py");
const assertChooses = (chosen, { runs = [], skips = [] }, label) => {
  for (const suite of runs) assert.ok(chosen.includes(suite), `${label} runs ${suite}`);
  for (const suite of skips) assert.ok(!chosen.includes(suite), `${label} skips ${suite}`);
};
const PART_SECONDS = 120;
const WHOLE = new Set(["test/check-load-vitals.test.py"]);
const suiteOf = (unit) => unit.replace(/ --part=.*| --test-shard=\S+/, "");
const within = (inner, outer, label) => assert.deepEqual(inner.filter((s) => !outer.includes(s)), [], label);

test("the lander's --shard=k/n runs each unit in exactly one shard, their recorded seconds within one unit of each other (#462, #992, #1005)", () => {
  const readShard = (k, n) => {
    const r = allSh(["--plan", `--shard=${k}/${n}`]);
    assert.equal(r.status, 0, r.stderr);
    return parseRuns(r.stdout);
  };
  const n = JSON.parse(fs.readFileSync(path.join(ROOT, ".claude", "workflow-core.json"), "utf8")).fullTestShards;
  const shards = Array.from({ length: n }, (_, i) => readShard(i + 1, n));
  assert.deepEqual(shards.flat().sort(), readShard(1, 1).sort());
  const parts = new Map(SUITES.map((s) => [s, shards.flat().filter((u) => suiteOf(u) === s).length]));
  const share = (u) => SECONDS[keyOf(suiteOf(u))] / parts.get(suiteOf(u));
  const loads = shards.map((shard) => shard.reduce((sum, u) => sum + share(u), 0));
  const heaviest = Math.max(...shards.flat().map(share));
  assert.ok(Math.max(...loads) - Math.min(...loads) <= heaviest, `shard seconds ${loads} differ by more than one unit`);
});

test("a suite recorded past 120 s is cut into parts of 120 s or less, node's by --test-shard, unless its timing cases go red in parts, and no other suite is (#1005, #1051)", () => {
  const units = parseRuns(allSh(["--plan", "--shard=1/1"]).stdout);
  for (const suite of SUITES) {
    const cut = (suite.startsWith("python3 ") || suite === NODE) && !WHOLE.has(keyOf(suite));
    const n = cut ? Math.max(1, Math.ceil(SECONDS[keyOf(suite)] / PART_SECONDS)) : 1;
    const part = (k) => (suite === NODE ? suite.replace("node --test", `node --test --test-shard=${k}/${n}`) : `${suite} --part=${k}/${n}`);
    const expected = n === 1 ? [suite] : Array.from({ length: n }, (_, i) => part(i + 1));
    assert.deepEqual(units.filter((u) => suiteOf(u) === suite).sort(), expected.sort());
  }
  assert.ok(units.length > SUITES.length, "no suite is long enough to check a cut");
});

test("a shard holding a share of node's files checks the node suite's needs before it runs (#1051)", () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "vault-node-share-"));
  after(() => fs.rmSync(dir, { recursive: true, force: true }));
  const read = (file) => fs.readFileSync(path.join(__dirname, file), "utf8");
  const root = buildScratchVault(path.join(dir, "vault"), {
    "plan-shard.js": `console.log(${JSON.stringify(NODE.replace("node --test", "node --test --test-shard=2/3"))})`,
  });
  const needing = read("all.sh").replace(NODE, `${NODE}\tchromium`);
  assert.notEqual(needing, read("all.sh"));
  fs.writeFileSync(path.join(root, "test", "all.sh"), needing);
  fs.writeFileSync(path.join(dir, "python3"), "#!/bin/sh\nexit 1\n", { mode: 0o755 });
  const env = allShEnv({ ...idleMachine(dir), PATH: `${dir}${path.delimiter}${process.env.PATH}` });
  const r = spawnSync("bash", ["test/all.sh", "--shard=1/1"], { cwd: root, env, encoding: "utf8" });
  assert.equal(r.status, 1, r.stdout);
  assert.match(r.stderr, /MISSING the Python package playwright, for node --test --test-shard=2\/3 .* — install: /);
  assert.match(r.stderr, /no suite was run/);
});

test("a shard holding a part checks its suite's needs before any part runs (#1005)", () => {
  const bin = fs.mkdtempSync(path.join(os.tmpdir(), "vault-part-"));
  after(() => fs.rmSync(bin, { recursive: true, force: true }));
  fs.writeFileSync(path.join(bin, "python3"), "#!/bin/sh\nexit 1\n", { mode: 0o755 });
  const units = parseRuns(allSh(["--plan", "--shard=1/1"]).stdout);
  const n = units.length;
  const k = Array.from({ length: n }, (_, i) => i + 1)
    .find((i) => allSh(["--plan", `--shard=${i}/${n}`]).stdout.includes(" --part="));
  const r = allSh([`--shard=${k}/${n}`], { env: { PATH: `${bin}${path.delimiter}${process.env.PATH}` } });
  assert.equal(r.status, 1, r.stdout);
  assert.match(r.stderr, /MISSING the Python package playwright.* — install: /);
  assert.match(r.stderr, /no suite was run/);
});

test("test/suite-seconds.json times every suite all.sh lists and no other (#992)", () => {
  assert.deepEqual(Object.keys(SECONDS).sort(), SUITES.map(keyOf).sort());
});

test("--shard refuses a shard past its count, a zero, and test files beside it, with exit 2, and takes --plan after it", () => {
  for (const [args, said] of [
    [["--shard=5/4"], /--shard wants k\/n with 1 <= k <= n — got '5\/4'/],
    [["--shard=0/4"], /got '0\/4'/],
    [["--shard=1/x"], /got '1\/x'/],
    [["--shard=1/4", "test/gate.test.js"], /--shard takes no test files/],
  ]) {
    const r = allSh(["--plan", ...args]);
    assert.equal(r.status, 2, args.join(" "));
    assert.match(r.stderr, said);
  }
  const after = allSh(["--shard=1/4", "--plan"]);
  assert.equal(after.status, 0, after.stderr);
});

test("run by hand, all.sh runs every suite file git tracks in test/ and skips none", () => {
  assert.equal(byHand.status, 0);
  const tracked = execFileSync("git", ["ls-files", "test/*.test.py", "test/*.test.sh"], { cwd: ROOT, encoding: "utf8", env: HAND_ENV })
    .split("\n").filter((f) => /^test\/[^/]+$/.test(f)).map((f) => `${f.endsWith(".py") ? "python3" : "bash"} ${f}`);
  assert.deepEqual(tracked.filter((s) => !SUITES.includes(s)), [], "a tracked suite all.sh does not list");
  const missing = SUITES.filter((s) => s !== NODE && !fs.existsSync(path.join(ROOT, s.split(" ")[1])));
  assert.deepEqual(missing, [], "a suite all.sh lists that is not on disk");
  assert.doesNotMatch(byHand.stdout, /SKIP/);
});

test("a commit staging only docs/, data/ or images/ files runs the fast checks alone (#146)", () => {
  const p = plan(SUITES, ["docs/research/adopt-or-build.md", "data/gallery.json", "images/a.png"]);
  assert.deepEqual(ran(["docs/research/adopt-or-build.md", "data/gallery.json", "images/a.png"]), FAST);
  assert.ok(p.suites.filter((s) => s.why).every((s) => /none of the 3 staged file\(s\) is one it reads/.test(s.why)));
});

test("a script a named directory holds is followed, so colour_space.py, which probe.py there loads, runs the suites naming design-round's scripts (#382)", () => {
  const staged = ["plugin/skills/design-project/scripts/colour_space.py"];
  assert.ok(!plan(SUITES, staged).all);
  assertChooses(ran(staged), { runs: ["python3 test/check-dom.test.py", "python3 test/check-load-files.test.py"] }, "colour_space.py");
});

test("page-reading.py runs the suites whose scripts load it; check-frames.py runs a subset of them, contact-sheet.py a subset of check-frames.py's, and a check's own file leaves another check's suite out", () => {
  within(FAST, READING, "page-reading.py");
  assertChooses(READING, { runs: ["python3 test/page-reading.test.py", "python3 test/check-flow.test.py", "python3 test/check-layout.test.py", "python3 test/check-frames.test.py"],
    skips: ["python3 test/cutout.test.py", "python3 test/palette.test.py"] }, "page-reading.py");
  const frames = runsFor("check-frames.py");
  assertChooses(frames, { runs: ["python3 test/check-frames.test.py", "python3 test/look-renders.test.py", "python3 test/check-seams.test.py"],
    skips: ["python3 test/check-flow.test.py"] }, "check-frames.py");
  within(frames, READING, "check-frames.py");
  assertChooses(SHEET, { runs: ["python3 test/contact-sheet.test.py", "python3 test/look.test.py"],
    skips: ["python3 test/check-frames.test.py", "python3 test/check-flow.test.py"] }, "contact-sheet.py");
  within(FAST, SHEET, "contact-sheet.py");
  within(SHEET, frames, "contact-sheet.py");
  assertChooses(runsFor("check-flow.py"), { runs: ["python3 test/check-flow.test.py"], skips: ["python3 test/check-layout.test.py"] }, "check-flow.py");
  assertChooses(runsFor("check-layout.py"), { runs: ["python3 test/check-layout.test.py"], skips: ["python3 test/check-flow.test.py"] }, "check-layout.py");
});

test("runner.py runs the suites whose scripts load it, to open Chromium or name a missing package: the page-reading loaders, its own, cutout's, check-render's and video-sheet's (#640, #556, #598)", () => {
  const viaRunner = runsFor("runner.py");
  within(READING, viaRunner, "runner.py");
  assertChooses(viaRunner, { runs: ["python3 test/runner.test.py", "python3 test/cutout.test.py", "python3 test/check-render.test.py", "python3 test/video-sheet.test.py"],
    skips: ["python3 test/palette.test.py", "python3 test/colour-space.test.py"] }, "runner.py");
});

test("a suite runs for its own test file, its fixtures, and a script its test runs", () => {
  assert.ok(ran(["test/cutout.test.py"]).includes("python3 test/cutout.test.py"));
  assertChooses(ran(["test/fixtures/flow/new-page.html"]), { runs: ["python3 test/check-flow.test.py", "python3 test/check-flow-records.test.py"],
    skips: ["python3 test/cutout.test.py", "python3 test/check-dom.test.py"] }, "a flow fixture");
  within(FAST, runsFor("fall.js"), "fall.js");
  assertChooses(runsFor("fall.js"), { runs: ["python3 test/check-flow.test.py", "python3 test/check-dom.test.py"],
    skips: ["python3 test/cutout.test.py", "python3 test/contact-sheet.test.py"] }, "fall.js");
});

test("a suite runs for a root file a script it reads names alone (#962)", () => {
  const flags = ["confined", "child.json"].join("-");
  assertChooses(ran([flags]), { runs: ["python3 test/planted-faults-runner.test.py"], skips: ["python3 test/check-flow.test.py"] }, flags);
});

test("a suite runs for a module beside it that it imports by name, as every Chromium suite does test/child.py (#454)", () => {
  const p = plan(SUITES, ["test/child.py"]);
  assert.equal(p.all, undefined, p.all);
  assertChooses(ran(["test/child.py"]), { runs: ["python3 test/child.test.py", "python3 test/check-access.test.py", "python3 test/check-seams.test.py"],
    skips: ["python3 test/cutout.test.py"] }, "test/child.py");
});

test("the suite that scans every Python file under test/ runs for a test, a helper and a hand-run harness (#1029)", () => {
  for (const file of ["test/palette.test.py", "test/child.py", "test/load/renderer-kill.py"]) {
    assert.ok(ran([file]).includes("python3 test/siblings.test.py"), file);
  }
});

test("an unrecognised file under plugin/**/scripts/ or test/, or the runner itself, runs every suite", () => {
  for (const stray of [`${SCRIPTS}/new-checker.py`, "test/load/new-load.py", "test/new.test.py", "test/fixtures/new-dir/a.html",
    "test/all.sh", "test/select-suites.js", "package.json", "package-lock.json"]) {
    const p = plan(SUITES, ["docs/a.md", stray]);
    assert.match(p.all ?? "", new RegExp(`^${stray.replace(/[.*]/g, "\\$&")} is staged`), stray);
  }
});

test("a file only the fast checks read is recognised, so it runs no Python suite", () => {
  for (const file of ["plugin/skills/design-project/scripts/client-originals.py", `${SCRIPTS}/higgsfield.js`, "test/fixtures/validate/x.json"]) {
    assert.equal(plan(SUITES, [file]).all, undefined, file);
  }
});

test("a script joined on from a directory a test named runs that test's suite (#486)", () => {
  const dom = runsFor("check-dom.py");
  within(FAST, dom, "check-dom.py");
  assertChooses(dom, { runs: ["python3 test/check-dom.test.py", "python3 test/check-load-files.test.py"], skips: ["python3 test/check-flow.test.py"] }, "check-dom.py");
  assert.equal(plan(SUITES, [`${SCRIPTS}/check-dom.table`]).all, undefined);
  assert.deepEqual(runsFor("check-dom.table"), dom);
});

test("a file check-layout.py loads runs every suite that loads check-layout.py (#486)", () => {
  const layout = ran([`${SCRIPTS}/check-layout.py`]);
  for (const file of ["layout-records.py", "check-measure.py", "drive-overlay.py", "probe.py"]) {
    assert.equal(plan(SUITES, [`${SCRIPTS}/${file}`]).all, undefined, file);
    const chosen = ran([`${SCRIPTS}/${file}`]);
    within(layout, chosen, file);
  }
});

test("a file in a test/ directory a suite reads runs that suite: child.py puts test/child-site on its children's path (#486)", () => {
  const unquoted = path.posix.join("test", "child" + "-site", "sitecustomize.py");
  assert.equal(plan(SUITES, [unquoted]).all, undefined);
  assert.deepEqual(ran([unquoted]), ran(["test/child.py"]));
});

const CASE_FILES = ["test/style_cases/colour.py", "test/style_cases/__init__.py"];
const caseReaders = () => SUITES.filter((s) => !s.startsWith("python3 ") || /test\/(check-style|siblings)\.test\.py/.test(s));

test("a staged case file, or its package's __init__.py, runs the suite that imports the package (#1060)", () => {
  for (const file of CASE_FILES) assert.deepEqual(ran([file]), caseReaders(), file);
});

test("a deleted case file runs the suite that imported its package at HEAD (#1060)", () => {
  const [gone] = CASE_FILES;
  const p = plan(SUITES, [gone], { gone: [gone], rev: "HEAD", before: ALL_SH });
  assert.equal(p.all, undefined);
  assert.deepEqual(p.suites.filter((s) => !s.why).map((s) => s.suite), caseReaders());
});

test("a deleted path no suite read at HEAD runs every suite (#488)", () => {
  const gone = "test/gone-helper.py";
  assert.match(plan(SUITES, [gone], { gone: [gone], rev: "HEAD", before: ALL_SH }).all ?? "", /^test\/gone-helper\.py is staged, and no suite is known to read it/);
});

const relist = (from, to) => {
  assert.equal(ALL_SH.split(from).length, 2, from);
  return ALL_SH.replace(from, to);
};

const relisting = (after) => plan(SUITES, ["test/all.sh"], { before: ALL_SH, after });
const runs = (p) => p.suites.filter((s) => !s.why).map((s) => s.suite);

test("a commit editing only all.sh's list runs the fast checks and the suites on the lines it added or changed", () => {
  const added = relist("python3 test/palette.test.py\n", "python3 test/palette.test.py\npython3 test/new.test.py\tchromium\n");
  assert.deepEqual(runs(relisting(added)), FAST);
  const needs = relist("python3 test/palette.test.py\n", "python3 test/palette.test.py\timages\n");
  assert.deepEqual(runs(relisting(needs)), [...FAST, "python3 test/palette.test.py"]);
  assert.deepEqual(runs(relisting(relist("python3 test/palette.test.py\n", ""))), FAST);
});

test("an edit to all.sh outside its list, another runner file beside it, or an all.sh HEAD or the commit lacks, runs every suite", () => {
  const needs = relist("python3 test/palette.test.py\n", "python3 test/palette.test.py\timages\n");
  for (const after of [`${needs}# touched\n`, relist("set -u\n", "set -eu\n"), null, ALL_SH.replace(/^registry='/m, "suites='")]) {
    assert.match(relisting(after).all ?? "", /^test\/all\.sh is staged/, String(after).slice(0, 40));
  }
  assert.match(plan(SUITES, ["test/all.sh"], { before: null, after: needs }).all, /^test\/all\.sh is staged/);
  assert.match(plan(SUITES, ["test/all.sh", "package.json"], { before: ALL_SH, after: needs }).all, /^test\/all\.sh is staged/);
});

test("a merge runs a suite only where the plan against every parent runs it, and every suite only where every plan does (#457)", () => {
  const side = (label, staged) => ({ label, staged, before: ALL_SH });
  const flow = `${SCRIPTS}/page-reading.py`;
  const sheet = `${SCRIPTS}/contact-sheet.py`;
  const merged = planSides(SUITES, [side("HEAD", ["test/all.sh", flow, "docs/a.md"]), side("abc1234", [sheet])], ALL_SH);
  assert.deepEqual(runs(merged), SHEET);
  assert.match(merged.suites.find((s) => s.suite === "python3 test/check-flow.test.py").why, /^against abc1234, none of the 1 staged file\(s\) is one it reads/);
  assert.deepEqual(runs(planSides(SUITES, [side("HEAD", [flow]), side("abc1234", [sheet])], ALL_SH)),
    ran([flow]).filter((s) => ran([sheet]).includes(s)));
  assert.match(planSides(SUITES, [side("HEAD", ["package.json"]), side("abc1234", ["package-lock.json", "docs/a.md"])], ALL_SH).all, /^package\.json is staged/);
  assert.deepEqual(planSides(SUITES, [side("HEAD", [sheet])], ALL_SH), plan(SUITES, [sheet], { before: ALL_SH, after: ALL_SH }));
});

test("a commit retiring a suite, its file and its line, runs the fast checks alone: HEAD's list placed the file (#488)", () => {
  const file = path.posix.join("test", "rule-table" + ".test.py");
  const retired = `python3 ${file}`;
  const after = relist(`${retired}\n`, "");
  const p = plan(SUITES.filter((s) => s !== retired), ["test/all.sh", file], { before: ALL_SH, after, gone: [file], rev: "HEAD" });
  assert.deepEqual(runs(p), [...FAST, "python3 test/siblings.test.py"]);
});

const scratch = fs.mkdtempSync(path.join(os.tmpdir(), "select-suites-"));
after(() => fs.rmSync(scratch, { recursive: true, force: true }));
const repo = path.join(scratch, "repo");
const isCodeOrDir = (src) => fs.statSync(src).isDirectory() || /\.(py|js|sh)$/.test(src);
for (const [dir, keep] of [["test", () => true], ["plugin", () => true], ["kits", isCodeOrDir]]) {
  fs.cpSync(path.join(ROOT, dir), path.join(repo, dir), { recursive: true, filter: (src) => !src.includes("__pycache__") && keep(src) });
}
for (const file of fs.readdirSync(ROOT).filter((f) => /\.(py|js)$/.test(f))) fs.copyFileSync(path.join(ROOT, file), path.join(repo, file));
const hooks = path.join(scratch, "hooks");
const planOut = path.join(scratch, "plan.txt");
fs.mkdirSync(hooks);
fs.writeFileSync(path.join(hooks, "pre-commit"), `#!/bin/sh\nbash test/all.sh --plan >"${planOut}"\n`, { mode: 0o755 });
const git = (args, env = HAND_ENV) => execFileSync("git", ["-c", "user.name=test", "-c", "user.email=test@example.com", ...args],
  { cwd: repo, encoding: "utf8", env });
git(["init", "-q", "-b", "main"]);
git(["-c", "core.hooksPath=/dev/null", "add", "-A"]);
git(["-c", "core.hooksPath=/dev/null", "commit", "-q", "-m", "base"]);
git(["config", "core.hooksPath", hooks]);
const touch = (rel) => fs.appendFileSync(path.join(repo, rel), "\n# touched\n");
const readPlanRuns = () => parseRuns(fs.readFileSync(planOut, "utf8"));
const readRepoPlan = (env) => {
  const r = allSh(["--plan"], { cwd: repo, env });
  assert.equal(r.status, 0, r.stderr);
  return { runs: parseRuns(r.stdout), out: r.stdout };
};

test("a script a followed directory holds, named by no suite, still runs every suite (#382)", () => {
  const unnamed = `${SCRIPTS}/unnamed-by-any-suite.py`;
  fs.writeFileSync(path.join(repo, unnamed), "");
  try {
    const scratchPlan = require(path.join(repo, "test", "select-suites.js")).plan;
    assert.match(scratchPlan(SUITES, [unnamed]).all ?? "", /no suite is known to read it/);
  } finally {
    fs.rmSync(path.join(repo, unnamed));
  }
});

test("a directory named by a lone bare word is not followed: a suite whose only \"load\" is a word is not run for runner.py, which test/load/ loads (#382)", () => {
  const word = "test/lone-word.test.py";
  const suite = `python3 ${word}`;
  fs.writeFileSync(path.join(repo, word), 'mode = "lo' + 'ad"\n');
  try {
    const scratchPlan = require(path.join(repo, "test", "select-suites.js")).plan;
    assert.match(fs.readFileSync(path.join(repo, "test", "lo" + "ad", "renderer-kill.py"), "utf8"), /"runner\.py"/);
    const chosen = runs(scratchPlan([...SUITES, suite], [`${SCRIPTS}/runner.py`]));
    assertChooses(chosen, { runs: ["python3 test/runner.test.py"], skips: [suite] }, "runner.py");
  } finally {
    fs.rmSync(path.join(repo, word));
  }
});

test("a commit through its own index file, as commit-paths.js makes, is judged on that index, not the shared one", () => {
  touch(`${SCRIPTS}/check-flow.py`);
  git(["add", `${SCRIPTS}/check-flow.py`]);
  touch(`${SCRIPTS}/contact-sheet.py`);
  const index = path.join(scratch, "private-index");
  const env = { ...HAND_ENV, GIT_INDEX_FILE: index };
  git(["read-tree", "HEAD"], env);
  git(["add", `${SCRIPTS}/contact-sheet.py`], env);
  git(["commit", "-q", "-m", "private"], env);
  assert.deepEqual(readPlanRuns(), SHEET);
  assert.match(fs.readFileSync(planOut, "utf8"), /^SKIP python3 test\/check-flow\.test\.py — /m);
});

test("a plain commit is judged on the shared index, and VAULT_ALL_SUITES=1 runs every suite", () => {
  git(["commit", "-q", "-m", "shared"], { ...HAND_ENV, VAULT_ALL_SUITES: "1" });
  assert.deepEqual(readPlanRuns(), SUITES);
  touch(`${SCRIPTS}/check-flow.py`);
  git(["add", `${SCRIPTS}/check-flow.py`]);
  git(["commit", "-q", "-m", "shared"]);
  assert.deepEqual(readPlanRuns(), runsFor("check-flow.py"));
});

test("in workflow-core's gate, which drops GIT_INDEX_FILE and sets WFC_GATE_SEAT, staged files choose; by hand they do not (#457)", () => {
  assert.equal(git(["diff", "--cached", "--name-only"]), "");
  const gate = { WFC_GATE_SEAT: path.join(scratch, "seat.json") };
  assert.deepEqual(readRepoPlan(gate).runs, FAST);
  touch(`${SCRIPTS}/contact-sheet.py`);
  git(["add", `${SCRIPTS}/contact-sheet.py`]);
  try {
    const staged = readRepoPlan(gate);
    assert.deepEqual(staged.runs, SHEET);
    assert.match(staged.out, /^SKIP python3 test\/check-flow\.test\.py — /m);
    assert.deepEqual(readRepoPlan({}).runs, SUITES);
  } finally {
    git(["commit", "-q", "-m", "contact sheet"]);
  }
});

test("a commit staging the runner runs every suite through all.sh, and so does a selection that fails", () => {
  touch("test/all.sh");
  git(["add", "test/all.sh"]);
  git(["commit", "-q", "-m", "runner"]);
  assert.deepEqual(readPlanRuns(), SUITES);
  assert.match(fs.readFileSync(planOut, "utf8"), /^all suites: test\/all\.sh is staged/m);
  const selector = path.join(repo, "test", "select-suites.js");
  const kept = fs.readFileSync(selector, "utf8");
  fs.writeFileSync(selector, "process.exit(1);\n");
  try {
    fs.writeFileSync(path.join(repo, "notes.md"), "a\n");
    git(["add", "notes.md"]);
    git(["commit", "-q", "-m", "docs"]);
  } finally {
    fs.writeFileSync(selector, kept);
  }
  assert.deepEqual(readPlanRuns(), SUITES);
  assert.match(fs.readFileSync(planOut, "utf8"), /^all suites: test\/select-suites\.js could not choose/m);
});

test("a commit through all.sh editing only its list runs only the suite on the line it changed", () => {
  const sh = path.join(repo, "test", "all.sh");
  const text = fs.readFileSync(sh, "utf8");
  fs.writeFileSync(sh, text.replace("python3 test/palette.test.py\n", "python3 test/palette.test.py\timages\n"));
  const index = path.join(scratch, "list-index");
  const env = { ...HAND_ENV, GIT_INDEX_FILE: index };
  git(["read-tree", "HEAD"], env);
  git(["add", "test/all.sh"], env);
  git(["commit", "-q", "-m", "list"], env);
  assert.deepEqual(readPlanRuns(), [...FAST, "python3 test/palette.test.py"]);
});

test("a merge commit through all.sh is judged against MERGE_HEAD, or in the gate against WFC_MERGE_PARENTS (#457)", () => {
  git(["checkout", "-q", "-b", "branch"]);
  touch(`${SCRIPTS}/contact-sheet.py`);
  git(["add", "-A"]);
  git(["commit", "-q", "-m", "branch"], { ...HAND_ENV, VAULT_ALL_SUITES: "1" });
  git(["checkout", "-q", "main"]);
  touch("test/all.sh");
  touch(`${SCRIPTS}/check-flow.py`);
  git(["add", "-A"]);
  git(["commit", "-q", "-m", "main"], { ...HAND_ENV, VAULT_ALL_SUITES: "1" });
  const main = git(["rev-parse", "main"]).trim();
  git(["checkout", "-q", "branch"]);
  git(["merge", "-q", "--no-commit", "--no-ff", "main"]);
  const seat = { WFC_GATE_SEAT: path.join(scratch, "seat.json") };
  try {
    assert.deepEqual(readRepoPlan({ ...seat, WFC_MERGE_PARENTS: main }).runs, SHEET);
    assert.deepEqual(readRepoPlan({ ...seat, WFC_MERGE_PARENTS: "" }).runs, SUITES);
    const unread = readRepoPlan({ ...seat, WFC_MERGE_PARENTS: "unread: no git" });
    assert.deepEqual(unread.runs, SUITES);
    assert.match(unread.out, /^merge parents unread, so judged against HEAD alone: no git$/m);
    const bad = readRepoPlan({ ...seat, WFC_MERGE_PARENTS: "f".repeat(40) });
    assert.deepEqual(bad.runs, SUITES);
    assert.match(bad.out, /^merge parent f{40} will not read/m);
    const mergeHead = path.join(repo, ".git", "MERGE_HEAD");
    const heads = fs.readFileSync(mergeHead, "utf8");
    fs.rmSync(mergeHead);
    try {
      assert.deepEqual(readRepoPlan({ GIT_INDEX_FILE: path.join(repo, ".git", "index"), [`GITHEAD_${main}`]: "main" }).runs, SHEET);
      assert.deepEqual(readRepoPlan({ GIT_INDEX_FILE: path.join(repo, ".git", "index") }).runs, SUITES);
    } finally {
      fs.writeFileSync(mergeHead, heads);
    }
  } finally {
    git(["commit", "-q", "--no-edit"]);
  }
  assert.deepEqual(readPlanRuns(), SHEET);
  assert.match(fs.readFileSync(planOut, "utf8"), /^SKIP python3 test\/check-flow\.test\.py — against [0-9a-f]{7}, none of /m);
});

test("a deleted path a suite read at HEAD runs that suite: test/child.py by `import child`, test/late-input.py by a join (#486, #488)", () => {
  for (const gone of ["test/child.py", "test/late-input.py"]) {
    const kept = fs.readFileSync(path.join(repo, gone));
    fs.rmSync(path.join(repo, gone));
    try {
      const scratchPlan = require(path.join(repo, "test", "select-suites.js")).plan;
      assert.deepEqual(runs(scratchPlan(SUITES, [gone], { gone: [gone], rev: "HEAD", before: ALL_SH })), ran([gone]), gone);
    } finally {
      fs.writeFileSync(path.join(repo, gone), kept);
    }
  }
});

test("a commit renaming a table and its reader's name for it runs the reader's suites (#486)", () => {
  const reader = path.join(repo, SCRIPTS, "check-dom.py");
  git(["mv", `${SCRIPTS}/check-dom.table`, `${SCRIPTS}/check-dom-rows.table`]);
  fs.writeFileSync(reader, fs.readFileSync(reader, "utf8").replaceAll("check-dom.table", "check-dom-rows.table"));
  git(["add", "-A"]);
  git(["commit", "-q", "-m", "rename"]);
  assert.doesNotMatch(fs.readFileSync(planOut, "utf8"), /^all suites/m);
  assert.deepEqual(readPlanRuns(), ran([`${SCRIPTS}/check-dom.py`]));
});

test("a deleted directory a suite read at HEAD runs that suite for each file it held: test/child-site (#486)", () => {
  const dir = path.join(repo, "test", "child" + "-site");
  const held = path.posix.join("test", "child" + "-site", "sitecustomize.py");
  const kept = path.join(scratch, "kept-site");
  fs.renameSync(dir, kept);
  try {
    const scratchPlan = require(path.join(repo, "test", "select-suites.js")).plan;
    assert.deepEqual(runs(scratchPlan(SUITES, [held], { gone: [held], rev: "HEAD", before: ALL_SH })), ran(["test/child.py"]));
  } finally {
    fs.renameSync(kept, dir);
  }
});

test("a merge whose other parent lacks a rename runs, against that parent, the reader's suites (#486)", () => {
  const base = git(["rev-parse", "--abbrev-ref", "HEAD"]).trim();
  git(["checkout", "-q", "-b", "sheet-side"]);
  touch(`${SCRIPTS}/contact-sheet.py`);
  git(["add", "-A"]);
  git(["commit", "-q", "-m", "sheet"], { ...HAND_ENV, VAULT_ALL_SUITES: "1" });
  const sheet = git(["rev-parse", "sheet-side"]).trim();
  git(["checkout", "-q", base]);
  const reader = path.join(repo, SCRIPTS, "check-dom.py");
  git(["mv", `${SCRIPTS}/check-dom-rows.table`, `${SCRIPTS}/check-dom-entries.table`]);
  fs.writeFileSync(reader, fs.readFileSync(reader, "utf8").replaceAll("check-dom-rows.table", "check-dom-entries.table"));
  git(["add", "-A"]);
  git(["commit", "-q", "-m", "rename"], { ...HAND_ENV, VAULT_ALL_SUITES: "1" });
  git(["merge", "-q", "--no-commit", "--no-ff", "sheet-side"]);
  try {
    const dom = ran([`${SCRIPTS}/check-dom.py`]);
    const both = ran([`${SCRIPTS}/contact-sheet.py`]).filter((s) => dom.includes(s));
    assert.deepEqual(readRepoPlan({ WFC_GATE_SEAT: path.join(scratch, "seat.json"), WFC_MERGE_PARENTS: sheet }).runs, both);
  } finally {
    git(["commit", "-q", "--no-edit"], { ...HAND_ENV, VAULT_ALL_SUITES: "1" });
  }
});

test("a commit deleting a file HEAD reads only through an unquoted form runs every suite, where one HEAD reads by a quoted path or import runs its readers (#488)", () => {
  const helper = path.posix.join("test", "unquoted" + "_helper.py");
  fs.writeFileSync(path.join(repo, helper), "");
  fs.appendFileSync(path.join(repo, "test", "child.py"), '\nimportlib.import_module("unquoted" + "_helper")\n');
  git(["add", "-A"]);
  git(["commit", "-q", "-m", "helper"], { ...HAND_ENV, VAULT_ALL_SUITES: "1" });
  git(["rm", "-q", helper]);
  git(["commit", "-q", "-m", "drop helper"]);
  assert.deepEqual(readPlanRuns(), SUITES);
  assert.match(fs.readFileSync(planOut, "utf8"), /^all suites: test\/unquoted_helper\.py is staged, and no suite is known to read it$/m);
});

test("a commit renaming a suite's file and its line runs the fast checks and the renamed suite (#488)", () => {
  const [from, to] = [path.posix.join("test", "rule-table" + ".test.py"), path.posix.join("test", "rules" + ".test.py")];
  fs.renameSync(path.join(repo, from), path.join(repo, to));
  try {
    const scratchPlan = require(path.join(repo, "test", "select-suites.js")).plan;
    const after = relist(`python3 ${from}\n`, `python3 ${to}\n`);
    const suites = SUITES.map((s) => (s === `python3 ${from}` ? `python3 ${to}` : s));
    assert.deepEqual(runs(scratchPlan(suites, ["test/all.sh", from, to], { before: ALL_SH, after, gone: [from], rev: "HEAD" })), [...FAST, `python3 ${to}`, "python3 test/siblings.test.py"]);
  } finally {
    fs.renameSync(path.join(repo, to), path.join(repo, from));
  }
});
