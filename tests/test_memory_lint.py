"""tests/test_memory_lint.py — scripts/memory-lint: резолв корня, автопоиск, гигиена индекса.

Слой памяти (docs/MEMORY.md, правки по независимому ревью): линтер обязан
1) резолвить корень ЕДИНЫМ порядком (--root > ZCODE_MEMORY_ROOT > memory_root >
   автопоиск memory_base+project.slug) — тому же порядку делегирует preflight;
2) ловить строки индекса вне слоёв canon/active/archive и выход за корень памяти;
3) держать коды выхода 0/1/2/3 (3 = память не настроена: для watcher-memory это
   сигнал «роль не работает», для preflight — честное memory=off).

Фикстуры — временные каталоги; оверлей передаётся через --project-config,
чтобы тесты не зависели от реальной памяти/конфигурации хоста.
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
    """Прогон линтера в чистом окружении (без ZCODE_MEMORY_ROOT/AGENT_PROJECT_CONFIG хоста)."""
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
    """Корень памяти с корректным индексом; возвращает путь корня."""
    root = base / "projects" / name / "memory"
    (root / "canon").mkdir(parents=True)
    (root / "active").mkdir()
    (root / "archive" / "2026-11").mkdir(parents=True)
    (root / "canon" / "rule-a.md").write_text("# Правило A\n", encoding="utf-8")
    (root / "active" / "test.md").write_text("# Заметка\n", encoding="utf-8")
    (root / "archive" / "2026-11" / "old.md").write_text("# Архив\n", encoding="utf-8")
    (root / "MEMORY.md").write_text(
        "- canon/rule-a.md — правило A\n- active/test.md — рабочие заметки test\n",
        encoding="utf-8",
    )
    return root


class MemoryRootResolutionTest(unittest.TestCase):
    """Единый порядок: --root > ZCODE_MEMORY_ROOT > memory_root > memory_base+slug."""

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
        # Второй кандидат без MEMORY.md игнорируется автопоиском.
        (self.tmp / "base" / "projects" / "demo-ffffffffffffffff" / "memory" / "canon").mkdir(parents=True)
        cfg = write_cfg(self.tmp, memory_base=str(self.tmp / "base"))
        res = run_lint("--project-config", str(cfg))
        self.assertEqual(0, res.returncode, res.stderr or res.stdout)
        self.assertIn("автопоиск", res.stdout)

    def test_autodiscovery_none_is_exit_3(self):
        (self.tmp / "base" / "projects").mkdir(parents=True)
        cfg = write_cfg(self.tmp, memory_base=str(self.tmp / "base"))
        res = run_lint("--project-config", str(cfg))
        self.assertEqual(3, res.returncode)
        self.assertIn("корень памяти не задан", res.stderr)

    def test_autodiscovery_ambiguous_is_exit_2(self):
        base = self.tmp / "base"
        make_memory(base, name="demo-a1b2c3d4e5f60708")
        make_memory(base, name="demo-b2c3d4e5f607081")
        cfg = write_cfg(self.tmp, memory_base=str(base))
        res = run_lint("--project-config", str(cfg))
        self.assertEqual(2, res.returncode)
        self.assertIn("несколько корней", res.stderr)

    def test_unconfigured_is_exit_3(self):
        cfg = write_cfg(self.tmp)
        res = run_lint("--project-config", str(cfg))
        self.assertEqual(3, res.returncode)
        self.assertIn("корень памяти не задан", res.stderr)

    def test_base_flag_autodiscovery_without_overlay(self):
        root = make_memory(self.tmp / "base")
        cfg = write_cfg(self.tmp)  # оверлей без memory-полей
        res = run_lint("--project-config", str(cfg),
                       "--base", str(self.tmp / "base"), "--slug", "demo")
        self.assertEqual(0, res.returncode, res.stderr or res.stdout)


class MemoryHygieneTest(unittest.TestCase):
    """Гигиена корня: коды 0/1, валидация путей индекса, посторонние каталоги."""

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
        (self.root / "active" / "fresh.md").write_text("# Новая\n", encoding="utf-8")
        res = run_lint("--project-config", str(self.cfg))
        self.assertEqual(1, res.returncode)
        self.assertIn("без строки индекса", res.stderr)

    def test_index_line_without_file(self):
        (self.root / "MEMORY.md").write_text(
            "- canon/rule-a.md — A\n- active/test.md — t\n- canon/ghost.md — нет файла\n",
            encoding="utf-8",
        )
        res = run_lint("--project-config", str(self.cfg))
        self.assertEqual(1, res.returncode)
        self.assertIn("без файла", res.stderr)

    def test_out_of_layer_index_path_is_error(self):
        (self.root / "notes").mkdir()
        (self.root / "notes" / "x.md").write_text("x\n", encoding="utf-8")
        (self.root / "MEMORY.md").write_text(
            "- canon/rule-a.md — A\n- active/test.md — t\n- notes/x.md — вне слоёв\n",
            encoding="utf-8",
        )
        res = run_lint("--project-config", str(self.cfg))
        self.assertEqual(1, res.returncode)
        self.assertIn("вне слоёв", res.stderr)
        self.assertIn("каталог вне слоёв", res.stderr)

    def test_escape_outside_root_is_error(self):
        (self.root / "MEMORY.md").write_text(
            "- canon/rule-a.md — A\n- ../../outside.md — побег\n",
            encoding="utf-8",
        )
        res = run_lint("--project-config", str(self.cfg))
        self.assertEqual(1, res.returncode)
        self.assertIn("выход за MEMORY_ROOT", res.stderr)

    def test_budget_overflow_is_error(self):
        (self.root / "MEMORY.md").write_text(
            "\n".join(f"- canon/rule-a.md — заметка {i}" for i in range(41)) + "\n",
            encoding="utf-8",
        )
        res = run_lint("--project-config", str(self.cfg))
        self.assertEqual(1, res.returncode)
        self.assertIn("бюджет строк", res.stderr)

    def test_index_line_requires_em_dash_and_nonempty_description(self):
        (self.root / "MEMORY.md").write_text(
            "- canon/rule-a.md\n- active/test.md —   \n",
            encoding="utf-8",
        )
        res = run_lint("--project-config", str(self.cfg))
        self.assertEqual(1, res.returncode)
        self.assertIn("строка не формата", res.stderr)

    def test_symlink_target_outside_memory_root_is_error(self):
        outside = self.tmp / "outside.md"
        outside.write_text("outside\n", encoding="utf-8")
        link = self.root / "canon" / "outside-link.md"
        try:
            link.symlink_to(outside)
        except (OSError, NotImplementedError) as exc:
            self.skipTest(f"symlink недоступен в этой среде: {exc}")
        (self.root / "MEMORY.md").write_text(
            "- canon/rule-a.md — правило A\n"
            "- active/test.md — рабочие заметки\n"
            "- canon/outside-link.md — ссылка наружу\n",
            encoding="utf-8",
        )
        res = run_lint("--project-config", str(self.cfg))
        self.assertEqual(1, res.returncode)
        self.assertIn("symlink выходит за MEMORY_ROOT", res.stderr)


class MemoryBaseOverlayFieldTest(unittest.TestCase):
    """Оверлей принимает memory_base (базовый каталог CLI для автопоиска корня)."""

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
