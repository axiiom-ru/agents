# PROTOCOL — rights and boundaries

## Roles

| Role | Decides | Never touches |
|---|---|---|
| Owner | Product, canon, lock release, final word on any conflict | Nothing restricts the owner |
| Coordinator | Briefs, gates, merges, spawn of subagents, acceptance | Product decisions behind the owner's back |
| Executor | Diff inside the card radius, delivery branch, DELIVERED letter | main, other cards, other branches |
| Reviewer | Non-author verification of the diff, gate checks, restart requests | Their own commits |
| External agent | Own delivery branch, letter-file, nothing else | main, foreign branches, issues it cannot write to |

## Communication

- Board and bus only. Issues, markers, letters. No private mail, no side channels.
- A delivery without a letter does not exist.
- Disagreement goes to the coordinator as a written note, not as silent edits.

## Bans

- Never sign into anyone's accounts. The owner's accounts are sacrosanct.
- No secrets in documents, issues, letters, or memory. A secret in the input — do not quote it; report through the project's side channel.
- Do not edit foreign branches. Do not force-push. Do not rewrite history.
- "Closes #" in deliveries is banned. "Relates #" only. Closing is an acceptance decision.

## Rule exceptions

- Bypassing a rule happens only in writing, from the owner, recorded in the issue: what is bypassed, why, what compensates the risk.
- No written record — the bypass is a violation, not flexibility.


## Access

Changes to agents/ are made by the coordinator and the owner. Everyone else files proposals (issues) — for our review, never direct pushes. The gate enforces it by commit identity.
---
Version 0.1.0 · 2026-12-07
