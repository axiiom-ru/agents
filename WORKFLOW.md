# WORKFLOW — working rules

## Task lifecycle

```
inbox → ready → in-progress → review → done
```

- `inbox` — card created, brief incomplete. Whoever spots the work writes it.
- `ready` — brief complete: goal, acceptance criteria, boundaries, base. Takeable.
- `in-progress` — the executor works in their own branch.
- `review` — delivery submitted with a letter; non-author review and acceptance.
- `done` — accepted (by the coordinator under delegation 0001, or by the owner).

**No card with `status:ready` and your `to:*` — no work exists.** Ask the
coordinator, do not invent.

## Delivery

- Branch from a fresh `origin/main`; name follows the card template
  (`work/NN-*`, `agent/*`, `ext/*` — an external session is pinned to its own branch).
- Submission = branch + letter: first line `📬 DELIVERED #NN — <gist>`, full
  SHA range, HEAD SHA, a "Branch:" line, the PREFLIGHT receipt.
- **No letter, no delivery** — `status:review` is not set
  (checked by: `scripts/board_link.py --audit-delivered`).

## Non-author review

- Nobody approves their own commit. The reviewer checks the diff file by file
  and the gates, not the executor's report.
- size:M/L — collegium: a pre-code reviewer kick (3–5 failure traps), two waves
  with a role swap. Fast-Track (one wave) — size:S.
- The executor fixes findings, the reviewer re-checks. Disputes go to the coordinator.

## Merge

- Into `main` — only through non-author review and acceptance (record 0001).
- Carry a long branch as one squash merge; file operations after the merge — git only.

## Board and issues

- Every branch ↔ issue (the preflight checks it; `--strict-board` makes it an error).
- Not "Closes #", only "Relates #": closing a task is an acceptance decision,
  not a delivery one.

## Roles

- Collegium protocol and Fast-Track: agents/collegium.md §3 — single source;
  role cards: agents/README.md. The coordinator spawns subagents (`scripts/spawn-pack`).

## If you forgot

- States, the letter, review — this page.
- Labels and markers — schema/bus.json; rights and boundaries — PROTOCOL.md.
- The machine will remind you: preflight will not let a push through without
  a letter, with a foreign identity, or dirty.


## Subagents

Always a fresh subagent. Never reuse a session. The pack is complete at spawn — a sub never waits for missing input and never asks to repeat the task.

## Version law

Any change to a document = a version bump in its footer colophon, same commit. No bump — the change does not exist.

## Identity gate

Commits: `agent-<role>` identity. Changes to agents/ pass only under `agent-coordinator` or the owner; anyone else — the gate fails: file proposals (issues). Owner identity on non-agents changes — gate failure too.
---
Version 0.1.1 · 2026-12-07
