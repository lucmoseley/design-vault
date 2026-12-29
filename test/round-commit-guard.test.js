"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { execFileSync, spawnSync } = require("node:child_process");
require("./no-git-env");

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
  assert.match(commit(t, {}, { loose: { ...report, ...BOTH }, command: "git add r1/v1/whole-page-1.md && git commit -m round" }), /impeccable\/a\.md/);
});

test("a report over several candidates owes each candidate's two reports (#987)", (t) => {
  const round = { "r1/gate/gate-round.json": JSON.stringify({ pages: { v1: "v1.html", v2: "v2.html" } }), "r1/whole-page-1.md": METHOD, ...BOTH };
  assert.match(commit(t, round), /v2\/impeccable\/a\.md/);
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
  for (const command of ["git -C ROOT commit -m round", "cd ROOT && git add -A && git commit -qm round"]) assert.match(commit(t, bad, { command, cwd: os.tmpdir() }), /impeccable/, command);
  assert.equal(commit(t, bad, { command: "git status" }), null);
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

test("both hooks are wired in the plugin (#987)", () => {
  const { hooks } = JSON.parse(fs.readFileSync(path.join(HOOKS, "hooks.json"), "utf8"));
  const wired = (event, matcher) => hooks[event].filter((h) => h.matcher === matcher).flatMap((h) => h.hooks.map((x) => x.command)).join(" ");
  assert.match(wired("PreToolUse", "Bash"), /round-commit-guard\.sh/);
  assert.match(wired("PostToolUse", "Write|Edit"), /assessment-id\.sh/);
});
