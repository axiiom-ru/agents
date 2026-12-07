# ADOPTION — installing the canon into a project

## Before copying

- Inventory the target: working changes, existing agent instructions, delivery and check practices. Do not overwrite uncommitted work, local templates, or settings without agreement.
- Read the incoming reviews, accepted decisions, and unfinished changes first. Absence of access is not absence of a decision.
- Record incompatibilities and what cannot be verified. An unresolved conflict blocks the install from counting as canon-compliant.

## Install

1. Copy the live canon (no archive) into the repo root or `workflow/` subdirectory. Never copy the donor's `project.json` — start from `project.example.json`.
2. Fill the overlay: roster `to:<id>`, branch prefixes, regression commands. Create `PROJECT.md` from docs/templates/PROJECT.template.md.
3. Install hooks: `python3 scripts/preflight --install-hooks`. Verify: `python3 tests/regression.py` green.

## Mapping to the real project

- test → staging → production are abstract gates, not a requirement of three physical stands. Map them to the project's actual mechanism.
- No Projects view or a different board tool — agree with the coordinator first. This does not override decision #9: labels on issues are the truth, any view is a view.
- Some temporary divergence during staged rollout is allowed; record its borders and the migration order.

## Reviews

- Existing local review practice stays; the canon adds the non-author requirement. An absent tool for spawning another agent never authorizes self-review.
- Incoming reviews on open work are preserved, not reset, by the install.

## Memory on adoption

- Seed project memory per MEMORY.md: index at the root of the memory layer, budgets ≤40 lines / ≤8 000 characters, layers canon / active / archive.
- What is retired goes per docs/ARCHIVE-MAP.md. The canon archive (docs/history/) is not copied into project repos.

---
Version 0.1.0 · 2026-12-07
