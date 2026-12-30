"use strict";
const assert = require("node:assert/strict");
const { spawn, spawnSync } = require("node:child_process");
const { once } = require("node:events");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { after, test } = require("node:test");
const { fakeProc, smapsLine } = require("./proc-fake");

const dir = fs.mkdtempSync(path.join(os.tmpdir(), "proc-contract-"));
after(() => fs.rmSync(dir, { recursive: true, force: true }));

const readPssMb = (proc, pid) => spawnSync("bash", ["-c", 'set -u; source "$0"; pss_mb "$1"', path.join(__dirname, "lane-readers.sh"), String(pid)],
  { encoding: "utf8", env: { ...process.env, VAULT_PROC: proc } });

test("the kernel's stat, Pss and SwapPss lines have the fake's shape, and run-lanes reads each as total then resident MB", async (t) => {
  const child = spawn("sleep", ["600"], { stdio: "ignore" });
  t.after(() => child.kill());
  await once(child, "spawn");
  const real = path.join(dir, "real", String(child.pid));
  fs.mkdirSync(real, { recursive: true });
  for (const name of ["stat", "smaps_rollup"]) fs.writeFileSync(path.join(real, name), fs.readFileSync(`/proc/${child.pid}/${name}`, "utf8"));
  assert.match(fs.readFileSync(path.join(real, "stat"), "utf8"), new RegExp(`^${child.pid} \\(sleep\\) \\S \\d+ `));
  const lines = fs.readFileSync(path.join(real, "smaps_rollup"), "utf8").split("\n");
  const [pssKb, swapPssKb] = ["Pss", "SwapPss"].map((name) => {
    const line = lines.find((l) => l.startsWith(`${name}:`));
    const kb = Number(line.match(/(\d+) kB$/)[1]);
    assert.equal(smapsLine(name, kb), line);
    return kb;
  });
  fakeProc(path.join(dir, "fake"), child.pid, { pssKb, swapPssKb });
  for (const proc of ["real", "fake"]) {
    const r = readPssMb(path.join(dir, proc), child.pid);
    assert.equal(r.status, 0, r.stderr);
    assert.equal(r.stdout, `${child.pid} ${Math.floor((pssKb + swapPssKb) / 1024)} ${Math.floor(pssKb / 1024)}\n`, proc);
  }
});
