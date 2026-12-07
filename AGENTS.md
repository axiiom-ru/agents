# AGENTS — entry point to the canon

This is the **core working protocol for teams of AI agents**: rules for how the
owner, the coordinator, and a swarm of sessions collaborate on any project.
No names or platforms live here — the project overlay (`project.json`)
defines them at adoption time.

## Who lives here

| Who | What they do |
|---|---|
| **Owner** | Decides the product, canonizes the canon; only they release the lock |
| **Coordinator** | Briefs, gates, merges, spawns subagents; your first stop for questions |
| **Subagents** | `auditor` `researcher` `executor` `reviewer` — role cards in agents/; the collegium (agents/collegium.md) §3 is the single source of the Fast-Track definition |
| **External agents** | Work in their own delivery branch; a session is pinned to its branch |

## Where to go (three directions)

1. **RULES** — task lifecycle: [WORKFLOW.md](./WORKFLOW.md); rights and boundaries: PROTOCOL.md;
   role rules: docs/AGENT-RULES.md, docs/COORDINATOR-RULES.md;
   label dictionary: docs/KNOWLEDGE-BASE.md + schema/bus.json
2. **HARNESS** — the harness contour v4.2: [HARNESS.md](./HARNESS.md);
   skills: skills/README.md (edit only in skills/, mirrors are generated)
3. **MEMORY** — canon/active/archive layers: [MEMORY.md](./MEMORY.md);
   where retired material goes: docs/ARCHIVE-MAP.md

## First five minutes

1. Read this file and [WORKFLOW.md](./WORKFLOW.md) — how to live and work here.
2. Take your role card from agents/.
3. Find a task: an issue with `status:ready` and your `to:*`. None — ask the coordinator.
4. Work in a delivery branch, submit with a DELIVERED letter (format — docs/MAIL.md).
5. Not sure — ask the coordinator, do not invent.

## Iron rules

- Never sign into anyone's accounts. The owner's accounts are sacrosanct.
- Lock (`scripts/guard`): writing requires an owner-spoken `scripts/guard --unlock`.
- Into `main` — only through non-author review and acceptance.
- Secrets — never: not in code, not in documents, not in memory.
- Sterility: no real names, brands, or prices (the tests/regression.py gate).

## Session hygiene

- `git fetch origin --prune && git status -sb` — work from a fresh `origin/main`.
- Identity: `git config user.name agent-<role>` — commits under the owner's
  identity are an error.
- Before a push: `python3 scripts/preflight` (hooks: `--install-hooks`).
- Silence >30 minutes — compress your context and re-check the board first.

---
Version 0.1.0 · 2026-12-07
