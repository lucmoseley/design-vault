"use strict";
require("./no-git-env");
const assert = require("node:assert/strict");
const { spawnSync } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { after, test } = require("node:test");
const { idleMachine } = require("./idle-machine");
const { allShEnv, buildScratchVault } = require("./scratch-vault");

const dir = fs.mkdtempSync(path.join(os.tmpdir(), "retry-red-parts-"));
after(() => fs.rmSync(dir, { recursive: true, force: true }));
const IDLE = idleMachine(dir);

test("after a red shard, a run naming the long suite's file in the same job runs only the parts red there (#1077)", () => {
  const read = (file) => fs.readFileSync(path.join(__dirname, file), "utf8");
  const temp = path.join(dir, "runner-temp");
  fs.mkdirSync(temp);
  const root = buildScratchVault(path.join(dir, "vault"), {
    "run-lanes.sh": read("run-lanes.sh"),
    "lane-readers.sh": read("lane-readers.sh"),
    "plan-shard.js": 'console.log("python3 test/long.test.py --part=2/4\\npython3 test/long.test.py --part=3/4\\npython3 test/other.test.py")',
    "long.test.py": "import os, sys\nassert 'VAULT_RED_SUITES' not in os.environ\nsys.exit(sys.argv[1] == '--part=2/4')\n",
    "other.test.py": "",
  });
  const allShPath = path.join(root, "test", "all.sh");
  fs.writeFileSync(allShPath, read("all.sh").replace(/^registry='/m, "registry='python3 test/long.test.py\npython3 test/other.test.py\n"));

  const env = allShEnv({ ...IDLE, CI: "1", RUNNER_TEMP: temp, VAULT_RED_SUITES: undefined, GIT_INDEX_FILE: undefined });
  const allSh = (...args) => spawnSync("bash", ["test/all.sh", ...args], { cwd: root, env, encoding: "utf8" });
  const readRecorded = () => fs.readFileSync(path.join(temp, "vault-red-suites"), "utf8");
  const oneRed = "python3 test/long.test.py --part=2/4\n";

  const shard = allSh("--shard=1/1");
  assert.deepEqual([shard.status, shard.stderr, readRecorded()], [1, "FAIL test/long.test.py\n", oneRed], shard.stdout);
  const plan = allSh("--plan", "test/long.test.py", "test/other.test.py");
  assert.deepEqual([plan.status, plan.stdout], [0, "RUN python3 test/long.test.py --part=2/4\nRUN python3 test/other.test.py\n"], plan.stderr);
  const retry = allSh("test/long.test.py");
  assert.deepEqual([retry.status, retry.stderr, readRecorded()], [1, "FAIL test/long.test.py\n", oneRed], retry.stdout);
});
