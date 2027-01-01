"use strict";
const { spawnSync } = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");

const psLines = (lines) => lines.map((line, i) => {
  const [pid, ppid, args] = Array.isArray(line) ? line : [11 + i, 1, line];
  return `${String(pid).padStart(7)} ${String(ppid).padStart(7)} ${args}`;
}).join("\n");

function fakePs(dir, name, args = [], { reads } = {}) {
  const file = path.join(dir, `ps-${name}`);
  const end = args.some((line) => Array.isArray(line) && line[1] === "$RUN") ? "EOF" : "'EOF'";
  const served = args.length ? `cat <<${end}\n${psLines(args)}\nEOF\n` : "";
  const count = `echo >>'${file}.reads'\n[ "$(wc -l <'${file}.reads')" -gt ${reads} ] && exit 0\n`;
  fs.writeFileSync(file, `#!/bin/sh\n${reads === undefined ? "" : count}${served}`, { mode: 0o755 });
  return file;
}

const readSuitesCounted = (psBin) => spawnSync("bash", ["-c", 'set -u; export RUN=$$; source "$0"; others', path.join(__dirname, "lane-readers.sh")],
  { encoding: "utf8", env: { ...process.env, VAULT_PS: psBin } });

function realPsMatching(dir, name, fixed) {
  const file = path.join(dir, `ps-${name}`);
  fs.writeFileSync(file, `#!/bin/sh\nps "$@" | grep -F '${fixed}' || true\n`, { mode: 0o755 });
  return file;
}

module.exports = { fakePs, psLines, readSuitesCounted, realPsMatching };
