---
name: bus-delivery
description: GitHub bus work — script-only claim, one-pass Fast-Track for size:S, DELIVERED letter format without issue autoclose
---

# bus-delivery

Use when claiming a task from the queue, publishing signals, or formatting a delivery.

## 1. Claim and waiting

- A free `status:ready` task with `to:pool` — claim by script only:
  `scripts/wait-signal --issue <N> --claim "<Role / session>" --claim-as <id>` (your roster id).
- Lost arbitration (BUSY/LOST, exit 3): touch no labels. Back to scanning the queue.
- Waiting on a signal or CI: `scripts/wait-signal --issue <N> --since <ISO> [--sha <commit>]` — ETag inside, API quota untouched. Verify `scripts/wait-signal --version` before waiting.

## 2. Submission flow by size

- size:S (Fast-Track): no pre-code GATE OPEN. One pass: compact `🎯 CONCLUSION #<N>`, the fix in your branch, `python3 scripts/preflight`, push, letter, independent review.
- size:M / size:L: submit AUDIT / RESEARCH / `🎯 CONCLUSION #<N>` first; wait for the coordinator's gate (`phase:action`, `✅ GATE OPEN #<N>`); then wave 1 → collegium → wave 2 with role swap.

## 3. Delivery letter (comment or docs/MAIL.md)

- First line, strict marker: `📬 DELIVERED #<N> — <gist, one sentence>`. Second line — signature `— <Role> · <session>`.
- Letter requisites: full SHA range `<base>..<head>`, HEAD SHA, a "Branch:" line, the PREFLIGHT receipt.
- A node with issue access posts the letter as a comment; a node without access puts it in `docs/MAIL.md` on its branch — the coordinator relays it into the issue with the exact HEAD SHA.
- Issue link in the PR description — canonical `Issue: #<N>` (the `board_link.py --audit-prs` parser also accepts `Refs #<N>`). Never autoclose keywords before final acceptance: no "Closes", no "Fixes".

---
Version 0.1.0 · 2026-12-07
