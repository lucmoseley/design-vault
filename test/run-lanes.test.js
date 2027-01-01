"use strict";
require("./no-git-env");
const assert = require("node:assert/strict");
const { spawn, spawnSync } = require("node:child_process");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { after, describe, test } = require("node:test");
const { idleMachine, MARGIN_PCT } = require("./idle-machine");
const { fakeMeminfo } = require("./meminfo-fake");
const { fakePs, readSuitesCounted, realPsMatching } = require("./ps-fake");

const LANES = path.join(__dirname, "run-lanes.sh");
const dir = fs.mkdtempSync(path.join(os.tmpdir(), "run-lanes-"));
after(() => fs.rmSync(dir, { recursive: true, force: true }));

const FAKE = path.join(dir, "lane.test.py");
fs.writeFileSync(FAKE, `import os, subprocess, sys, time
d, name, code = sys.argv[1], sys.argv[2], int(sys.argv[3])
# guess #604
pause = float(sys.argv[4]) if len(sys.argv) > 4 else float(os.environ.get("LANE_SLEEP", "1"))
peers = int(os.environ.get("LANE_PEERS", "1"))
# guess #604
limit = float(os.environ.get("LANE_BARRIER_S", "60"))
run, started, noted = (os.path.join(d, k) for k in ("running", "started", "noted"))
for k in (run, started, noted):
    os.makedirs(k, exist_ok=True)
# #604
open(os.path.join(run, name), "w").close()
open(os.path.join(started, name), "w").close()
def wait_for(done, shortfall):
    end = time.monotonic() + limit
    while not done():
        if time.monotonic() > end:
            print(f"{name}: {shortfall()} within {limit:g} s", flush=True)
            os.remove(os.path.join(run, name))
            sys.exit(3)
        # guess #604
        time.sleep(0.02)
def meet(at, what):
    wait_for(lambda: len(os.listdir(at)) >= peers, lambda: f"{len(os.listdir(at))} of the {peers} suites expected side by side {what}")
def note():
    with open(os.path.join(d, "peaks"), "a") as fh:
        fh.write(f"{len(os.listdir(run))} {name}\\n")
meet(started, "started")
note()
hold_mb = int(sys.argv[5]) if len(sys.argv) > 5 else 0
held = b"\\x01" * (hold_mb * 1024 * 1024)
if hold_mb:
    sampled_file = os.readlink("/proc/self/fd/1") + ".mb"
    def sampled():
        return int(open(sampled_file).read()) if os.path.exists(sampled_file) else 0
    wait_for(lambda: sampled() >= hold_mb, lambda: f"the sampler recorded {sampled()} of the {hold_mb} MB held")
open(os.path.join(noted, name), "w").close()
meet(noted, "noted")
if os.environ.get("LANE_KID"):
    os.makedirs(os.path.join(d, "kids"), exist_ok=True)
    subprocess.Popen([sys.executable, "-c", "import sys, time; open(sys.argv[2], 'w').close(); time.sleep(float(sys.argv[1]))",
        os.environ["LANE_SLEEP"], os.path.join(d, "kids", name)])
print(f"{name} one", flush=True)
time.sleep(pause)
print(f"{name} two", flush=True)
note()
os.remove(os.path.join(run, name))
sys.exit(code)
`);

const meminfo = (mb) => fakeMeminfo(dir, mb);
const ps = (name, args) => fakePs(dir, name, args);
const keptFile = (times, suite) => path.join(times, spawnSync("cksum", { input: suite, encoding: "utf8" }).stdout.split(" ")[0]);

const IDLE = idleMachine(dir);

let runs = 0;
function spawnLanes(args, env, { cwd } = {}) {
  const full = { ...process.env, ...IDLE, CI: "1", ...env };
  for (const key of Object.keys(full)) if (full[key] === undefined) delete full[key];
  return spawn("bash", [LANES, ...args], { cwd, env: full });
}
// #370
function run(args, env, opts) {
  return new Promise((resolve) => {
    const child = spawnLanes(args, env, opts);
    const out = { stdout: "", stderr: "" };
    child.stdout.on("data", (b) => (out.stdout += b));
    child.stderr.on("data", (b) => (out.stderr += b));
    child.on("close", (status) => resolve({ ...out, status }));
  });
}

const keptFor = (chargeMb) => Math.ceil((chargeMb * 100) / (100 + MARGIN_PCT));

function keepPeaks(d, suites, mb) {
  const times = path.join(d, "times");
  fs.mkdirSync(times, { recursive: true });
  for (const suite of suites) fs.writeFileSync(`${keptFile(times, suite)}.mb`, `${mb}\n`);
  return times;
}

async function lanes(n, { env = {}, red = [], psFor, own, peak, keptMb } = {}) {
  const d = path.join(dir, `run-${runs++}`);
  fs.mkdirSync(d);
  if (psFor) env = { ...env, VAULT_PS: psFor(d) };
  const fake = (i) => {
    if (!own) return FAKE;
    const copy = path.join(d, `s${i}.test.py`);
    fs.copyFileSync(FAKE, copy);
    return copy;
  };
  const suites = Array.from({ length: n }, (_, i) => `python3 ${fake(i)} ${d} s${i} ${red.includes(i) ? 1 : 0}`);
  if (keptMb !== undefined) env = { VAULT_SUITE_TIMES: keepPeaks(d, suites, keptMb), ...env };
  const proc = await run(suites, { LANE_PEERS: String(peak ?? 1), ...env });
  assert.equal(proc.status, red.length ? 1 : 0, proc.stderr + proc.stdout);
  const counts = fs.readFileSync(path.join(d, "peaks"), "utf8").trim().split("\n").map((l) => Number(l.split(" ")[0]));
  if (peak !== undefined) assert.equal(Math.max(...counts), peak);
  return { proc, suites };
}

describe("run-lanes.sh", { concurrency: true }, () => {
  test("every suite runs, and only a red one's test file is named, as `FAIL <path>`, with exit 1", async () => {
    const { proc, suites } = await lanes(4, { red: [2], own: true });
    assert.equal(proc.status, 1, proc.stderr);
    assert.equal(proc.stderr, `FAIL ${suites[2].split(" ")[1]}\n`);
    for (const s of suites) assert.match(proc.stdout, new RegExp(`^== ${s.replace(/[.]/g, "\\.")} \\(\\d+ s\\)$`, "m"));
  });

  test("two reds print a FAIL line each", async () => {
    const { proc, suites } = await lanes(3, { red: [0, 2], own: true });
    const lines = proc.stderr.trim().split("\n").sort();
    assert.deepEqual(lines, [0, 2].map((i) => `FAIL ${suites[i].split(" ")[1]}`).sort());
  });

  test("a red suite that writes its failing files to VAULT_FAILED_FILES is named by those alone", async () => {
    const writer = path.join(dir, "writer.sh");
    fs.writeFileSync(writer, 'code=$1; shift; printf "%s\\n" "$@" >>"$VAULT_FAILED_FILES"; exit "$code"\n');
    const proc = await run([`sh ${writer} 1 test/a.test.js test/b.test.js`, `sh ${writer} 0 test/green.test.js`]);
    assert.equal(proc.status, 1, proc.stderr);
    assert.equal(proc.stderr, "FAIL test/a.test.js\nFAIL test/b.test.js\n");
  });

  test("a red suite that names no test file, or several, and writes none is printed `RED  <suite>`", async () => {
    const two = path.join(dir, "two.test.py");
    fs.writeFileSync(two, "");
    const several = `sh -c false ${FAKE} ${two}`;
    const proc = await run(["false", several]);
    assert.equal(proc.status, 1);
    assert.deepEqual(proc.stderr.trim().split("\n").sort(), ["RED  false", `RED  ${several}`]);
  });

  test("an all-green run exits 0 and prints nothing to stderr", async () => {
    const { proc } = await lanes(2);
    assert.equal(proc.status, 0, proc.stderr);
    assert.equal(proc.stderr, "");
  });

  test("each suite's output is printed whole under its own header, though the suites ran side by side", async () => {
    const { proc } = await lanes(3, { peak: 3 });
    for (let i = 0; i < 3; i++) assert.match(proc.stdout, new RegExp(`\\(\\d+ s\\)\\ns${i} one\\ns${i} two\\n`));
  });

  test("with memory to spare and nothing else running, three suites run at once and never a fourth (#363)", async () => {
    await lanes(5, { peak: 3 });
  });

  test("each suite reads in VAULT_SUITE_MB what its lane was charged (#770)", async () => {
    const kept = keptFor(2000);
    const suite = "printenv VAULT_SUITE_MB";
    const times = keepPeaks(fs.mkdtempSync(path.join(dir, "granted-")), [suite], kept);
    const proc = await run([suite], { VAULT_SUITE_TIMES: times });
    assert.equal(proc.status, 0, proc.stderr + proc.stdout);
    assert.match(proc.stdout, new RegExp(`^${Math.floor((kept * (100 + MARGIN_PCT)) / 100)}$`, "m"));
  });

  test("VAULT_SUITE_LANES=1 runs one suite at a time", async () => {
    await lanes(3, { env: { VAULT_SUITE_LANES: "1" }, peak: 1 });
  });

  test("a VAULT_SUITE_LANES that is no count of 1 or more runs nothing and exits 2", async () => {
    const proc = await run(["true"], { VAULT_SUITE_LANES: "0" });
    assert.equal(proc.status, 2);
    assert.match(proc.stderr, /VAULT_SUITE_LANES wants 1 or more — got '0'/);
  });

  const THREE = ["python3 -m pytest", "node --test", "node /r/node_modules/.bin/vitest run"];
  for (const [others, lines, n, peak] of [
    ["one", ["/usr/bin/python3 test/check-flow.test.py"], 3, 2],
    ["two", ["python3 test/check-flow.test.py", "/home/u/.nvm/bin/node --test"], 3, 1],
  ]) {
    test(`with ${others} suite(s) running elsewhere on the machine, ${peak} of this run's go at once`, async () => {
      await lanes(n, { env: { VAULT_PS: ps(others, lines) }, peak });
    });
  }

  test("a checker, a node --test child, a wrapper shell and a vitest list are no suites", async () => {
    const busy = ps("busy", [
      "python3 plugin/skills/design-round/scripts/check-access.py page.html",
      "/usr/bin/node --test-concurrency=0 --test-isolation=process test/fall.test.js",
      "bash -c python3 test/check-flow.test.py",
      "node --testing",
      "node /r/node_modules/.bin/vitest list --json",
      "bash -c node_modules/.bin/vitest run",
      "timeout 300 node_modules/.bin/vitest run",
    ]);
    await lanes(3, { env: { VAULT_PS: busy }, peak: 3 });
  });

  test("a suite is counted once with its workers, and none of this run's own is counted (#1051)", () => {
    const worker = "python3 /r/test/check-state.test.py";
    const got = readSuitesCounted(ps("tree", [
      [11, 1, "python3 test/check-state.test.py"],
      [12, 11, worker],
      [13, 11, "sh -c held"],
      [14, 13, worker],
      [21, 1, "node --test"],
      [31, "$RUN", "python3 test/check-style.test.py"],
      [32, 31, "python3 /r/test/check-style.test.py"],
    ]));
    assert.equal(got.status, 0, got.stderr);
    assert.equal(got.stdout, "2\n");
  });

  test("this run's own suites are counted once, not again as the machine's", async () => {
    const psFor = (d) => realPsMatching(d, "own", `${FAKE} ${d} `);
    await lanes(3, { psFor, peak: 3 });
  });

  for (const [mb, peak] of [[2500, 1], [3399, 1], [3400, 2], [4049, 2], [4050, 3]]) {
    test(`at ${mb} MB available and peaks kept too small to bind, ${peak} suite(s) run at once: a first waits for 2,500 MB, a second for 3,400 MB and a third for 4,050 MB`, async () => {
      await lanes(3, { env: { VAULT_MEMINFO: meminfo(mb) }, keptMb: 1, peak });
    });
  }
  for (const [mb, peak] of [[3900, 1], [4100, 2]]) {
    test(`at ${mb} MB available and 2,000 MB charged a suite, ${peak} run at once: a second waits for the first's outstanding charge plus its own (#734)`, async () => {
      await lanes(2, { env: { VAULT_MEMINFO: meminfo(mb) }, keptMb: keptFor(2000), peak });
    });
  }
  test("the budget counts only the lanes MemAvailable covers at their charges, two where the rungs alone open three (#734)", async () => {
    const proc = await underBudget(8, { VAULT_MEMINFO: meminfo(4050) }, { keptMb: keptFor(2000) });
    assert.equal(proc.status, 1, proc.stderr);
    assert.match(proc.stderr, /on the 2 lane\(s\) the machine opens now/);
  });

  // #434
  for (const [why, env] of [
    ["the machine already runs 3 suites", { VAULT_PS: ps("three", THREE) }],
    ["MemAvailable is short of the first rung", { VAULT_MEMINFO: meminfo(2499) }],
  ]) {
    test(`where ${why}, the first suite waits for its rung too, and the run is refused at VAULT_LANE_WAIT_S`, async () => {
      const d = path.join(dir, `held-${runs++}`);
      fs.mkdirSync(d);
      const proc = await run([`python3 ${FAKE} ${d} s0 0`], { ...env, VAULT_LANE_WAIT_S: "0" });
      assert.equal(proc.status, 1, proc.stderr);
      assert.equal(fs.existsSync(path.join(d, "peaks")), false, "a suite ran");
      assert.match(proc.stdout, /waiting up to 0 s for the machine to run fewer suites or free more memory/);
      assert.match(proc.stderr, /^test\/run-lanes\.sh: refused: after 0 s the machine still runs too many suites/);
    });
  }

  test("a first suite held for its rung starts once it frees", async () => {
    const d = path.join(dir, "freed");
    fs.mkdirSync(d);
    const freeing = fakePs(dir, "freeing", THREE, { reads: 2 });
    const proc = await run([`python3 ${FAKE} ${d} s0 0 0.1`], { VAULT_PS: freeing });
    assert.equal(proc.status, 0, proc.stderr);
    assert.ok(fs.existsSync(path.join(d, "peaks")), "the suite never ran");
  });

  test("an unparsable VAULT_LANE_WAIT_S runs nothing and exits 2", async () => {
    const proc = await run(["true"], { VAULT_LANE_WAIT_S: "soon" });
    assert.equal(proc.status, 2);
    assert.match(proc.stderr, /VAULT_LANE_WAIT_S wants whole seconds — got 'soon'/);
  });

  const cgroupWithRoom = (name, roomMb) => {
    const c = path.join(dir, `cgroup-${name}`);
    fs.mkdirSync(c, { recursive: true });
    const mib = 1024 * 1024;
    fs.writeFileSync(path.join(c, "memory.max"), `${3584 * mib}\n`);
    fs.writeFileSync(path.join(c, "memory.current"), `${(3584 - roomMb + 100) * mib}\n`);
    fs.writeFileSync(path.join(c, "memory.stat"), `anon 1\ninactive_file ${100 * mib}\nactive_file 5\n`);
    return c;
  };
  for (const [room, peak] of [[1900, 1], [2100, 2], [2900, 2], [3100, 3]]) {
    test(`with ${room} MB left under this run's cgroup limit and 1,000 MB charged a suite, the first included, ${peak} suite(s) run at once (#728)`, async () => {
      await lanes(3, { env: { VAULT_CGROUP: cgroupWithRoom(`room-${room}`, room) }, keptMb: keptFor(1000), peak });
    });
  }
  for (const [room, peak] of [[3400, 1], [3550, 2]]) {
    test(`a suite with no peak kept is charged the unmeasured default plus the margin: ${room} MB of room runs ${peak} (#728)`, async () => {
      await lanes(2, { env: { VAULT_CGROUP: cgroupWithRoom(`unkept-${room}`, room) }, peak });
    });
  }
  test("the budget counts only the lanes the cgroup's room opens (#434)", async () => {
    const proc = await underBudget(8, { VAULT_CGROUP: cgroupWithRoom("budget-room", 899) });
    assert.equal(proc.status, 1, proc.stderr);
    assert.match(proc.stderr, /on the 1 lane\(s\) the machine opens now/);
  });

  test("a cgroup limit of max reads as no limit", async () => {
    const c = cgroupWithRoom("max", 0);
    fs.writeFileSync(path.join(c, "memory.max"), "max\n");
    await lanes(3, { env: { VAULT_CGROUP: c }, peak: 3 });
  });

  describe("under a gate seat (#434)", () => {
    let seats = 0;
    const gateSeatMarker = (fields) => {
      const file = path.join(dir, `seat-${seats++}.json`);
      fs.writeFileSync(file, typeof fields === "string" ? fields
        : JSON.stringify({ at: Date.now(), role: "gate", repo: "design-vault", session: null, command: "bash test/all.sh", ...fields }));
      return file;
    };
    const ladderHoldsAll = () => ({ VAULT_PS: ps("seat-full", THREE), VAULT_MEMINFO: meminfo(0), VAULT_LANE_WAIT_S: "0" });

    test("a seat this run sits under sizes its lanes by its charge alone: no ps count or MemAvailable is read", async () => {
      const env = { ...ladderHoldsAll(), WFC_GATE_SEAT: gateSeatMarker({ pid: process.pid, chargeMb: 3350 }) };
      await lanes(3, { env, keptMb: keptFor(500), peak: 3 });
    });

    for (const [chargeMb, peak] of [[999, 1], [1000, 2], [1499, 2], [1500, 3]]) {
      test(`a seat charged ${chargeMb} MB runs ${peak} suite(s) charged 500 MB each at once`, async () => {
        const env = { ...ladderHoldsAll(), WFC_GATE_SEAT: gateSeatMarker({ pid: process.pid, chargeMb }) };
        await lanes(3, { env, keptMb: keptFor(500), peak });
      });
    }

    test("a lane's PSS, with every process under it, counts against the charge", async () => {
      // s1's 4 s pause outlasting s0's 1 s: guess #604
      const d = path.join(dir, "pss");
      fs.mkdirSync(d);
      const wrap = path.join(d, "wrap.sh");
      fs.writeFileSync(wrap, '"$@"\n');
      const suites = [`sh ${wrap} python3 ${FAKE} ${d} s1 0 4 300`, `python3 ${FAKE} ${d} s0 0`, `python3 ${FAKE} ${d} s2 0 0.1`];
      const proc = await run(suites, {
        ...ladderHoldsAll(), VAULT_SUITE_LANES: "2", LANE_PEERS: "2", VAULT_SUITE_TIMES: keepPeaks(d, suites, keptFor(100)),
        WFC_GATE_SEAT: gateSeatMarker({ pid: process.pid, chargeMb: 300 }),
      });
      assert.equal(proc.status, 0, proc.stderr + proc.stdout);
      const notes = fs.readFileSync(path.join(d, "peaks"), "utf8").trim().split("\n").map((l) => l.split(" "));
      assert.ok(notes.some(([c, n]) => n === "s0" && c === "2"), "s0 and s1 never ran together");
      assert.deepEqual(notes.filter(([, n]) => n === "s2").map(([c]) => c), ["1", "1"], "s2 ran beside s1's 300 MB");
    });

    test("a seat's run is still bound by its cgroup's room (#434)", async () => {
      const env = { ...ladderHoldsAll(), VAULT_CGROUP: cgroupWithRoom("seat-room", 899), WFC_GATE_SEAT: gateSeatMarker({ pid: process.pid, chargeMb: 3350 }) };
      await lanes(3, { env, peak: 1 });
    });

    for (const [why, file] of [
      ["names a live pid that is not this run's ancestor", (t) => {
        const sibling = spawn("sleep", ["600"], { stdio: "ignore" });
        t.after(() => sibling.kill());
        return gateSeatMarker({ pid: sibling.pid, chargeMb: 3350 });
      }],
      ["does not parse", () => gateSeatMarker("{ not json")],
      ["carries no chargeMb", () => gateSeatMarker({ pid: process.pid })],
      ["names a file that is not there", () => path.join(dir, "no-seat.json")],
    ]) {
      test(`a seat marker that ${why} leaves the ladder in force`, async (t) => {
        const d = path.join(dir, `unseated-${seats++}`);
        fs.mkdirSync(d);
        const proc = await run([`python3 ${FAKE} ${d} s0 0`], { ...ladderHoldsAll(), WFC_GATE_SEAT: file(t) });
        assert.equal(proc.status, 1, proc.stderr);
        assert.equal(fs.existsSync(path.join(d, "peaks")), false, "a suite ran past the ladder");
      });
    }

    test("the budget counts the lanes the charge opens, not the machine's", async () => {
      const proc = await underBudget(8, { ...ladderHoldsAll(), WFC_GATE_SEAT: gateSeatMarker({ pid: process.pid, chargeMb: 3350 }) }, { keptMb: keptFor(500) });
      assert.equal(proc.status, 0, proc.stderr);
      assert.equal(proc.ran, true);
    });
  });

  test("where ps cannot be read, suites run one at a time", async () => {
    await lanes(2, { env: { VAULT_PS: "false" }, peak: 1 });
  });

  test("where the memory reading cannot be had, suites run one at a time", async () => {
    await lanes(2, { env: { VAULT_MEMINFO: path.join(dir, "absent") }, peak: 1 });
  });

  test("suites start longest first by their kept green seconds, one with none kept first; a red keeps its old figure (#457)", async () => {
    const d = path.join(dir, "timed");
    const kept = path.join(d, "times");
    fs.mkdirSync(kept, { recursive: true });
    const suite = (name, code = 0) => `python3 ${FAKE} ${d} ${name} ${code}`;
    const file = (s) => keptFile(kept, s);
    // guess, #457
    const seed = { short: 5000, long: 30000, red: 77000 };
    for (const [name, secs] of Object.entries(seed)) fs.writeFileSync(file(suite(name, name === "red" ? 1 : 0)), `${secs}\n`);
    const given = [suite("short"), suite("red", 1), suite("new"), suite("long")];
    const proc = await run(given, { VAULT_SUITE_LANES: "1", VAULT_SUITE_TIMES: kept });
    assert.equal(proc.status, 1, proc.stderr);
    const ended = [...proc.stdout.matchAll(/^== python3 \S+ \S+ (\w+) /gm)].map((m) => m[1]);
    assert.deepEqual(ended, ["new", "red", "long", "short"]);
    for (const name of ["short", "new", "long"]) {
      const secs = fs.readFileSync(file(suite(name)), "utf8");
      assert.match(secs, /^\d+\n$/, name);
      assert.notEqual(Number(secs), seed[name], name);
    }
    assert.equal(fs.readFileSync(file(suite("red", 1)), "utf8"), "77000\n");
  });

  test("a green suite's sampled peak PSS, with every process under it, is kept beside its seconds where it tops the kept one; a red keeps its old figure (#728)", async () => {
    const d = path.join(dir, "peaked");
    const kept = path.join(d, "times");
    fs.mkdirSync(kept, { recursive: true });
    const wrap = path.join(d, "wrap.sh");
    fs.writeFileSync(wrap, '"$@"\n');
    const green = `sh ${wrap} python3 ${FAKE} ${d} green 0 0 200`;
    const red = `python3 ${FAKE} ${d} red 1 0 200`;
    const lighter = `python3 ${FAKE} ${d} lighter 0 0.1`;
    fs.writeFileSync(`${keptFile(kept, red)}.mb`, "77\n");
    fs.writeFileSync(`${keptFile(kept, lighter)}.mb`, "9999\n");
    const proc = await run([green, red, lighter], { VAULT_SUITE_TIMES: kept });
    assert.equal(proc.status, 1, proc.stderr);
    for (const name of ["green", "red"]) assert.match(proc.stdout, new RegExp(`^${name} two$`, "m"));
    const peak = Number(fs.readFileSync(`${keptFile(kept, green)}.mb`, "utf8"));
    assert.ok(peak >= 200 && peak < 300, `${peak} MB kept for a suite holding 200 MB`);
    assert.equal(fs.readFileSync(`${keptFile(kept, red)}.mb`, "utf8"), "77\n");
    assert.equal(fs.readFileSync(`${keptFile(kept, lighter)}.mb`, "utf8"), "9999\n");
  });

  function swappedSuite(d, log) {
    const file = path.join(d, "swapped.js");
    // a hold of at least 3 s, past the reserved case's 1 s neighbour: guess, #728
    fs.writeFileSync(file, `const fs = require("node:fs");
const { fakeProc } = require(${JSON.stringify(path.join(__dirname, "proc-fake"))});
fs.appendFileSync(${JSON.stringify(log)}, "swapped start\\n");
fakeProc(process.env.VAULT_PROC, process.pid, { pssKb: 102400, swapPssKb: 1075200 });
const sampledFile = fs.readlinkSync("/proc/self/fd/1") + ".mb";
const began = Date.now();
const poll = setInterval(() => {
  const mb = fs.existsSync(sampledFile) ? Number(fs.readFileSync(sampledFile, "utf8")) : 0;
  const held = Date.now() - began;
  // guess #604
  if (held > 60000) {
    console.log("swapped: the sampler recorded " + mb + " of 1150 MB");
    process.exit(3);
  }
  if (mb < 1150 || held < 3000) return;
  clearInterval(poll);
  fs.appendFileSync(${JSON.stringify(log)}, "swapped end\\n");
// guess #604
}, 20);
`);
    return `node ${file}`;
  }

  test("a suite's swapped-out memory counts towards its kept peak, beside the #728 sampled-peak case (#773)", async () => {
    const d = path.join(dir, "swapped");
    const kept = path.join(d, "times");
    fs.mkdirSync(kept, { recursive: true });
    const given = swappedSuite(d, path.join(d, "log"));
    const ran = await run([given], { VAULT_SUITE_TIMES: kept, VAULT_PROC: path.join(d, "proc") });
    assert.equal(ran.status, 0, ran.stderr + ran.stdout);
    assert.equal(fs.readFileSync(`${keptFile(kept, given)}.mb`, "utf8"), "1150\n");
  });

  test("a suite's swapped-out memory is still reserved against MemAvailable, so no suite opens into it; its pair is the PSS-against-the-charge case (#773)", async () => {
    const d = path.join(dir, "reserved");
    fs.mkdirSync(d);
    const log = path.join(d, "log");
    const short = `sleep 1`;
    const wrap = path.join(d, "next.sh");
    fs.writeFileSync(wrap, `echo "next start" >>${log}\n`);
    const given = [swappedSuite(d, log), short, `sh ${wrap}`];
    const times = keepPeaks(d, [given[0]], keptFor(1150));
    fs.writeFileSync(`${keptFile(times, short)}.mb`, "1\n");
    fs.writeFileSync(`${keptFile(times, given[2])}.mb`, `${keptFor(2530)}\n`);
    const ran = await run(given, {
      VAULT_SUITE_TIMES: times, VAULT_PROC: path.join(d, "proc"), VAULT_SUITE_LANES: "2", VAULT_MEMINFO: meminfo(3500),
    });
    assert.equal(ran.status, 0, ran.stderr + ran.stdout);
    assert.deepEqual(fs.readFileSync(log, "utf8").trim().split("\n"), ["swapped start", "swapped end", "next start"]);
  });

  test("without VAULT_SUITE_TIMES, suites start in the order given", async () => {
    const d = path.join(dir, "untimed");
    fs.mkdirSync(d);
    const given = ["b", "a", "c"].map((n) => `python3 ${FAKE} ${d} ${n} 0`);
    const proc = await run(given, { VAULT_SUITE_LANES: "1", VAULT_SUITE_TIMES: "" });
    assert.deepEqual([...proc.stdout.matchAll(/^== python3 \S+ \S+ (\w+) /gm)].map((m) => m[1]), ["b", "a", "c"]);
  });

  let budgeted = 0;
  function underBudget(budget, env = {}, { untimed = false, keptMb } = {}) {
    const d = path.join(dir, `budget-${budgeted++}`);
    const times = path.join(d, "times");
    fs.mkdirSync(times, { recursive: true });
    const suite = (name) => `python3 ${FAKE} ${d} ${name} 0`;
    const given = [];
    for (const [name, secs] of [["a", 6], ["b", 5], ["c", 4], ["d", 3]]) {
      fs.writeFileSync(keptFile(times, suite(name)), `${secs}\n`);
      given.push(suite(name));
    }
    if (untimed) given.push(suite("new"));
    if (keptMb !== undefined) keepPeaks(d, given, keptMb);
    return run(given, { VAULT_SUITE_TIMES: times, VAULT_SUITE_BUDGET: String(budget), ...env })
      .then((proc) => ({ ...proc, ran: fs.existsSync(path.join(d, "peaks")) }));
  }

  test("a run whose kept seconds end past VAULT_SUITE_BUDGET on one lane is refused before any suite starts (#473)", async () => {
    const proc = await underBudget(17, { VAULT_SUITE_LANES: "1" });
    assert.equal(proc.status, 1, proc.stderr);
    assert.equal(proc.ran, false);
    assert.match(proc.stderr, /refused before any suite ran: the 4 suites' kept green seconds sum to 18 s, which on the 1 lane\(s\) the machine opens now end at about 18 s, past VAULT_SUITE_BUDGET's 17 s, the time a gate run has left under workflow-core's suite ceiling \(workflow-core#2667\)\. VAULT_SUITE_LANES caps this run at 1 lane\(s\); raise it, or run it again once fewer suites run on the machine and more memory is free/);
  });

  test("a run whose kept seconds end at VAULT_SUITE_BUDGET runs", async () => {
    const proc = await underBudget(18, { VAULT_SUITE_LANES: "1" });
    assert.equal(proc.status, 0, proc.stderr);
    assert.equal(proc.ran, true);
  });

  test("the budget is judged on the lanes open at the start, longest first onto the one that frees first", async () => {
    const three = await underBudget(8);
    assert.equal(three.status, 0, three.stderr);
    const two = await underBudget(8, { VAULT_PS: ps("one-budget", ["python3 test/check-flow.test.py"]) });
    assert.equal(two.status, 1, two.stderr);
    assert.equal(two.ran, false);
    assert.match(two.stderr, /on the 2 lane\(s\) the machine opens now end at about 9 s, past VAULT_SUITE_BUDGET's 8 s/);
  });

  test("a suite with no seconds kept counts as none against the budget", async () => {
    const proc = await underBudget(18, { VAULT_SUITE_LANES: "1" }, { untimed: true });
    assert.equal(proc.status, 0, proc.stderr);
    assert.equal(proc.ran, true);
  });

  test("a VAULT_SUITE_BUDGET that is no whole count of seconds runs nothing and exits 2", async () => {
    const proc = await underBudget(0);
    assert.equal(proc.status, 2);
    assert.equal(proc.ran, false);
    assert.match(proc.stderr, /VAULT_SUITE_BUDGET wants whole seconds, 1 or more — got '0'/);
  });

  // guess, #622
  const START_S = 60;
  // guess, #622
  const GONE_S = 2;
  for (const [signal, status] of [["SIGINT", 130], ["SIGTERM", 143]]) {
    test(`a run stopped by ${signal} exits ${status} and stops the suites it started, and what they started`, async (t) => {
      const d = path.join(dir, `stopped-${signal}`);
      fs.mkdirSync(d);
      const child = spawnLanes(["a", "b"].map((n) => `python3 ${FAKE} ${d} ${n} 0`),
        { LANE_SLEEP: String(5 * (START_S + GONE_S)), LANE_KID: "1" });
      t.after(() => spawnSync("pkill", ["-KILL", "-f", d]));
      const kids = path.join(d, "kids");
      const readProcs = () => spawnSync("pgrep", ["-af", d], { encoding: "utf8" }).stdout.trim().split("\n")
        .filter((line) => line && Number(line.split(" ")[0]) !== child.pid);
      const alive = () => readProcs().filter((line) => !line.includes(LANES));
      for (let i = 0; i < START_S * 10 && !(fs.existsSync(kids) && fs.readdirSync(kids).length === 2); i++) {
        await new Promise((r) => setTimeout(r, 100));
      }
      assert.deepEqual(fs.existsSync(kids) && fs.readdirSync(kids).sort(), ["a", "b"], "both suites' children started");
      assert.equal(alive().length, 4, "both suites and their children running");
      const code = new Promise((r) => child.on("exit", r));
      child.kill(signal);
      assert.equal(await code, status);
      for (let i = 0; i < GONE_S * 10 && readProcs().length; i++) await new Promise((r) => setTimeout(r, 100));
      assert.deepEqual(readProcs(), [], "a suite, its child or a sampler outlived the run");
    });
  }

  describe("the run-cost report (#370)", () => {
    const coreStandIn = (name, { throws } = {}) => {
      const core = path.join(dir, `core-${name}`);
      fs.mkdirSync(path.join(core, "scripts", "lib"), { recursive: true });
      const called = path.join(core, "called.json");
      fs.writeFileSync(path.join(core, "scripts", "lib", "run-cost-report.js"), throws ? 'throw new Error("at load");\n'
        : `exports.reportForRun = (root, timings) => {
  require("node:fs").writeFileSync(${JSON.stringify(called)}, JSON.stringify({ root, timings }));
  return ["STAND-IN REPORT"];
};\n`);
      return { core, called };
    };
    const selfTimingSuite = (d, name, lines, code = 0) => {
      const file = path.join(d, `${name}.test.sh`);
      fs.writeFileSync(file, `printf '${lines.map((l) => `${l}\\n`).join("")}' >>"$VAULT_FILE_SECONDS"\nexit ${code}\n`);
      return `bash ${file}`;
    };
    const scratch = (name) => {
      const d = path.join(dir, `cost-${name}`);
      fs.mkdirSync(d);
      return d;
    };
    const ROOT = spawnSync("git", ["rev-parse", "--show-toplevel"], { cwd: __dirname, encoding: "utf8" }).stdout.trim();
    const reporting = (core) => ({ CI: "", WORKFLOW_CORE_DIR: core });

    for (const red of [false, true]) {
      test(`a ${red ? "red" : "green"} run hands the report each file's own seconds, after the suites' output, and exits as its suites ${red ? "failed" : "passed"}`, async () => {
        const d = scratch(red ? "red" : "green");
        const { core, called } = coreStandIn(red ? "red" : "green");
        const one = path.join(d, "one.test.py");
        fs.writeFileSync(one, `import sys\nsys.exit(${red ? 1 : 0})\n`);
        const many = selfTimingSuite(d, "many", ["test/a.test.js\t1.250", "test/b.test.js\t0.040"]);
        const proc = await run([`python3 ${one}`, many, "true"],
          reporting(core));
        assert.equal(proc.status, red ? 1 : 0, proc.stderr);
        assert.equal(proc.stderr.includes(`FAIL ${one}`), red);
        const { root, timings } = JSON.parse(fs.readFileSync(called, "utf8"));
        assert.equal(root, ROOT);
        assert.deepEqual(Object.keys(timings).sort(), [one, "test/a.test.js", "test/b.test.js"].sort());
        assert.equal(timings["test/a.test.js"], 1.25);
        assert.equal(timings["test/b.test.js"], 0.04);
        assert.ok(Number.isFinite(timings[one]) && timings[one] >= 0, `${timings[one]} s for one.test.py`);
        assert.match(proc.stdout, /\n== true \(\d+ s\)\n(.*\n)*STAND-IN REPORT\n$/);
      });
    }

    test("with CI set the report is not called", async () => {
      const d = scratch("ci");
      const { core, called } = coreStandIn("ci");
      const proc = await run([selfTimingSuite(d, "many", ["test/a.test.js\t12"])], { ...reporting(core), CI: "true" });
      assert.equal(proc.status, 0, proc.stderr);
      assert.equal(fs.existsSync(called), false);
      assert.doesNotMatch(proc.stdout, /STAND-IN|run-cost/);
    });

    for (const code of [0, 1]) {
      test(`a report that will not run prints one line and leaves the exit at ${code}`, async () => {
        const d = scratch(`broken-${code}`);
        const { core } = coreStandIn(`broken-${code}`, { throws: true });
        const many = selfTimingSuite(d, "many", ["test/a.test.js\t12"], code);
        const proc = await run([many], reporting(core));
        assert.equal(proc.status, code, proc.stderr);
        assert.equal(proc.stdout.match(/run-cost/g).length, 1);
        assert.match(proc.stdout, /test\/run-lanes\.sh: workflow-core's run-cost report would not run \(at load\); the suites' verdict stands \(#370\)\.\n$/);
        assert.deepEqual(proc.stderr.split("\n").filter(Boolean), code ? [`FAIL ${many.replace(/^bash /, "")}`] : []);
      });
    }

    test("the core's own report names a new test file timed past its budget, after the suites' output", async () => {
      const d = scratch("core");
      const git = (...args) => spawnSync("git", ["-c", "user.name=t", "-c", "user.email=t@t", ...args], { cwd: d, encoding: "utf8" });
      git("init", "-q");
      fs.writeFileSync(path.join(d, "old.test.py"), "");
      git("add", "old.test.py");
      git("commit", "-qm", "base");
      fs.writeFileSync(path.join(d, "new.test.py"), "");
      const proc = await run([selfTimingSuite(d, "many", ["new.test.py\t12.5", "old.test.py\t11"])],
        { ...reporting(undefined), WFC_SHARD_TIMINGS: path.join(d, "absent.csv") }, { cwd: d });
      assert.equal(proc.status, 0, proc.stderr);
      assert.match(proc.stdout, /^== bash .*many\.test\.sh \(\d+ s\)\nRUN COST: new\.test\.py took 12\.5 s, over the 10 s budget — new since HEAD: /);
      assert.doesNotMatch(proc.stdout, /old\.test\.py/);
    });
  });
});
