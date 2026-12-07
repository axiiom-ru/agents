# agents/ — canon for teams of AI agents

The core working protocol: how the owner, the coordinator, and agents work
together. Sterile: no names, brands, or machines of a specific project —
the project overlay (`project.json`) defines them at adoption time.

## Entry

Start with [AGENTS.md](./AGENTS.md) — it walks you through the whole canon
and its three directions: rules, harness, memory.

## Canon map

| Direction | File | Limit |
|---|---|---|
| Entry | `AGENTS.md` · `MEMORY.md` (memory sits next to the entry) | ≤60 / ≤120 |
| Rules | `WORKFLOW.md` · `PROTOCOL.md` · `docs/AGENT-RULES.md` · `docs/COORDINATOR-RULES.md` | ≤150 / ≤120 / ≤120 / ≤120 |
| Harness | [HARNESS.md](./HARNESS.md) (v4.2) · `skills/README.md` · `agents/` (roles) | 378 / ≤80 / ≤30 |
| Memory | [MEMORY.md](./MEMORY.md) · [docs/ARCHIVE-MAP.md](./docs/ARCHIVE-MAP.md) · [docs/templates/HANDOFF.template.md](./docs/templates/HANDOFF.template.md) | ≤120 / ≤40 / ≤30 |
| Decisions | `docs/decisions/` (ADR, ≤20-line card; create only for size L) | ≤20 |
| Status | `STATUS.md` (date ≥ last canon edit) | ≤15 |

The machine (`scripts/` · `tests/` · `schema/` · `skills/` · `project.json`)
does not live on this branch — it returns when the finished canon is transplanted into `agents/`.

## Records

- 0001 — the coordinator runs acceptance · 0002 — collegium: 2 waves, non-author review ·
  0003 — sterile core + overlay
