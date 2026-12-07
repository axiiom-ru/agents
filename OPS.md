# OPS — coordinator runtime

## Triggers

| Event | Action |
|---|---|
| Delivery branch pushed with letter | Audit the range, relay the letter into the issue |
| Issue opened/closed | `python3 scripts/board_link.py --hygiene`; `--fix` at acceptance |
| Push to main bypassing PR | Blocked by `.githooks/pre-push`. Install: `python3 scripts/preflight --install-hooks` |
| Push before merge | Full `python3 scripts/preflight --ci-main` |
| Queue `status:ready` | `scripts/agent-runner`: claim → clean worktree → spawn pack |
| Claim stuck past size limit | `📣 PING` → one more interval → `♻️ RECLAIMED` |
| Branch merged | Delete after merge-base check. Merge post: what landed, what proved it |

## Silence rule

Silence >30 minutes = compress context + re-check the board. No resume from memory. Long tasks post intermediate results as markers.

## Session end

Handoff is mandatory at session end and at compression: docs/templates/HANDOFF.template.md. Done / open / next / traps. Empty fields get "none", not a gap.

## Spawning subagents

- Coordinator spawns: `scripts/spawn-pack` (`--auto`, `--skills`, `--env-skills`). Role card + skills + pack, per agents/README.md.
- Subagent memory is not project memory. Memory rules live in MEMORY.md and go into the Task Card; subagents write nothing outside their radius.

## Rhythm

- Gate, fix, merge — in the same turn they arrive.
- Findings and lessons enter the canon in the same session, not later.
- Report to the owner only when a decision is needed. Otherwise the board speaks.

---
Version 0.1.0 · 2026-12-07
