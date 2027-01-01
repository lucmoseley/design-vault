"use strict";
require("./no-git-env");
const assert = require("node:assert/strict");
const { spawnSync } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { after, test } = require("node:test");
const { idleMachine } = require("./idle-machine");

const dir = fs.mkdtempSync(path.join(os.tmpdir(), "retry-red-parts-"));
after(() => fs.rmSync(dir, { recursive: true, force: true }));
const IDLE = idleMachine(dir);

test("after a red shard, a run naming the long suite's file in the same job runs only the parts red there (#1077)", () => {
  const root = path.join(dir, "vault");
  const temp = path.join(dir, "runner-temp");
  fs.mkdirSync(path.join(root, "test"), { recursive: true });
  fs.mkdirSync(temp);
  for (const file of ["all.sh", "run-lanes.sh"]) fs.copyFileSync(path.join(__dirname, file), path.join(root, "test", file));
  const all = path.join(root, "test", "all.sh");
  fs.writeFileSync(all, fs.readFileSync(all, "utf8").replace(/^registry='/m, "registry='python3 test/long.test.py\npython3 test/other.test.py\n"));
  fs.writeFileSync(path.join(root, "test", "plan-shard.js"),
    'console.log("python3 test/long.test.py --part=2/4\\npython3 test/long.test.py --part=3/4\\npython3 test/other.test.py")');
  fs.writeFileSync(path.join(root, "test", "long.test.py"), "import sys\nsys.exit(sys.argv[1] == '--part=2/4')\n");
  fs.writeFileSync(path.join(root, "test", "other.test.py"), "");

  const env = { ...process.env, ...IDLE, CI: "1", RUNNER_TEMP: temp };
  for (const key of ["VAULT_SUITE_TIMES", "VAULT_RED_SUITES", "GIT_INDEX_FILE", "WFC_GATE_SEAT"]) delete env[key];
  const all_sh = (...args) => spawnSync("bash", ["test/all.sh", ...args], { cwd: root, env, encoding: "utf8" });

  const shard = all_sh("--shard=1/1");
  assert.equal(shard.status, 1, shard.stderr + shard.stdout);
  const retry = all_sh("--plan", "test/long.test.py", "test/other.test.py");
  assert.equal(retry.stdout, "RUN python3 test/long.test.py --part=2/4\nRUN python3 test/other.test.py\n", retry.stderr);
});
