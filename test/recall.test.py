import io
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

VAULT = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = VAULT / "kits/recall/tools/recall.py"
SET = VAULT / "kits/recall"
CLAUDE = VAULT / "test/claude-fake.js"
VERSION = "2.1.358 (Claude Code)"
CHILD_MODES = ("confirm", "critics", "match", "group", "real")
CRITICS = ("--critics", "P=2,W,G", "--jobs", "1")


def event(role, **block):
    return {"type": role, "message": {"content": [block]}}


def shown(name):
    use = {"id": name, "name": "Read", "input": {"file_path": name}}
    return [
        event("assistant", type="tool_use", **use),
        event("user", type="tool_result", tool_use_id=name, content="x"),
    ]


LOOKED = [
    *shown("brief.md"),
    *shown("shots/shot-01.png"),
    event("assistant", type="text", text="## The look\n\n- Header: too small."),
]
PAGE = {"id": "p01", "source": "hcb", "viewport": [400, 300], "brief": "A page."}
PANE_PAGE = """<!doctype html><title>Pane</title><style>body{margin:0;height:500px}
div{height:200px;overflow-y:auto}p{margin:0;height:200px}</style>
<div><p style="background:#f00">Top</p><p style="background:#0f0">Below</p></div>"""
CLICK_PAGE = """<!doctype html><title>Click</title><body style="background:#f00">
<button data-n="2" onclick="document.body.style.background='#0f0'">Two</button>"""
GH_STUB = """#!/usr/bin/env python3
import sys
assert sys.argv[1:] == ["api", "repos/o/r/issues/comments/7"]
print({body!r})
"""
FILER = """const fs = require("node:fs");
fs.writeFileSync(process.env.FILED, JSON.stringify({ args: process.argv.slice(2), body: fs.readFileSync(0, "utf8") }));
console.log("#950");
"""


def fault(fid, source, **more):
    row = {"id": fid, "page": fid.split(".")[0], "source": source}
    return row | {"what": "x", "where": "y"} | more


def verdicts(**said):
    return {"verdicts": {k: {"verdict": v} for k, v in said.items()}}


def model_of(call):
    return call["args"][call["args"].index("--model") + 1]


# #828
class PublicSet(unittest.TestCase):
    def setUp(self):
        self.pages = {
            p["id"]: p for p in json.loads((SET / "pages.json").read_text())["pages"]
        }
        self.key = json.loads((SET / "key.json").read_text())

    def test_every_page_ships_its_html_and_its_frozen_shots(self):
        for page in self.pages:
            folder = SET / "hcb" / page
            self.assertTrue((folder / "page.html").exists(), page)
            self.assertTrue(list((folder / "shots").glob("shot-*.jpg")), page)

    def test_every_fault_names_a_page_a_place_and_who_said_it(self):
        self.assertEqual(len({r["id"] for r in self.key}), len(self.key))
        for r in self.key:
            self.assertIn(r["page"], self.pages)
            self.assertTrue(r["what"] and r["where"] and r["judges"], r["id"])

    def test_the_public_half_holds_no_health_page(self):
        self.assertEqual({p["source"] for p in self.pages.values()}, {"hcb"})
        self.assertEqual({r["source"] for r in self.key}, {"hcb"})


class Kit:
    def __init__(self, *key):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.work = self.tmp / "work"
        self.env = os.environ | {
            "RECALL_SET": str(self.tmp / "set"),
            "RECALL_PRIVATE": str(self.tmp / "private"),
            "RECALL_WORK": str(self.work),
            "RECALL_CLONES": str(self.tmp),
            "WFC_GH": str(self.tmp / "gh"),
            "WFC_CLAUDE_BIN": str(CLAUDE),
            "FAKE_CLAUDE_VERSION": VERSION,
            "FAKE_CLAUDE_REPLIES": str(self.tmp / "replies.json"),
        }
        where = {"repo": "o/r", "comments": {"7": ["h01.1"]}}
        data = {"pages": [PAGE], "private": where, "judges": {"p01": 5}}
        self.write("set/pages.json", data)
        self.write("set/key.json", key)
        for name in ("brief.md", "parts.txt", "shots/shot-01.png"):
            self.write(f"work/packets/p01/{name}", name)

    def write(self, name, data):
        path = self.tmp / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(data if isinstance(data, str) else json.dumps(data))

    def read(self, name):
        return json.loads((self.tmp / name).read_text())

    def run(self, *args, code=0):
        cmd = [sys.executable, str(SCRIPT), *args]
        done = subprocess.run(cmd, env=self.env, capture_output=True, text=True)
        if done.returncode != code:
            raise AssertionError(f"exit {done.returncode}: {done.stdout}{done.stderr}")
        return done

    def serve(self, *replies, events=LOOKED):
        said = [
            {"text": f"```json\n{json.dumps(r)}\n```", "events": events}
            for r in replies
        ]
        self.write("replies.json", said)
        self.calls = self.tmp / f"calls-{len(list(self.tmp.glob('calls-*')))}.jsonl"
        self.calls.touch()
        self.env["FAKE_CLAUDE_LOG"] = str(self.calls)

    def called(self):
        return [json.loads(line) for line in self.calls.read_text().splitlines()]

    def step(self, mode, *replies):
        self.serve(*replies)
        self.run(mode, *CRITICS)
        calls = self.called()
        if len(calls) != len(replies):
            raise AssertionError(f"{mode} made {len(calls)} calls, not {len(replies)}")
        return calls


class Refusals(unittest.TestCase):
    def setUp(self):
        self.kit = Kit(fault("p01.1", "hcb", judges=["a"]))
        self.addCleanup(shutil.rmtree, self.kit.tmp)

    def refused(self, *args, code=1):
        return self.kit.run(*args, code=code).stderr

    def test_no_child_starts_before_the_canary_holds(self):
        self.kit.serve({})
        for mode in CHILD_MODES:
            self.assertIn("no canary held", self.refused(mode), mode)
        self.assertEqual(self.kit.called(), [])

    def test_a_page_or_critic_the_set_has_not_is_named(self):
        self.assertIn("no page p99", self.refused("packets", "--pages", "p99"))
        for bad in ("X", "P=0", "P=x"):
            said = self.refused("critics", "--critics", bad, code=2)
            self.assertIn(f"{bad}: a critic of P, W, G, A, B", said)

    def test_a_score_before_the_second_reader_has_run_is_refused(self):
        self.assertIn("no second reader on p01", self.refused("tally"))


class Private(unittest.TestCase):
    def setUp(self):
        self.kit = Kit()
        self.addCleanup(shutil.rmtree, self.kit.tmp)

    def git(self, *args):
        who = ["-c", "user.name=t", "-c", "user.email=t@example.com"]
        cmd = ["git", "-C", str(self.kit.tmp / "app"), *who, *args]
        return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout

    def comment(self, pages, *key):
        half = json.dumps({"pages": pages, "key": key})
        body = json.dumps({"body": f"```json\n{half}\n```"})
        self.kit.write("gh", GH_STUB.format(body=body))
        (self.kit.tmp / "gh").chmod(0o755)

    def packet_of(self, html, **more):
        self.kit.write("app/guides/a.html", html)
        self.git("init", "-q")
        self.git("add", ".")
        self.git("commit", "-qm", "page")
        sha = self.git("rev-parse", "HEAD").strip()
        page = PAGE | {"id": "h01", "sha": sha, "repo": "app", "path": "guides/a.html"}
        self.comment([page | more], fault("h01.1", "luc"), fault("h01.2", "plain13"))

        self.assertIn("1 pages, 2 faults", self.kit.run("private").stdout)
        self.kit.run("packets", "--pages", "h01")
        return self.kit.work / "packets/h01"

    def test_a_private_page_is_fetched_and_shot_to_the_end_of_its_pane(self):
        from PIL import Image

        packet = self.packet_of(PANE_PAGE)
        shots = sorted((packet / "shots").iterdir())
        self.assertEqual([s.name for s in shots], [f"shot-0{n}.png" for n in (1, 2, 3)])
        images = [Image.open(io.BytesIO(shots[n].read_bytes())) for n in (0, 2)]
        colours = [im.convert("RGB").getpixel((200, 100)) for im in images]
        self.assertEqual(colours, [(255, 0, 0), (0, 255, 0)])
        brief = (packet / "brief.md").read_text()
        self.assertIn("A pane scrolls inside the page", brief)
        self.assertTrue((packet / "parts.txt").exists())

    # #910
    def test_a_page_is_shot_after_the_click_it_names(self):
        from PIL import Image

        packet = self.packet_of(CLICK_PAGE, click='[data-n="2"]')
        with Image.open(packet / "shots/shot-01.png") as shot:
            self.assertEqual(shot.convert("RGB").getpixel((200, 200)), (0, 255, 0))

    def test_a_click_that_finds_nothing_is_refused(self):
        with self.assertRaisesRegex(AssertionError, "h01: click #gone finds nothing"):
            self.packet_of(CLICK_PAGE, click="#gone")

    def test_a_comment_holding_other_faults_than_the_set_lists_is_refused(self):
        self.comment([PAGE | {"id": "h01"}], fault("h01.3", "luc"))
        said = self.kit.run("private", code=1).stderr
        self.assertIn(
            "comment 7 holds h01.3: pages.json lists h01.1; make its ids under private.comments match",
            said,
        )


def confirm(kit):
    minor = verdicts(f1="minor", f2="minor", f3="minor")
    kit.step("confirm", verdicts(f1="minor"), minor)
    folder = "work/runs/score/confirm/p01-1"
    reply = kit.read(f"{folder}/result.json")
    for shown, known in kit.read(f"{folder}.ids.json").items():
        said = "fix" if known == "p01.2" else "absent"
        reply["parsed"]["verdicts"][shown]["verdict"] = said
    kit.write(f"{folder}/result.json", reply)


def judge(kit):
    gate = VAULT / "plugin/skills/design-round/scripts/gate.js"
    rules = VAULT / "plugin/skills/design-critique/rules"
    cmd = f"node {gate} list --asset web-surface --fact has-cta --look {rules}".split()
    asked = subprocess.run(cmd, capture_output=True, text=True, check=True).stdout
    passes = int(re.search(r"in (\d+) passes", asked).group(1))
    ids = re.findall(r"^\d+\. (vault\.[\w-]+)", asked, re.MULTILINE)
    answers = {q: {"answer": "yes", "evidence": "seen"} for q in ids}
    answers[ids[0]] = {"answer": "No", "evidence": "small (vault.type-floor)"}
    found = {"findings": [{"where": "Header", "fault": "Too small."}]}
    none = {"findings": []}
    gate_replies = [{"answers": {}}] + [{"answers": answers}] * passes
    return passes, kit.step("critics", found, none, none, *gate_replies)


class Score(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kit = kit = Kit(
            fault("p01.1", "hcb", judges=["a"]),
            fault("p01.2", "plain13"),
            fault("p01.3", "plain13"),
        )
        cls.addClassCleanup(shutil.rmtree, kit.tmp)
        held = {"held": True, "claude_code": VERSION.split()[0]}
        kit.write("work/canary.json", held)
        confirm(kit)
        cls.passes, cls.judged = judge(kit)
        named = {"f1": "full", "f2": "full"}
        wrong = {"matches": {"k1": {"f1": "Full"}, "k2": {}}}
        match = {"matches": {"k1": named, "k2": named}}
        cls.matched = kit.step("match", wrong, match, match, match)
        whole = {"groups": [{"fault": "small", "findings": ["f1", "f2"]}]}
        kit.step("group", {"groups": []}, whole)
        fix, absent = verdicts(f1="fix"), verdicts(f1="absent")
        kit.step("real", verdicts(f1="Fix"), fix, absent, fix)
        kit.run("tally", *CRITICS, "--out", str(kit.tmp / "score.json"))

    def test_the_modes_score_a_set_end_to_end(self):
        got = self.kit.read("score.json")
        second = got["second reader on the known faults"]
        self.assertEqual(second["plain13"], {"fix": 1, "absent": 1})
        self.assertEqual(second["hcb"], {"absent": 1})
        self.assertEqual(got["recall"]["plain13"]["faults"], 1)
        hcb = got["recall"]["hcb"]
        self.assertEqual(hcb["faults"], 1)
        for side, share in (("P", 0.5), ("P x2", 1), ("W", 0), ("G", 1), ("vault", 1)):
            self.assertEqual(hcb[side]["full"], share, side)
            self.assertEqual(got["found"][side]["fix a page"], share, side)
        self.assertEqual(got["found"]["P x2"]["tokens a page"], 4)
        self.assertEqual(got["found"]["G"]["tokens a page"], 2 * self.passes)
        alone = {"P": [], "W": [], "G": []}
        self.assertEqual(hcb["full match by one critic alone"], alone)
        self.assertEqual(hcb["full match by no critic"], [])

    def test_critics_and_judges_run_on_different_models(self):
        self.assertEqual({model_of(c) for c in self.judged}, {"claude-opus-5-6"})
        self.assertEqual({model_of(c) for c in self.matched}, {"claude-sonnet-5-6"})

    def test_a_rerun_keeps_finished_children_and_refuses_another_tests_folder(self):
        self.kit.serve({})
        self.kit.run("critics", *CRITICS)
        self.assertEqual(self.kit.called(), [])
        said = self.kit.run("group", "--critics", "P=2", code=1).stderr
        self.assertIn("give this test its own RECALL_WORK", said)

    # #828
    def test_no_child_is_shown_the_known_faults_or_whose_finding_it_reads(self):
        own = {"brief.md", "shots", "rules", "parts.txt", "look.txt"}
        for call in self.judged:
            held = {f.name for f in pathlib.Path(call["cwd"]).iterdir()}
            extra = {f for f in held - own if not f.startswith("transcript")}
            self.assertEqual(extra, {"result.json"})
        for call in self.matched:
            folder = pathlib.Path(call["cwd"])
            shown = {f.name for f in folder.glob("*.json")}
            self.assertEqual(shown, {"findings.json", "faults.json", "result.json"})
            rows = json.loads((folder / "findings.json").read_text())
            said = {r["fault"] for r in rows}
            self.assertEqual(said, {"Header: Too small.", "small"})
            self.assertEqual({tuple(r) for r in rows}, {("id", "fault")})
            self.assertNotIn("p01.", (folder / "faults.json").read_text())

    def test_the_whole_page_critic_is_told_of_the_shots_it_gets(self):
        prompt = self.judged[2]["prompt"]
        self.assertNotIn("No change for the sake", prompt)
        self.assertIn("shot-01", prompt)
        self.assertNotIn("desktop-", prompt)
        self.assertNotIn("{EXTRA_FILES}", prompt)


# #944
class Regression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kit = kit = Kit()
        cls.addClassCleanup(shutil.rmtree, kit.tmp)
        kit.write("work/canary.json", {"held": True, "claude_code": VERSION.split()[0]})
        kit.run("stored")
        digests = kit.read("work/digests.json") | {"W": "old"}
        sha = kit.read("work/commit.json")
        scored = {"scored": "2026-12-01T12:00+00:00", "commit": sha, "digests": digests}
        kit.write("set/results-1.json", scored)
        small = {"findings": [["0", "Header: Too small."]], "tokens": 10, "cost": 1}
        clean = {"findings": [], "tokens": 10, "cost": 1}
        kept = {"G": {r: {"p01": clean} for r in "12"}}
        kept |= {c: {r: {"p01": small} for r in "12"} for c in "PW"}
        kit.write("private/replies-1.json", kept)
        kit.write("private/pages.json", [])
        kit.write("gh", "#!/bin/sh\necho []")
        (kit.tmp / "gh").chmod(0o755)
        kit.write("core/scripts/file-issue.js", FILER)
        kit.env |= {
            "WORKFLOW_CORE_DIR": str(kit.tmp / "core"),
            "FILED": str(kit.tmp / "filed.json"),
        }
        cls.asked = kit.run("stored").stdout.strip()
        run = ("--critics", cls.asked, "--jobs", "1")
        kit.serve({"findings": []}, {"findings": []})
        kit.run("critics", *run)
        cls.judged = kit.called()
        kit.run("confirm", *run)
        one = {"groups": [{"fault": "small", "findings": ["f1", "f2", "f3", "f4"]}]}
        fix = verdicts(f1="fix")
        kit.serve(one, fix, fix)
        for mode in ("match", "group", "real"):
            kit.run(mode, *run)
        out = str(kit.tmp / "set/results-2.json")
        cls.said = kit.run("tally", *run, "--out", out).stdout

    def test_only_the_changed_critic_runs_again_beside_its_last_replies(self):
        self.assertEqual(self.asked, "P=2,W=2,last-W=2,G=2")
        folders = [pathlib.Path(c["cwd"]).parent.name for c in self.judged]
        self.assertEqual(folders, ["W", "W"])

    def test_the_score_records_what_it_scored_and_what_it_cost(self):
        got = self.kit.read("set/results-2.json")
        self.assertEqual(got["digests"], self.kit.read("work/digests.json"))
        self.assertEqual(got["spent"]["critics"]["children"], 2)
        self.assertEqual(got["spent"]["scoring"]["children"], 3)
        self.assertEqual(got["runs"], {"P": 2, "W": 2, "G": 2})
        self.assertEqual(self.kit.run("due", "--today", "2027-01-01").stdout, "")

    def test_a_score_without_the_private_pages_counts_as_no_run(self):
        (self.kit.tmp / "private/pages.json").rename(self.kit.tmp / "away.json")
        out = str(self.kit.tmp / "results-part.json")
        said = self.kit.run("tally", "--critics", self.asked, "--out", out).stdout
        (self.kit.tmp / "away.json").rename(self.kit.tmp / "private/pages.json")
        part = self.kit.read("results-part.json")
        self.assertEqual(part["digests"], {})
        self.assertEqual(part["regression"]["failed"], ["one plain run"])
        self.assertNotIn("ticket", said)

    def test_the_replies_are_kept_for_the_next_run(self):
        kept = self.kit.read("private/replies-2.json")
        self.assertEqual(set(kept), {"P", "W", "G"})
        self.assertEqual(kept["W"]["1"]["p01"]["findings"], [])
        said = [["0", "Header: Too small."]]
        self.assertEqual(kept["P"]["2"]["p01"]["findings"], said)

    def test_a_vault_below_one_plain_run_files_an_urgent_ticket(self):
        got = self.kit.read("set/results-2.json")["regression"]
        self.assertEqual(got["failed"], ["one plain run"])
        self.assertEqual(got["fix a page"]["last vault on those"], 1)
        self.assertIn("filed its ticket: #950", self.said)
        filed = self.kit.read("filed.json")
        self.assertIn("urgent", filed["args"])
        reason = filed["args"][filed["args"].index("--standalone") + 1]
        self.assertRegex(reason, "^[^-]")
        self.assertIn("\nKeys: critics\n", filed["body"])
        self.assertIn("results-2.json", filed["body"])

    def test_a_replies_file_that_is_gone_is_named(self):
        kit = Kit()
        self.addCleanup(shutil.rmtree, kit.tmp)
        kit.run("stored")
        old = {
            "scored": "2026-12-01T12:00+00:00",
            "commit": "a",
            "digests": {"W": "old"},
        }
        kit.write("set/results-1.json", old)
        said = kit.run("stored", code=1).stderr
        self.assertIn("no replies of W in", said)
        self.assertIn("replies-1.json", said)

    def test_a_work_folder_begun_on_other_text_is_refused(self):
        kit = Kit()
        self.addCleanup(shutil.rmtree, kit.tmp)
        kit.write("work/canary.json", {"held": True, "claude_code": VERSION.split()[0]})
        kit.write("work/digests.json", {"P": "older"})
        said = kit.run("critics", "--critics", "P=1", code=1).stderr
        self.assertIn("P: the prompt, rules or model changed", said)


# #941
class Order(unittest.TestCase):
    def test_a_critic_told_to_write_its_look_is_refused_without_one(self):
        kit = Kit()
        self.addCleanup(shutil.rmtree, kit.tmp)
        kit.write("work/canary.json", {"held": True, "claude_code": VERSION.split()[0]})
        kit.serve({"findings": []}, events=[])
        for critic in "WHIJK":
            with self.subTest(critic):
                said = kit.run("critics", "--critics", critic, "--jobs", "1", code=1)
                self.assertIn("never wrote its list", said.stdout)
        kit.run("critics", "--critics", "O", "--jobs", "1")


# #1024
class Reuse(unittest.TestCase):
    def test_a_run_on_another_model_asks_its_critics_again(self):
        kit = Kit()
        self.addCleanup(shutil.rmtree, kit.tmp)
        kit.write("work/canary.json", {"held": True, "claude_code": VERSION.split()[0]})
        kit.serve({"findings": []})
        for model, asked in (("claude-a", 1), ("claude-a", 1), ("claude-b", 2)):
            kit.env["CRITIC_MODEL"] = model
            kit.run("critics", "--critics", "O", "--jobs", "1")
            self.assertEqual(len(kit.called()), asked, model)

    def test_a_scorer_folder_refuses_findings_worded_anew(self):
        root = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root)
        code = """
import pathlib, sys
import recall
folder = pathlib.Path(sys.argv[1]) / "match"
for text in ("a", "a", "b"):
    recall.blind(folder, "findings", [{"src": "O#1", "fault": text}], seed="s")
    print(text)
"""
        ran = subprocess.run(
            [sys.executable, "-c", code, root],
            capture_output=True,
            text=True,
            env={**os.environ, "PYTHONPATH": str(SCRIPT.parent)},
        )
        self.assertEqual(ran.stdout.split(), ["a", "a"], ran.stderr)
        self.assertIn("scored other findings", ran.stderr)


# #944
class RuleCut(unittest.TestCase):
    def test_a_critic_that_starts_mid_cut_still_gets_every_rule(self):
        root = pathlib.Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, root)
        code = """
import pathlib, shutil, sys, threading
import recall
copy, got, root = shutil.copy, [], pathlib.Path(sys.argv[1])
late = threading.Thread(target=lambda: got.extend(recall.rule_files("O", root)))
def slow(*args):
    if late.ident is None:
        late.start()
        late.join(1)
    return copy(*args)
shutil.copy = slow
whole = recall.rule_files("O", root)
late.join()
print(len(got), len(whole))
"""
        ran = subprocess.run(
            [sys.executable, "-c", code, root],
            capture_output=True,
            text=True,
            check=True,
            env={
                **os.environ,
                "PYTHONPATH": str(SCRIPT.parent),
            },
        )
        late, whole = ran.stdout.split()
        self.assertEqual(late, whole)


# #829
class Variants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kit = kit = Kit()
        cls.addClassCleanup(shutil.rmtree, kit.tmp)
        kit.write("work/canary.json", {"held": True, "claude_code": VERSION.split()[0]})
        kit.serve(*[{"findings": []}] * 12)
        kit.run("critics", "--critics", "W,A,B,C,D,E,F,O,H,I,J,K", "--jobs", "1")
        cls.calls = dict(zip("WABCDEFOHIJK", kit.called(), strict=True))

    def held(self, critic):
        folder = pathlib.Path(self.calls[critic]["cwd"])
        rules = {f.name for f in folder.glob("rules/*")}
        return rules, (folder / "parts.txt").exists()

    def test_each_variant_holds_only_the_files_it_is_told_of(self):
        whole = {"house-principles.md", "first-visit-trust.md", "tone.md", "lenses.md"}
        every = whole | {"records.md", "sections.md"}
        for critic, rules, parts in (
            ("W", every - {"sections.md"}, True),
            ("A", whole, True),
            ("B", whole, False),
            ("C", {"lenses.md"}, False),
            ("D", every, True),
            ("E", {"lenses.md"}, False),
            ("F", every, True),
            ("O", every, True),
            ("H", {"records.md"}, True),
            ("I", every - {"sections.md"}, True),
            ("J", set(), True),
            ("K", every, True),
        ):
            self.assertEqual(self.held(critic), (rules, parts), critic)
            folder = pathlib.Path(self.calls[critic]["cwd"])
            self.assertEqual((folder / "rules").exists(), bool(rules), critic)
            prompt = self.calls[critic]["prompt"]
            self.assertEqual("records.md" in prompt, "records.md" in rules, critic)
            if "sections.md" not in rules:
                self.assertNotIn("sections.md", prompt, critic)
            self.assertEqual("parts.txt" in prompt, parts, critic)
            self.assertNotIn("{SHOTS}", prompt)
            self.assertIn("reply with only one JSON object", prompt)

    def test_each_variant_is_told_only_what_the_readme_leaves_it(self):
        for words, told in (
            ("No change for the sake of change", "ABCO"),
            ("Out of scope: scripts", "ADO"),
            ("The `function` records.", "DHIKOW"),
            ("Severity (impeccable's scale)", "ABCDEHIJKOW"),
            ("finishing each step", "ABDO"),
            ("**Look.**", "F"),
            ("## The look", "HIJKW"),
            ("rules/", "ABCDEFHIKOW"),
            ("**Tone:**", "ABDIKOW"),
        ):
            said = {c for c in "ABCDEFHIJKOW" if words in self.calls[c]["prompt"]}
            with self.subTest(words):
                self.assertEqual(said, set(told))


# #861
class Shoot(unittest.TestCase):
    def test_861_a_page_is_shot(self):
        with tempfile.TemporaryDirectory() as tmp:
            html = pathlib.Path(tmp, "page.html")
            html.write_text("<p>what to log</p>")
            shots = pathlib.Path(tmp, "shots")
            subprocess.run(
                [
                    sys.executable,
                    "-c",
                    "import pathlib, sys, recall; recall.shoot("
                    "{'viewport': [390, 664]}, *map(pathlib.Path, sys.argv[1:]))",
                    html,
                    shots,
                ],
                check=True,
                env={**os.environ, "PYTHONPATH": str(SCRIPT.parent)},
            )
            self.assertTrue((shots / "shot-01.png").is_file())


if __name__ == "__main__":
    unittest.main()
