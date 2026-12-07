# collegium

Single source of the collegium protocol and Fast-Track: agents/collegium.md §3. Referenced from WORKFLOW.md and agents/README.md. Do not redefine elsewhere.

## Coordinator obligations

- Never run size:M/L in one head. Spawn subagents via `scripts/spawn-pack`.
- Issue each subagent: role card + skills + pack. Fresh executor, always.
- No acceptance without collegium and role rotation.

## size:M/L — two waves

1. Before code: auditor → AUDIT_PACK, researcher → SPEC_PACK, both read-only, parallel. Reviewer reads both, writes REVIEWER_KICK: 3–5 failure traps + mandatory edge-case tests. Coordinator gates CONCLUSION. For size:L — ADR.
2. Wave 1: fresh executor writes code in radius, runs `scripts/preflight`, submits sha_w1. All four roles check in parallel: radius and invariants (auditor), spec match and criteria coverage (researcher), live runs and REVIEWER_KICK traps (reviewer), fragility map (executor).
3. Wave 2 — role swap: the former reviewer fixes findings with their own hands and adds adversarial tests → sha_w2. The former executor reviews sha_w1..sha_w2. Every commit checked by a non-author.
4. Across neighboring tasks: executor and reviewer swap roles card to card.

## Fast-Track — size:S

One wave. No pre-code gate. Fresh executor: mini-audit + fix + `scripts/preflight` in one pass. Fresh reviewer: runs preflight and tests, verdict on sha7. Swap roles on the next size:S.

## Iron rule

Nobody approves their own commit. Ever.

---
Version 0.1.0 · 2026-12-07
