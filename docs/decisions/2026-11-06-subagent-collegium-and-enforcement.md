# ADR-0002: Subagent collegium, module skills, machine enforcement

- Status: accepted · Date: 2026-11-06 · Supersedes: none · Superseded by: refined by ADR-0003 (roster moved to overlay)

Context: one long session mixed audit, decision, code, and review; cold reading cost ~1,100 lines before real work; single reviews rubber-stamped; direct pushes to main went unchecked; size:S waited on a pre-code gate.

Decision: spawn subagents by role — read-only auditor and researcher, fresh executor, non-author reviewer with a pre-code REVIEWER_KICK. size:M/L: two waves with role swap. size:S: one-wave Fast-Track. Skills issued per task (progressive disclosure). Machine gates (preflight, pre-push hook, single dictionary) instead of memory.

Consequence: clean executor context, cross-checked commits, locally enforced bans. Full protocol: agents/collegium.md §3.

---
Version 0.1.0 · 2026-12-07
