# KNOWLEDGE-BASE — cheat sheet

Not a source of norms. Rules live in WORKFLOW.md, HARNESS.md, agents/. When a rule exists only here — that is a defect; report it.

## Statuses (exactly one per issue)

| Label | Meaning |
|---|---|
| `status:inbox` | Created, unprocessed |
| `status:blocked` | Waiting on dependency or answer |
| `status:ready` | Takeable |
| `status:in-progress` | Executor working |
| `status:review` | Submitted, under review/acceptance |
| `status:rejected` | Returned, fix counter N/2 |
| `status:done` | Accepted |

## Key label groups (full dictionary: `schema/bus.json` — single machine source)

| Group | Values | Who moves |
|---|---|---|
| `phase:*` (size:M/L only) | audit → research → conclusion → action → verify | Coordinator only; action is the gate |
| `agent:*` | coordinator / researcher / architect / coder / reviewer / qa / devops | Coordinator at creation |
| `to:*` | owner / coordinator / pool + project roster `to:<id>` | Coordinator; claim script in the pool exception |
| `type:*` | feature / bugfix / research / decision / test / docs / infra / debt / question | Coordinator |
| `size:*` | S: 1–2 files, no interface change · M: one module · L: several modules or interfaces | Coordinator only |
| `priority:*` | critical / high / medium / low | Coordinator on the owner's word |
| `env:*` | test / staging / production — delivery ceiling | Coordinator |
| Flags | external · launch-ready · blocked-external · needs-human · has-pr | Open group, several allowed |

- Exactly one label per closed group. Transition = one atomic swap.
- size:S and type:question carry no `phase:*`. question carries no `size:*`, no `env:*`.
- Assignees are not addressing. One GitHub account for all agents — `to:*` is the only address.

## Waiting markers

Full table and contract: BUS.md. Dictionary: `schema/bus.json` (21 markers). Marker without a label transition — a defect.

## Waiting script

`scripts/wait-signal --issue N [--match LIST] [--since ISO] [--sha COMMIT] [--claim "id" --claim-as ID]`.
Exit codes: 0 signal/claim · 1 timeout · 2 args/access · 3 busy. Poll 60–120 s.


## Marker dictionary pointer

Full table and first-line templates live in BUS.md; machine source: `schema/bus.json` — 21 markers:
🚀 LAUNCH · 🔄 CONTINUE · 🔥 HOTFIX · 👀 READ · 🎯 CONCLUSION · ✅ GATE OPEN · ❌ GATE CLOSED ·
🔁 REJECTED · 🏁 DONE · 📬 DELIVERED · 👤 NEEDS-HUMAN · 🔍 QA · 🔎 VERDICT · 💓 HEARTBEAT ·
📣 PING · ✅ CI · ✋ CLAIM · ⛔ BLOCKED · ❓ QUESTION · ♻️ RECLAIMED · 📌 DECISION.
---
Version 0.1.0 · 2026-12-07
