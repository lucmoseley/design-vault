"use strict";
const assert = require("node:assert/strict");
const { gateScratch, refusedWithout, runGate: run } = require("./gate-files.js");
const path = require("node:path");
const { test } = require("node:test");

const FIXTURES = path.join(__dirname, "fixtures", "gate", "affordance");
const GATE = path.join(FIXTURES, "gate.md");
const ANSWERED = path.join(FIXTURES, "answered.json");
const CRITIC = path.join(FIXTURES, "critic-a.json");
const CANDIDATES = ["pill", "hidden", "minor", "split", "clean", "unlisted"];
const PARTS = Object.fromEntries(CANDIDATES.map((c) => [c, path.join(FIXTURES, `parts-${c}.json`)]));

const { writeSettle, writeText, buildBrokenCopy } = gateScratch("gate-affordance-");

const tally = ({ critics = [CRITIC], parts = PARTS, settles = [] } = {}) =>
  run("tally", "--asset", "web-surface", "--answered", ANSWERED, ...critics.flatMap((c) => ["--critic", c]),
    ...Object.entries(parts).flatMap(([c, f]) => ["--parts", `${c}=${f}`]), ...settles.flatMap((s) => ["--settle", s]), GATE);
const at = (part, answer) => ({ "vault.affordance": { parts: { [part]: { answer, evidence: `settle on ${part}: ${answer}` } } } });
const settleBoth = ({ p2 = "No", offKey = "No" } = {}) => writeSettle({
  pill: at("p2", "Yes"),
  hidden: at("p2", "No"),
  minor: at("p2", "No"),
  split: at("p2", p2),
  unlisted: { "vault.affordance": { unlisted: { answer: offKey, evidence: `settle off the key: ${offKey}` } } },
});
const settled = () => tally({ settles: [settleBoth()] });

const block = (out, candidate) => {
  const start = out.indexOf(`\n${candidate}: `);
  const end = out.slice(start + 1).search(/\n(\S+: \d+ fault|Clashes)/);
  return out.slice(start + 1, start + 1 + end);
};
const verdict = (out, candidate, id) => block(out, candidate).match(new RegExp(`^ {2}\\d+\\. ${id.replace(".", "\\.")} \\(([^)]+)\\): (for a settle critic|\\w+)`, "m"))?.slice(1);

const refused = refusedWithout(/^Tally of/m);

test("a look that disagrees with the parts map, or an Unsure, awaits a settle critic and is no fault on the critic's word", () => {
  const r = tally();
  assert.equal(r.status, 3, r.out + r.err);
  for (const c of ["pill", "hidden", "minor", "split", "unlisted"]) assert.deepEqual(verdict(r.out, c, "vault.affordance"), ["look, part by part", "for a settle critic"], c);
  assert.match(block(r.out, "pill"), /^ {5}p2 "Free breakfast": for a settle critic, 1 Yes\n {7}\S*critic-a\.json: Yes\. /m);
  assert.match(block(r.out, "split"), /p2 "Our rooms": for a settle critic, 1 Unsure$/m);
});

test("a part the settle critic confirms cannot be acted on but looks as if it can is false, and one that can but does not look it is hidden: each a fault (#162)", () => {
  const r = settled();
  assert.equal(r.status, 0, r.out + r.err);
  assert.deepEqual(verdict(r.out, "pill", "vault.affordance"), ["look, part by part", "fault"]);
  assert.match(block(r.out, "pill"), /^ {5}p2 "Free breakfast": false, it cannot be acted on and looks as if it can \(1 Yes; settled by \S*settle\.json: Yes\)\n {7}\S*critic-a\.json: Yes\. [^\n]*\n {7}\S*settle\.json: Yes\. settle on p2: Yes$/m);
  assert.deepEqual(verdict(r.out, "hidden", "vault.affordance"), ["look, part by part", "fault"]);
  assert.match(block(r.out, "hidden"), /^ {5}p2 "Read more": hidden, it can be acted on and does not look it \(1 No; settled by \S*settle\.json: No\)$/m);
  assert.match(r.out, /^pill: 1 fault\(s\), 0 to settle, 0 for the founder, 2 pass\.$/m);
});

test("a part that looks as it is, actable or not, passes and is not printed", () => {
  const { out } = tally();
  assert.deepEqual(verdict(out, "clean", "vault.affordance"), ["look, part by part", "pass"]);
  assert.doesNotMatch(block(out, "clean"), /p1 "Rooms"|p2 "Breakfast/);
  assert.doesNotMatch(block(out, "pill"), /p1 "Book a bed"/);
});

test("a hidden link that goes where a part that looks actable goes is reported and does not fail", () => {
  const { out } = settled();
  assert.deepEqual(verdict(out, "minor", "vault.affordance"), ["look, part by part", "pass"]);
  assert.match(block(out, "minor"), /^ {5}p2 "Photo of Hostel A": hidden, minor: p1 looks actable and goes to the same place \(1 No; settled by \S*settle\.json: No\)$/m);
  const elsewhere = buildBrokenCopy(PARTS.minor, (d) => (d.parts[1].href = "#b"));
  assert.deepEqual(verdict(tally({ parts: { ...PARTS, minor: elsewhere }, settles: [settleBoth()] }).out, "minor", "vault.affordance"), ["look, part by part", "fault"]);
  const unseen = buildBrokenCopy(CRITIC, (d) => (d.answers.minor["vault.affordance"].parts.p1.answer = "No"));
  const both = buildBrokenCopy(settleBoth(), (d) => (d.answers.minor["vault.affordance"].parts.p1 = { answer: "No", evidence: "x" }));
  assert.deepEqual(verdict(tally({ critics: [unseen], settles: [both] }).out, "minor", "vault.affordance"), ["look, part by part", "fault"], "p1 looks static too");
  const nowhere = buildBrokenCopy(PARTS.hidden, (d) => (d.parts[0].href = null));
  assert.deepEqual(verdict(tally({ parts: { ...PARTS, hidden: nowhere }, settles: [settleBoth()] }).out, "hidden", "vault.affordance"), ["look, part by part", "fault"], "two parts that go nowhere do not go to the same place");
});

test("a link the map marks as going nowhere is dead, a fault however it looks and owing no settle critic (#236)", () => {
  const dead = buildBrokenCopy(PARTS.clean, (d) => (d.parts[0].dead = "#destinations"));
  const looked = tally({ parts: { ...PARTS, clean: dead } });
  assert.deepEqual(verdict(looked.out, "clean", "vault.affordance"), ["look, part by part", "fault"]);
  assert.match(block(looked.out, "clean"), /^ {5}p1 "Rooms": dead, it goes to #destinations, which nothing on the page carries \(1 Yes\)$/m);
  const placeholder = buildBrokenCopy(PARTS.split, (d) => (d.parts[1].dead = "#"));
  const split = tally({ parts: { ...PARTS, split: placeholder } });
  assert.deepEqual(verdict(split.out, "split", "vault.affordance"), ["look, part by part", "fault"]);
  assert.match(block(split.out, "split"), /^ {5}p2 "Our rooms": dead, it goes to # alone \(1 Unsure\)$/m);
  const live = buildBrokenCopy(PARTS.clean, (d) => (d.parts[0].dead = null));
  assert.deepEqual(verdict(tally({ parts: { ...PARTS, clean: live } }).out, "clean", "vault.affordance"), ["look, part by part", "pass"]);
  const shapeless = buildBrokenCopy(PARTS.clean, (d) => (d.parts[0].dead = true));
  refused(tally({ parts: { ...PARTS, clean: shapeless } }), /parts-clean\.json: part 1 has a `dead` that is neither null nor a link's target/);
  const hollow = buildBrokenCopy(PARTS.clean, (d) => (d.parts[0] = null));
  refused(tally({ parts: { ...PARTS, clean: hollow } }), /parts-clean\.json: part 1 has no id, no actable true or false, or no text/);
});

test("a part the critic names off the key awaits a settle critic, with the critic's line", () => {
  const { out } = tally();
  assert.match(block(out, "unlisted"), /^ {5}parts off the key: for a settle critic$/m);
  assert.match(block(out, "unlisted"), /^ {5}\S*critic-a\.json names a part off the key: the 'Call us' line at the foot is in the link colour$/m);
});

test("a false part makes the question a fault though another part is for the founder, and it is not decided before its settle critic answers", () => {
  const both = buildBrokenCopy(PARTS.split, (d) => d.parts.push({ id: "p3", actable: false, href: null, text: "Free breakfast" }));
  const critic = buildBrokenCopy(CRITIC, (d) => (d.answers.split["vault.affordance"].parts.p3 = { answer: "Yes", evidence: "a filled pill" }));
  const settle = writeSettle({ split: at("p3", "Yes") });
  const rest = buildBrokenCopy(settleBoth(), (d) => delete d.answers.split);
  const r = tally({ critics: [critic], parts: { ...PARTS, split: both }, settles: [settle, rest] });
  assert.match(r.out, /no --settle file settles vault\.affordance's part p2 for split/);
  const open = tally({ critics: [critic], parts: { ...PARTS, split: both } });
  assert.deepEqual(verdict(open.out, "split", "vault.affordance"), ["look, part by part", "for a settle critic"]);
  const all = tally({ critics: [critic], parts: { ...PARTS, split: both }, settles: [settle, settleBoth({ p2: "Unsure" })] });
  assert.deepEqual(verdict(all.out, "split", "vault.affordance"), ["look, part by part", "fault"]);
  assert.match(block(all.out, "split"), /p2 "Our rooms": for the founder/);
});

test("a settle critic settles each part it is sent and the parts off the key: Yes to a static part, or to a part off the key, is false", () => {
  const passed = settled();
  assert.equal(passed.status, 0, passed.out + passed.err);
  assert.deepEqual(verdict(passed.out, "split", "vault.affordance"), ["look, part by part", "pass"]);
  assert.match(block(passed.out, "split"), /^ {5}p2 "Our rooms": pass \(1 Unsure; settled by \S*settle\.json: No\)\n {7}\S*critic-a\.json: Unsure\. [^\n]*\n {7}\S*settle\.json: No\. settle on p2: No$/m);
  assert.deepEqual(verdict(passed.out, "unlisted", "vault.affordance"), ["look, part by part", "pass"]);
  assert.match(passed.out, /^For the round log: "splits":5,"settled":5,"first_settle":\{\}$/m);
  const failed = tally({ settles: [settleBoth({ p2: "Yes", offKey: "Yes" })] });
  assert.match(block(failed.out, "split"), /p2 "Our rooms": false, it cannot be acted on and looks as if it can/);
  assert.deepEqual(verdict(failed.out, "unlisted", "vault.affordance"), ["look, part by part", "fault"]);
  assert.match(block(failed.out, "unlisted"), /parts off the key: false, one looks as if it can be acted on; settled by/);
  const unsure = tally({ settles: [settleBoth({ p2: "Unsure", offKey: "Unsure" })] });
  assert.deepEqual(verdict(unsure.out, "split", "vault.affordance"), ["look, part by part", "founder"]);
  assert.deepEqual(verdict(unsure.out, "unlisted", "vault.affordance"), ["look, part by part", "founder"]);
});

test("a settle critic may not settle a part whose look agrees with the map, nor the parts off the key where none was named", () => {
  const agreed = buildBrokenCopy(settleBoth(), (d) => (d.answers.split["vault.affordance"].parts.p1 = { answer: "No", evidence: "x" }));
  refused(tally({ settles: [agreed] }), /settles vault\.affordance's part p1 for split, which the tally sends to no settle critic/);
  const none = buildBrokenCopy(settleBoth(), (d) => (d.answers.clean = { "vault.affordance": { unlisted: { answer: "No", evidence: "x" } } }));
  refused(tally({ settles: [none] }), /settles vault\.affordance's parts off the key for clean, which the tally sends to no settle critic/);
  const empty = buildBrokenCopy(settleBoth(), (d) => (d.answers.split["vault.affordance"] = {}));
  refused(tally({ settles: [empty] }), /settles vault\.affordance for split with no `parts` object and no `unlisted` answer/);
});

test("a look question passed with a minor case prints it, as rules.md's function walk asks", () => {
  const { out } = tally();
  assert.deepEqual(verdict(out, "clean", "vault.edge-look"), ["look", "pass"]);
  assert.match(block(out, "clean"), /vault\.edge-look \(look\): pass, 1 Yes, a minor case reported\n {5}\S*critic-a\.json: Minor: the footer rule is a shade light\n/);
  assert.doesNotMatch(block(out, "pill"), /critic a on vault\.edge-look/, "a plain pass prints no evidence");
});

test("a critic who answers vault.affordance whole, misses a part or answers one off the key is refused", () => {
  const whole = buildBrokenCopy(CRITIC, (d) => (d.answers.pill["vault.affordance"] = { answer: "Yes", evidence: "all fine" }));
  refused(tally({ critics: [whole] }), /critic-a\.json: answers vault\.affordance for pill whole, not part by part under `parts`/);
  const missing = buildBrokenCopy(CRITIC, (d) => delete d.answers.pill["vault.affordance"].parts.p2);
  refused(tally({ critics: [missing] }), /critic-a\.json: gives pill no answer to vault\.affordance's part p2/);
  const stranger = buildBrokenCopy(CRITIC, (d) => (d.answers.pill["vault.affordance"].parts.p9 = { answer: "No", evidence: "x" }));
  refused(tally({ critics: [stranger] }), /critic-a\.json: answers vault\.affordance's part p9 for pill, which is not on its parts map/);
});

test("a part's answer outside Yes, No and Unsure, without one line of evidence, or a bad unlisted line is refused", () => {
  const maybe = buildBrokenCopy(CRITIC, (d) => (d.answers.pill["vault.affordance"].parts.p2.answer = "maybe"));
  refused(tally({ critics: [maybe] }), /answers vault\.affordance's part p2 for pill "maybe", not one of yes, no, unsure/);
  const mute = buildBrokenCopy(CRITIC, (d) => (d.answers.pill["vault.affordance"].parts.p2.evidence = ""));
  refused(tally({ critics: [mute] }), /gives vault\.affordance's part p2 for pill no one line of evidence/);
  for (const unlisted of ["one line", [""], ["two\nlines"]]) {
    const bad = buildBrokenCopy(CRITIC, (d) => (d.answers.pill["vault.affordance"].unlisted = unlisted));
    refused(tally({ critics: [bad] }), /gives vault\.affordance for pill an `unlisted` that is not a list of one-line parts/);
  }
});

test("a parts map is owed for each candidate where vault.affordance is on the list, and only those, in the map's form", () => {
  const { pill, ...rest } = PARTS;
  const none = tally({ parts: rest });
  assert.equal(none.status, 2);
  assert.match(none.err, /^tally needs a parts map for pill, --parts pill=<parts\.json>/);
  const stranger = tally({ parts: { ...PARTS, nobody: PARTS.pill } });
  assert.equal(stranger.status, 2);
  assert.match(stranger.err, /^--parts names nobody, which the building session's answers do not name/);
  const bare = run("tally", "--asset", "web-surface", "--answered", ANSWERED, "--critic", CRITIC, "--parts", "pill", GATE);
  assert.equal(bare.status, 2);
  assert.match(bare.err, /^--parts takes <candidate>=<parts\.json>, not pill/);
  const shapeless = buildBrokenCopy(PARTS.pill, (d) => delete d.parts[1].actable);
  refused(tally({ parts: { ...PARTS, pill: shapeless } }), /parts-pill\.json: part 2 has no id, no actable true or false, or no text/);
  const twice = buildBrokenCopy(PARTS.pill, (d) => (d.parts[1].id = "p1"));
  refused(tally({ parts: { ...PARTS, pill: twice } }), /parts-pill\.json: part 2 has the id p1 again/);
});

test("the summary counts the parts still awaiting a settle critic or the founder inside a failed question, and says nothing where there are none (#873)", () => {
  const dead = buildBrokenCopy(PARTS.hidden, (d) => (d.parts[1].dead = "#"));
  const unsureCritic = (offKey = []) => buildBrokenCopy(CRITIC, (d) => {
    const answer = d.answers.hidden["vault.affordance"];
    answer.parts.p1.answer = "Unsure";
    answer.unlisted = offKey;
  });
  const summary = ({ settles, offKey, unsure = true } = {}) => {
    const r = tally({ critics: [unsure ? unsureCritic(offKey) : CRITIC], parts: { ...PARTS, hidden: dead }, settles });
    assert.equal(r.status, settles ? 0 : 3, r.out + r.err);
    return block(r.out, "hidden").split("\n")[0];
  };
  const counts = "hidden: 1 fault(s), 0 to settle, 0 for the founder, 2 pass.";
  const still = { answer: "Unsure", evidence: "still unsure" };
  const settles = (given) => {
    const others = buildBrokenCopy(settleBoth(), (d) => delete d.answers.hidden);
    return [others, writeSettle({ hidden: { "vault.affordance": given } })];
  };
  assert.equal(summary({ unsure: false }), counts);
  assert.equal(summary(), `${counts} Inside the faults: 1 part(s) for a settle critic.`);
  assert.equal(summary({ settles: settles({ parts: { p1: still } }) }), `${counts} Inside the faults: 1 part(s) for the founder.`);
  const offKey = ["a card", "a tag"];
  assert.equal(summary({ offKey }), `${counts} Inside the faults: 2 part(s) for a settle critic.`, "parts named off the key count as one");
  assert.equal(summary({ offKey, settles: settles({ parts: { p1: still }, unlisted: still }) }), `${counts} Inside the faults: 2 part(s) for the founder.`);
});

test("a recorded answer that overrules vault.affordance covers how a part looks, never a link going nowhere (#1006)", () => {
  const project = writeText("project.md", "### demo.look\n- applies-when: any; the page\n- question: Does demo.look hold?\n- answered-by: code\n- writes: affordance\n- yields-to: level 1\n- source: the client's brief; strength: kept against vault.affordance, the client 2027-01-01\n- era: timeless\n- owner: demo\n");
  const answered = buildBrokenCopy(ANSWERED, ({ answers }) => {
    for (const given of Object.values(answers)) given["demo.look"] = { answer: "pass", evidence: "one look, as the client asked" };
  });
  const dead = buildBrokenCopy(PARTS.clean, (d) => (d.parts[0].dead = "#rooms"));
  const parts = Object.entries({ ...PARTS, clean: dead }).flatMap(([c, f]) => ["--parts", `${c}=${f}`]);
  const r = run("tally", "--asset", "web-surface", "--answered", answered, "--critic", CRITIC, ...parts, GATE, project);
  assert.equal(r.status, 0, r.out + r.err);
  assert.equal(verdict(r.out, "pill", "vault.affordance")[1], "overruled");
  assert.equal(verdict(r.out, "clean", "vault.affordance")[1], "fault");
});
