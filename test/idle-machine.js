"use strict";
const fs = require("node:fs");
const path = require("node:path");
const { fakeMeminfo } = require("./meminfo-fake");
const { fakePs } = require("./ps-fake");

const LANES_SH = fs.readFileSync(path.join(__dirname, "run-lanes.sh"), "utf8");
const parseSetting = (name) => Number(LANES_SH.match(new RegExp(`^${name}=(\\d+)$`, "m"))[1]);
const MARGIN_PCT = parseSetting("margin_pct");
const AMPLE_MB = Math.max(Number(LANES_SH.match(/^rungs=\(.* (\d+)\)$/m)[1]),
  Math.ceil((parseSetting("ceiling") * parseSetting("unmeasured_mb") * (100 + MARGIN_PCT)) / 100));

function idleMachine(dir) {
  const cgroup = path.join(dir, "cgroup-unlimited");
  fs.mkdirSync(cgroup, { recursive: true });
  return {
    VAULT_PS: fakePs(dir, "quiet"), VAULT_MEMINFO: fakeMeminfo(dir, AMPLE_MB), VAULT_CGROUP: cgroup,
    WFC_GATE_SEAT: "", VAULT_SUITE_LANES: "", VAULT_LANE_WAIT_S: "", VAULT_SUITE_BUDGET: "", VAULT_SUITE_TIMES: "",
  };
}

module.exports = { idleMachine, MARGIN_PCT };
