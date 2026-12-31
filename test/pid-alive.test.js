"use strict";
const assert = require("node:assert/strict");
const { spawnSync } = require("node:child_process");
const { test } = require("node:test");
const { pidAlive } = require("../plugin/skills/design-round/scripts/pid-alive.mts");

test("a running process is alive", () => {
  assert.equal(pidAlive(process.pid), true);
});

test("a process that has ended is not alive", () => {
  const { pid } = spawnSync(process.execPath, ["-e", ""]);
  assert.equal(pidAlive(pid), false);
});

test("a process that refuses the signal with EPERM is alive (#1028)", (t) => {
  t.mock.method(process, "kill", () => {
    throw Object.assign(new Error("EPERM"), { code: "EPERM" });
  });
  assert.equal(pidAlive(4321), true);
});
