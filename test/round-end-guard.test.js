"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { execFileSync, spawnSync } = require("node:child_process");
require("./no-git-env.js");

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
    env: { ...process.env, HOME: dir, WFC_GH: gh },
  });
  assert.equal(run.status, 0, run.stderr);
  if (!run.stdout) return null;
  const { decision, reason } = JSON.parse(run.stdout);
  assert.equal(decision, "block");
  return reason;
}

test("a session whose critics ran cannot end without the round's record (#986)", (t) => {
  const dir = home(t);
  assert.equal(stop(dir, []), null, "no round owed");
  owing(dir);
  assert.match(stop(dir, ["## Answer\nfive designs judged"]), /round 2 has no round record[\s\S]*opens `failed:`/);
  assert.match(stop(dir, [BLIND.replace(" r2:", " r1:")]), /has no round record/);
  owing(dir);
  assert.match(stop(dir, null), /could not be checked/);
  assert.match(stop(dir, [MARKER]), /no Pick or Look line/);
  assert.match(stop(dir, [], { stop_hook_active: true }), /has no round record/);
  assert.equal(stop(dir, [], { background_tasks: [{ type: "subagent" }] }), null);
  assert.equal(stop(dir, [], { background_tasks: [{ type: "shell", command: "python3 plain-critic.py run r1" }] }), null);
  assert.match(stop(dir, [], { background_tasks: [{ type: "shell", command: "python3 -m http.server" }] }), /has no round record/);
  assert.equal(stop(dir, [], { last_assistant_message: "stuck\nfailed: gh is down" }), null);
  assert.equal(stop(dir, ["other", BLIND]), null);
  assert.equal(fs.existsSync(owedIn(dir)), false, "a settled round is cleared");
});

test("an answered record owes a round-log row, in the vault or a worktree of it (#986)", (t) => {
  const dir = home(t);
  owing(dir);
  assert.match(stop(dir, [ANSWERED]), /no row in data\/round-log\.jsonl/);
  const log = path.join(dir, "design-vault", ".claude", "worktrees", "w", "data", "round-log.jsonl");
  put(log, `${JSON.stringify({ ticket: TICKET, round: 1 })}\n`);
  assert.match(stop(dir, [ANSWERED]), /no row/);
  put(log, `${JSON.stringify({ ticket: TICKET, round: 2 })}\n`);
  assert.equal(stop(dir, [ANSWERED]), null);
});

test("posting an answered record notes the row as owed to the posting session (#986)", (t) => {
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

test("the plugin runs the guard at Stop (#986)", () => {
  const { hooks } = JSON.parse(fs.readFileSync(path.join(__dirname, "..", "plugin", "hooks", "hooks.json"), "utf8"));
  assert.match(hooks.Stop.flatMap((entry) => entry.hooks.map((h) => h.command)).join(), /round-end-guard\.sh/);
});

test("a round waiting on a blocked.md answer may end, and a round that will not settle is let go after five (#986)", (t) => {
  const dir = home(t);
  const folder = path.join(dir, "rounds", "r2");
  put(owedIn(dir), `${JSON.stringify({ ticket: TICKET, round: 2, folder })}\n`);
  put(path.join(folder, "blocked.md"), "**Answer**\n");
  assert.equal(stop(dir, []), null);
  owing(dir);
  put(path.join(folder, "blocked.md"), "**Answer** narrow it\n");
  put(owedIn(dir), `${JSON.stringify({ ticket: TICKET, round: 2, folder })}\n`);
  for (let n = 0; n < 5; n++) assert.match(stop(dir, []), /has no round record/);
  assert.equal(stop(dir, []), null);
});

test("gate.js list is refused in a repo that names design-round and does not enable the plugin (#986)", (t) => {
  const dir = home(t);
  put(path.join(dir, ".git"), "gitdir: elsewhere\n");
  put(path.join(dir, "CLAUDE.md"), "Design work runs through design-vault:design-round.\n");
  const gate = path.join(__dirname, "..", "plugin", "skills", "design-round", "scripts", "gate.js");
  const list = () => spawnSync("node", [gate, "list"], { cwd: dir, encoding: "utf8", env: { ...process.env, CLAUDE_CODE_SESSION_ID: "s1", CLAUDE_CONFIG_DIR: path.join(dir, "config") } }).stderr;
  assert.match(list(), /does not enable the design-vault@lucmoseley plugin/);
  put(path.join(dir, ".claude", "settings.json"), JSON.stringify({ enabledPlugins: { "design-vault@lucmoseley": true } }));
  assert.doesNotMatch(list(), /does not enable/);
});

test("a row landed on origin/main counts where the vault's checkout is behind (#986)", (t) => {
  const dir = home(t);
  const vault = path.join(dir, "design-vault");
  const log = path.join(vault, "data", "round-log.jsonl");
  put(log, `${JSON.stringify({ ticket: TICKET, round: 2 })}\n`);
  const git = (...args) => execFileSync("git", ["-C", vault, "-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.hooksPath=/dev/null", ...args], { stdio: "pipe" });
  git("init", "-q");
  git("add", "-A");
  git("commit", "-qm", "row");
  git("update-ref", "refs/remotes/origin/main", "HEAD");
  fs.rmSync(log);
  owing(dir);
  assert.equal(stop(dir, [ANSWERED]), null);
});
