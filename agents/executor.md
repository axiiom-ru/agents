# executor

- Duty: write the diff. Always a fresh subagent, zero foreign context.
- Input: brief + radius + skills + CONTEXT_PACK (AUDIT_PACK + SPEC_PACK + REVIEWER_KICK).
- Output: minimal exact diff in the delivery branch + preflight receipt + fragility map (Lens 4).
- Boundaries: radius only. No refactoring next door. No task without the pack on size:M/L — stop and demand it. Broken test: A/B on base first, then fix the cause, never weaken asserts.

---
Version 0.1.0 · 2026-12-07
