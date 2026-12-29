#!/usr/bin/env python3
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

VAULT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(VAULT))
import critic_round  # noqa: E402

TOLD = {"ticket": "lucmoseley/health-and-fitness#9", "round": 2}


class OpenRound(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = pathlib.Path(temp.name)
        self.repo = self.home / "repo"
        self.folder = self.repo / "rounds/r1"
        self.folder.mkdir(parents=True)
        (self.repo / ".git").write_text("gitdir: elsewhere\n")
        env = {"HOME": str(self.home), "CLAUDE_CODE_SESSION_ID": "s1"}
        env["CLAUDE_CONFIG_DIR"] = str(self.home / "config")
        patch = mock.patch.dict(os.environ, env)
        patch.start()
        self.addCleanup(patch.stop)
        self.owed = self.home / ".claude/design-round-owed/s1.jsonl"

    def settings(self, name, on):
        path = self.home / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"enabledPlugins": {critic_round.PLUGIN: on}}))

    def test_a_repo_without_the_plugin_is_refused(self):
        with self.assertRaisesRegex(critic_round.RefusedError, "does not enable"):
            critic_round.open_round(self.folder, TOLD)
        self.settings("config/settings.json", True)
        self.settings("repo/.claude/settings.json", False)
        with self.assertRaises(critic_round.RefusedError):
            critic_round.open_round(self.folder, TOLD)
        self.assertFalse(self.owed.exists())

    def test_an_enabled_repo_notes_the_round_owed(self):
        self.settings("repo/.claude/settings.json", True)
        critic_round.open_round(self.folder, TOLD)
        self.assertEqual(json.loads(self.owed.read_text()), TOLD)

    def test_both_critic_scripts_open_the_round(self):
        (self.folder / "gate").mkdir()
        told = dict.fromkeys(critic_round.FIELDS, "x")
        told.update(TOLD, asset="web-surface", candidates={"v1-a": []})
        (self.folder / "gate/plain-round.json").write_text(json.dumps(told))
        for command in (["plain-critic.py", "run"], ["gate-critics.py"]):
            run = subprocess.run(
                [sys.executable, str(VAULT / command[0]), *command[1:], self.folder],
                capture_output=True,
                text=True,
                timeout=60,
            )
            self.assertEqual(run.returncode, 1, command)
            self.assertIn("does not enable", run.stderr)


if __name__ == "__main__":
    unittest.main()
