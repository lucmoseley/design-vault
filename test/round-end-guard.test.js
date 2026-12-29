"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { execFileSync, spawnSync } = require("node:child_process");

const HOOKS = path.join(__dirname, "..", "plugin", "hooks");
const TICKET = "lucmoseley/health-and-fitness#9";
const MARKER = `<!-- round-record: ${TICKET} r2: v1-arches -->`;
const BLIND = `${MARKER}\n\n**Pick**\n\nBrief delta:\n`;
const ANSWERED = `${MARKER}\n\n**Pick** v1-arches, 70%, in session\n`;

function home(t) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "round-end-"));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  return dir;
}
function put(file, text) {
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, text);
}
const owedIn = (dir) => path.join(dir, ".claude", "design-round-owed", "s1.jsonl");
const owing = (dir) => put(owedIn(dir), `${JSON.stringify({ ticket: TICKET, round: 2 })}\n`);

function stop(dir, comments, payload = {}) {
  const gh = path.join(dir, "bin", "gh");
  const out = comments === null ? "exit 1" : `cat <<'END'\n${comments.map((c) => JSON.stringify(c)).join("\n")}\nEND`;
  put(gh, `#!/bin/sh\n[ "$2" = repos/lucmoseley/health-and-fitness/issues/9/comments ] || exit 2\n${out}\n`);
  fs.chmodSync(gh, 0o755);
  const run = spawnSync("bash", [path.join(HOOKS, "round-end-guard.sh")], {
    input: JSON.stringify({ hook_event_name: "Stop", session_id: "s1", ...payload }),
    encoding: "utf8",
    env: { ...process.env, HOME: dir, PATH: `${path.dirname(gh)}:${process.env.PATH}` },
  });
  assert.equal(run.status, 0, run.stderr);
  if (!run.stdout) return null;
  const { decision, reason } = JSON.parse(run.stdout);
  assert.equal(decision, "block");
  return reason;
}

test("a session whose critics ran cannot end without the round's record", (t) => {
  const dir = home(t);
  assert.equal(stop(dir, []), null, "no round owed");
  owing(dir);
  assert.match(stop(dir, ["## Answer\nfive designs judged"]), /round 2 has no round record/);
  assert.match(stop(dir, [BLIND.replace(" r2:", " r1:")]), /has no round record/);
  assert.match(stop(dir, null), /could not be checked/);
  assert.equal(stop(dir, ["other", BLIND]), null);
  assert.match(stop(dir, [], { stop_hook_active: true }), /has no round record/);
  assert.equal(stop(dir, [], { background_tasks: [{ id: "b1" }] }), null);
  assert.equal(stop(dir, [], { last_assistant_message: "stuck\nfailed: gh is down" }), null);
});

test("an answered record owes a round-log row, in the vault or a worktree of it", (t) => {
  const dir = home(t);
  owing(dir);
  assert.match(stop(dir, [ANSWERED]), /no row in data\/round-log\.jsonl/);
  const log = path.join(dir, "design-vault", ".claude", "worktrees", "w", "data", "round-log.jsonl");
  put(log, `${JSON.stringify({ ticket: TICKET, round: 1 })}\n`);
  assert.match(stop(dir, [ANSWERED]), /no row/);
  put(log, `${JSON.stringify({ ticket: TICKET, round: 2 })}\n`);
  assert.equal(stop(dir, [ANSWERED]), null);
});

test("posting an answered record notes the row as owed to the posting session", (t) => {
  const dir = home(t);
  put(path.join(dir, "design-vault", "data", "plain-critic-log.jsonl"), `${JSON.stringify({ ticket: TICKET, round: 2, candidate: "v1-arches" })}\n`);
  const post = (body) => {
    put(path.join(dir, "r.md"), body);
    const input = JSON.stringify({ session_id: "s1", cwd: dir, tool_input: { command: "gh issue comment 9 --body-file r.md" } });
    const out = execFileSync("bash", [path.join(HOOKS, "round-record-guard.sh")], { input, encoding: "utf8", env: { ...process.env, HOME: dir } });
    assert.equal(out, "");
  };
  post(BLIND);
  assert.equal(fs.existsSync(owedIn(dir)), false);
  post(ANSWERED);
  assert.match(stop(dir, [ANSWERED]), /no row/);
});

test("the plugin runs the guard at Stop", () => {
  const { hooks } = JSON.parse(fs.readFileSync(path.join(HOOKS, "hooks.json"), "utf8"));
  assert.match(hooks.Stop.flatMap((entry) => entry.hooks.map((h) => h.command)).join(), /round-end-guard\.sh/);
});
