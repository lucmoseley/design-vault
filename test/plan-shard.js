"use strict";
const path = require("node:path");
const { resolveCore } = require("../scripts/lib/resolve-core.js");
const SECONDS = require("./suite-seconds.json");
const { keyOf } = require("./suite-key.js");

// guess, #1005
const PART_SECONDS = 120;
// measured a red timing case in its parts on lander runs 52893128668 and 52895401894, #1005
const WHOLE = new Set(["test/check-load-vitals.test.py"]);

function unitsOf(suite) {
  const seconds = SECONDS[keyOf(suite)];
  const parts = suite.startsWith("python3 ") && !WHOLE.has(keyOf(suite)) && seconds > PART_SECONDS ? Math.ceil(seconds / PART_SECONDS) : 1;
  if (parts === 1) return [[suite, seconds]];
  return Array.from({ length: parts }, (_, i) => [`${suite} --part=${i + 1}/${parts}`, seconds / parts]);
}

if (require.main === module) {
  const [k, n, ...suites] = process.argv.slice(2);
  const { planShard } = require(path.join(resolveCore(), "scripts", "lib", "shard-plan.js"));
  const units = suites.flatMap(unitsOf);
  const seconds = new Map(units.filter(([, s]) => s !== undefined));
  for (const unit of planShard(units.map(([u]) => u), seconds, Number(k), Number(n))) console.log(unit);
}
