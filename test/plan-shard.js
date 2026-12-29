"use strict";
// #992
const path = require("node:path");
const { resolveCore } = require("../scripts/lib/resolve-core.js");
const SECONDS = require("./suite-seconds.json");

const secondsOf = (suite) => SECONDS[suite.startsWith("node ") ? "node" : suite.split(" ").at(-1)];

if (require.main === module) {
  const [k, n, ...suites] = process.argv.slice(2);
  const { planShard } = require(path.join(resolveCore(), "scripts", "lib", "shard-plan.js"));
  const seconds = new Map(suites.map((s) => [s, secondsOf(s)]).filter(([, s]) => s !== undefined));
  for (const suite of planShard(suites, seconds, Number(k), Number(n))) console.log(suite);
}

module.exports = { secondsOf };
