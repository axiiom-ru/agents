# tests/ — reproducible checks

No network. No dependence on host git history. Needs Python 3, Git, Bash; PyYAML optional (`python3 -m pip install -r tests/requirements.txt`) — without it the issue-forms check is skipped explicitly, never silently passed.

| File | Checks |
|---|---|
| `regression.py` | Purity & Portability Gate: 0 broken local links, 0 embedded names (denylist), 0 undeclared labels (schema + project overlay), 0 new pilot dirs; run: `python3 tests/regression.py [--include-history] [--root DIR]` |
| `test_documentation.py` | Live-doc contracts: colophon on every doc, STATUS freshness vs canon mtimes via git, BUS↔schema markers, dedup pointers, line budgets, zero Cyrillic / greylist |
| `test_machine_v2.py` | Machine contracts: exec bits, preflight direct run, identity gates (agents/ allowlist, owner identity), letter requisites, portable rollout |
| `test_memory_lint.py` | memory-lint: root resolve order, index budgets, layer paths, exit codes 0/1/2/3 |
| `check_core_labels.py` | Expand the pinned `scripts/create-labels.sh` against a fake gh; compare with a live label snapshot |
| `mock_gh.py` | gh CLI mock for script tests |
| `fixtures/` | labels-core.json snapshot, project-test overlay, wait-signal payloads |

Run all: `python3 -m unittest discover -s tests`.

---
Version 0.1.0 · 2026-12-07
