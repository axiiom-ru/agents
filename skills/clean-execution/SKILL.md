---
name: clean-execution
description: Fresh-subagent discipline — CONTEXT_PACK and REVIEWER_KICK only, isolated branch, machine-checked preflight
---

# clean-execution

Use for any change to code, scripts, configs, or documentation.

## Before the first line

1. `git fetch origin --prune && git status -sb`. Work branch only (never main), cut from fresh `origin/main`.
2. `python3 scripts/preflight --install-hooks` — local push protection.
3. Re-read AUDIT_PACK, SPEC_PACK, REVIEWER_KICK. Turn every named trap into a test plan item — close each on the first attempt.

## Change rules

- Exact radius: only files on the card's allowlist. A file outside — stop, ask the coordinator. No radius expansion without asking; never grow the diff silently.
- Prefer reuse: existing functions and schemas of the repo. No one-off wrappers. No refactoring of neighboring lines.
- No time bombs in tests: never embed today's calendar date in a window check — compute against an injected `now` fixture.
- Never weaken asserts. A failing old test: A/B on the base commit (`git stash` / `git worktree`), then fix the cause. Deleting an assert is not a fix.
- Clean tree before commit: `git status --short`, then `git add <explicit paths>` only. Never `git add -A` in a foreign tree. Foreign untracked files (local overrides, scratch scripts, evidence dumps) do not enter the PR — a real incident: foreign untracked files leaked into a PR; second commit cleaned staging.
- Run `python3 scripts/preflight` before commit and submission. Attach the PREFLIGHT receipt and an honest fragility map.

## Handoff block — machine-readable, mandatory

- Confidence: HIGH / MEDIUM / LOW — that the artifact meets the acceptance criteria.
- Flags: NEEDS_REVIEW / PARTIAL_RESULT (list what is missing) / BLOCKED (reason + what releases it). Only the applicable ones.
- Artifacts: files created or changed + where the evidence lives (tests, preflight receipt).

LOW confidence or any flag is not a hidden failure. The coordinator reads the block before the artifact and decides: accept, return, escalate.

---
Version 0.1.0 · 2026-12-07
