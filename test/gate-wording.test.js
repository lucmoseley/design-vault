"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { test } = require("node:test");
const { parseGate } = require("../plugin/skills/design-round/scripts/gate-form.js");
const { RECORD_COUNT } = require("./rule-store.js");

const ROOT = path.join(__dirname, "..");
const SCANNED = ["plugin", "data"]; // #154
const TEXT = /\.(md|js|json|py|sh|html|css|txt)$/;
const BUNDLE = "data/vault-data.js";
const RUN = 8; // guess, #165

const wordsIn = (text) => text.normalize("NFKC").toLowerCase().replace(/['’]/g, "").match(/[\p{L}\p{N}]+/gu) ?? [];
const normalised = (text) => wordsIn(text).join(" ");
const SLOT = /<[^<>]*>/g;

function stringValues(value) {
  if (typeof value === "string") return [value];
  if (value && typeof value === "object") return Object.values(value).flatMap(stringValues);
  return [];
}

const readable = (file, raw) => (file.endsWith(".json") ? stringValues(JSON.parse(raw)).join("\n") : raw);

function readScannedFiles(root) {
  const out = [];
  const walk = (rel) => {
    for (const entry of fs.readdirSync(path.join(root, rel), { withFileTypes: true })) {
      const child = path.posix.join(rel, entry.name);
      if (entry.isDirectory()) {
        if (entry.name !== "__pycache__" && entry.name !== "node_modules") walk(child);
      } else if (TEXT.test(entry.name) && child !== BUNDLE) {
        out.push({ file: child, chunks: [{ text: readable(child, fs.readFileSync(path.join(root, child), "utf8")) }] });
      }
    }
  };
  for (const dir of SCANNED) if (fs.existsSync(path.join(root, dir))) walk(dir);
  return out;
}

// A file is `chunks`, texts that read as one, joined by newlines. copies() runs thousands of times, each on the tree
// with one file changed (#349, #462), so what a chunk or a file holds is worked out once and kept on it: a changed
// file costs only its new chunk and the few words each side of a join (#919).
const textIn = (f) => f.chunks.map((c) => c.text).join("\n");
const wordsOf = (chunk) => (chunk.words ??= wordsIn(chunk.text));
const isGate = (f) => f.chunks.some((c) => (c.gate ??= /^- question: /m.test(c.text)));
const questionsOf = (f) =>
  (f.questions ??= parseGate(textIn(f))
    .questions.map((q) => {
      const words = wordsIn((q.fields.question?.value ?? "").replace(SLOT, " "));
      return { id: q.id, gate: f.file, words, size: Math.min(RUN, words.length), wording: words.join(" ") };
    })
    .filter((q) => q.size));

// Each trie holds the runs of the wordings first asked for together: word → the next word's node, and under END the
// [wording, first word of the run] pairs that end there. A later gate adds a trie, and only that one is then read.
const END = Symbol("end");
const tries = [];
const indexed = new Set();
function index(questions) {
  const added = questions.filter((q) => !indexed.has(q.wording));
  if (!added.length) return;
  const root = new Map();
  for (const { words, size, wording } of added) {
    if (indexed.has(wording)) continue;
    indexed.add(wording);
    for (let i = 0; i + size <= words.length; i++) {
      let node = root;
      for (const word of words.slice(i, i + size)) {
        if (!node.has(word)) node.set(word, new Map());
        node = node.get(word);
      }
      if (!node.has(END)) node.set(END, []);
      node.get(END).push([wording, i]);
    }
  }
  tries.push(root);
}

const note = (first, wording, i) => {
  if (!(first.get(wording) <= i)) first.set(wording, i);
};
function search(words, trie, first) {
  for (let j = 0; j < words.length; j++) {
    let node = trie;
    for (let k = j; k < words.length && (node = node.get(words[k])); k++) {
      const ends = node.get(END);
      if (ends) for (const [wording, i] of ends) note(first, wording, i);
    }
  }
}

/** Brings `of.first` (wording → its first run found in `of`) up to the latest trie. */
function upToDate(of, read) {
  of.first ??= new Map();
  for (of.read ??= 0; of.read < tries.length; of.read++) read(tries[of.read], of.first);
  return of.first;
}
const inChunk = (chunk) => upToDate(chunk, (trie, first) => search(wordsOf(chunk), trie, first));
const inFile = (f) =>
  upToDate(f, (trie, first) => {
    let before = [];
    for (const chunk of f.chunks) {
      const words = wordsOf(chunk);
      if (before.length) search(before.concat(words.slice(0, RUN - 1)), trie, first);
      inChunk(chunk);
      for (const [wording, i] of chunk.first) note(first, wording, i);
      before = (words.length < RUN - 1 ? before.concat(words) : words).slice(1 - RUN);
    }
  });

let asked = { gates: [] };
/** The questions of the gate files `gates`, in order, and by wording; kept while the same gates are asked for. */
function ask(gates) {
  if (gates.length !== asked.gates.length || gates.some((g, n) => g !== asked.gates[n])) {
    const questions = gates.flatMap(questionsOf);
    index(questions);
    const byWording = new Map();
    questions.forEach((q, n) => {
      if (!byWording.has(q.wording)) byWording.set(q.wording, []);
      byWording.get(q.wording).push({ ...q, n });
    });
    asked = { gates, byWording };
  }
  return asked;
}

/** The copies in the file `f` of the questions `asked`, each { n, copy } with the question's place among them. */
function copiesIn(f, asked) {
  if (f.asked !== asked) {
    f.asked = asked;
    f.copies = [];
    for (const [wording, i] of inFile(f)) {
      for (const { n, id, gate, words, size } of asked.byWording.get(wording) ?? []) {
        if (f.file !== gate) f.copies.push({ n, copy: { file: f.file, id, gate, words: words.slice(i, i + size).join(" ") } });
      }
    }
  }
  return f.copies;
}

function copies(files) {
  const asked = ask(files.filter(isGate));
  const found = files.flatMap((f) => copiesIn(f, asked));
  return found.sort((a, b) => a.n - b.n).map((hit) => hit.copy);
}

const VAULT_STORE = "plugin/skills/design-critique/rules/";
const tree = readScannedFiles(ROOT);
const textOf = (files, file) => textIn(files.find((f) => f.file === file));
const fileAndId = (found) => found.map((c) => [c.file, c.id]);
const vaultQuestions = tree.filter((f) => f.file.startsWith(VAULT_STORE)).flatMap((f) => parseGate(textIn(f)).questions);

test("no gate question's wording appears outside its gate file in the plugin or the library data (#103)", () => {
  assert.ok(tree.length > 20, `only ${tree.length} files scanned`);
  assert.equal(vaultQuestions.length, RECORD_COUNT);
  const found = copies(tree);
  assert.deepEqual(
    found.map((c) => `${c.file} repeats ${c.id} (${c.gate}): "${c.words}" — cite the id instead`),
    [],
  );
});

test("the proof question has one home, and its three old homes cite its id (#165)", () => {
  assert.ok(vaultQuestions.some((q) => q.id === "vault.proof"));
  for (const file of ["plugin/skills/design-critique/SKILL.md", "plugin/skills/design-round/SKILL.md", "data/gallery.json"]) {
    assert.match(textOf(tree, file), /vault\.proof/, file);
  }
});

const changed = (file, chunks) => tree.map((f) => (f.file === file ? { file, chunks: chunks(f) } : f));
const plant = (file, added) => changed(file, (f) => [...f.chunks, { text: added }]);

// A JSON file's text, cut where `put` writes its string: read once, so a copy planted there re-reads none of the file.
const MARK = "\0planted\0";
const cuts = new Map();
function plantJson(file, put, added) {
  if (!cuts.has(file)) {
    const value = JSON.parse(fs.readFileSync(path.join(ROOT, file), "utf8"));
    put(value, MARK);
    cuts.set(file, readable(file, JSON.stringify(value)).split(MARK).map((text) => ({ text })));
  }
  return changed(file, () => cuts.get(file).flatMap((cut, n) => (n ? [{ text: added }, cut] : [cut])));
}

for (const q of vaultQuestions) {
  test(`a copy of ${q.id}'s wording is refused, in a skill and in the library data`, () => {
    const wording = q.fields.question.value;
    const inSkill = copies(plant("plugin/skills/design-round/SKILL.md", `\nAlways ask: *${wording}*\n`));
    assert.deepEqual(fileAndId(inSkill), [["plugin/skills/design-round/SKILL.md", q.id]]);
    const line = `"${wording.replace(/ /g, "\n")}"`;
    const inData = copies(plantJson("data/gallery.json", (gallery, mark) => gallery.dna.never.push(mark), line));
    assert.deepEqual(fileAndId(inData), [["data/gallery.json", q.id]]);
  });

  test(`a part copy of ${q.id}'s wording is refused, in a script's comment and in the styles data`, () => {
    const all = normalised(q.fields.question.value).split(" ");
    const middle = all.slice(Math.floor((all.length - RUN) / 2)).slice(0, RUN).join(" ");
    const inScript = copies(plant("plugin/skills/design-round/scripts/check-layout.py", `# Fails when ${middle}.\n`));
    assert.deepEqual(fileAndId(inScript), [["plugin/skills/design-round/scripts/check-layout.py", q.id]]);
    const put = (styles, mark) => (styles.vaultQuestionCopy = mark);
    const inData = copies(plantJson("data/styles.json", put, `Ask: ${middle}`));
    assert.deepEqual(fileAndId(inData), [["data/styles.json", q.id]]);
  });
}

test("a copy reworded at both ends, wrapped across lines, still holds a run of the question's words and is refused", () => {
  const plain = "Is every piece of proof the asset shows the project's own, from a source it can name, with none invented?";
  assert.equal(vaultQuestions.find((q) => q.id === "vault.proof").fields.question.value, plain);
  const reworded = "Check that each\npiece of proof the asset shows the **project's**\nown — a source it can name — and flag fakes.";
  const found = copies(plant("plugin/skills/design-critique/SKILL.md", `${reworded}\n`));
  assert.deepEqual(found.map((c) => c.id), ["vault.proof"]);
});

const CALM_GATE = {
  file: "plugin/skills/design-project/references/demo-gate.md",
  chunks: [{ text: "### demo.calm\n- question: Does the page keep a single quiet accent colour against its white ground?\n" }],
};

test("a project gate file found in the plugin is a home too: its wording copied elsewhere is refused, its id cited is not", () => {
  assert.deepEqual(copies([...tree, CALM_GATE]), []);
  const cited = plant("plugin/skills/design-round/SKILL.md", `Answer \`demo.calm\`.\n`);
  assert.deepEqual(copies([...cited, CALM_GATE]), []);
  const copied = plant("plugin/skills/design-round/SKILL.md", `Keep a single quiet accent colour against its white ground.\n`);
  assert.deepEqual(fileAndId(copies([...copied, CALM_GATE])), [["plugin/skills/design-round/SKILL.md", "demo.calm"]]);
});

test("a copy is reported by the first run of the question's words the file holds", () => {
  const copied = plant("plugin/skills/design-round/SKILL.md", `The page keeps a single quiet accent colour against its white ground.\n`);
  assert.deepEqual(copies([...copied, CALM_GATE]).map((c) => c.words), ["a single quiet accent colour against its white"]);
});

test("a gate added after a search is looked for in the files that search already read", () => {
  const copied = plant("plugin/skills/design-round/SKILL.md", `Each page should keep a single quiet accent colour against its white ground.\n`);
  assert.deepEqual(copies(copied), []);
  assert.deepEqual(fileAndId(copies([...copied, CALM_GATE])), [["plugin/skills/design-round/SKILL.md", "demo.calm"]]);
});

test("a question shorter than the run is refused when copied whole", () => {
  const projectGate = { file: "plugin/demo-gate.md", chunks: [{ text: "### demo.upright\n- question: Is the logo upright?\n" }] };
  const copied = plant("plugin/skills/design-round/SKILL.md", `Check: is the logo upright?\n`);
  assert.deepEqual(copies([...copied, projectGate]).map((c) => c.id), ["demo.upright"]);
});

test("a template's `<…>` slot is not its question's wording, so the step that fills it may say the same", () => {
  const template = {
    file: "plugin/demo-template.md",
    chunks: [{ text: "### <key>.fit\n- question: Does the feel fit <who the site serves, how senior they are and the register they expect>?\n" }],
  };
  const filler = plant("plugin/skills/design-round/SKILL.md", `- who the site serves, how senior they are and the register they expect;\n`);
  assert.deepEqual(copies([...filler, template]), []);
});

test("a copy that runs across the pieces a file is read in, short ones too, is refused (#919)", () => {
  const split = {
    file: "plugin/demo-split.md",
    chunks: [{ text: "Keep a single quiet accent" }, { text: "colour" }, { text: "against its white ground." }],
  };
  assert.deepEqual(fileAndId(copies([split, CALM_GATE])), [["plugin/demo-split.md", "demo.calm"]]);
});
