# MEMORY — project memory

**Who reads this:** an agent saving or searching knowledge; the coordinator during hygiene.
**Delivery:** referenced from `AGENTS.md` (three directions); checked by the machine
(`scripts/memory-lint` once the canon is transplanted into agents/).

## Three layers

| Layer | What lives there | Rule |
|---|---|---|
| `canon/` | standing precepts: how to work with the owner, delivery, domain models | edit only when touching the topic |
| `active/` | live contours: 1 file = 1 contour ("the payments contour", "courier radii rules") | state changed → file rewritten |
| `archive/` | journal and retired material, dated | do not open; grep only when needed |

## The index (`MEMORY.md`)

- One line per memory: `- [Title](file.md) — a memory hook of ≤200 chars`, newest-first.
- Budget: ≤40 lines / ≤8 000 characters (system cap: 200 lines / 25 000 —
  trimmed with a WARNING at injection).
- Moving a file = update its line in the same action (no slug registry:
  fail to update — the file is silently lost).
- Events and statuses ("delivered", "verdict", "deploy") do not go into the index:
  an event → `archive/`; only a standing precept enters the index.

## How to write

1. grep the topic/file: a line already exists → update it and the file, do not create a duplicate.
2. New file: frontmatter `name` / `description` / `metadata.type`
   (user, feedback, project, reference); for feedback — mandatory
   **Why:** and **How to apply:**.
3. Put the file in the layer matching its lifetime; prepend its line to the index; linter:
   `python3 scripts/memory-lint`.

## What goes where

See [ARCHIVE-MAP.md](./ARCHIVE-MAP.md): canon archive, memory archive,
issue journal, superseded decisions.
