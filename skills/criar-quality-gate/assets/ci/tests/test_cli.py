import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from ci.config import CONFIG


ROOT = Path(__file__).resolve().parents[2]

SOURCE = f"source{sorted(CONFIG.extensions)[0]}"


class GateIntegrationTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="quality-gate-test-")
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.environment = os.environ.copy()
        self.environment.update(PYTHONPATH=str(ROOT), GIT_CONFIG_GLOBAL="/dev/null", GIT_CONFIG_NOSYSTEM="1")
        self.environment.pop("GITHUB_EVENT_PATH", None)
        self.environment.pop("GITHUB_EVENT_NAME", None)
        self.git("init", "-q", "-b", "main")
        self.write(SOURCE, "value = 0\n")
        self.commit()
        self.base = self.git("rev-parse", "HEAD").strip()

    def git(self, *arguments):
        return subprocess.check_output([
            "git", "-c", "core.hooksPath=/dev/null", "-c", "commit.gpgsign=false",
            "-c", "user.name=Gate Test", "-c", "user.email=ci@example.test", *arguments,
        ], cwd=self.root, env=self.environment, text=True)

    def write(self, path, content):
        (self.root / path).write_text(content)

    def commit(self):
        self.git("add", ".")
        self.git("commit", "-qm", "fixture")

    def check(self, *arguments):
        return subprocess.run([
            sys.executable, "-m", "ci.check", "--base", self.base, *arguments,
        ], cwd=self.root, env=self.environment, capture_output=True, text=True, timeout=30)

    def test_committed_oversized_source_is_rejected(self):
        self.write(f"new-{SOURCE}", "value = 1\n" * (CONFIG.line_limit + 1))
        self.commit()
        result = self.check()
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(f"new-{SOURCE}: {CONFIG.line_limit + 1} linhas", result.stderr)

    def test_worktree_option_includes_uncommitted_files(self):
        self.write(f"new-{SOURCE}", "value = 1\n" * (CONFIG.line_limit + 1))
        self.assertEqual(self.check().returncode, 0)
        self.assertEqual(self.check("--worktree").returncode, 1)

    def test_pull_request_body_is_data_and_all_checkboxes_are_required(self):
        body = "\n".join(f"- [x] {label}: conferido" for label in CONFIG.checks)
        event = {"pull_request": {
            "base": {"ref": "main", "sha": self.base}, "head": {"ref": "ci/gate"},
            "body": body + "\n$(touch injected)\n",
        }}
        self.write("event.json", json.dumps(event))
        self.environment.update(GITHUB_EVENT_NAME="pull_request", GITHUB_EVENT_PATH=str(self.root / "event.json"))
        self.assertEqual(self.check().returncode, 0)
        self.assertFalse((self.root / "injected").exists())
        event["pull_request"]["body"] = body.replace("[x]", "[ ]", 1)
        self.write("event.json", json.dumps(event))
        self.assertEqual(self.check().returncode, 1)
