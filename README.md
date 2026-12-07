# agents/ — canon

Core working protocol for owner–coordinator–agent teams. Sterile: no real names,
brands, or project-specific machines — project specifics live in the overlay
(`project.json`) at adoption.

## Entry

Start at [AGENTS.md](./AGENTS.md). It routes everything: who lives here, the three
knowledge directions, the first five minutes, hard rules, session hygiene.

## Canon map

Law: any edit to a document bumps the Version in its footer — same commit.
Real names (banned_names, owner identities) live in the private overlay's project.json — never in this public core.


| Direction | File | Limit |
|---|---|---|
| Entry | `AGENTS.md` | ≤60 lines |
| Memory | [MEMORY.md](./MEMORY.md) (three layers, index budget, write rules) | ≤120 |
| Workflow | [WORKFLOW.md](./WORKFLOW.md) (task lifecycle, delivery, non-author review, merge) | ≤60 |
| Harness | [HARNESS.md](./HARNESS.md) (v4.2: phases 0–6, gates G-0…G-5, Task Card) | — |
| Board | [BOARD.md](./BOARD.md) (one card = one task = one issue) | ≤40 |
| Bus | [BUS.md](./BUS.md) (nodes, 21 markers, single dictionary) | ≤100 |
| Ops | [OPS.md](./OPS.md) (coordinator runtime, HANDOFF) | ≤80 |
| Cheat sheet | [docs/KNOWLEDGE-BASE.md](./docs/KNOWLEDGE-BASE.md) (labels, statuses, markers) | ≤80 |
| Skills | [skills/README.md](./skills/README.md) (23 skills, mirror rule) | ≤80 |
| Roles | [agents/README.md](./agents/README.md) + 4 cards + [collegium](./agents/collegium.md) §3 | ≤30 |

Support: [docs/ARCHIVE-MAP.md](./docs/ARCHIVE-MAP.md) (where dead things go) ·
[docs/templates/HANDOFF.template.md](./docs/templates/HANDOFF.template.md) ·
[docs/templates/pull_request_template.md](./docs/templates/pull_request_template.md).

## Records

Decisions 0001 (coordinator accepts deliveries) · 0002 (collegium: two waves,
non-author review) · 0003 (sterile core + project overlay). Cards ≤20 lines each. Restored on stage 4.

## Machine

Not documentation: `scripts/` · `tests/` · `schema/bus.json` · `skills/` ·
`project.json` (overlay: roster, memory, custodians, regress).

---
Version 0.1.2 · 2026-12-07
