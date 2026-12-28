#!/usr/bin/env node
/**
 * Usage:
 *   node plain-critic-log.js                         the working tree's data/plain-critic-log.jsonl against HEAD's
 *   node plain-critic-log.js --staged                the index's copy against HEAD's
 *   node plain-critic-log.js --log <file> [--previous <file>]
 *
 * It refuses a malformed row, a second row for a round's candidate, and any change to a row HEAD holds. A row counts the
 * faults only the blind plain critic found on one candidate, by severity in plain_only, and how each ended: fixed,
 * not_there (declined as not on the page) or declined (for another reason). It never holds a fault's text, since this
 * repo is public. plain-critic.py writes the rows.
 *
 * Its exit codes are log-gate.js's.
 */
"use strict";
const { TICKET, isObject, isText, isDate, parseRows, runGate } = require("./log-gate.js");

const LOG = "data/plain-critic-log.jsonl";
const FIELDS = ["date", "project", "ticket", "round", "candidate", "model", "plain_only", "fixed", "not_there", "declined", "report"];
const SEVERITIES = ["P0", "P1", "P2", "P3"];
const OUTCOMES = ["fixed", "not_there", "declined"];
const CANDIDATE = /^v[1-9]\d*-[\w-]+$/;

const isCount = (value) => Number.isInteger(value) && value >= 0;
const isWord = (value) => isText(value) && !/\s/.test(value);
const sum = (counts) => counts.reduce((a, b) => a + b, 0);

function checkPlainCriticLog(text, previousText = "") {
  const faults = [];
  const fault = (rule, message) => faults.push(`${rule}: ${message}`);
  const rows = parseRows(text, fault);
  const seen = new Set();
  for (const { row, line } of rows) {
    const at = `line ${line}`;
    for (const key of Object.keys(row)) if (!FIELDS.includes(key)) fault("unknown-field", `${at}: ${key} is not a plain-critic-log field`);
    if (!isDate(row.date)) fault("date", `${at}: date ${JSON.stringify(row.date)} is not a YYYY-MM-DD day`);
    for (const field of ["project", "model", "report"]) if (!isWord(row[field])) fault(field, `${at}: ${field} ${JSON.stringify(row[field])} is not one word or link`);
    if (!(typeof row.ticket === "string" && TICKET.test(row.ticket))) fault("ticket", `${at}: ticket ${JSON.stringify(row.ticket)} is not owner/repo#n`);
    if (!(Number.isInteger(row.round) && row.round >= 1)) fault("round", `${at}: round ${JSON.stringify(row.round)} is not a whole number from 1`);
    if (!(typeof row.candidate === "string" && CANDIDATE.test(row.candidate))) fault("candidate", `${at}: candidate ${JSON.stringify(row.candidate)} is not v<n>-<short-name>`);
    const found = isObject(row.plain_only) ? row.plain_only : {};
    const whole = Object.keys(found).join() === SEVERITIES.join() && SEVERITIES.every((s) => isCount(found[s]));
    if (!whole) fault("plain-only", `${at}: plain_only is not a count for each of ${SEVERITIES.join(", ")}`);
    else if (!OUTCOMES.every((o) => isCount(row[o]))) fault("outcome", `${at}: ${OUTCOMES.join(", ")} are not three counts`);
    else if (sum(OUTCOMES.map((o) => row[o])) !== sum(Object.values(found))) fault("outcome", `${at}: ${OUTCOMES.join(", ")} do not add up to the plain-only faults`);
    const key = `${row.ticket} r${row.round} ${row.candidate}`;
    if (seen.has(key)) fault("duplicate-candidate", `${at}: ${key} already has a row`);
    seen.add(key);
  }
  const before = parseRows(previousText, (rule, message) => fault("previous", `HEAD's log, ${message}`));
  before.forEach(({ row: old }, index) => {
    if (JSON.stringify(rows[index]?.row) !== JSON.stringify(old)) fault("rewrite", `HEAD's row ${index + 1} (${old.ticket} r${old.round} ${old.candidate}) is changed or gone — the log only grows`);
  });
  return faults;
}

const main = (argv) => runGate(argv, { log: LOG, name: "plain-critic-log.js", noun: "plain-critic log", check: checkPlainCriticLog });

if (require.main === module) process.exitCode = main(process.argv.slice(2));

module.exports = { checkPlainCriticLog };
