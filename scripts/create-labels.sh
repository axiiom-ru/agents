#!/usr/bin/env bash
# create-labels.sh — idempotent creation of the core label set.
# Single machine source of the dictionary: schema/bus.json (ADR-0002), checked by
# scripts/preflight (KNOWLEDGE-BASE.md). Change labels only by editing together:
# schema/bus.json, KNOWLEDGE-BASE.md, this script, .github/ISSUE_TEMPLATE/*.yml.
# Usage:  bash scripts/create-labels.sh            (current gh repository)
#         bash scripts/create-labels.sh owner/repo (explicit repository)
set -euo pipefail

REPO="${1:-}"
GH=(gh)
if [[ -n "$REPO" ]]; then GH=(gh --repo "$REPO"); fi

create() { # name color description
  "${GH[@]}" label create "$1" --color "$2" --description "$3" --force >/dev/null
  echo "label: $1"
}

# status:* — where the task is (exactly one)
create "status:inbox"       "C5DEF5" "Created, not processed by the coordinator"
create "status:ready"       "0E8A16" "Brief complete; takeable"
create "status:in-progress" "FBCA04" "Executor is working"
create "status:blocked"     "D93F0B" "Waiting on a dependency or a question answer"
create "status:review"      "6F42C1" "Delivery submitted; under review or acceptance"
create "status:done"        "1D76DB" "Accepted (coordinator after acceptance)"
create "status:rejected"    "B60205" "Returned for rework (counter N/2)"

# phase:* — ARCA phase, size M/L only (exactly one)
create "phase:audit"      "BFE5BF" "ARCA phase: radius audit"
create "phase:research"   "BFD4F2" "ARCA phase: solution options"
create "phase:conclusion" "F9D0C4" "ARCA phase: decision, waits for the coordinator gate"
create "phase:action"     "E11D21" "ARCA phase: gate open, files may change"
create "phase:verify"     "5319E7" "ARCA phase: delivery submitted, review in progress"

# agent:* — which function is needed (exactly one)
for role in coordinator researcher architect coder reviewer qa devops; do
  create "agent:$role" "7057FF" "Task function: $role"
done

# to:* — who exactly performs the next action (exactly one on an open task;
# cleared on done/cancel). The core ships only the universal governance and pool
# roles; concrete to:<id> nodes come from the project overlay roster (project.json).
create "to:owner"       "1F6FEB" "Current addressee: owner"
create "to:coordinator" "1F6FEB" "Current addressee: coordinator"
create "to:pool"        "1F6FEB" "Current addressee: shared pool of free executors, waiting for claim"

# type:* — what it is (exactly one)
create "type:feature"  "A2EEEF" "New functionality"
create "type:bugfix"   "D73A4A" "Fix"
create "type:research" "0075CA" "Research without a code delivery"
create "type:decision" "8A6D3B" "Decision, recorded as an ADR"
create "type:test"     "F9A825" "Testing / level verification"
create "type:docs"     "0B6E99" "Documentation"
create "type:infra"    "434343" "Infrastructure, CI, process files"
create "type:debt"     "795548" "Clearing a recorded debt"
create "type:question" "D876E3" "Blocking or clarifying question on a task"

# size:* — ceremony size (exactly one; set by the coordinator only)
create "size:S" "C2E0C6" "1-2 files, no interface change, one-pass Fast-Track duet"
create "size:M" "FEF2C0" "One module; collegium of 4 subs + wave 2 with a role swap"
create "size:L" "F9C6C6" "Several modules or interfaces; ARCA + ADR + 2 waves with role swap"

# priority:* (exactly one)
create "priority:critical" "B60205" "Priority: critical"
create "priority:high"     "D93F0B" "Priority: high"
create "priority:medium"   "FBCA04" "Priority: medium"
create "priority:low"      "0E8A16" "Priority: low"

# env:* — delivery ceiling (exactly one)
create "env:test"       "7ED3B2" "Delivery ceiling: test level"
create "env:staging"    "F5A623" "Delivery ceiling: staging level"
create "env:production" "E11D21" "Delivery ceiling: production level"

# Flags (open group)
create "external"         "9E7BFF" "The owner starts the executor manually"
create "launch-ready"     "00A6A6" "Launch pack published; waiting for the owner to start"
create "blocked-external" "8B5CF6" "Blocker — an external agent or a manual owner start"
create "needs-human"      "FF7A00" "Needs an owner decision or acceptance"
create "has-pr"           "2B6CB0" "A linked PR exists"

# Optional project node roster from project.json (ADR-0003)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CANON_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
OVERLAY_SCRIPT="$CANON_ROOT/scripts/project_overlay.py"
if [[ -f "$OVERLAY_SCRIPT" ]] && { [[ -n "${AGENT_PROJECT_CONFIG:-}" ]] || [[ -f "$CANON_ROOT/project.json" ]] || { [[ "$(basename "$CANON_ROOT")" == "workflow" ]] && [[ -f "$CANON_ROOT/../project.json" ]]; }; }; then
  while IFS=$'\t' read -r _lbl_name _lbl_color _lbl_desc; do
    [[ -n "$_lbl_name" ]] || continue
    create "$_lbl_name" "$_lbl_color" "$_lbl_desc"
  done < <(python3 "$OVERLAY_SCRIPT" --root "$CANON_ROOT" --emit-labels-tsv)
fi

echo "OK: core label set synchronized (see docs/KNOWLEDGE-BASE.md)."
