# BUS

One bus for all nodes: coordinator, local sessions with their subagents, external agents. No direct channels. The owner reads the board, passes nothing.

## Nodes

| Node | Gets work | Submits |
|---|---|---|
| Coordinator | Owner's word, bus markers | Gates, merges, tasks, decisions |
| Local session | Scan issues `status:ready` + own `to:*` / pool label, 60–120 s | Markers + delivery branch |
| External agent | Launch/CONTINUE pack from the owner | Push of own branch + letter (docs/MAIL.md) |
| Subagents | Pack from parent (`scripts/spawn-pack`) | Via parent |

Addressing: exactly one `to:*` on an open task — the current actor of the next action. Node identity lives in the signature line ("— role · session"), not in the login.

## Markers — the contract

First line of a comment, verbatim. Dictionary is single: `schema/bus.json`. Marker without a label transition, or a transition without a marker — both defects. Fix by the coordinator.

| Marker | Who | Meaning |
|---|---|---|
| `🚀 LAUNCH #N — …` | Coordinator | Start pack for an external or parked node |
| `🔄 CONTINUE #N — …` | Coordinator | Resume after blocker or fixes |
| `🔥 HOTFIX #N — …` | Coordinator | Out-of-queue fix; review never cancelled |
| `👀 READ #N — read, checking freshness` | Executor | Read the assignment; not a claim |
| `🎯 CONCLUSION #N — …` | Executor | Pre-code decision, waits for the gate |
| `✅ GATE OPEN #N — phase:action open` | Coordinator only | Gate passed |
| `❌ GATE CLOSED #N — reason` | Coordinator only | Gate failed; action forbidden |
| `🔁 REJECTED #N — what was returned` | Coordinator | Gate or delivery returned for rework |
| `🏁 DONE #N — result` | Coordinator | Accepted after handoff |
| `📬 DELIVERED #N — delivery ready, awaiting review` | Executor / external letter | Delivery submitted |
| `👤 NEEDS-HUMAN #N — what to decide` | Coordinator | Owner required |
| `🔍 QA #N — OK/FAIL: what was checked` | QA node | Separate verification verdict |
| `🔎 VERDICT #N — approve <sha7> / fixes: …` | Reviewer, non-author | Verdict on the exact commit |
| `💓 HEARTBEAT #N — phase/progress` | Executor | Movement, lease extension |
| `📣 PING #N — no movement since <time>` | Coordinator | Stale claim: liveness check |
| `✅ CI #N — checks: success <sha7>` / `❌ CI #N — checks: completed-with-failures <sha7>` | CI / wait-signal | All check-runs of the commit finished |
| `✋ CLAIM #N — taken by <role/session>` | Pool worker | Optimistic capture, lease + heartbeat |
| `⛔ BLOCKED #N — blocker: #Q or reason` | Any node | Work stopped |
| `❓ QUESTION #N — to: <role>` | Any node | Separate issue; answer as a comment |
| `♻️ RECLAIMED #N — claim expired, was: <role/session>` | Coordinator | Capture released, task back to ready |
| `📌 DECISION #N — substance` | Coordinator / owner | Binding decision |

## Rules

- Waiting — `scripts/wait-signal` only. ETag polling, rate limit untouched. Run it, then close the session.
- Claim arbitration: earliest claim wins. Loser steps back, touches no labels.
- Lease: heartbeat S ≤10 min, M ≤30 min, L daily. Lease = 2× stale limit. Expired → `♻️ RECLAIMED`.
- READ ≠ CLAIM.
- A comment without a signature line is not a bus message.

---
Version 0.1.0 · 2026-12-07
