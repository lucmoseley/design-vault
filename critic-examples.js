#!/usr/bin/env node
/**
 * critic-examples.js — deals a design round's gate critic examples of the founder's taste from
 * data/corrections-log.jsonl.
 *
 * Usage:
 *   node critic-examples.js --project <key> --asset <class> --brief <file> [--count <n>] [--log <file>]
 *
 * Only the project's entries are dealt, ranked by relevance to the round: an entry for the brief's asset class first,
 * then by how many words its principle and his words share with the brief, then newest first.
 *
 * The set holds as many kept entries as rejected, the most relevant of each stance: `--count` (10) halved, or fewer
 * where one stance holds fewer entries. It alternates rejected and kept.
 *
 * Prints the set on stdout, each entry his words quoted beside its principle, and what it was dealt from on stderr.
 * Exits 0 on a deal, stdout empty where the log holds no entry of one stance; 2 on bad usage, an unreadable file or
 * a log its gate, corrections-log.js, refuses.
 */
"use strict";
const fs = require("fs");
const path = require("path");
const { parseArgs } = require("node:util");
const { parseRows } = require("./log-gate.js");
const { checkCorrectionsLog, STANCES } = require("./corrections-log.js");
const { ASSET_CLASSES } = require("./plugin/skills/design-round/scripts/gate-form.js");

const LOG = "data/corrections-log.jsonl";
const [KEPT, REJECTED] = STANCES;
// guess, #193
const SHORTEST_WORD = 3;
const STOPWORDS = new Set(
  "the and for are but not you all any can had her was one our out has his how its may new now see two who did get him let say she too use that with have this will your from they been more when what were than then them into only some such also just over very most must each much well here there their which would could should about after before where these those while being every other".split(" "),
);

const USAGE = "usage: node critic-examples.js --project <key> --asset <class> --brief <file> [--count <n>] [--log <file>]";

const words = (text) => new Set(text.toLowerCase().split(/[^a-z]+/).filter((w) => w.length >= SHORTEST_WORD && !STOPWORDS.has(w)));

function rank(entries, asset, briefWords) {
  const scored = entries.map((e, order) => {
    const shared = [...words(`${e.row.principle} ${e.row.words}`)].filter((w) => briefWords.has(w)).length;
    return { ...e, key: [e.row.asset === asset ? 1 : 0, shared, e.row.date, order] };
  });
  return scored.sort((a, b) => {
    for (let i = 0; i < a.key.length; i++) if (a.key[i] !== b.key[i]) return a.key[i] < b.key[i] ? 1 : -1;
    return 0;
  });
}

function deal(rows, { project, asset, brief, count }) {
  const own = rows.filter(({ row }) => row.project === project);
  const briefWords = words(brief);
  const kept = rank(own.filter(({ row }) => row.stance === KEPT), asset, briefWords);
  const rejected = rank(own.filter(({ row }) => row.stance === REJECTED), asset, briefWords);
  const n = Math.min(Math.floor(count / 2), kept.length, rejected.length);
  const set = rejected.slice(0, n).flatMap((entry, i) => [entry, kept[i]]);
  return { set, kept: kept.length, rejected: rejected.length, n };
}

function print({ set, kept, rejected, n }, { project, asset, count }) {
  const from = `${kept} kept and ${rejected} rejected ${project} entries`;
  if (n === 0) {
    console.error(`No examples for ${project}'s ${asset} gate critic: the log holds ${from}, and a set takes as many of each.`);
    return;
  }
  const short = n < Math.floor(count / 2) ? `, fewer than --count ${count} asks, as one stance holds only ${n}` : "";
  console.error(`Examples for ${project}'s ${asset} gate critic, from ${from}: ${n} of each${short}.`);
  set.forEach(({ row }, i) => console.log(`${i + 1}. The founder ${row.stance}: "${row.words}" — ${row.principle}`));
}

function main(argv) {
  let values;
  try {
    ({ values } = parseArgs({
      args: argv,
      options: { project: { type: "string" }, asset: { type: "string" }, brief: { type: "string" }, count: { type: "string", default: "10" }, log: { type: "string" } },
    }));
  } catch (err) {
    console.error(`${err.message}\n${USAGE}`);
    return 2;
  }
  const count = Number(values.count);
  let why = null;
  if (!values.project || !values.brief) why = "--project and --brief are both needed";
  else if (!ASSET_CLASSES.includes(values.asset)) why = `--asset is ${values.asset ?? "missing"}, not one of ${ASSET_CLASSES.join(", ")}`;
  else if (!(Number.isInteger(count) && count >= 2)) why = `--count ${values.count} is not a whole number from 2`;
  if (why) {
    console.error(`${why}\n${USAGE}`);
    return 2;
  }
  let brief, text;
  try {
    brief = fs.readFileSync(values.brief, "utf8");
    const log = values.log ?? path.join(__dirname, LOG);
    text = fs.existsSync(log) || values.log ? fs.readFileSync(log, "utf8") : "";
  } catch (err) {
    console.error(`critic-examples.js: ${err.message}`);
    return 2;
  }
  const faults = checkCorrectionsLog(text);
  if (faults.length) {
    console.error(`critic-examples.js: the corrections log is refused by its gate — ${faults.length} fault(s)`);
    for (const f of faults) console.error(`  ${f}`);
    return 2;
  }
  const options = { project: values.project, asset: values.asset, brief, count };
  print(deal(parseRows(text, () => {}), options), options);
  return 0;
}

if (require.main === module) process.exitCode = main(process.argv.slice(2));
