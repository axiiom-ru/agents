# HARNESS — project contour (7 phases, gates, Task Card, REGISTRY)
> The reference contour for a single project: from idea to release. Version: 4.2 (canonized).


## Agent rules

General rules: <address of the rules canon — the coordinator substitutes it at adoption>.

The rules take priority over harness for how tasks are executed. Harness defines the contour (phases, gates, Sign-off); the rules define how an agent works inside the contour. On conflict — the coordinator decides, the owner confirms.

Custom rule sets from the project's local rules folder are referenced in the Task Card (§3, field `Agent rules`).

---

## 0. Contour (7 phases)

**Idea → Requirements → Research+Estimate+Decomposition → Documentation → Development → Demo → Release**

Moving to the next phase — only after the coordinator's Sign-off. Without Sign-off the next stage does not start.

| Stage | Name | Gate | Who accepts |
|------|----------|------|---------------|
| 0 | Idea and initiation | G-0 | Owner confirms in writing |
| 1 | Requirements (PRD + User Stories + AC) | G-1 | Coordinator |
| 2 | Research + Estimate + Decomposition | G-1.5 | Coordinator |
| 3 | Documentation (Tech Spec + API Spec + UX Flows) | G-2 | Coordinator (owner optional) |
| 4 | Development (in waves) | G-3 | Coordinator |
| 5 | Demo (staging) | G-4 | Coordinator + demonstration to the owner |
| 6 | Release + post-mortem | G-5 | Owner gives the "go" |

---

## 1. Subagent roles

| # | Role | Required artifacts |
|---|------|------------------------|
| 1 | Product analyst | PRD, User Stories, Acceptance Criteria |
| 2 | Researcher | Research memo, gap matrix, recommendations |
| 3 | Architect | Tech spec, DB schema, API specification, diagrams |
| 4 | Backend developer | Code, migrations, unit tests, API documentation |
| 5 | Frontend developer | Code, components, pages, build artifacts |
| 6 | QA / Auditor | Audit reports, acceptance checklists, bug reports |
| 7 | DevOps | Stand, deploy configs, deployment runbook |
| 8 | Release manager | Readiness report, release plan, post-mortem |

No artifacts — the task is not closed.

**Agent assignment** (recorded for each subagent role):
- Which tools and data it can access
- What output format is expected (this is the handoff contract)
- What to do when the task cannot be completed (escalation §5)

---

## 2. Phases and gates

```
Stage 0. Idea and initiation  → G-0 (owner confirms in writing)
Stage 1. Requirements        → G-1 (coordinator)
Stage 2. Research+Estimate     → G-1.5 (coordinator)
Stage 3. Documentation      → G-2 (coordinator, owner optional)
Stage 4. Development        → G-3 (coordinator)
Stage 5. Demo              → G-4 (coordinator + demo to the owner)
Stage 6. Release             → G-5 (owner gives the "go")
```

### Stage 0. Idea and initiation
1. The coordinator receives the idea from the owner.
2. The analyst formulates: what we build, for whom, what problem, success criterion.
3. Output: an "Idea and initiation" memo (1–2 pages).
4. G-0: the owner confirms in writing that the idea is understood correctly. Without confirmation — no work starts.

### Stage 1. Requirements
1. The analyst writes the PRD: user stories, roles, requirements, Acceptance Criteria.
2. Output: `PRD-<project>-<date>.md`.
3. Gate G-1: every story has measurable Acceptance Criteria. Acceptance without criteria — forbidden.

### Stage 2. Research + Estimate + Decomposition
1. The researcher looks for analogues, practices, metrics, risks.
2. The architect estimates complexity (S/M/L/XL), decomposes into tasks, identifies dependencies.
3. Output: `RESEARCH-<project>.md`, `ESTIMATE-<project>.md`, `DECOMPOSITION-<project>.md`.
4. Gate G-1.5: every task has an estimate, an owner (a subagent role), dependencies, a readiness criterion. Without a readiness criterion it is not accepted into development.

### Stage 3. Documentation
1. The architect writes the Tech Spec: DB schema, API contracts, diagrams, integrations.
2. The analyst refines UX requirements, screens, user flows.
3. Output: `TECH-SPEC-<project>.md`, `API-SPEC-<project>.md`, `UX-FLOWS-<project>.md`.
4. Gate G-2: the documentation is sufficient for development without asking the owner. Otherwise — back for rework.

### Stage 4. Development
1. The coordinator assigns tasks to subagents by role (§1).
2. Each subagent writes code, tests, documentation. **Code without tests — not accepted.**
3. Checkpoints at least once every 2–3 days.
4. Output: code, tests, commits to a branch.
5. Gate G-3: all tasks closed, tests green, no regressions. A regression is a blocking gate.

### Stage 5. Demo
1. QA / Auditor verifies against the Acceptance Criteria.
2. The coordinator brings up staging.
3. Demo to the owner: scenarios from the PRD shown in fact.
4. Output: `DEMO-REPORT-<project>.md`, readiness report.
5. Gate G-4: the owner confirms it matches expectations.

### Stage 6. Release and post-mortem
1. DevOps deploys to production (after the owner's "go" at G-5).
2. The coordinator writes the post-mortem: what worked, what did not, what to improve.
3. Output: `RELEASE-REPORT-<project>.md`, `POSTMORTEM-<project>.md`.
4. Gate G-5: code in production, monitoring stable, the owner signed the acceptance act.

---

## 3. Protocol for working with subagents

The coordinator hires subagents and assigns tasks by Task Card.

### Task Card (mandatory for every task)

```
Task name: <short name>
Subagent role: <e.g. Backend developer>
Phase: <0–6>
Goal: <one sentence, what the output must be>
Input: <links to previous artifacts>
Output artifacts: <list of files/documents>
Acceptance criteria: <list, each criterion measurable>
Deadline: <date/time>
execution_timeout_minutes: <max time, after which the task is stalled>
token_budget_tokens: <token limit, above which — over_budget>
rework_expected: <expected rework ratio 0.0–1.0>
rework_actual: <filled at completion: fix tokens ÷ new-development tokens>
Dependencies: <which subagent tasks must be done earlier>
Constraints: <what must not be done, which constants are immutable>
Commit branch: <project branch prefix>/<project>-<phase>-<role>-<task>
Agent rules: <link to a rule set from the rules canon or the project's local rules folder>
```

### Coordinator's process
1. Writes the Task Card. Without a Task Card — a subagent does not start.
2. Tracks execution (checkpoints at least once every 2–3 days).
3. Checks the artifact against the acceptance criteria.
4. Fails — returns for rework. A second failure — escalation (§5).
5. Passes — Sign-off in REGISTRY.md, the artifact moves to the next stage.

### Subagent interaction rules (no exceptions)
1. **Context isolation.** A subagent starts with a clean context: only the Task Card and links to input artifacts.
2. **Parent reads child results.** A subagent does not edit another subagent's files. All results go through the coordinator.
3. **Single response principle.** Only the coordinator talks to the owner. Subagents never write to the owner directly.
4. **No direct reply.** In the Task Card: "Return results to the coordinator only".
5. **Timeouts.** `execution_timeout_minutes` — after expiry the task is `stalled`.
6. **Recursion limit.** A subagent does not spawn its own subagents. Depth — 1.
7. **No shared mutable state.** Two subagents never edit one file at the same time. The coordinator does the fan-in merge.
8. **Validation.** A subagent is done only after checking its artifacts against the acceptance criteria.
9. **Graceful degradation.** One subagent fails — the stage continues with partial results, the failed task goes into the REGISTRY.
10. **The agent rules take priority over harness** for how work is executed, but not for the contour and gates.

### Structured handoff (passing work between subagents)
Every handoff of results from one subagent to another (via the coordinator) must contain:
- **Task definition** — what the receiving subagent must do, in exact terms
- **Relevant context** — what the sender found, decided, or produced
- **Output format** — in what form the receiving subagent returns the result
- **Procedure when completion is impossible** — what to do when the task cannot be done (escalation §5)
- **Confidence** — HIGH | MEDIUM | LOW
- **Flags** — NEEDS_REVIEW, PARTIAL_RESULT, BLOCKED (if applicable)
- **Artifacts** — links to the created files

### Checkpoint system
The coordinator saves a checkpoint to disk after every completed stage (file, commit, artifact link). After an interruption, work resumes from the last checkpoint, not from the start.

### Observability handoffs
Every handoff between agents is instrumented: who sent, to whom, when, with what result, with which flags. The log lives in the project journal `<project journal>/HANDOFFS.md` (the path is set by the project overlay).

---

## 4. Artifact registry (REGISTRY.md)

The coordinator maintains `artifacts/REGISTRY.md`:

| # | Artifact | File | Status | Owner | Ready date | Sign-off | Autonomy | Idempotency key | Token budget | Tokens spent | Rework ratio |
|---|----------|------|--------|----------|-----------------|----------|-----------|-----------------|---------------|-----------------|-------------------|
| 1 | Initiation memo | `artifacts/01-idea-memo.md` | ⏳ | Coordinator | | | owner | — | — | — | — |
| 2 | PRD | `artifacts/02-prd.md` | ⏳ | Analyst | | | owner | — | — | — | — |
| 3 | Research | `artifacts/03-research.md` | ⏳ | Researcher | | | research | — | — | — | — |
| 4 | Estimate and decomposition | `artifacts/04-estimate-decomp.md` | ⏳ | Architect | | | architect | — | — | — | — |
| 5 | Technical specification | `artifacts/05-tech-spec.md` | ⏳ | Architect | | | architect | — | — | — | — |
| 6 | Code (branch) | `git branch <prefix>/...` | ⏳ | Developers | | | dev | `<prefix>-<project>-<phase>` | `<N>` | `<N>` | `<0.0–N>` |
| 7 | Audit report | `artifacts/07-audit-report.md` | ⏳ | QA / Auditor | | | qa | — | — | — | — |
| 8 | Demo report | `artifacts/08-demo-report.md` | ⏳ | Coordinator | | | coordinator | — | — | — | — |
| 9 | Release report | `artifacts/09-release-report.md` | ⏳ | Release manager | | | owner | — | — | — | — |
| 10 | Post-mortem | `artifacts/10-postmortem.md` | ⏳ | Coordinator | | | coordinator | — | — | — | — |

Statuses: `✅ done` / `❌ failed` / `⏸️ blocked` / `🚫 cancelled` / `⏳ in progress`

Rework ratio = fix tokens ÷ new-development tokens.
- > 1.0 — the task needs the coordinator's decision.
- > 2.0 — the task is suspended, escalation to the owner.

---

## 5. Escalation and rollback

### Escalation to the owner
The coordinator escalates when:
1. A subagent failed after 2 rework attempts.
2. A task exceeded `execution_timeout_minutes` and the coordinator cannot resolve it.
3. A regression of existing functionality cannot be fixed within the stage.
4. An architectural decision contradicts the §7 constants.
5. The §7 constants must change, or HARNESS must be deviated from.
6. The rework ratio > 2.0 (§4).
7. A documentation gap (§9): not enough data to continue; requirements or architecture must change.

### Stage rollback
If Stage 4 or 5 fails:
1. All changes roll back to the last green commit.
2. The stage artifacts in the REGISTRY → `❌ failed` with a reason.
3. The coordinator drafts a fix plan, agrees it with the owner.
4. A re-run — only after the owner's Sign-off.

### Documentation rollback
If, at Stages 4–5, the documentation of Stages 1–3 turns out insufficient or wrong:
1. Development pauses; the stage's tasks → `⏸️ blocked`.
2. The coordinator returns the artifact to Stage 1, 2, or 3 with a list of gaps.
3. The stage runs again with the coordinator's Sign-off.
4. Development resumes.

### Backpressure
When an error or mismatch is found at any stage — the work flow stops. The error is not passed further along the contour. The fix is mandatory before continuing.

---

## 6. Gates and the owner's role

| Gate | When | Owner | Agent |
|------|-------|----------|-------|
| G-0. Initiation | After Stage 0 | Confirms in writing | Initiation memo |
| G-1. Requirements | After Stage 1 | — | PRD, Acceptance Criteria |
| G-1.5. Cross-phase readability | Before Stage 4 | — | All artifacts `✅ done`, no `❌ failed` without resolutions, §9 findings handled |
| G-2. Documentation | After Stage 3 | (optionally) approves the Tech Spec | Tech Spec, API Spec, UX Flows |
| G-3. Development | After Stage 4 | — | All tasks closed, tests green, no regressions |
| G-4. Demo | After Stage 5 | Confirms it matches expectations | Demo, report |
| G-5. Release | After Stage 6 | "go" to production, or a block | Release, awaiting confirmation |

All other decisions — the agent makes on its own within the §7 constants.

Token control (formerly G-5) — an operational checkpoint for the coordinator after every subagent task, recorded in the REGISTRY; it is not an owner gate.

### Hotfix (after release)
A critical bug after release:
1. A separate branch `<prefix>/hotfix-<description>` is created.
2. The coordinator hires a subagent (usually the one who wrote the code).
3. The fix goes through Stage 4 (development) → Stage 5 (demo) → Stage 6 (release).
4. The owner confirms the hotfix before deploying to production.

---

## 7. Immutable project constants (§7)

The coordinator fills them before Stage 1. Agents do not violate them without the owner's consent. A deviation is recorded in `<project journal>/FINDINGS.md` (F-NNN; the path is set by the project overlay).

| ID | Constant | Value | Source |
|----|-----------|----------|----------|
| K-01 | Project domain | — | Owner |
| K-02 | Account/instance | — | Owner |
| K-03 | Authentication | — | Owner |
| K-04 | Fee | — | Owner |
| K-05 | Stack | — | Owner |
| K-06 | Budget/resources | Person-hours / calendar | Owner |
| K-07 | MVP deadline | Date | Owner |
| K-08 | Legal block | Needed before first payouts / not needed | Owner |

---

## 8. Integration with the rules canon

**Priority of rules:**
1. The agent rules take priority over harness for how a task is executed.
2. Harness takes priority over the rules for the contour, gates, and Sign-off.
3. The §7 constants take priority over both.
4. The owner decides on any conflict.

**Subagent obligations:**
- Does not deviate from the agent rules without the coordinator's consent.
- Carries the process to the end — does not stop halfway, does not skip stages or gates.
- Picks optimal paths within the rules and harness, without shrinking the volume of checks and tests.
- On a conflict between the rules and the §7 constants — the coordinator decides, the owner confirms.

The `Agent rules` field of the Task Card holds a link to a file from the rules canon or the project's local rules folder. If there is no rule set — the field stays empty, and the subagent follows harness only.

---

## 9. Handling findings and enriching documentation (before every gate)

Before moving to each phase, the coordinator and subagents process all findings. Goal: the subagent and the coordinator have sufficient data and documentation at the next stage.

### What counts as a finding
- A contradiction between the PRD and the Tech Spec
- A missing scenario not covered by the Acceptance Criteria
- A new dependency discovered during development
- A regression of existing functionality
- A proposed change to the §7 constants
- A documentation gap that blocks a subagent from starting
- A conflict between the agent rules and harness

### Findings Review process
Before every gate (G-0, G-1, G-1.5, G-2, G-3, G-4, G-5):
1. **Collect.** All findings are written to `<project journal>/FINDINGS.md` (F-NNN) with description, impact, and proposed resolution.
2. **Process.** The coordinator handles every finding. Resolution: `resolved` / `accepted` / `deferred` / `escalated`.
3. **Enrich.** Findings `resolved` or `accepted` → update the PRD, Tech Spec, API Spec, UX Flows, §7 constants. The coordinator signs off again.
4. **Block.** Findings `deferred` that block continuation — moving to the next phase is forbidden until they are resolved.

### The "insufficient data" rule
If a subagent or the coordinator determines that data/documentation is insufficient to continue:
1. Work pauses (the task `⏸️ blocked`).
2. The coordinator lists what is missing, naming the artifact to enrich.
3. The artifact returns to Stage 1, 2, or 3 for rework.
4. After the update — the coordinator's Sign-off again.
5. Work resumes.

### Blocking the transition
If unresolved findings (without `resolved` or `accepted`) exceed 5 — the transition to the next phase is blocked until the count drops to 3 or fewer.

---

## 10. Operating principles (immutable, no exceptions)

1. **An agent writes no code without the owner's explicit "go" for code.**
2. **Every decision not covered by the §7 constants is recorded in `<project journal>/FINDINGS.md` (F-NNN)** before implementation.
3. **The owner is involved only at gates G-0, G-4, G-5** (plus the legal verdict before first payouts).
4. **Every artifact has an owner and a ready date** in REGISTRY.md.
5. **A staging demo is mandatory** before any production release.
6. **A regression of existing functionality = a blocking gate.**
7. **Context isolation and structured handoff.** Subagents work with a clean context: only the Task Card and artifact links. Results pass through the coordinator.
8. **Generation is separated from evaluation.** The subagent who wrote the code does not review it. The review — another subagent (QA/Auditor) or the coordinator.
9. **Cross-harness review.** Code is reviewed by an agent of a different environment/stack or on a different harness.
10. **Timeouts and graceful degradation.** Every task has a timeout. If one subagent fails — the stage continues with partial results.
11. **Recursion is bounded.** A subagent does not spawn its own subagents. Depth — 1.
12. **Branch convention:** `<project branch prefix>/<project>-<phase>-<role>-<task>` (the prefix is an overlay field, no agent or platform names).
13. **Code without tests is not accepted.** Every development task includes unit tests.
14. **Sign-off = the coordinator's written confirmation in REGISTRY.md.** Verbal consent does not count.
15. **Token accounting.** Every task has a `token_budget_tokens`. The coordinator records `token_spent` in the REGISTRY. Exceeding it without the coordinator's decision is a violation.
16. **Rework control.** A rework ratio > 1.0 — the coordinator revisits the approach. > 2.0 — the task is suspended, escalation to the owner. Before new code — check for analogous existing code in the repository.
17. **Tokens and rework go into the post-mortem.**
18. **Documentation is enriched before every gate.** Without processing findings (§9), moving to the next phase is forbidden.
19. **The agent rules take priority over harness for how work is executed, but not for the contour and gates.**
20. **Evidence-gated phases.** A phase is not complete without linked evidence: research, tests, reviews, artifacts — traceable to each other. Traceability gaps are registered as findings (§9).
21. **Backpressure.** An error at any stage stops the work flow. The fix is mandatory before continuing.


---

## 11. Mapping to the agents/ canon (adaptation at adoption)

Harness is a **project overlay** on the canon (ADR-0003), not a replacement for its documents:

| Harness concept | Equivalent in the agents/ canon | Docking rule |
|---|---|---|
| Task Card (§3) | CONTEXT_PACK from `scripts/spawn-pack` + the issue card on the board | The coordinator assembles subagent packs via `spawn-pack`; Task Card fields (timeout, token budget, rework) go into the issue brief — no duplicate cards |
| REGISTRY.md (§4) | BOARD.md + issues + labels (`schema/bus.json`) | The canonical source of statuses is labels on issues (owner decision №4); the REGISTRY is allowed only as a local artifact journal of the project |
| Sign-off of gates G-0…G-5 (§0, §6) | WORKFLOW gates (`GATE OPEN`, `🔎 VERDICT`, delivery letters in MAIL.md) | A harness gate is accepted by the coordinator in the issue with canon markers; a verbal sign-off does not count — matches §10.14 |
| Collegium/waves | `agents/` (auditor, researcher, executor, reviewer), 2 waves with a role swap | §10.8 "generation ≠ evaluation" and §10.9 cross-review are already canonized; subagents are hired per [collegium.md](../../agents/collegium.md) §3 |
| Findings (§9, `canon/FINDINGS.md`) | DEBT.md + issues | Project findings are registered as issues; FINDINGS.md is an allowed local list with links to issues |
| Branches `<prefix>/<project>-<phase>-<role>-<task>` (§10.12) | `work/NN-*` / `ext/NN-*` from a fresh `main` | The harness branch prefix is a project overlay field (`project.json`/`PROJECT.md`, ADR-0003); embedding agent/platform names into the canon is forbidden; the preflight gate `board_link` is mandatory in the harness contour too |
| "No code without the owner's go" (§10.1) | Fast-Track for `size:S` without a `GATE OPEN` pause | For harness projects the "go" = the confirmed G-0 of the contour (the owner confirmed the idea in writing); inside the contour the canon tiers S/M/L apply as-is |
| Timeouts, token budget, rework (§3, §4) | Coordinator monitoring (COORDINATOR_RULES §4–5) | Harness metrics are kept by the coordinator in the REGISTRY; rework > 2.0 escalation → a question to the owner on the board |

### Conflicts resolved in favor of the canon

1. **Accounts.** Nothing in the harness contour requires signing into the owner's accounts
   (the owner's accounts are sacrosanct) — deploy/release is prepared by the DevOps subagent as an artifact,
   and the action is performed by the owner.
2. **Identity and lock.** Commits in the harness contour go under `agent-<role>` (the gate of the identity incident);
   a merge into `main` — only after the owner releases the lock.
3. **Progressive loading.** An agent reads harness only when it is referenced in its
   Task Card / CONTEXT_PACK (the `Agent rules` field), not in full by default.
