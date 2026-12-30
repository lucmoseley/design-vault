"use strict";
const fs = require("node:fs");
const path = require("node:path");

const smapsLine = (name, kb) => `${`${name}:`.padEnd(16)}${String(kb).padStart(8)} kB`;

function fakeProc(root, pid, { pssKb, swapPssKb }) {
  const d = path.join(root, String(pid));
  fs.mkdirSync(d, { recursive: true });
  fs.writeFileSync(path.join(d, "smaps_rollup"), `${smapsLine("Pss", pssKb)}\n${smapsLine("SwapPss", swapPssKb)}\n`);
  fs.writeFileSync(path.join(d, "stat"), `${pid} (node) S 1\n`);
}

module.exports = { fakeProc, smapsLine };
