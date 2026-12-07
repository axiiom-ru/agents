"""tests/test_memory_lint.py — scripts/memory-lint: root resolve, auto-discovery, index hygiene.

The memory layer: the linter must
1) resolve the root in ONE fixed order (--root > ZCODE_MEMORY_ROOT > memory_root >
   auto-discovery memory_base+project.slug) — preflight delegates to the same order;
2) catch index lines outside the canon/active/archive layers and escapes beyond
   the memory root;
3) hold exit codes 0/1/2/3 (3 = memory not configured: for watcher-memory a
   "role is down" signal, for preflight an honest memory=off).

Fixtures are temporary directories; the overlay is passed via --project-config,
so the tests never depend on real host memory/configuration.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
MEMORY_LINT = SCRIPTS / "memory-lint"

if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))


def run_lint(*flags: str, env_extra: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    """Run the linter in a clean environment (no host ZCODE_MEMORY_ROOT/AGENT_PROJECT_CONFIG)."""
    env = os.environ.copy()
    env.pop("ZCODE_MEMORY_ROOT", None)
    env.pop("AGENT_PROJECT_CONFIG", None)
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        [sys.executable, str(MEMORY_LINT), *flags],
        text=True, capture_output=True, timeout=60, env=env,
    )


def write_cfg(directory: Path, **extra) -> Path:
    cfg = {
        "schema_version": "1.0",
        "project": {"slug": "demo", "repo": "org/demo", "canon_prefix": ""},
    }
    cfg.update(extra)
    path = directory / "project.json"
    path.write_text(json.dumps(cfg, ensure_ascii=False), encoding="utf-8")
    return path


def make_memory(base: Path, name: str = "demo-a1b2c3d4e5f60708") -> Path:
    """Memory root with a valid index; returns the root path."""
    root = base / "projects" / name / "memory"
    (root / "canon").mkdir(parents=True)
    (root / "active").mkdir()
    (root / "archive" / "2026-11").mkdir(parents=True)
    (root / "canon" / "rule-a.md").write_text("# Rule A\n", encoding="utf-8")
    (root / "active" / "test.md").write_text("# Note\n", encoding="utf-8")
    (root / "archive" / "2026-11" / "old.md").write_text("# Archive\n", encoding="utf-8")
    (root / "MEMORY.md").write_text(
        "- canon/rule-a.md — rule A\n- active/test.md — working notes test\n",
        encoding="utf-8",
    )
    return root


class MemoryRootResolutionTest(unittest.TestCase):
    """Fixed order: --root > ZCODE_MEMORY_ROOT > memory_root > memory_base+slug."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="memlint-res-"))

    def tearDown(self):
        subprocess.run(["rm", "-rf", str(self.tmp)], check=False)

    def test_root_flag_wins_over_env_and_overlay(self):
        root = make_memory(self.tmp / "a")
        bad = self.tmp / "nowhere"
        cfg = write_cfg(self.tmp, memory_root=str(bad))
        res = run_lint("--root", str(root), "--project-config", str(cfg),
                       env_extra={"ZCODE_MEMORY_ROOT": str(bad)})
        self.assertEqual(0, res.returncode, res.stderr or res.stdout)

    def test_env_wins_over_overlay_memory_root(self):
        root = make_memory(self.tmp / "a")
        bad = self.tmp / "nowhere"
        cfg = write_cfg(self.tmp, memory_root=str(bad))
        res = run_lint("--project-config", str(cfg), env_extra={"ZCODE_MEMORY_ROOT": str(root)})
        self.assertEqual(0, res.returncode, res.stderr or res.stdout)

    def test_overlay_memory_root_used(self):
        root = make_memory(self.tmp / "a")
        cfg = write_cfg(self.tmp, memory_root=str(root))
        res = run_lint("--project-config", str(cfg))
        self.assertEqual(0, res.returncode, res.stderr or res.stdout)
        self.assertIn("memory_root (project.json)", res.stdout)

    def test_autodiscovery_single_candidate(self):
        root = make_memory(self.tmp / "base")  # base/projects/demo-.../memory
        # A second candidate without MEMORY.md is ignored by auto-discovery.
        (self.tmp / "base" / "projects" / "demo-ffffffffffffffff" / "memory" / "canon").mkdir(parents=True)
        cfg = write_cfg(self.tmp, memory_base=str(self.tmp / "base"))
        res = run_lint("--project-config", str(cfg))
        self.assertEqual(0, res.returncode, res.stderr or res.stdout)
        self.assertIn("auto-discovery", res.stdout)

    def test_autodiscovery_none_is_exit_3(self):
        (self.tmp / "base" / "projects").mkdir(parents=True)
        cfg = write_cfg(self.tmp, memory_base=str(self.tmp / "base"))
        res = run_lint("--project-config", str(cfg))
        self.assertEqual(3, res.returncode)
        self.assertIn("memory root not set", res.stderr)

    def test_autodiscovery_ambiguous_is_exit_2(self):
        base = self.tmp / "base"
        make_memory(base, name="demo-a1b2c3d4e5f60708")
        make_memory(base, name="demo-b2c3d4e5f607081")
        cfg = write_cfg(self.tmp, memory_base=str(base))
        res = run_lint("--project-config", str(cfg))
        self.assertEqual(2, res.returncode)
        self.assertIn("several memory roots", res.stderr)

    def test_unconfigured_is_exit_3(self):
        cfg = write_cfg(self.tmp)
        res = run_lint("--project-config", str(cfg))
        self.assertEqual(3, res.returncode)
        self.assertIn("memory root not set", res.stderr)

    def test_base_flag_autodiscovery_without_overlay(self):
        root = make_memory(self.tmp / "base")
        cfg = write_cfg(self.tmp)  # overlay without memory fields
        res = run_lint("--project-config", str(cfg),
                       "--base", str(self.tmp / "base"), "--slug", "demo")
        self.assertEqual(0, res.returncode, res.stderr or res.stdout)


class MemoryHygieneTest(unittest.TestCase):
    """Root hygiene: codes 0/1, index path validation, foreign directories."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="memlint-hyg-"))
        self.root = make_memory(self.tmp)
        self.cfg = write_cfg(self.tmp, memory_root=str(self.root))

    def tearDown(self):
        subprocess.run(["rm", "-rf", str(self.tmp)], check=False)

    def test_clean_memory_ok(self):
        res = run_lint("--project-config", str(self.cfg))
        self.assertEqual(0, res.returncode, res.stderr or res.stdout)
        self.assertIn("MEMORY OK", res.stdout)

    def test_note_without_index_line(self):
        (self.root / "active" / "fresh.md").write_text("# Fresh\n", encoding="utf-8")
        res = run_lint("--project-config", str(self.cfg))
        self.assertEqual(1, res.returncode)
        self.assertIn("without an index line", res.stderr)

    def test_index_line_without_file(self):
        (self.root / "MEMORY.md").write_text(
            "- canon/rule-a.md — A\n- active/test.md — t\n- canon/ghost.md — no file\n",
            encoding="utf-8",
        )
        res = run_lint("--project-config", str(self.cfg))
        self.assertEqual(1, res.returncode)
        self.assertIn("without a file", res.stderr)

    def test_out_of_layer_index_path_is_error(self):
        (self.root / "notes").mkdir()
        (self.root / "notes" / "x.md").write_text("x\n", encoding="utf-8")
        (self.root / "MEMORY.md").write_text(
            "- canon/rule-a.md — A\n- active/test.md — t\n- notes/x.md — outside the layers\n",
            encoding="utf-8",
        )
        res = run_lint("--project-config", str(self.cfg))
        self.assertEqual(1, res.returncode)
        self.assertIn("outside the canon/active/archive layers", res.stderr)
        self.assertIn("directory outside canon/active/archive", res.stderr)

    def test_escape_outside_root_is_error(self):
        (self.root / "MEMORY.md").write_text(
            "- canon/rule-a.md — A\n- ../../outside.md — escape\n",
            encoding="utf-8",
        )
        res = run_lint("--project-config", str(self.cfg))
        self.assertEqual(1, res.returncode)
        self.assertIn("escaping MEMORY_ROOT", res.stderr)

    def test_budget_overflow_is_error(self):
        (self.root / "MEMORY.md").write_text(
            "\n".join(f"- canon/rule-a.md — note {i}" for i in range(41)) + "\n",
            encoding="utf-8",
        )
        res = run_lint("--project-config", str(self.cfg))
        self.assertEqual(1, res.returncode)
        self.assertIn("line budget", res.stderr)

    def test_index_line_requires_em_dash_and_nonempty_description(self):
        (self.root / "MEMORY.md").write_text(
            "- canon/rule-a.md\n- active/test.md —   \n",
            encoding="utf-8",
        )
        res = run_lint("--project-config", str(self.cfg))
        self.assertEqual(1, res.returncode)
        self.assertIn("format", res.stderr)

    def test_symlink_target_outside_memory_root_is_error(self):
        outside = self.tmp / "outside.md"
        outside.write_text("outside\n", encoding="utf-8")
        link = self.root / "canon" / "outside-link.md"
        try:
            link.symlink_to(outside)
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"symlinks unavailable in this environment: {exc}")
        (self.root / "MEMORY.md").write_text(
            "- canon/rule-a.md — rule A\n"
            "- active/test.md — working notes\n"
            "- canon/outside-link.md — outside link\n",
            encoding="utf-8",
        )
        res = run_lint("--project-config", str(self.cfg))
        self.assertEqual(1, res.returncode)
        self.assertIn("symlink escapes MEMORY_ROOT", res.stderr)


class MemoryBaseOverlayFieldTest(unittest.TestCase):
    """The overlay accepts memory_base (the CLI base directory for root auto-discovery)."""

    def test_validate_accepts_memory_root_and_base(self):
        from project_overlay import validate_and_normalize

        out = validate_and_normalize({
            "project": {"slug": "demo", "repo": "org/demo"},
            "memory_root": "/tmp/mem",
            "memory_base": "~/.cli/memories",
        })
        self.assertEqual("/tmp/mem", out["memory_root"])
        self.assertEqual("~/.cli/memories", out["memory_base"])

    def test_rejects_non_string_memory_base(self):
        from project_overlay import validate_and_normalize

        with self.assertRaisesRegex(ValueError, "memory_base"):
            validate_and_normalize({"project": {"slug": "demo"}, "memory_base": 17})


if __name__ == "__main__":
    unittest.main()
