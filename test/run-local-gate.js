"use strict";
const { spawnSync } = require("node:child_process");
const path = require("node:path");
const { resolveCore } = require("../scripts/lib/resolve-core.js");

const GATE_LIB = path.join(resolveCore(), "scripts", "lib", "precommit-gate.sh");
const AS_THE_CORE_HOOK_RUNS_IT = '. "$1"; gate_begin_apart; . ./.husky/pre-commit.local; exit "$gate_rc"';

module.exports = function runLocalGate(cwd, env = {}) {
  return spawnSync("sh", ["-ec", AS_THE_CORE_HOOK_RUNS_IT, "sh", GATE_LIB], { cwd, encoding: "utf8", env: { ...process.env, ...env } });
};
