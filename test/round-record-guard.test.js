"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { execFileSync, spawnSync } = require("node:child_process");

// code-edges loads: ../plugin/hooks/round-record-guard.mts
// code-edges loads: ../plugin/hooks/guard-decision.sh
const HOOK = path.join(__dirname, "..", "plugin", "hooks", "round-record-guard.sh");
const MARKER = "<!-- round-record: lucmoseley/mmm-infra#9 r2: v1-arches, v2-water -->";
const TABLE = "| Candidate | Purpose |\n|---|---|\n| v1-arches | a |\n| **v2-water** | b |";
const RECORD = `${MARKER}\n${TABLE}\n\n**Pick**\n\nBrief delta:\n`;
const rowOf = (candidate, round = 2) => ({ ticket: "lucmoseley/mmm-infra#9", round, candidate });

function hook(t, command, { rows = [], vault = true, script = true, files = {}, bin } = {}) {
  const home = fs.mkdtempSync(path.join(os.tmpdir(), "round-record-"));
  t.after(() => fs.rmSync(home, { recursive: true, force: true }));
  if (vault) {
    fs.mkdirSync(path.join(home, "design-vault", "data"), { recursive: true });
    fs.writeFileSync(path.join(home, "design-vault", "data", "plain-critic-log.jsonl"), typeof rows === "string" ? rows : rows.map((r) => `${JSON.stringify(r)}\n`).join(""));
    if (script) fs.writeFileSync(path.join(home, "design-vault", "plain-critic.py"), "");
  }
  for (const [name, text] of Object.entries(files)) {
    fs.mkdirSync(path.dirname(path.join(home, name)), { recursive: true });
    fs.writeFileSync(path.join(home, name), text);
  }
  const payload = { hook_event_name: "PreToolUse", tool_name: "Bash", cwd: home, tool_input: { command } };
  const env = { ...process.env, HOME: home };
  if (bin) {
    env.PATH = path.join(home, "bin");
    fs.mkdirSync(env.PATH);
    for (const tool of bin) fs.symlinkSync(execFileSync("which", [tool], { encoding: "utf8" }).trim(), path.join(env.PATH, tool));
  }
  return spawnSync("/bin/bash", [HOOK], { input: JSON.stringify(payload), encoding: "utf8", env });
}
function guard(t, command, options) {
  const run = hook(t, command, options);
  assert.equal(run.status, 0, run.stderr);
  if (!run.stdout) return null;
  const { permissionDecision, permissionDecisionReason } = JSON.parse(run.stdout).hookSpecificOutput;
  assert.equal(permissionDecision, "deny");
  return permissionDecisionReason;
}
const post = "gh issue comment 9 --body-file record.md";
const record = (t, body, more) => guard(t, post, { files: { "record.md": body }, ...more });

test("a round record posts only once every candidate has its plain-critic row (#943)", (t) => {
  assert.match(record(t, RECORD), /no plain-critic row for v1-arches, v2-water/);
  assert.match(record(t, RECORD, { rows: [rowOf("v1-arches"), rowOf("v2-water", 1)] }), /row for v2-water\./);
  assert.equal(record(t, RECORD, { rows: [rowOf("v1-arches"), rowOf("v2-water")] }), null);
});

test("a candidate in the table that the round-record line leaves out is owed too (#943)", (t) => {
  assert.match(record(t, RECORD.replace(", v2-water", ""), { rows: [rowOf("v1-arches")] }), /row for v2-water\./);
});

test("an empty Pick or Look line marks a record with no round-record line (#943)", (t) => {
  for (const line of ["**Pick**", "**Pick:**", "**Look** —", "- **Look:** _(empty)_"]) assert.match(record(t, `Round 2\n\n${line}\n\nmore`), /no `<!-- round-record/, line);
  for (const line of ["**Pick:** v1-arches, the clearest", "Pick one of these", "**Look** yes, abc1234"]) assert.equal(record(t, `Round 2\n\n${line}\n\nmore`), null, line);
});

test("every way of handing gh the body is read (#943)", (t) => {
  const files = { "record.md": RECORD, "rounds/r2.md": RECORD };
  const ways = [
    `gh issue comment 9 --body "${RECORD}"`,
    `cat > new.md <<'EOF'\n${RECORD}EOF\ngh issue comment 9 --body-file new.md`,
    "gh issue comment 9 -F record.md",
    "gh api repos/lucmoseley/mmm-infra/issues/9/comments -F body=@record.md",
    "gh api -X POST repos/lucmoseley/mmm-infra/issues/9/comments --field 'body=@record.md'",
    "gh issue comment 9 --body-file ~/record.md",
    'gh issue comment 9 --body-file "$HOME/record.md"',
    "cd rounds && gh issue comment 9 --body-file r2.md",
    "f=rounds/r2.md; gh issue comment 9 --body-file \"$f\"",
    'gh issue comment 9 --body "$(cat rounds/r2.md)"',
    'gh api repos/lucmoseley/mmm-infra/issues/9/comments -f body="$(cat rounds/r2.md)"',
    "gh issue comment 9 --body-file - < rounds/r2.md",
    "cat rounds/r2.md | gh issue comment 9 -F -",
    "gh -R lucmoseley/mmm-infra issue comment 9 -F rounds/r2.md",
  ];
  for (const command of ways) assert.match(guard(t, command, { files }), /no plain-critic row/, command);
});

test("a command that posts no round record is let through (#943)", (t) => {
  const files = { "record.md": RECORD };
  assert.equal(guard(t, "cat record.md # gh comment", { files }), null);
  for (const read of ["gh issue view 9 --comments", "gh api repos/lucmoseley/mmm-infra/issues/9/comments"]) assert.equal(guard(t, `cat > r.md <<'E'\n${RECORD}E\n${read}`), null, read);
  assert.equal(guard(t, "cat record.md; gh issue comment 9 --body 'the draft is above'", { files }), null);
  assert.equal(record(t, "A plain comment.", { rows: "<<<<<<< HEAD\n" }), null);
});

test("a table row for another round's candidate is owed nothing, nor is one in another table (#943)", (t) => {
  const rows = [rowOf("v1-arches"), rowOf("v2-water")];
  assert.equal(record(t, RECORD.replace("| v1-arches | a |", "| v7-old (round 1) | led |\n| v1-arches | a |"), { rows }), null);
  assert.equal(record(t, `${RECORD}\n| Delta | From |\n|---|---|\n| v7-old | led |\n`, { rows }), null);
});

test("a machine with no vault, or one behind, is told how to get the plain critic (#943)", (t) => {
  assert.match(record(t, RECORD, { vault: false }), /clone lucmoseley\/design-vault/);
  assert.match(record(t, RECORD, { script: false }), /up to origin\/main first/);
});

test("a broken row for the round's ticket refuses its record, and another broken line does not (#943)", (t) => {
  const files = { "record.md": RECORD };
  const whole = [rowOf("v1-arches"), rowOf("v2-water")].map((r) => `${JSON.stringify(r)}\n`).join("");
  assert.equal(hook(t, post, { files, rows: `${whole}{"ticket":"lucmoseley/mmm-infra#9",\n` }).status, 1);
  assert.equal(record(t, RECORD, { rows: `<<<<<<< HEAD\n${whole}` }), null);
});

test("a row in a worktree of the vault, not yet landed, counts (#943)", (t) => {
  const waiting = [rowOf("v1-arches"), rowOf("v2-water")].map((r) => `${JSON.stringify(r)}\n`).join("");
  const files = { "record.md": RECORD, "design-vault/.claude/worktrees/r2/data/plain-critic-log.jsonl": waiting };
  assert.equal(guard(t, post, { files }), null);
});

test("what it cannot check it allows and says so, and an unrelated command starts no node (#943)", (t) => {
  const gone = hook(t, "gh issue comment 9 --body-file gone.md");
  assert.deepEqual([gone.status, gone.stdout], [0, ""]);
  assert.match(gone.stderr, /gone\.md is not there to read/);
  for (const [bin, missing] of [[["cat", "dirname", "jq"], "node"], [["cat", "dirname", "node"], "jq"]]) {
    const run = hook(t, `gh issue comment 9 --body "${RECORD}"`, { bin });
    assert.deepEqual([run.status, run.stdout], [0, ""]);
    assert.match(run.stderr, new RegExp(`no ${missing} on PATH`));
  }
  const other = hook(t, "ls", { bin: ["cat"] });
  assert.deepEqual([other.status, other.stdout, other.stderr], [0, "", ""]);
});

test("the line plain-critic.py log prints is the one this reads (#943)", (t) => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "round-line-"));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  const told = { project: "mmm-infra", ticket: "lucmoseley/mmm-infra#9", round: 2, asset: "web-surface", model: "m", brief: "b", stand_ins: [], report: "r", candidates: { "v1-arches": ["a.png"] } };
  fs.mkdirSync(path.join(dir, "gate"));
  fs.writeFileSync(path.join(dir, "gate", "plain-round.json"), JSON.stringify(told));
  fs.writeFileSync(path.join(dir, "gate", "plain-only.json"), JSON.stringify({ "v1-arches": { faults: [], tokens: 0 } }));
  const log = path.join(dir, "log.jsonl");
  const printed = execFileSync("python3", [path.join(__dirname, "..", "plain-critic.py"), "log", dir, "--log", log], { encoding: "utf8", env: { ...process.env, PLAIN_CRITIC_WORK: path.join(dir, "work") } });
  assert.match(record(t, printed), /no plain-critic row for v1-arches\./);
  assert.equal(record(t, printed, { rows: fs.readFileSync(log, "utf8") }), null);
});
