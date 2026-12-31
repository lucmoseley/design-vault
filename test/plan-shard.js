"use strict";
const path = require("node:path");
const { resolveCore } = require("../scripts/lib/resolve-core.js");
const SECONDS = require("./suite-seconds.json");
const { keyOf } = require("./suite-key.js");

// guess, #1005
const PART_SECONDS = 120;
// measured 327 s for one third of a 276 s suite, whose module fixture every part repeats, #1005
const WHOLE = new Set(["test/check-access-contrast.test.py", "test/check-access.test.py", "test/check-flow-records.test.py", "test/check-layout.test.py", "test/parts-map.test.py"]);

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
