"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { execFileSync, spawnSync } = require("node:child_process");

const SHARED = path.join(__dirname, "..", "plugin", "hooks", "guard-decision.sh");

function decide(t, event, body, { tools } = {}) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "guard-decision-"));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  fs.copyFileSync(SHARED, path.join(dir, "guard-decision.sh"));
  fs.writeFileSync(path.join(dir, "stub-guard.mts"), body);
  const env = { ...process.env };
  if (tools) {
    env.PATH = path.join(dir, "bin");
    fs.mkdirSync(env.PATH);
    for (const tool of tools) fs.symlinkSync(execFileSync("which", [tool], { encoding: "utf8" }).trim(), path.join(env.PATH, tool));
  }
  const script = '. "$1/guard-decision.sh"; guard_decide stub-guard "$2" "this call" "$3"';
  return spawnSync("/bin/bash", ["-c", script, "bash", dir, event, '{"why":"not \\"yet\\""}'], { encoding: "utf8", env });
}
const REFUSE = 'process.stdout.write(JSON.parse(process.getBuiltinModule("node:fs").readFileSync(0, "utf8")).why);';

test("each event gets the refusal in its own shape, with the .mts's reason (#1027)", (t) => {
  const shapes = {
    PreToolUse: { hookSpecificOutput: { hookEventName: "PreToolUse", permissionDecision: "deny", permissionDecisionReason: 'not "yet"' } },
    Stop: { decision: "block", reason: 'not "yet"' },
  };
  for (const [event, shape] of Object.entries(shapes)) {
    const done = decide(t, event, REFUSE);
    assert.equal(done.status, 0, done.stderr);
    assert.deepEqual(JSON.parse(done.stdout), shape, event);
  }
});

test("an event with no refusal shape fails loudly (#1027)", (t) => {
  for (const body of [REFUSE, ""]) {
    const done = decide(t, "PostToolUse", body);
    assert.notEqual(done.status, 0);
    assert.equal(done.stdout, "");
    assert.match(done.stderr, /stub-guard: no refusal shape for PostToolUse/);
  }
});

test("a .mts that fails exits 1, and one that prints nothing allows (#1027)", (t) => {
  assert.equal(decide(t, "Stop", "process.exit(3);").status, 1);
  const silent = decide(t, "Stop", "");
  assert.deepEqual([silent.status, silent.stdout], [0, ""]);
});

test("a missing node or jq is named, and the call goes unchecked (#1027)", (t) => {
  for (const [tools, missing] of [[["jq"], "node"], [["node"], "jq"]]) {
    const done = decide(t, "Stop", REFUSE, { tools });
    assert.deepEqual([done.status, done.stdout], [0, ""], missing);
    assert.equal(done.stderr, `stub-guard: no ${missing} on PATH, so this call goes unchecked\n`);
  }
});

test("each round guard finds the shared file when run by its bare name (#1027)", (t) => {
  const home = fs.mkdtempSync(path.join(os.tmpdir(), "round-bare-home-"));
  t.after(() => fs.rmSync(home, { recursive: true, force: true }));
  const owed = path.join(home, ".claude", "design-round-owed");
  fs.mkdirSync(owed, { recursive: true });
  fs.writeFileSync(path.join(owed, "s1.jsonl"), "");
  const input = JSON.stringify({ session_id: "s1", cwd: home, tool_input: { command: "git commit -m x && gh issue comment 1 --body hi" } });
  for (const guard of ["round-record-guard.sh", "round-commit-guard.sh", "round-end-guard.sh"]) {
    const done = spawnSync("/bin/bash", [guard], { cwd: path.dirname(SHARED), input, encoding: "utf8", env: { ...process.env, HOME: home } });
    assert.equal(done.status, 0, `${guard}: ${done.stderr}`);
    assert.doesNotMatch(done.stderr, /guard-decision|command not found/, guard);
  }
});
