"""tests/test_version_discipline.py — owner rule: any document change bumps its footer version.

Mechanics: for every live-canon .md file,
  - HEAD version is parsed from the footer colophon ("Version <v> · <date>");
  - HEAD~1 version is parsed the same way from the parent commit (absent = none);
  - if the file changed in the last canon commit and the (version, date) pair did
    not change — violation. The test fails listing "file changed, version not bumped".
New files in the last commit must simply carry the colophon (covered elsewhere).
"""
from __future__ import annotations

import re
import subprocess
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION_RE = re.compile(r"Version ([\d.]+) · (\d{4}-\d{2}-\d{2})")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def footer_version(text: str) -> tuple[str, str] | None:
    matches = VERSION_RE.findall(text)
    return matches[-1] if matches else None


def live_md_at(rev: str) -> set[str]:
    out = git("ls-tree", "-r", "--name-only", rev).splitlines()
    return {
        line for line in out
        if line.endswith(".md") and not line.startswith(("memory/", ".git"))
    }


class VersionDisciplineTests(unittest.TestCase):
    def test_changed_docs_bump_their_footer_version(self):
        changed = git("diff", "--name-only", "HEAD~1", "HEAD").splitlines()
        docs_changed = [f for f in changed if f.endswith(".md") and not f.startswith("memory/")]
        violations: list[str] = []
        for rel in docs_changed:
            head_text = git("show", f"HEAD:{rel}")
            head_version = footer_version(head_text)
            self.assertIsNotNone(head_version, f"{rel}: no footer version at HEAD")
            prev = subprocess.run(
                ["git", "show", f"HEAD~1:{rel}"], cwd=ROOT, capture_output=True, text=True,
            )
            prev_version = footer_version(prev.stdout) if prev.returncode == 0 else None
            if prev_version is not None and head_version == prev_version:
                violations.append(rel)
        self.assertEqual([], violations, "changed without a version bump: " + ", ".join(violations))

    def test_worktree_is_clean_for_the_check(self):
        dirty = [l for l in git("status", "--porcelain").splitlines() if l.strip()]
        self.assertEqual([], dirty, "commit your work before running version discipline")


if __name__ == "__main__":
    unittest.main()
