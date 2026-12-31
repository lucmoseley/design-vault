"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { spawnSync } = require("node:child_process");

const SCRIPT = path.join(__dirname, "..", "plain-critic-log.mts");

const row = {
  date: "2026-12-28", project: "mmm-infra", ticket: "lucmoseley/mmm-infra#9", round: 2, candidate: "v1-arches", model: "claude-opus-5-6",
  plain_only: { P0: 0, P1: 1, P2: 2, P3: 0 }, fixed: 1, not_there: 1, declined: 1, report: "https://example.com/r2/whole-page.md",
};
const log = (...rows) => rows.map((r) => `${JSON.stringify(r)}\n`).join("");
function readFaults(text, previous = "") {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "plain-critic-log-"));
  try {
    const [log, before] = [path.join(dir, "log.jsonl"), path.join(dir, "previous.jsonl")];
    fs.writeFileSync(log, text);
    fs.writeFileSync(before, previous);
    const run = spawnSync(process.execPath, [SCRIPT, "--log", log, "--previous", before], { encoding: "utf8" });
    const faults = [...run.stderr.matchAll(/^ {2}([\w-]+): /gm)].map(([, rule]) => rule);
    assert.equal(run.status, faults.length ? 1 : 0, run.stderr);
    return faults;
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
}

test("a whole row passes, one with nothing plain-only included (#943)", () => {
  const none = { ...row, candidate: "v2-water", plain_only: { P0: 0, P1: 0, P2: 0, P3: 0 }, fixed: 0, not_there: 0, declined: 0 };
  assert.deepEqual(readFaults(log(row, none)), []);
});

test("each broken field is refused by its rule (#943)", () => {
  const broken = {
    "unknown-field": { fault: "the menu is faint" },
    date: { date: "2026-13-01" },
    project: { project: "" },
    model: { model: null },
    report: { report: "the menu is faint" },
    ticket: { ticket: "#9" },
    round: { round: 0 },
    candidate: { candidate: "arches" },
    "plain-only": { plain_only: { P0: 0 } },
    outcome: { fixed: 2 },
  };
  for (const [rule, change] of Object.entries(broken)) assert.deepEqual(readFaults(log({ ...row, ...change })), [rule], rule);
});

test("a round's candidate has one row, and a row HEAD holds never changes (#943)", () => {
  assert.deepEqual(readFaults(log(row, row)), ["duplicate-candidate"]);
  assert.deepEqual(readFaults(log(row, { ...row, round: 3 }), log(row)), []);
  assert.deepEqual(readFaults(log({ ...row, fixed: 0, declined: 2 }), log(row)), ["rewrite"]);
  assert.deepEqual(readFaults("", log(row)), ["rewrite"]);
});
