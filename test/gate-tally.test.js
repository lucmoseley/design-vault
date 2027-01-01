"use strict";
const assert = require("node:assert/strict");
const { gateScratch, refusedWithout, runGate: run } = require("./gate-files.js");
const { STORE } = require("./rule-store.js");
const fs = require("node:fs");
const path = require("node:path");
const { test } = require("node:test");

const FIXTURES = path.join(__dirname, "fixtures", "gate", "tally");
const GATE = path.join(FIXTURES, "gate.md");
const ANSWERED = path.join(FIXTURES, "answered.json");
const CRITIC = path.join(FIXTURES, "critic-a.json");

const { writeText, writeSettle, buildBrokenCopy } = gateScratch("gate-tally-");

const tally = ({ answered = ANSWERED, critics = [CRITIC], args = ["--asset", "web-surface"], settles = [] } = {}) =>
  run("tally", ...args, "--answered", answered, ...critics.flatMap((c) => ["--critic", c]), ...settles.flatMap((s) => ["--settle", s]), GATE);

function parseVerdicts(out) {
  const found = {};
  let current;
  for (const line of out.split("\n")) {
    const head = line.match(/^(\S+): \d+ fault/);
    if (head) found[(current = head[1])] = {};
    const row = line.match(/^ {2}\d+\. (\S+) \(([^)]+)\): (for a settle critic|\w+)/);
    if (row) found[current][row[1]] = { by: row[2], verdict: row[3] };
  }
  return found;
}

const said = (answer, evidence = `settled ${answer}`) => ({ answer, evidence });

const refused = refusedWithout(/^Tally of/m);

test("a vault question a recorded answer overrules is no fault and owes no settle critic, and its evidence still prints (#1006)", () => {
  const rule = (id, against) => `### demo.${id}\n- applies-when: any; the page\n- question: Does demo.${id} hold?\n- answered-by: code\n- writes: ${id}\n- yields-to: level 1\n- source: the client's brief; strength: kept against ${against}, the client 2027-01-01\n- era: timeless\n- owner: demo\n`;
  const project = writeText("project.md", `${rule("tone", "vault.tone-look")}\n${rule("proof", "vault.proof")}`);
  const answered = buildBrokenCopy(ANSWERED, ({ answers }) => {
    for (const given of Object.values(answers)) for (const id of ["demo.tone", "demo.proof"]) given[id] = said("pass", "as the client asked");
  });
  const r = run("tally", "--asset", "web-surface", "--answered", answered, "--critic", CRITIC, GATE, project);
  assert.match(r.err, /unfinished: 2 question\(s\)/, "the two No or Unsure on vault.tone-look await no one");
  const v = parseVerdicts(r.out);
  for (const candidate of ["v1-arches", "v2-water"]) assert.equal(v[candidate]["vault.tone-look"].verdict, "overruled");
  assert.equal(v["v2-water"]["vault.proof"].verdict, "overruled");
  assert.equal(v["v1-arches"]["vault.proof"].verdict, "pass");
  assert.match(r.out, /^v2-water: 0 fault\(s\), .*, 2 overruled\.$/m);
  assert.match(r.out, /vault\.proof \(code\): overruled, .*\n {5}the '200 happy guests' count has no source/);
});

test("the one critic's Yes passes a look question, and its No or Unsure awaits a settle critic, never a fault on its word", () => {
  const r = tally();
  assert.equal(r.status, 3, r.out + r.err);
  assert.match(r.err, /unfinished: 4 question\(s\) or part\(s\) await a settle critic/);
  const v = parseVerdicts(r.out);
  assert.equal(v["v1-arches"]["vault.edge-look"].verdict, "pass");
  assert.equal(v["v1-arches"]["vault.tone-look"].verdict, "for a settle critic", "No");
  assert.equal(v["v2-water"]["vault.tone-look"].verdict, "for a settle critic", "Unsure");
  assert.match(r.out, /^v1-arches: 0 fault\(s\), 1 to settle, 0 for the founder, 4 pass\.$/m);
  assert.match(r.out, /^v2-water: 1 fault\(s\), 3 to settle, 0 for the founder, 1 pass\.$/m);
  assert.doesNotMatch(r.out, /For the round log/);
});

const SETTLES = { "v1-arches": { "vault.tone-look": said("No") }, "v2-water": { "vault.edge-look": said("Yes", "at 8x the edge is one clean curve"), "vault.tone-look": said("Unsure"), "vault.contrast": said("No") } };
const settledAll = () => tally({ settles: [writeSettle(SETTLES)] });

test("a settle critic's Yes passes, its No makes a fault, and only its Unsure sends a question to the founder", () => {
  const r = settledAll();
  assert.equal(r.status, 0, r.out + r.err);
  const v = parseVerdicts(r.out);
  assert.equal(v["v1-arches"]["vault.tone-look"].verdict, "fault");
  assert.equal(v["v2-water"]["vault.edge-look"].verdict, "pass");
  assert.equal(v["v2-water"]["vault.tone-look"].verdict, "founder");
  assert.match(r.out, /^v2-water: 2 fault\(s\), 0 to settle, 1 for the founder, 2 pass\.$/m);
  assert.match(r.out, /vault\.edge-look \(look\): pass, 1 No; settled by \S*settle\.json: Yes\n {5}\S*critic-a\.json: No\. critic a on vault\.edge-look: a seam shows at 1x\n {5}\S*settle\.json: Yes\. at 8x the edge is one clean curve/);
});

test("the tally counts for the round log what settle critics were asked and answered, the gate critic's answer beside theirs", () => {
  assert.match(settledAll().out, /^For the round log: "splits":4,"settled":3,"first_settle":\{"no":\{"no":2,"yes":1\},"unsure":\{"unsure":1\}\}$/m);
});

test("a settle critic may answer a look question the critic passed, and one critic a question may each write its own file", () => {
  const walk = writeSettle({ "v1-arches": { "vault.edge-look": said("No", "the walk's P0 stands at 1x") } });
  const rest = Object.entries(SETTLES).flatMap(([c, given]) => Object.entries(given).map(([id, a]) => writeSettle({ [c]: { [id]: a } })));
  const r = tally({ settles: [walk, ...rest] });
  assert.equal(r.status, 0, r.out + r.err);
  assert.equal(parseVerdicts(r.out)["v1-arches"]["vault.edge-look"].verdict, "fault");
  assert.match(r.out, /\S*critic-a\.json: Yes\. [^\n]*\n {5}\S*settle\.json: No\. the walk's P0 stands at 1x/);
});

test("a settle file that leaves a No or an Unsure open, answers what the tally sends to no settle critic, or settles one twice is refused", () => {
  const all = writeSettle(SETTLES);
  const toneOnly = writeSettle({ "v1-arches": SETTLES["v1-arches"] });
  refused(tally({ settles: [toneOnly] }), /no --settle file settles vault\.edge-look for v2-water, which awaits a settle critic/);
  const script = writeSettle({ "v1-arches": { "vault.contrast": said("No") } });
  refused(tally({ settles: [all, script] }), /settles vault\.contrast for v1-arches, which the tally sends to no settle critic/);
  refused(tally({ settles: [all, toneOnly] }), /settles vault\.tone-look for v1-arches, which \S*settle\.json settles too/);
  const maybe = writeSettle({ "v1-arches": { "vault.tone-look": said("maybe") } });
  refused(tally({ settles: [maybe] }), /answers vault\.tone-look for v1-arches "maybe", not one of yes, no, unsure/);
});

test("a critic whose candidates or questions were split across dispatches is tallied from its files comma-joined, each question once", () => {
  const whole = JSON.parse(fs.readFileSync(path.join(__dirname, "fixtures", "gate", "tally", "critic-a.json"), "utf8"));
  const half = (candidate, clashes) => buildBrokenCopy(CRITIC, (d) => {
    d.answers = { [candidate]: whole.answers[candidate] };
    d.clashes = clashes;
  });
  const joined = `${half("v1-arches", [])},${half("v2-water", whole.clashes)}`;
  const r = tally({ critics: [joined] });
  assert.equal(r.status, 3, r.out + r.err);
  assert.deepEqual(parseVerdicts(r.out), parseVerdicts(tally().out));
  assert.match(r.out, /on v2-water: "the hero runs edge to edge"/);
  refused(tally({ critics: [`${half("v1-arches", [])},${CRITIC}`] }), /critic-a\.json: answers \S+ for v1-arches, which another of \S+ answers too/);
  const [byHand] = Object.keys(whole.answers["v1-arches"]);
  const only = (keep) => buildBrokenCopy(CRITIC, (d) => {
    for (const given of Object.values(d.answers)) for (const id of Object.keys(given)) if ((id === byHand) !== keep) delete given[id];
  });
  assert.deepEqual(parseVerdicts(tally({ critics: [`${only(false)},${only(true)}`] }).out), parseVerdicts(tally().out));
});

test("a question for a settle critic or for the founder shows the critic's answer and evidence, a pass shows none", () => {
  const { out } = tally();
  const v2 = out.slice(out.indexOf("v2-water:"));
  assert.match(v2, /critic-a\.json: Unsure\. critic a on vault\.tone-look/);
  const v1 = out.slice(out.indexOf("v1-arches:"), out.indexOf("v2-water:"));
  assert.doesNotMatch(v1, /on vault\.edge-look/, "v1's edge-look passed, so no evidence");
  assert.match(v1, /critic-a\.json: No\. critic a on vault\.tone-look/);
});

test("a script or code answer stands without the tally, whatever the critics say", () => {
  const v = parseVerdicts(tally().out);
  assert.deepEqual(v["v1-arches"]["vault.contrast"], { by: "script", verdict: "pass" });
  assert.deepEqual(v["v1-arches"]["vault.proof"], { by: "code", verdict: "pass" });
  assert.deepEqual(v["v2-water"]["vault.focus"], { by: "script", verdict: "pass" });
  assert.deepEqual(v["v2-water"]["vault.proof"], { by: "code", verdict: "fault" });
  assert.match(tally().out, /vault\.proof \(code\): fault\n {5}the '200 happy guests' count has no source/);
});

test("a script's cannot measure is tallied from the look critic", () => {
  const { out } = tally();
  const v = parseVerdicts(out);
  assert.deepEqual(v["v1-arches"]["vault.focus"], { by: "script cannot measure it, so look", verdict: "pass" });
  assert.deepEqual(v["v2-water"]["vault.contrast"], { by: "script cannot measure it, so look", verdict: "for a settle critic" });
  assert.match(out, /script: v2-water\/access\/access\.json, exit 6: the hero text sits on video/);
});

test("check-frames.py's exit 6 sends the vault gate's end-frame and drafts-kept to the gate critics, who answer them (#613)", () => {
  const args = ["--asset", "motion", "--fact", "has-motion", "--fact", "has-brand-motion"];
  const ids = (out, head) => [...out.slice(out.indexOf(head)).split("\n\n")[1].matchAll(/^\d+\. (\S+?)[ :]/gm)].map((m) => m[1]);
  const unmeasured = ["vault.end-frame", "vault.drafts-kept"];
  const scripted = ids(run("list", ...args, STORE).out, "Script and code questions");
  assert.ok(unmeasured.every((id) => scripted.includes(id)), scripted.join(", "));
  const exit6 = { answer: "cannot measure", evidence: "v1-build/frames/out.txt, exit 6: a visible canvas" };
  const answered = writeText(
    "frames-answered.json",
    JSON.stringify({ answers: { "v1-build": Object.fromEntries(scripted.map((id) => [id, unmeasured.includes(id) ? exit6 : said("pass")])) } }),
  );
  const listed = run("list", ...args, "--look", "--answered", answered, STORE);
  assert.equal(listed.status, 0, listed.out + listed.err);
  for (const id of unmeasured) assert.match(listed.out, new RegExp(`^\\d+\\. ${id.replace(".", "\\.")} \\(script cannot measure it for v1-build\\):`, "m"));
  const looked = ids(listed.out, "Look questions");
  const critic = (n) =>
    writeText(
      `frames-critic-${n}.json`,
      JSON.stringify({ answers: { "v1-build": Object.fromEntries(looked.map((id) => [id, said(id === "vault.end-frame" ? "No" : "Yes")])) }, clashes: [] }),
    );
  const r = run("tally", ...args, "--answered", answered, "--critic", critic(1), STORE);
  assert.equal(r.status, 3, r.out + r.err);
  const v = parseVerdicts(r.out)["v1-build"];
  assert.deepEqual(v["vault.end-frame"], { by: "script cannot measure it, so look", verdict: "for a settle critic" });
  assert.deepEqual(v["vault.drafts-kept"], { by: "script cannot measure it, so look", verdict: "pass" });
});

test("a chart whose script answer passes with marks exempt passes or fails on the critics' answer to vault.chart-carried alone (#507)", () => {
  const data = fs.readFileSync(path.join(STORE, "data.md"), "utf8");
  const record = (id) => data.slice(data.indexOf(`### ${id}\n`)).split(/\n(?=#)/)[0];
  const gate = writeText("chart-gate.md", `# Charts\n\n${record("vault.chart-contrast")}\n\n${record("vault.chart-carried")}\n`);
  const args = ["--asset", "web-surface", "--staged"];
  const answered = writeText("chart-answered.json", JSON.stringify({ answers: { "v1-chart": { "vault.chart-contrast": said("pass") } } }));
  const verdicts = (carried) => {
    const critic = (n) =>
      writeText(`chart-critic-${carried}-${n}.json`, JSON.stringify({ answers: { "v1-chart": { "vault.chart-carried": said(carried) } }, clashes: [] }));
    const r = run("tally", ...args, "--answered", answered, "--critic", critic(1), gate);
    assert.equal(r.status, carried === "Yes" ? 0 : 3, r.out + r.err);
    const v = parseVerdicts(r.out)["v1-chart"];
    return [v["vault.chart-contrast"], v["vault.chart-carried"]];
  };
  assert.deepEqual(verdicts("Yes"), [{ by: "script", verdict: "pass" }, { by: "look", verdict: "pass" }]);
  assert.deepEqual(verdicts("No"), [{ by: "script", verdict: "pass" }, { by: "look", verdict: "for a settle critic" }]);
});

test("every clash a critic named is printed for the reveal or the look request, and None where none was", () => {
  const { out } = tally();
  const clashes = out.slice(out.indexOf("Clashes the critics named")).split("\n").filter((l) => l.startsWith("- "));
  assert.equal(clashes.length, 1);
  assert.match(clashes[0], /critic-a\.json, on v2-water: "the hero runs edge to edge" against "keep 24 px clear around the logo"/);
  const quiet = buildBrokenCopy(CRITIC, (d) => (d.clashes = []));
  assert.match(tally({ critics: [quiet] }).out, /Clashes the critics named, for the reveal or the look request:\n\nNone\./);
});

test("list --answered adds each question a script could not measure to the critics' list, keeping its number", () => {
  const plain = run("list", "--asset", "web-surface", "--look", GATE);
  assert.doesNotMatch(plain.out, /vault\.contrast|vault\.focus/);
  const r = run("list", "--asset", "web-surface", "--look", "--answered", ANSWERED, GATE);
  assert.equal(r.status, 0, r.out + r.err);
  const items = [...r.out.matchAll(/^(\d+)\. (\S+?)(?: \(([^)]+)\))?:/gm)].map((m) => [m[1], m[2], m[3]]);
  assert.deepEqual(items, [
    ["1", "vault.edge-look", undefined],
    ["2", "vault.tone-look", undefined],
    ["3", "vault.contrast", "script cannot measure it for v2-water"],
    ["4", "vault.focus", "script cannot measure it for v1-arches"],
  ]);
  assert.match(r.out, /: 4 question\(s\)\./);
});

test("a question the asset's facts drop is owed by no one", () => {
  assert.equal(tally().status, 3);
  refused(tally({ args: ["--asset", "web-surface", "--fact", "has-motion"] }), /critic-a\.json: gives v1-arches no answer to vault\.motion-look/);
});

test("a critic who leaves a look question, or a question no script could measure, unanswered is refused", () => {
  const noLook = buildBrokenCopy(CRITIC, (d) => delete d.answers["v2-water"]["vault.tone-look"]);
  refused(tally({ critics: [noLook] }), /critic-a\.json: gives v2-water no answer to vault\.tone-look/);
  const noFallback = buildBrokenCopy(CRITIC, (d) => delete d.answers["v2-water"]["vault.contrast"]);
  refused(tally({ critics: [noFallback] }), /critic-a\.json: gives v2-water no answer to vault\.contrast/);
  const noCandidate = buildBrokenCopy(CRITIC, (d) => delete d.answers["v1-arches"]);
  refused(tally({ critics: [noCandidate] }), /critic-a\.json: gives no answers for v1-arches/);
});

test("a critic's answer outside Yes, No and Unsure, or without one line of evidence, is refused", () => {
  const maybe = buildBrokenCopy(CRITIC, (d) => (d.answers["v1-arches"]["vault.edge-look"].answer = "maybe"));
  refused(tally({ critics: [maybe] }), /answers vault\.edge-look for v1-arches "maybe", not one of yes, no, unsure/);
  const pass = buildBrokenCopy(CRITIC, (d) => (d.answers["v1-arches"]["vault.edge-look"].answer = "pass"));
  refused(tally({ critics: [pass] }), /not one of yes, no, unsure/);
  for (const evidence of ["", "two\nlines", undefined]) {
    const bad = buildBrokenCopy(CRITIC, (d) => (d.answers["v1-arches"]["vault.edge-look"].evidence = evidence));
    refused(tally({ critics: [bad] }), /gives vault\.edge-look for v1-arches no one line of evidence/);
  }
});

test("a critic who does not say what clashes it named, or quotes other than two rules, is refused", () => {
  const silent = buildBrokenCopy(CRITIC, (d) => delete d.clashes);
  refused(tally({ critics: [silent] }), /critic-a\.json: has no `clashes` list/);
  for (const quotes of [["only one rule"], ["a", "b", "c"], ["a", " "]]) {
    const bad = buildBrokenCopy(CRITIC, (d) => (d.clashes = [{ candidate: null, quotes }]));
    refused(tally({ critics: [bad] }), /clash 1 does not quote exactly two rules/);
  }
  const stranger = buildBrokenCopy(CRITIC, (d) => (d.clashes[0].candidate = "v9-nobody"));
  refused(tally({ critics: [stranger] }), /names a clash on v9-nobody, which the building session's answers do not name/);
});

test("a critic answering for a candidate or a question that is not on the list is refused", () => {
  const extra = buildBrokenCopy(CRITIC, (d) => (d.answers["v9-nobody"] = {}));
  refused(tally({ critics: [extra] }), /answers for v9-nobody, which the building session's answers do not name/);
  const typo = buildBrokenCopy(CRITIC, (d) => (d.answers["v1-arches"]["vault.edge-lok"] = { answer: "yes", evidence: "x" }));
  refused(tally({ critics: [typo] }), /answers vault\.edge-lok for v1-arches, which is not on the list/);
});

test("the building session's answers are refused, naming the gap, where they miss a script or code question or answer another", () => {
  const missing = buildBrokenCopy(ANSWERED, (d) => delete d.answers["v2-water"]["vault.proof"]);
  refused(tally({ answered: missing }), /answered\.json: gives v2-water no answer to vault\.proof/);
  const look = buildBrokenCopy(ANSWERED, (d) => (d.answers["v1-arches"]["vault.edge-look"] = { answer: "pass", evidence: "x" }));
  refused(tally({ answered: look }), /answers vault\.edge-look for v1-arches, which is no script or code question on the list/);
  const yes = buildBrokenCopy(ANSWERED, (d) => (d.answers["v1-arches"]["vault.contrast"].answer = "yes"));
  refused(tally({ answered: yes }), /"yes", not one of pass, fail, cannot measure/);
  const none = buildBrokenCopy(ANSWERED, (d) => (d.answers = {}));
  refused(tally({ answered: none }), /answered\.json: answers for no candidate/);
  refused(run("list", "--asset", "web-surface", "--look", "--answered", missing, GATE), /gives v2-water no answer to vault\.proof/);
});

test("a file that is not JSON is refused, an unreadable one and anything but one critic are bad usage", () => {
  const notJson = writeText("critic.json", "Yes, Yes, No");
  const dir = path.dirname(notJson);
  refused(tally({ critics: [notJson] }), /critic\.json: is not JSON/);
  const absent = tally({ critics: [path.join(dir, "absent.json")] });
  assert.equal(absent.status, 2);
  assert.match(absent.err, /absent\.json: ENOENT/);
  for (const critics of [[], [CRITIC, CRITIC], [CRITIC, CRITIC, CRITIC]]) {
    const r = tally({ critics });
    assert.equal(r.status, 2);
    assert.match(r.err, /^tally takes one gate critic's answers, one --critic <file>, not \d/);
  }
  const noAnswered = run("tally", "--asset", "web-surface", "--critic", CRITIC, GATE);
  assert.equal(noAnswered.status, 2);
  assert.match(noAnswered.err, /^tally needs the building session's answers/);
});
