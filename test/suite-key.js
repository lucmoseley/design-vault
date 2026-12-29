"use strict";
const keyOf = (suite) => (suite.startsWith("node ") ? "node" : suite.split(" ").at(-1));

module.exports = { keyOf };
