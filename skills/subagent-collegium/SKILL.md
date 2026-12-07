---
name: subagent-collegium
description: Coordinator duty — spawn subagents with roles and skills, pre-code reviewer kick, 4-lens collegium, wave 2 role swap
---

# subagent-collegium

Use when running a task as coordinator or producing AUDIT_PACK / SPEC_PACK.

## Coordinator algorithm — no steps skipped

1. Tier by size (`schema/bus.json`):
   - size:S: spawn a duet — fresh executor (`clean-execution,bus-delivery`) → fresh reviewer (`adversarial-review,bus-delivery`). Do not wait for a pre-code GATE OPEN.
   - size:M / size:L: full contour — 4 subagents, 2 waves with role swap (`agents/collegium.md`).
2. Assemble inputs before code (M/L): run auditor (→ AUDIT_PACK) and researcher (→ SPEC_PACK) in parallel. Feed both to the reviewer; require REVIEWER_KICK — 3–5 concrete failure traps + mandatory edge-case tests.
3. Wave 1, fresh executor (clean room): build the pack with `scripts/spawn-pack` (`--auto` or explicit `--skills`). Never hand the executor raw search logs — only the compressed CONTEXT_PACK.
4. Collegium acceptance, 4 lenses in parallel: LENS-AUDIT (radius, invariants), LENS-RESEARCH (spec match, criteria coverage), LENS-REVIEW (live `scripts/preflight` + tests), fragility map from the executor.
5. Wave 2, role swap (executor ↔ reviewer): former reviewer gets the executor role (`--wave 2 --swap-from reviewer`), fixes findings by hand, adds adversarial edge-case tests → sha_w2. Former executor gets the reviewer role (`--wave 2 --swap-from executor`), reviews sha_w1..sha_w2.
6. Check the invariant: no commit in the range approved by its own author.

## Rules

- No size:M/L spawn without the pack — the delivery comes back.
- Role cards: agents/. Skills: only the issued ones.
- Fast-Track single source: agents/collegium.md §3. Do not redefine here.

---
Version 0.1.0 · 2026-12-07
