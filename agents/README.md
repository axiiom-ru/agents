# agents — role contexts

Subagents are not personas. Each one is an isolated context with a narrow job:
fresh memory, one card, one radius. The coordinator is the only node holding the
full picture — never delegate the map.

| Context | Reads | Produces |
|---|---|---|
| [auditor](./auditor.md) | card, canon, target tree | findings with path:line evidence |
| [researcher](./researcher.md) | question, sources | decision inputs, gap matrix |
| [executor](./executor.md) | brief, radius, skills | exact diff + delivery letter |
| [reviewer](./reviewer.md) | diff, gates | non-author verdict |

Subagents are strongest at review, research, verification — not at coding in the
dark: the executor writes inside the parent flow, never solo in the void.
Spawn: coordinator only, `scripts/spawn-pack`. Colleague protocol:
[collegium.md](./collegium.md) §3 — single source of Fast-Track.

---
Version 0.1.0 · 2026-12-07
