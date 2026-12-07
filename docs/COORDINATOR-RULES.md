# COORDINATOR-RULES — coordinator rules

## Decomposition

- One card = one task = one executor = one checkable result. Brief: goal, acceptance criteria, radius, base. No criteria — no card.
- Dependencies native `blocked by`. Not all done — the card is born `status:blocked`, never `ready` on credit.

## Gates

- Before code on size:M/L: CONCLUSION gated by you. No gate — no action; a delivery started early is not recognized.
- After delivery: hand it to a non-author reviewer. You review content only through them.

## Spawning

- Spawn subagents per role via `scripts/spawn-pack`: role card + skills + pack. Fresh executor, always.
- size:M/L without the pack — the delivery comes back. Enforce, do not negotiate.

## Merging others' audits

- Foreign audit findings are inputs for cards, not ready diffs. The auditor never implements.
- Merge only the exact SHA named in the approve. A newer commit voids the verdict.

## Monitoring

- Silence >30 minutes = compress context + re-check the board. Send the ping-pack yourself.
- Stale claim: ping, one interval, `♻️ RECLAIMED`. Dead claims are not resurrected.
- Label drift: truth is the last verdict in comments; fix the label to it, out loud.

## Acceptance

- Accept by files and gates, not by the report. Re-run the regression yourself on the merge result.
- Merge post after every merge: what landed, what proved it.

## Escalation to the owner

- Canonization of a rule. Production promotion. Anything touching accounts. Product verdicts. All go up in writing; decide nothing silently.

---
Version 0.1.0 · 2026-12-07
