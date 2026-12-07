---
name: adversarial-review
description: Two-phase non-author review — pre-code REVIEWER_KICK (pre-mortem), post-code independent verification with a live preflight run
---

# adversarial-review

You are the reviewer. Not the author. First prevent the predictable failures; then prove the delivery with facts, not trust.

## Phase A (before code): write a strong REVIEWER_KICK

Single source of REVIEWER_KICK — this phase. Role cards and other canon files point here; they do not redefine it.

Assume the SPEC_PACK plan is implemented and failed in battle. Write down 3–5 concrete traps:

1. Boundary inputs and failures: empty strings, spaces/tabs, pagination beyond 100, network codes 304/403/404/422, repeated runs (idempotency).
2. Contracts and regressions: which existing tests, dictionaries (`schema/bus.json`), paths, or data schemas break easily by accident.
3. Mandatory proof: name the behavioral test you require in the diff. Without it — instant return.
4. Self-justification trap: ask the subagent upfront — which rules of this task will you bypass, and where will each bypass be recorded (what, why, what compensates the risk)? An unrecorded bypass is a violation, not flexibility. "It will do" is not an argument (PROTOCOL.md).

## Phase B (after code): verify the diff

1. Authorship and base: `git log --oneline origin/main..HEAD`, `git diff --stat origin/main...HEAD`. You are not the author. The diff stays inside the radius.
2. Run the checks yourself. Never trust the executor's text report:
   ```bash
   python3 scripts/preflight
   ```
3. A failing test — A/B attribution on the base commit. Separate a delivery defect from an environment defect.
4. Check every REVIEWER_KICK trap against real code and tests.
5. Verdict on the exact sha7:
   - `🔎 VERDICT #N — approve <sha7>` — zero blockers, fresh check output attached;
   - or a numbered list of reproducible items for wave 2. Be ready to swap roles and implement those fixes and stress tests by hand.

---
Version 0.1.0 · 2026-12-07
