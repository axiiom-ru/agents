"""tests/test_documentation.py — contracts of the canon-clean live docs.

Tree: AGENTS.md / WORKFLOW.md / HARNESS.md / MEMORY.md / README.md at the root,
rules in docs/, memory index in memory/. Checks:
1) every live doc carries the release colophon (Version 0.1.0 · 2026-12-07);
2) STATUS footer date >= last commit date of every live canon file (a frozen
   status is a defect);
3) BUS.md carries all 21 schema markers with first-line templates; the marker
   dictionary never returns into docs/KNOWLEDGE-BASE.md (single source: BUS.md
   + schema/bus.json);
4) dedup markers: single-source pointers exist and full definitions do not
   duplicate;
5) AGENTS.md stays within the 60-line budget; skills stay within 50;
6) language and sterility: zero Cyrillic, zero greylist literals in live docs;
7) agents/ access rule is written in PROTOCOL.md (machine gate mirrors it).
"""
from __future__ import annotations

import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

COLOPHON_RE = re.compile(r"Version \d+\.\d+\.\d+ · \d{4}-\d{2}-\d{2}")
GREYLIST = (
    "best" + "deejay", "lo" + "vii", "ku" + "zyukov", "fono" + "text", "chuwi", "tbank",
    "ax" + "iiom", "192.168", "89.19",
)
CYRILLIC = re.compile("[\u0410-\u044f\u0401\u0451]")
CANON_FILES = (
    "AGENTS.md", "README.md", "STATUS.md", "WORKFLOW.md", "HARNESS.md",
    "MEMORY.md", "BOARD.md", "BUS.md", "OPS.md", "PROTOCOL.md",
    "docs/AGENT-RULES.md", "docs/ARCHIVE-MAP.md", "docs/ADOPTION.md",
    "docs/COORDINATOR-RULES.md", "docs/FIELD-LESSONS.md", "docs/KNOWLEDGE-BASE.md",
    "agents/README.md", "agents/auditor.md", "agents/researcher.md",
    "agents/executor.md", "agents/reviewer.md", "agents/collegium.md",
    "skills/README.md", "skills/subagent-collegium/SKILL.md",
    "skills/clean-execution/SKILL.md", "skills/adversarial-review/SKILL.md",
    "skills/bus-delivery/SKILL.md",
)


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def live_md() -> list[Path]:
    out = []
    for p in sorted(ROOT.rglob("*.md")):
        rel = p.relative_to(ROOT).as_posix()
        if rel.startswith(("memory/", ".git")):
            continue
        out.append(p)
    return out


class ColophonTests(unittest.TestCase):
    def test_every_live_doc_carries_a_dated_version_footer(self):
        for p in live_md():
            tail = "\n".join(p.read_text(encoding="utf-8").splitlines()[-4:])
            self.assertTrue(COLOPHON_RE.search(tail), f"no version footer: {p.relative_to(ROOT)}")

    def test_footer_versions_stay_within_the_release_line(self):
        # Per-doc versioning after release: every footer is a semver of the 0.1.x
        # release line dated today. A jump outside the line (1.x, another date) fails.
        versions = set()
        for p in live_md():
            versions.update(re.findall(r"Version ([\d.]+) · (\d{4}-\d{2}-\d{2})", p.read_text(encoding="utf-8")))
        for version, date in versions:
            self.assertTrue(version.startswith("0.1."), f"unexpected version {version}")
            self.assertEqual("2026-12-07", date)


class StatusFreshnessTests(unittest.TestCase):
    def test_status_date_is_not_older_than_canon_changes(self):
        status = (ROOT / "STATUS.md").read_text(encoding="utf-8")
        m = re.search(r"Version [\d.]+ · (\d{4}-\d{2}-\d{2})", status)
        self.assertIsNotNone(m, "STATUS.md must carry a dated colophon")
        status_date = m.group(1)
        for rel in CANON_FILES + ("schema/bus.json", "project.json"):
            path = ROOT / rel
            if not path.is_file():
                continue
            last = git("log", "-1", "--format=%cs", "--", rel).strip()
            if not last:
                continue
            self.assertLessEqual(last, status_date, f"{rel} changed after STATUS date")


class BusDictionaryTests(unittest.TestCase):
    def test_bus_carries_all_21_markers_with_first_line_templates(self):
        schema = (ROOT / "schema" / "bus.json").read_text(encoding="utf-8")
        markers = re.findall(r'"prefix":\s*"([^"]+)"', schema)
        self.assertEqual(21, len(markers))
        bus = (ROOT / "BUS.md").read_text(encoding="utf-8")
        for prefix in markers:
            self.assertIn(prefix, bus, prefix)
            self.assertIn(f"{prefix} #N", bus, prefix)

    def test_marker_table_never_returns_into_knowledge_base(self):
        kb = (ROOT / "docs" / "KNOWLEDGE-BASE.md").read_text(encoding="utf-8")
        self.assertNotIn("| Marker | Who publishes |", kb)
        for prefix in ("🚀 LAUNCH", "🔎 VERDICT", "♻️ RECLAIMED"):
            self.assertIn(prefix, kb)  # pointer line, not a table


class DedupMarkerTests(unittest.TestCase):
    def test_single_source_pointers_exist(self):
        needles = (
            ("agents/collegium.md", "single source"),
            ("skills/adversarial-review/SKILL.md", "Single source of REVIEWER_KICK"),
            ("agents/README.md", "collegium.md) §3"),
            ("WORKFLOW.md", "agents/collegium.md §3"),
            ("AGENTS.md", "agents/collegium.md) §3"),
        )
        for rel, needle in needles:
            self.assertIn(needle, (ROOT / rel).read_text(encoding="utf-8"), rel)

    def test_agents_access_rule_is_written_in_protocol(self):
        protocol = (ROOT / "PROTOCOL.md").read_text(encoding="utf-8")
        self.assertIn("Changes to agents/ are made by the coordinator and the owner", protocol)
        self.assertIn("proposals (issues)", protocol)


class BudgetAndHygieneTests(unittest.TestCase):
    def test_agents_entry_stays_within_60_lines(self):
        self.assertLessEqual(len((ROOT / "AGENTS.md").read_text(encoding="utf-8").splitlines()), 60)

    def test_skills_stay_within_50_lines(self):
        for p in sorted((ROOT / "skills").rglob("SKILL.md")):
            self.assertLessEqual(len(p.read_text(encoding="utf-8").splitlines()), 50, p)

    def test_only_four_process_skills_in_the_core(self):
        self.assertEqual(
            {"subagent-collegium", "clean-execution", "adversarial-review", "bus-delivery"},
            {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")},
        )

    def test_live_docs_have_zero_cyrillic_and_zero_greylist(self):
        for p in live_md():
            text = p.read_text(encoding="utf-8")
            self.assertIsNone(CYRILLIC.search(text), f"cyrillic in {p.relative_to(ROOT)}")
            low = text.lower()
            for token in GREYLIST:
                self.assertNotIn(token, low, f"greylist '{token}' in {p.relative_to(ROOT)}")

    def test_memory_root_passes_the_linter(self):
        res = subprocess.run(
            [__import__("sys").executable, str(ROOT / "scripts" / "memory-lint")],
            cwd=ROOT, capture_output=True, text=True,
        )
        self.assertEqual(0, res.returncode, res.stdout + res.stderr)


if __name__ == "__main__":
    unittest.main()
