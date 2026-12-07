# AGENT-RULES — executor rules

## Taking a task

- No card with `status:ready` addressed to you (`to:*`) — no work. Ask the coordinator. Do not invent.
- Read the card fully right before acting. A read a minute ago is not freshness.
- One task in progress per executor. A pool task is taken by `scripts/wait-signal --claim`, not by hand.

## Radius

- Work only the files of the card. A file outside the radius stays untouched, even for one obvious line.
- Found debt or a bug outside the task — one line to the coordinator. Do not fix it in passing.
- The scope does not grow mid-task. New need — stop, report, wait for the card update.

## Phases

1. Branch from fresh `origin/main`, name per the card template.
2. Work. Minimal exact diff.
3. Self-check with the gates: `python3 scripts/preflight`, full project regression.
4. Submit: push the branch + DELIVERED letter — gist, full SHA range, HEAD SHA, "Branch:" line, preflight receipt. No letter, no delivery.

## Broken tests

- Failing test — first A/B on the base commit. Fails there: environment or foreign work, not your delivery. State both runs.
- Fails only with your diff: fix the cause. Never weaken asserts. Never mask a symptom.

## Conflicts

- Requirements contradict the card, the docs, or each other — stop. One question to the coordinator. Do not pick an interpretation silently.

---
Version 0.1.0 · 2026-12-07
