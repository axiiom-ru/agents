# ADR-0003: Sterile portable core and project overlay

- Status: accepted · Date: 2026-11-11 · Supersedes: refines ADR-0002 · Superseded by: none

Context: the canon and its scripts carried embedded names of subagents, platforms, and one stand's slots. Every new project inherited a foreign roster; the purity checker could not run as a gate.

Decision: the core keeps only universal roles (`to:owner`, `to:coordinator`, `to:pool`). Each coordinator copies the sterile canon and defines roster, branch prefixes, regression commands, and frozen zones in the project overlay (`project.json` + `PROJECT.md`). The purity gate (tests/regression.py) runs automatically in preflight.

Consequence: one canon, many projects, zero embedded names in live docs.

---
Version 0.1.0 · 2026-12-07
