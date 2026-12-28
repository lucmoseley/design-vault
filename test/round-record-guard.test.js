"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { spawnSync } = require("node:child_process");

const HOOK = path.join(__dirname, "..", "plugin", "hooks", "round-record-guard.sh");
const MARKER = "<!-- round-record: lucmoseley/mmm-infra#9 r2: v1-arches, v2-water -->";
const TABLE = "| Candidate | Purpose |\n|---|---|\n| v1-arches | a |\n| **v2-water** | b |";
const RECORD = `${MARKER}\n${TABLE}\n\n**Pick**\n\nBrief delta:\n`;
const rowOf = (candidate, round = 2) => ({ ticket: "lucmoseley/mmm-infra#9", round, candidate });

function guard(t, command, { rows = [], vault = true, files = {} } = {}) {
  const home = fs.mkdtempSync(path.join(os.tmpdir(), "round-record-"));
  t.after(() => fs.rmSync(home, { recursive: true, force: true }));
  if (vault) {
    fs.mkdirSync(path.join(home, "design-vault", "data"), { recursive: true });
    fs.writeFileSync(path.join(home, "design-vault", "data", "plain-critic-log.jsonl"), rows.map((r) => `${JSON.stringify(r)}\n`).join(""));
  }
  for (const [name, text] of Object.entries(files)) fs.writeFileSync(path.join(home, name), text);
  const payload = { hook_event_name: "PreToolUse", tool_name: "Bash", cwd: home, tool_input: { command } };
  const run = spawnSync("bash", [HOOK], { input: JSON.stringify(payload), encoding: "utf8", env: { ...process.env, HOME: home } });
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
  const files = { "record.md": RECORD };
  const ways = [
    `gh issue comment 9 --body "${RECORD}"`,
    `cat > new.md <<'EOF'\n${RECORD}EOF\ngh issue comment 9 --body-file new.md`,
    "gh issue comment 9 -F record.md",
    "gh api repos/lucmoseley/mmm-infra/issues/9/comments -F body=@record.md",
    "gh api -X POST repos/lucmoseley/mmm-infra/issues/9/comments --field 'body=@record.md'",
    "gh issue comment 9 --body-file ~/record.md",
  ];
  for (const command of ways) assert.match(guard(t, command, { files }), /no plain-critic row/, command);
});

test("any other command, and a machine with no vault, is let through (#943)", (t) => {
  assert.equal(guard(t, "cat record.md # gh", { files: { "record.md": RECORD } }), null);
  assert.equal(record(t, "A plain comment."), null);
  assert.equal(record(t, RECORD, { vault: false }), null);
});
