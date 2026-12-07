# skills/ — catalog

4 process skills in the sterile core. Progressive disclosure: name + description always load; the body loads when the skill is issued or triggered. Load nothing else.

| Skill | Context | For |
|---|---|---|
| [subagent-collegium](./subagent-collegium/SKILL.md) | size:M/L assembly, waves, role swap | Coordinator |
| [clean-execution](./clean-execution/SKILL.md) | Any code/script/config/docs change | Executor (always fresh) |
| [adversarial-review](./adversarial-review/SKILL.md) | REVIEWER_KICK before code, verification after | Reviewer (non-author) |
| [bus-delivery](./bus-delivery/SKILL.md) | Claim, waiting, DELIVERED letter | Any submitting node |

## Rules

- Edit only in skills/. Mirrors (.claude/, .agents/) are generated — when the machine is attached (`scripts/install-skills`; `--check` catches drift).
- Domain skills (security audit, migration, deploy, design...) are added per project overlay, not in the sterile core.
- Skill body ≤50 lines. A rule that does not fit — split the skill or cut the rule. No prose.

---
Version 0.1.0 · 2026-12-07
