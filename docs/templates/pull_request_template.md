# PR: <what was done, one sentence>

<!-- Install: the project layer copies this file to `.github/pull_request_template.md`
     of the project repo root without editing the fields; concrete regression
     commands live in the project rules, not here. -->

The only issue link is the canonical `Issue: #<N>` in the Delivery section below
(BOARD rules; no autoclose before acceptance).

## Delivery

- Issue: #<N> · commit range: `<base>..<head>`
- Head commit of this PR: `<full SHA>` — the review verdict is valid for this commit only;
  any new commit on the branch voids the approve.
- What was done and why: <per the card, without retelling the whole diff>
- What was deliberately NOT done: <delivery boundaries>

## Checks (evidence, not promises)

- [ ] Full project check list ran; result: <commands and per-item outcome>
- [ ] Nothing red / red listed in the issue with a reason: <...>
- [ ] Radius only: foreign and frozen zones untouched
- [ ] Memory updated if the change touched stored knowledge (index line included)

## For the reviewer (non-author)

- [ ] Diff checked against the card criteria item by item
- [ ] Verdict in the issue names the exact head SHA: `🔎 VERDICT #N — approve <sha7>` or a rework list
- [ ] Merge happens on exactly this SHA

---
Version 0.1.0 · 2026-12-07
