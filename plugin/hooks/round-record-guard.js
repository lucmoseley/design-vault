#!/usr/bin/env node
/**
 * Usage: printf '%s' "$hook_payload_json" | node round-record-guard.js
 *
 * Denies a `gh` comment that posts a round record, blind or a round of one's, while a candidate in it has no row in the
 * vault's data/plain-critic-log.jsonl. A round record is a body with an empty **Pick** or **Look** line, or with the line
 * plain-critic.py log prints, `<!-- round-record: <owner>/<repo>#<n> r<n>: <candidate>, … -->`; without that line it is
 * denied too, since nothing else says which rows it owes. Its candidates are those the line names and those that open a
 * row of its table.
 *
 * It reads the body from the command and from each file the command gives as one, and says nothing of a file it cannot
 * read. It allows everything where ~/design-vault does not exist, as no plain critic can run there.
 */
"use strict";
const fs = require("fs");
const os = require("os");
const path = require("path");

const POSTS = /\bgh\b[\s\S]*\bcomments?\b/;
const BODY_FILE = /(?:--body-file[= ]|-F[= ]?|--field[= ]|--input[= ])\s*["']?(?:body=@)?([^\s"';|&)]+)/g;
const EMPTY_ANSWER = /^[ \t>|*-]*\*\*(?:Pick|Look)\b[ \t]*:?\*\*[ \t|:—–-]*(?:[_(*]+[^)_*\n]*[_)*]+)?[ \t|.]*["']?$/m;
const MARKER = /<!-- round-record: ([\w.-]+\/[\w.-]+#\d+) r(\d+): ([^>]*?) -->/;
const NAME = String.raw`v[1-9]\d*-[\w-]+`;
const TABLE_NAME = new RegExp(String.raw`^\s*\|[\s*\`\[]*(${NAME})`, "gm");

function bodyOf(command, cwd) {
  const texts = [command];
  for (const [, named] of command.matchAll(BODY_FILE)) {
    const file = path.resolve(cwd, named.replace(/^~(?=\/)/, os.homedir()));
    try {
      texts.push(fs.readFileSync(file, "utf8"));
    } catch {
      continue;
    }
  }
  return texts.join("\n").replace(/\r/g, "");
}

function loggedRows(vault) {
  const log = path.join(vault, "data", "plain-critic-log.jsonl");
  if (!fs.existsSync(log)) return [];
  return fs.readFileSync(log, "utf8").split("\n").filter((line) => line.trim()).map((line) => JSON.parse(line));
}

function refusal(body, rows) {
  const marker = body.match(MARKER);
  if (!marker && !EMPTY_ANSWER.test(body)) return null;
  if (!marker) return "it has no `<!-- round-record: … -->` line";
  const [, ticket, round, listed] = marker;
  const names = new Set([...listed.split(",").map((n) => n.trim()).filter(Boolean), ...[...body.matchAll(TABLE_NAME)].map(([, name]) => name)]);
  if (!names.size) return "its round-record line names no candidate";
  const owed = [...names].filter((name) => !rows.some((r) => r.ticket === ticket && r.round === Number(round) && r.candidate === name));
  return owed.length ? `${ticket} round ${round} has no plain-critic row for ${owed.join(", ")}` : null;
}

function main() {
  const payload = JSON.parse(fs.readFileSync(0, "utf8"));
  const command = payload.tool_input?.command ?? "";
  const vault = path.join(os.homedir(), "design-vault");
  if (!POSTS.test(command) || !fs.existsSync(vault)) return;
  const why = refusal(bodyOf(command, payload.cwd ?? process.cwd()), loggedRows(vault));
  if (!why) return;
  const reason = `This round record cannot post: ${why}. Every candidate gets one blind plain critic a round, matched and logged first (design-round references/gate-check.md §4a): python3 ~/design-vault/plain-critic.py run, then match, then log, each on the round folder. log prints the round-record line to paste.`;
  console.log(JSON.stringify({ hookSpecificOutput: { hookEventName: "PreToolUse", permissionDecision: "deny", permissionDecisionReason: reason } }));
}

main();
