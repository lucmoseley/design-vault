"use strict";
require("./no-git-env");
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { execFileSync, spawnSync } = require("node:child_process");

const HOOKS = path.join(__dirname, "..", "plugin", "hooks");
const METHOD = "Method: dual-agent (A: a726c89d5c922c9ec · B: a60c668a8876d4cc8)\n";
const BOTH = { "r1/v1/impeccable/a.md": "A\n", "r1/v1/impeccable/b.md": "B\n" };

const put = (root, files) => {
  for (const [name, text] of Object.entries(files)) {
    fs.mkdirSync(path.dirname(path.join(root, name)), { recursive: true });
    fs.writeFileSync(path.join(root, name), text);
  }
};
const run = (script, payload) => spawnSync("/bin/bash", [path.join(HOOKS, script)], { input: JSON.stringify(payload), encoding: "utf8" });

function repo(t) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), "round-commit-"));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  const git = (...args) => execFileSync("git", ["-C", root, "-c", "user.name=t", "-c", "user.email=t@t", ...args]);
  git("init", "-q");
  return { root, git };
}

function commit(t, staged, { loose = {}, command = "git commit -m round", cwd } = {}) {
  const { root, git } = repo(t);
  put(root, staged);
  git("add", "-A");
  put(root, loose);
  const done = run("round-commit-guard.sh", { tool_name: "Bash", cwd: cwd ?? root, tool_input: { command: command.replaceAll("ROOT", root) } });
  assert.equal(done.status, 0, done.stderr);
  if (!done.stdout) return null;
  const { permissionDecision, permissionDecisionReason } = JSON.parse(done.stdout).hookSpecificOutput;
  assert.equal(permissionDecision, "deny");
  return permissionDecisionReason;
}

test("a merged report commits only with both assessment reports in the commit (#987)", (t) => {
  const report = { "r1/v1/whole-page-1.md": METHOD };
  assert.equal(commit(t, { ...report, ...BOTH }), null);
  assert.match(commit(t, report), /v1\/impeccable\/a\.md.*v1\/impeccable\/b\.md/);
  assert.match(commit(t, { ...report, "r1/v1/impeccable/a.md": "A\n" }), /v1\/impeccable\/b\.md/);
  assert.match(commit(t, report, { loose: BOTH }), /impeccable\/a\.md/, "on disk is not in the commit");
});

test("the guard judges what the command commits, its own add and pathspecs included (#987)", (t) => {
  const report = { "r1/v1/whole-page-1.md": METHOD };
  const loose = { ...report, ...BOTH, "page.html": "a\n" };
  const run1 = (command, staged = {}) => commit(t, staged, { loose, command });
  for (const command of ["git add -A && git commit -m round", "git add r1 && git commit -qm round", "git add -N r1 page.html && git commit -m round -- r1", "node /x/commit-paths.js -m round -- r1"]) assert.equal(run1(command), null, command);
  for (const command of ["git add r1/v1/whole-page-1.md && git commit -m round", "git add -N r1 && git commit -m round -- r1/v1/whole-page-1.md", "node /x/commit-paths.js -m round -- r1/v1/whole-page-1.md", "timeout 60 git add r1/v1/whole-page-1.md && git commit -m 'cd into it'"])
    assert.match(run1(command), /v1\/impeccable\/a\.md/, command);
  assert.equal(run1("git add -N page.html && git commit -m 'fix page' -- page.html"), null, "a commit that leaves the report out");
  assert.match(commit(t, { ...report, ...BOTH }, { command: "git commit -m round -- r1/v1/whole-page-1.md" }), /impeccable\/a\.md/);
});

test("half an assessment cannot be committed, with or without a merged report (#987)", (t) => {
  assert.match(commit(t, { "r1/v1/impeccable/a.md": "A\n" }), /v1\/impeccable\/b\.md/);
  assert.match(commit(t, { "r1/v1/impeccable/a.md": "A\n", "r1/v1/whole-page-1.md": "No method line.\n" }), /v1\/impeccable\/b\.md/);
  assert.match(commit(t, { "r1/v1/whole-page-1.md": "Method: impeccable/a.md and impeccable/b.md\n", ...BOTH }), /Method line/);
});

test("the Method line names the ids the hook recorded (#987)", (t) => {
  const round = (a, b) => commit(t, { "r1/v1/whole-page-1.md": METHOD, ...BOTH }, { loose: { "r1/v1/impeccable/a.id": `${a}\n`, "r1/v1/impeccable/b.id": `${b}\n` } });
  assert.equal(round("a726c89d5c922c9ec", "a60c668a8876d4cc8"), null);
  assert.match(round("zzz1", "a60c668a8876d4cc8"), /a726c89d5c922c9ec is not the id/);
  assert.match(round("a726c89d5c922c9ec", "zzz2"), /a60c668a8876d4cc8 is not the id/);
});

test("impeccable's own snapshot and a dispatch under gate/ are no merged report (#987)", (t) => {
  assert.equal(commit(t, { ".impeccable/critique/2026-12-29__page.md": METHOD, "r1/gate/whole-page.md": METHOD }), null);
});

test("an unrelated command starts no node, and a commit with no node or repository says it goes unchecked (#987)", (t) => {
  const bin = fs.mkdtempSync(path.join(os.tmpdir(), "round-commit-bin-"));
  t.after(() => fs.rmSync(bin, { recursive: true, force: true }));
  for (const tool of ["cat", "jq"]) fs.symlinkSync(execFileSync("which", [tool], { encoding: "utf8" }).trim(), path.join(bin, tool));
  const bare = (command) => spawnSync("/bin/bash", [path.join(HOOKS, "round-commit-guard.sh")], { input: JSON.stringify({ tool_input: { command } }), encoding: "utf8", env: { ...process.env, PATH: bin } });
  assert.equal(bare("git status").stderr, "");
  assert.match(bare("git commit -m x").stderr, /no node on PATH/);
  const outside = run("round-commit-guard.sh", { cwd: bin, tool_input: { command: "git commit -m x" } });
  assert.deepEqual([outside.status, outside.stdout], [0, ""]);
  assert.match(outside.stderr, /goes unchecked/);
  const garbled = spawnSync("/bin/bash", [path.join(HOOKS, "round-commit-guard.sh")], { input: "git commit, not JSON", encoding: "utf8" });
  assert.deepEqual([garbled.status, garbled.stdout], [0, ""]);
  assert.match(garbled.stderr, /goes unchecked/);
});

test("a report over several candidates owes each candidate's two reports (#987)", (t) => {
  const round = { "r1/gate/gate-round.json": JSON.stringify({ pages: { v1: "v1.html", v2: "v2.html" } }), "r1/whole-page-1.md": METHOD, ...BOTH };
  assert.match(commit(t, round), /v2\/impeccable\/a\.md/);
  assert.equal(commit(t, { "r1/whole-page-1.md": METHOD, ...BOTH }), null, "with no gate-round.json, the folders that hold reports");
  assert.equal(commit(t, { ...round, "r1/v2/impeccable/a.md": "A\n", "r1/v2/impeccable/b.md": "B\n" }), null);
});

test("a report that cites an assessment report the folder does not hold is refused (#987)", (t) => {
  const report = `${METHOD}\nMerged from gym/impeccable/a.md and v1/impeccable/a.md.\n`;
  assert.match(commit(t, { "r1/whole-page-1.md": report, ...BOTH }), /cites gym\/impeccable\/a\.md/);
});

test("a path, or anything but two ids, on the Method line is refused (#987)", (t) => {
  for (const line of [
    "Method: dual-agent (A: impeccable/a.md · B: impeccable/b.md)",
    "**Method:** dual-agent (A: a726c89d5c922c9ec · B: r1/v1/impeccable/b.md). Both judged e1872c0.",
    "Method: dual-agent (A: <id> · B: <id>)",
    "Method: dual-agent",
  ])
    assert.match(commit(t, { "r1/v1/whole-page-1.md": `\n${line}\n`, ...BOTH }), /Method line/, line);
  assert.equal(commit(t, { "r1/v1/whole-page-1.md": "**Method:** dual-agent (A: `a1` · B: `b2`). Both judged e1872c0.\n", ...BOTH }), null);
});

test("the guard reads the repository the command commits in, and only commits (#987)", (t) => {
  const bad = { "r1/v1/whole-page-1.md": METHOD };
  for (const command of ["git -C ROOT commit -m round", "cd ROOT && git add -A && git commit -qm round"]) assert.match(commit(t, bad, { command, cwd: os.tmpdir() }), /v1\/impeccable\/a\.md/, command);
  for (const command of ["git status", "echo 'git commit'"]) assert.equal(commit(t, bad, { command }), null, command);
});

test("a report already committed and unchanged does not hold up a later commit (#987)", (t) => {
  const { root, git } = repo(t);
  put(root, { "r1/v1/whole-page-1.md": METHOD, "page.html": "a\n" });
  git("add", "-A");
  git("commit", "-qm", "old round");
  put(root, { "page.html": "b\n" });
  assert.equal(run("round-commit-guard.sh", { cwd: root, tool_input: { command: "git commit -am fix" } }).stdout, "");
});

test("an assessment subagent's report gets its id written beside it (#987)", (t) => {
  const { root } = repo(t);
  put(root, BOTH);
  const write = (name, agent) => run("assessment-id.sh", { tool_name: "Write", cwd: root, agent_id: agent, tool_input: { file_path: path.join(root, name) } });
  assert.equal(write("r1/v1/impeccable/a.md", "a726").status, 0);
  assert.equal(fs.readFileSync(path.join(root, "r1/v1/impeccable/a.id"), "utf8"), "a726\n");
  assert.equal(write("r1/v1/impeccable/b.md", undefined).status, 0);
  assert.equal(fs.existsSync(path.join(root, "r1/v1/impeccable/b.id")), false, "the building session's own write names no assessor");
});

test("redirects, quoting, subshells and wrappers do not hide a commit (#987)", (t) => {
  const loose = { "r1/v1/whole-page-1.md": METHOD, "page.html": "a\n" };
  for (const command of [
    "git add -A 2>/dev/null && git commit -m round",
    "git add -A 2>&1 | tail -1; git commit -m round > out.log 2>&1",
    'git add -A && git commit --message="round one" # done',
    "git add -A && \\\ngit commit -m round",
    "git add -A && git commit -F - <<'EOF'\ncd /nowhere\nEOF",
    "git add -A && if true; then timeout -k 5 60 git commit -m 'it'\\''s'; fi",
    "(cd /tmp && ls); git add -A && git commit -m 'cd into it'",
    "git add r1/v1/*.md && git commit -m round",
    'cd "$(pwd)" && git add -A && git commit -m round',
  ])
    assert.match(commit(t, {}, { loose, command }) ?? "allowed", /impeccable\/a\.md/, command);
  const whole = { ...loose, ...BOTH };
  assert.match(commit(t, {}, { loose: whole, command: "git add r1/v1/*.md && git commit -m round" }) ?? "allowed", /impeccable\/a\.md/, "a shell glob stops at a folder");
  assert.equal(commit(t, {}, { loose: whole, command: "git add -A && \\\ngit commit -m round" }), null);
});

test("a commit that unstages the report, a dry run or a merge's own files are let be (#987)", (t) => {
  const { root, git } = repo(t);
  const say = (command) => run("round-commit-guard.sh", { cwd: root, tool_input: { command } }).stdout;
  put(root, { "page.html": "a\n" });
  git("add", "-A");
  git("commit", "-qm", "base");
  git("checkout", "-qb", "other");
  put(root, { "r1/v1/whole-page-1.md": METHOD });
  git("add", "-A");
  assert.match(say("git commit -m round"), /impeccable/);
  for (const command of ["git reset -q && git commit -m fix", "git reset HEAD -- r1 && git commit -m fix", "git restore --staged r1 && git commit -m fix", "git rm -q --cached r1/v1/whole-page-1.md && git commit -m fix", "git commit --dry-run"])
    assert.equal(say(command), "", command);
  git("commit", "-qm", "an old round");
  git("checkout", "-q", "-");
  git("merge", "-q", "--no-ff", "--no-commit", "other");
  assert.equal(say("git commit --no-edit"), "");
});

test("-a stages a tracked report, and only a report's own Method line marks one (#987)", (t) => {
  const { root, git } = repo(t);
  put(root, { "r1/v1/whole-page-1.md": "draft\n" });
  git("add", "-A");
  git("commit", "-qm", "draft");
  put(root, { "r1/v1/whole-page-1.md": METHOD });
  assert.match(run("round-commit-guard.sh", { cwd: root, tool_input: { command: "git commit -am fix" } }).stdout, /impeccable\/a\.md/);
  assert.equal(commit(t, { "docs/research/note.md": "Method. I read impeccable 4.5.0 and the docs/impeccable/ folder.\n" }), null);
  assert.match(commit(t, { "r1/v1/whole-page-1.md": "Merged from impeccable/a.md.\n" }), /cites impeccable\/a\.md/);
});

test("what the guard cannot read it says, and lets through (#987)", (t) => {
  const { root, git } = repo(t);
  put(root, { "r1/whole-page-1.md": METHOD, "r1/gate/gate-round.json": "{", "r1/v1/impeccable/a.md": "A\n", "r1/v1/impeccable/b.md": "B\n" });
  git("add", "-A");
  const say = (command, env) => spawnSync("/bin/bash", [path.join(HOOKS, "round-commit-guard.sh")], { input: JSON.stringify({ cwd: root, tool_input: { command } }), encoding: "utf8", env: { ...process.env, ...env } });
  assert.match(say("git commit -m x").stderr, /gate-round\.json will not read/);
  assert.match(say("git add nowhere.md; git commit -m x").stderr, /would fail/);
  assert.match(say('git add "$UNSET"; git commit -m x').stderr, /goes unchecked/);
  const unwritable = say("git commit -m x", { TMPDIR: path.join(root, "none") });
  assert.deepEqual([unwritable.status, unwritable.stdout], [0, ""]);
  assert.match(unwritable.stderr, /goes unchecked/);
  const bin = path.join(root, "bin");
  fs.mkdirSync(bin);
  fs.symlinkSync(execFileSync("which", ["cat"], { encoding: "utf8" }).trim(), path.join(bin, "cat"));
  const bare = spawnSync("/bin/bash", [path.join(HOOKS, "assessment-id.sh")], { input: '{"file_path":"r1/impeccable/a.md"}', encoding: "utf8", env: { ...process.env, PATH: bin } });
  assert.deepEqual([bare.status, /no jq on PATH/.test(bare.stderr)], [0, true]);
});

test("both hooks are wired in the plugin (#987)", () => {
  const { hooks } = JSON.parse(fs.readFileSync(path.join(__dirname, "..", "plugin", "hooks", "hooks.json"), "utf8"));
  const wired = (event, matcher) => hooks[event].filter((h) => h.matcher === matcher).flatMap((h) => h.hooks.map((x) => x.command)).join(" ");
  assert.match(wired("PreToolUse", "Bash"), /round-commit-guard\.sh/);
  assert.match(wired("PostToolUse", "Write|Edit"), /assessment-id\.sh/);
});
