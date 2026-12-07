# BOARD

The board is the only accounting. No card — no work, no review, no deploy.

- One card = one task = one issue.
- Every branch ↔ issue. No issue reference — preflight warning; `--strict-board` — error.
- Card states: inbox → ready → in-progress → review → done. rejected = back to the executor, counter N/2.
- Card movement — coordinator only. The executor submits (letter, `⛔ BLOCKED`) and asks. Exception: pool claim via `scripts/wait-signal --claim` — the script moves status and `to:*` itself.
- Status truth: labels on the issue. Board views mirror labels. Drift — coordinator fixes the view, never the label.
- Closing an issue without acceptance — comment with the reason. Mandatory.
- Closed issue keeps no active status labels, no `to:*`.

---
Version 0.1.0 · 2026-12-07
