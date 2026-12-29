"use strict";
const path = require("node:path");
const { resolveCore } = require("../scripts/lib/resolve-core.js");
const SECONDS = require("./suite-seconds.json");
const { keyOf } = require("./suite-key.js");

if (require.main === module) {
  const [k, n, ...suites] = process.argv.slice(2);
  const { planShard } = require(path.join(resolveCore(), "scripts", "lib", "shard-plan.js"));
  const seconds = new Map(suites.map((s) => [s, SECONDS[keyOf(s)]]).filter(([, s]) => s !== undefined));
  for (const suite of planShard(suites, seconds, Number(k), Number(n))) console.log(suite);
}
