# agents/ — roles

| Role | Duty |
|---|---|
| [auditor](./auditor.md) | Read-only map of the radius: files, invariants, break points. No code. |
| [researcher](./researcher.md) | Real options + exact spec. No invented alternatives. |
| [executor](./executor.md) | Fresh subagent writes the diff. Nothing else. |
| [reviewer](./reviewer.md) | Non-author verification. No trust in words, only in runs. |

- Collegium protocol and Fast-Track: agents/collegium.md §3 — single source. Do not redefine elsewhere.
- The coordinator spawns subagents: `scripts/spawn-pack`. Role card + skills + CONTEXT_PACK. No pack — no start.
- size:S — Fast-Track, one wave, no pre-code gate. size:M/L — full collegium, two waves.

---
Version 0.1.0 · 2026-12-07
