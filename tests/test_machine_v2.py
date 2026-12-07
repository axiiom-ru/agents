"""tests/test_machine_v2.py — contracts of the attached machine (canon-clean).

1) exec bits on every script and the pre-push hook;
2) Purity & Portability Gate is green on this tree and portable to a bare copy;
3) preflight direct run prints a verified receipt;
4) identity gates: agents/ allowlist (coordinator + owner only), owner identity
   on regular changes, agent identity on regular changes;
5) delivery letter requisites stay in bus-delivery (DELIVERED #NN, SHA range,
   HEAD SHA, Branch:, PREFLIGHT receipt) and board_link --audit-delivered
   accepts such a letter.
"""
from __future__ import annotations

import importlib.machinery
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_preflight():
    loader = importlib.machinery.SourceFileLoader("preflight_under_test", str(ROOT / "scripts" / "preflight"))
    spec = importlib.util.spec_from_loader(loader.name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def run(cmd, cwd=ROOT, env=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, env=env)


class ExecBitsTests(unittest.TestCase):
    def test_scripts_and_hook_are_executable(self):
        for name in ("guard", "memory-lint", "preflight", "wait-signal",
                     "install-skills", "spawn-pack", "agent-runner", "custodian"):
            mode = (ROOT / "scripts" / name).stat().st_mode
            self.assertTrue(mode & 0o111, name)
        self.assertTrue((ROOT / ".githooks" / "pre-push").stat().st_mode & 0o111)


class PurityGateTests(unittest.TestCase):
    def test_gate_is_green_on_this_tree(self):
        res = run([sys.executable, str(ROOT / "tests" / "regression.py")])
        self.assertEqual(0, res.returncode, res.stdout + res.stderr)
        self.assertIn("PURITY & PORTABILITY GATE OK", res.stdout)

    def test_gate_is_portable_to_a_bare_copy(self):
        with tempfile.TemporaryDirectory(prefix="portable-copy-") as tmp:
            copy = Path(tmp) / "canon"
            shutil = __import__("shutil")
            shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            res = run([sys.executable, str(copy / "tests" / "regression.py"), "--root", str(copy)])
            self.assertEqual(0, res.returncode, res.stdout + res.stderr)

    def test_gate_catches_a_leaked_greylist_name(self):
        with tempfile.TemporaryDirectory(prefix="purity-leak-") as tmp:
            copy = Path(tmp) / "canon"
            shutil = __import__("shutil")
            shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            overlay = json.loads((copy / "project.json").read_text(encoding="utf-8"))
            leaked = overlay["banned_names"][0]
            (copy / "README.md").write_text(f"leaked: {leaked}\n", encoding="utf-8")
            res = run([sys.executable, str(copy / "tests" / "regression.py"), "--root", str(copy)])
            self.assertEqual(1, res.returncode)
            self.assertIn("PURITY VIOLATION", res.stderr)


class PreflightDirectTests(unittest.TestCase):
    def test_direct_run_prints_receipt(self):
        res = run([sys.executable, str(ROOT / "scripts" / "preflight"),
                   "--skip-tests", "--base", "HEAD", "--trivial"])
        self.assertEqual(0, res.returncode, res.stdout + res.stderr)
        self.assertIn("PREFLIGHT OK", res.stdout)
        self.assertIn("schema=46_labels+21_markers", res.stdout)
        self.assertIn("memory=ok", res.stdout)

    def test_regress_command_runs_from_overlay(self):
        res = run([sys.executable, str(ROOT / "scripts" / "preflight"),
                   "--skip-tests", "--base", "HEAD", "--trivial", "--regress"])
        self.assertEqual(0, res.returncode, res.stdout + res.stderr)
        self.assertIn("regress=1 commands passed", res.stdout)


class IdentityGateTests(unittest.TestCase):
    def _repo(self, directory: Path) -> Path:
        run(["git", "init", "-q", "-b", "work/1-seed"], cwd=directory)
        run(["git", "config", "user.name", "agent-executor"], cwd=directory)
        run(["git", "config", "user.email", "agent-executor@example.com"], cwd=directory)
        (directory / "README.md").write_text("seed\n", encoding="utf-8")
        run(["git", "add", "-A"], cwd=directory)
        run(["git", "commit", "-q", "-m", "seed"], cwd=directory)
        return directory

    def _commit_as(self, directory: Path, name: str, email: str, rel: str, content: str):
        path = directory / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        run(["git", "add", "-A"], cwd=directory)
        env = dict(os.environ, GIT_AUTHOR_NAME=name, GIT_AUTHOR_EMAIL=email,
                   GIT_COMMITTER_NAME=name, GIT_COMMITTER_EMAIL=email)
        res = run(["git", "commit", "-q", "-m", "change"], cwd=directory, env=env)
        self.assertEqual(0, res.returncode, res.stderr)

    def _base(self, directory: Path) -> str:
        return run(["git", "rev-parse", "HEAD"], cwd=directory).stdout.strip()

    def test_foreign_author_touching_agents_fails_with_owner_rule_text(self):
        preflight = load_preflight()
        with tempfile.TemporaryDirectory(prefix="identity-agents-") as tmp:
            repo = self._repo(Path(tmp))
            base = self._base(repo)
            self._commit_as(repo, "agent-executor", "agent-executor@example.com",
                            "agents/executor.md", "foreign edit\n")
            errors, _ = preflight.check_agent_identity(base, cwd=repo)
            self.assertTrue(any("agents/" in e for e in errors), errors)
            self.assertTrue(any("coordinator and the owner only" in e and "proposals (issues)" in e for e in errors))

    def test_coordinator_touching_agents_passes(self):
        preflight = load_preflight()
        with tempfile.TemporaryDirectory(prefix="identity-coord-") as tmp:
            repo = self._repo(Path(tmp))
            base = self._base(repo)
            self._commit_as(repo, "agent-coordinator", "agent-coordinator@example.com",
                            "agents/executor.md", "coordinator edit\n")
            errors, _ = preflight.check_agent_identity(base, cwd=repo)
            self.assertEqual([], errors)

    def test_owner_identity_on_regular_changes_fails(self):
        preflight = load_preflight()
        with tempfile.TemporaryDirectory(prefix="identity-owner-") as tmp:
            repo = self._repo(Path(tmp))
            base = self._base(repo)
            overlay = json.loads((ROOT / "project.json").read_text(encoding="utf-8"))
            owner_email = overlay["owner_identities"][0]
            self._commit_as(repo, "Owner", owner_email, "WORKFLOW.md", "owner edit\n")
            errors, _ = preflight.check_agent_identity(base, cwd=repo)
            self.assertTrue(any("owner identity" in e for e in errors), errors)

    def test_agent_identity_on_regular_changes_passes(self):
        preflight = load_preflight()
        with tempfile.TemporaryDirectory(prefix="identity-agent-") as tmp:
            repo = self._repo(Path(tmp))
            base = self._base(repo)
            self._commit_as(repo, "agent-executor", "agent-executor@example.com",
                            "WORKFLOW.md", "agent edit\n")
            errors, _ = preflight.check_agent_identity(base, cwd=repo)
            self.assertEqual([], errors)


class DeliveryLetterTests(unittest.TestCase):
    def test_letter_requisites_live_in_bus_delivery(self):
        text = (ROOT / "skills" / "bus-delivery" / "SKILL.md").read_text(encoding="utf-8")
        for token in ("📬 DELIVERED #<N>", "HEAD SHA", '"Branch:"', "PREFLIGHT receipt"):
            self.assertIn(token, text)

    def test_audit_delivered_accepts_a_canonical_letter(self):
        with tempfile.TemporaryDirectory(prefix="audit-delivered-") as tmp:
            copy = Path(tmp) / "canon"
            shutil = __import__("shutil")
            shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns(".git", "__pycache__"))
            letter = (
                "📬 DELIVERED #187 — delivery ready, awaiting review\n"
                "— executor · session-a\n\n"
                "Branch: work/187-demo\n"
                f"Range: {'a'*40}..{'b'*40}\n"
                f"HEAD SHA: {'b'*40}\n"
                f"PREFLIGHT receipt: PREFLIGHT OK | branch=work/187-demo | head={'b'*40}\n"
                "Relates #187\n"
            )
            audit_dir = copy / "docs" / "audit"
            audit_dir.mkdir(parents=True)
            (audit_dir / "187-MAIL.md").write_text(letter, encoding="utf-8")
            res = run([sys.executable, str(copy / "scripts" / "board_link.py"),
                       "--audit-delivered", "187"], cwd=copy)
            self.assertEqual(0, res.returncode, res.stdout + res.stderr)
            self.assertIn("DELIVERED OK", res.stdout)


if __name__ == "__main__":
    unittest.main()
