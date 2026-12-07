#!/usr/bin/env bash
# project-apply.sh — idempotent application of the Projects blueprint to a GitHub Project.
#
# What it does:
#   * aligns the built-in Status field options with the status:* dictionary;
#   * creates missing custom fields and extends single-select options,
#     preserving the IDs of already used options;
#   * creates/updates views: layout, filter, and the order of visible fields.
# What it deliberately does NOT do:
#   * never deletes extra options or cards;
#   * never sets sort/group-by/board columns/roadmap axes — the GitHub GraphQL API
#     does not cover them reliably; manual finishing is listed in the blueprint;
#   * never syncs labels of existing issues into project fields.
#
# Requires an authorization with the `project` scope (or read-only to view the plan):
#   gh auth login --scopes project
# Tokens are never used from or printed to arguments and files.
#
# Usage:
#   scripts/project-apply.sh --owner OWNER --number 7
#   scripts/project-apply.sh --owner OWNER --number 7 --apply
#   scripts/project-apply.sh --owner ORG --number 7 --owner-type organization --apply

set -euo pipefail

OWNER="" NUMBER="" OWNER_TYPE="user" APPLY=0 PROJECT_CFG=""
while [ $# -gt 0 ]; do
  case "$1" in
    --owner) OWNER="${2:-}"; shift 2;;
    --number) NUMBER="${2:-}"; shift 2;;
    --owner-type) OWNER_TYPE="${2:-}"; shift 2;;
    --project-config) PROJECT_CFG="${2:-}"; shift 2;;
    --apply) APPLY=1; shift;;
    -h|--help) sed -n '2,28p' "$0"; exit 0;;
    *) echo "project-apply: unknown argument: $1" >&2; exit 2;;
  esac
done

[ -n "$OWNER" ] || { echo "project-apply: --owner is required" >&2; exit 2; }
case "$NUMBER" in ''|*[!0-9]*) echo "project-apply: --number must be the numeric id from the project URL" >&2; exit 2;; esac
case "$OWNER_TYPE" in user|organization) :;; *) echo "project-apply: --owner-type user|organization" >&2; exit 2;; esac
command -v gh >/dev/null 2>&1 || { echo "project-apply: gh CLI not found" >&2; exit 2; }
command -v jq >/dev/null 2>&1 || { echo "project-apply: jq not found" >&2; exit 2; }
gh auth status >/dev/null 2>&1 || { echo "project-apply: gh not authenticated" >&2; exit 2; }

gql() { # gql QUERY VARIABLES_JSON -> JSON on stdout, non-zero exit on error
  local query="$1" vars="${2:-{\}}" response
  if ! response="$(jq -n --arg q "$query" --argjson v "$vars" '{query:$q,variables:$v}' | gh api graphql --input - 2>&1)"; then
    echo "$response" >&2; return 1
  fi
  if printf '%s' "$response" | jq -e '.errors and (.errors | length > 0)' >/dev/null 2>&1; then
    echo "project-apply: GraphQL returned an error. Common cause: missing project/read:project scope or no access to the project." >&2
    printf '%s\n' "$response" | jq -r '.errors[]?.message' >&2
    return 1
  fi
  printf '%s' "$response"
}

OWNER_FIELD="user"
[ "$OWNER_TYPE" = "organization" ] && OWNER_FIELD="organization"

PROJECT_Q='query($login:String!,$number:Int!){ owner: __OWNER_FIELD__(login:$login){ project: projectV2(number:$number){ id title url } } }'
PROJECT_Q="${PROJECT_Q/__OWNER_FIELD__/$OWNER_FIELD}"
PROJECT_VARS="$(jq -n --arg login "$OWNER" --argjson number "$NUMBER" '{login:$login,number:$number}')"
if ! PROJECT_RESP="$(gql "$PROJECT_Q" "$PROJECT_VARS")"; then
  echo "project-apply: failed to open project $OWNER/$NUMBER. Check the number from the URL and the project scope." >&2; exit 2
fi
PROJECT_ID="$(printf '%s' "$PROJECT_RESP" | jq -r '.data.owner.project.id // empty')"
PROJECT_TITLE="$(printf '%s' "$PROJECT_RESP" | jq -r '.data.owner.project.title // empty')"
[ -n "$PROJECT_ID" ] || { echo "project-apply: project not found" >&2; exit 2; }
echo "Project: $PROJECT_TITLE ($PROJECT_ID)"
[ "$APPLY" -eq 1 ] && echo "Mode: APPLY (changes will be written)" || echo "Mode: plan (nothing changes without --apply)"

FIELDS_Q='query($id:ID!){ node(id:$id){ ... on ProjectV2 { fields(first:50){ totalCount nodes { ... on ProjectV2Field { id name dataType } ... on ProjectV2SingleSelectField { id name dataType options { id name color description } } ... on ProjectV2IterationField { id name dataType } } } views(first:50){ totalCount nodes { id name layout filter } } } } }'
ID_VARS="$(jq -n --arg id "$PROJECT_ID" '{id:$id}')"
if ! STATE_RESP="$(gql "$FIELDS_Q" "$ID_VARS")"; then exit 2; fi
FIELDS_JSON="$(printf '%s' "$STATE_RESP" | jq -c '.data.node.fields.nodes')"
VIEWS_JSON="$(printf '%s' "$STATE_RESP" | jq -c '.data.node.views.nodes')"
if [ "$(printf '%s' "$STATE_RESP" | jq -r '.data.node.fields.totalCount')" -gt 50 ] || [ "$(printf '%s' "$STATE_RESP" | jq -r '.data.node.views.totalCount')" -gt 50 ]; then
  echo "project-apply: more than 50 fields or views; the script deliberately does not handle this case" >&2; exit 2
fi

STATUS_DESIRED='[
 {"name":"Inbox","color":"BLUE","description":"status:inbox"},
 {"name":"Ready","color":"GREEN","description":"status:ready"},
 {"name":"In progress","color":"YELLOW","description":"status:in-progress"},
 {"name":"Blocked","color":"RED","description":"status:blocked"},
 {"name":"Review","color":"PURPLE","description":"status:review"},
 {"name":"Rejected","color":"RED","description":"status:rejected"},
 {"name":"Done","color":"BLUE","description":"status:done"}
]'

DESIRED_FIELDS='[
 {"name":"Addressee","dataType":"SINGLE_SELECT","options":[
   {"name":"Owner","color":"ORANGE","description":"to:owner"},
   {"name":"Coordinator","color":"BLUE","description":"to:coordinator"},
   {"name":"Executor pool","color":"GREEN","description":"to:pool"}]},
 {"name":"Priority","dataType":"SINGLE_SELECT","options":[
   {"name":"Critical","color":"RED","description":"priority:critical"},
   {"name":"High","color":"ORANGE","description":"priority:high"},
   {"name":"Medium","color":"YELLOW","description":"priority:medium"},
   {"name":"Low","color":"GREEN","description":"priority:low"}]},
 {"name":"Size","dataType":"SINGLE_SELECT","options":[
   {"name":"S","color":"GREEN","description":"size:S"},
   {"name":"M","color":"YELLOW","description":"size:M"},
   {"name":"L","color":"RED","description":"size:L"}]},
 {"name":"Phase","dataType":"SINGLE_SELECT","options":[
   {"name":"Audit","color":"GREEN","description":"phase:audit"},
   {"name":"Research","color":"BLUE","description":"phase:research"},
   {"name":"Conclusion","color":"ORANGE","description":"phase:conclusion"},
   {"name":"Action","color":"RED","description":"phase:action"},
   {"name":"Verify","color":"PURPLE","description":"phase:verify"},
   {"name":"Not applied","color":"GRAY","description":"size:S or question"}]},
 {"name":"Started","dataType":"DATE"},
 {"name":"Due","dataType":"DATE"},
 {"name":"Done","dataType":"DATE"},
 {"name":"Rework iterations","dataType":"NUMBER"}
]'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CANON_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
OVERLAY_SCRIPT="$CANON_ROOT/scripts/project_overlay.py"
if [ -f "$OVERLAY_SCRIPT" ] && command -v python3 >/dev/null 2>&1; then
  OVERLAY_ARGS=(--root "$CANON_ROOT")
  [ -n "$PROJECT_CFG" ] && OVERLAY_ARGS+=(--project-config "$PROJECT_CFG")
  DESIRED_FIELDS="$(python3 "$OVERLAY_SCRIPT" "${OVERLAY_ARGS[@]}" --merge-board-fields-json "$DESIRED_FIELDS")"
fi

merge_options() { # CURRENT_JSON DESIRED_JSON
  jq -n --argjson current "${1:-[]}" --argjson desired "$2" '
    ($current // []) as $c
    | ($c | map({key:.name, value:.}) | from_entries) as $by
    | ([ $desired[] | . + (if $by[.name] then {id:$by[.name].id} else {} end) ]
       + [ $c[] | select(.name as $n | ($desired | map(.name) | index($n)) == null) ])'
}

options_differ() { # CURRENT_JSON MERGED_JSON
  local a b
  a="$(printf '%s' "${1:-[]}" | jq -c '[.[] | {name,color}]')"
  b="$(printf '%s' "$2" | jq -c '[.[] | {name,color}]')"
  [ "$a" != "$b" ]
}

update_field_options() { # FIELD_ID OPTIONS_JSON LABEL
  local vars resp
  vars="$(jq -n --arg fieldId "$1" --argjson opts "$2" '{fieldId:$fieldId,opts:$opts}')"
  if ! resp="$(gql 'mutation($fieldId:ID!,$opts:[ProjectV2SingleSelectFieldOptionInput!]){ updateProjectV2Field(input:{fieldId:$fieldId,singleSelectOptions:$opts}){ projectV2Field { ... on ProjectV2SingleSelectField { id name } } } }' "$vars")"; then
    echo "project-apply: failed to update options of field $3" >&2; exit 2
  fi
  echo "  options updated: $3"
}

# --- Status: align options, deleting nothing ---
STATUS_FIELD="$(printf '%s' "$FIELDS_JSON" | jq -c '[.[] | select(.name=="Status")][0] // empty')"
if [ -z "$STATUS_FIELD" ]; then
  echo "project-apply: built-in Status field not found; stop and inspect the project manually" >&2; exit 2
fi
STATUS_ID="$(printf '%s' "$STATUS_FIELD" | jq -r '.id')"
STATUS_CURRENT="$(printf '%s' "$STATUS_FIELD" | jq -c '.options // []')"
STATUS_MERGED="$(merge_options "$STATUS_CURRENT" "$STATUS_DESIRED")"
if options_differ "$STATUS_CURRENT" "$STATUS_MERGED"; then
  echo "Status: options must be aligned with the status:* dictionary (extra options are not deleted)"
  [ "$APPLY" -eq 1 ] && update_field_options "$STATUS_ID" "$STATUS_MERGED" "Status" || true
else
  echo "Status: options already match the dictionary"
fi

# --- Custom fields ---
CREATE_FIELD_Q='mutation($projectId:ID!,$name:String!,$dataType:ProjectV2CustomFieldType!,$opts:[ProjectV2SingleSelectFieldOptionInput!]){ createProjectV2Field(input:{projectId:$projectId,name:$name,dataType:$dataType,singleSelectOptions:$opts}){ projectV2Field { ... on ProjectV2Field { id name } ... on ProjectV2SingleSelectField { id name } } } }'
while IFS= read -r field; do
  fname="$(printf '%s' "$field" | jq -r '.name')"
  ftype="$(printf '%s' "$field" | jq -r '.dataType')"
  existing="$(printf '%s' "$FIELDS_JSON" | jq -c --arg n "$fname" '[.[] | select(.name==$n)][0] // empty')"
  if [ -z "$existing" ]; then
    echo "Field to create: $fname ($ftype)"
    if [ "$APPLY" -eq 1 ]; then
      opts="$(printf '%s' "$field" | jq -c '.options // null')"
      vars="$(jq -n --arg projectId "$PROJECT_ID" --arg name "$fname" --arg dataType "$ftype" --argjson opts "$opts" '{projectId:$projectId,name:$name,dataType:$dataType,opts:$opts}')"
      if ! resp="$(gql "$CREATE_FIELD_Q" "$vars")"; then echo "project-apply: failed to create field $fname" >&2; exit 2; fi
      echo "  created: $fname"
    fi
  else
    echo "Field already exists: $fname"
    if [ "$ftype" = "SINGLE_SELECT" ]; then
      current="$(printf '%s' "$existing" | jq -c '.options // []')"
      desired="$(printf '%s' "$field" | jq -c '.options // []')"
      merged="$(merge_options "$current" "$desired")"
      if options_differ "$current" "$merged"; then
        echo "  options need extending (existing IDs are preserved)"
        [ "$APPLY" -eq 1 ] && update_field_options "$(printf '%s' "$existing" | jq -r '.id')" "$merged" "$fname" || true
      fi
    fi
  fi
done <<EOF_FIELDS
$(printf '%s' "$DESIRED_FIELDS" | jq -c '.[]')
EOF_FIELDS

# After the fields, re-read the ID map: the views need the new fields.
if ! STATE_RESP="$(gql "$FIELDS_Q" "$ID_VARS")"; then exit 2; fi
FIELDS_JSON="$(printf '%s' "$STATE_RESP" | jq -c '.data.node.fields.nodes')"
VIEWS_JSON="$(printf '%s' "$STATE_RESP" | jq -c '.data.node.views.nodes')"
FIELD_MAP="$(printf '%s' "$FIELDS_JSON" | jq -c 'map({key:.name,value:.id}) | from_entries')"

DESIRED_VIEWS='[
 {"name":"01 Control","layout":"TABLE_LAYOUT","filter":"is:issue is:open","visible":["Title","Status","Addressee","Priority","Labels","Phase","Size","Started","Due","Updated","Linked pull requests","Parent issue","Sub-issues progress","Repository"]},
 {"name":"02 Mine — decisions and acceptance","layout":"TABLE_LAYOUT","filter":"is:issue is:open label:\"to:owner\"","visible":["Title","Status","Priority","Labels","Due","Updated","Linked pull requests","Repository"]},
 {"name":"03 By addressee","layout":"TABLE_LAYOUT","filter":"is:issue is:open -label:\"status:blocked\"","visible":["Title","Status","Addressee","Priority","Labels","Phase","Started","Due","Updated","Linked pull requests"]},
 {"name":"04 Due dates and stalls","layout":"TABLE_LAYOUT","filter":"is:issue is:open","visible":["Title","Status","Addressee","Priority","Started","Due","Updated","Labels","Linked pull requests"]},
 {"name":"05 Blockers and questions","layout":"TABLE_LAYOUT","filter":"is:issue is:open label:\"status:blocked\"","visible":["Title","Status","Addressee","Labels","Started","Updated","Parent issue","Repository"]},
 {"name":"06 Roadmap","layout":"ROADMAP_LAYOUT","filter":"is:issue is:open","visible":["Title","Status","Addressee","Priority","Started","Due","Labels"]},
 {"name":"07 Completed","layout":"TABLE_LAYOUT","filter":"is:issue is:closed label:\"status:done\"","visible":["Title","Status","Addressee","Priority","Labels","Created","Started","Done","Closed","Linked pull requests","Repository"]},
 {"name":"08 Board","layout":"BOARD_LAYOUT","filter":"is:issue is:open","visible":["Title","Status","Priority","Addressee","Due","Labels","Linked pull requests"]}
]'

UPDATE_VIEW_Q='mutation($viewId:ID!,$name:String!,$layout:ProjectV2ViewLayout!,$filter:String!,$ids:[ID!]!){ updateProjectV2View(input:{viewId:$viewId,name:$name,layout:$layout,filter:$filter,configuration:{visibleFieldIds:$ids}}){ projectV2View { id name } } }'
CREATE_VIEW_Q='mutation($projectId:ID!,$name:String!,$layout:ProjectV2ViewLayout!,$ids:[ID!]!){ createProjectV2View(input:{projectId:$projectId,name:$name,layout:$layout,configuration:{visibleFieldIds:$ids}}){ projectV2View { id name } } }'

while IFS= read -r view; do
  vname="$(printf '%s' "$view" | jq -r '.name')"
  vlayout="$(printf '%s' "$view" | jq -r '.layout')"
  vfilter="$(printf '%s' "$view" | jq -r '.filter')"
  visible="$(printf '%s' "$view" | jq -c '.visible')"
  ids="$(jq -n --argjson map "$FIELD_MAP" --argjson names "$visible" '[ $names[] | $map[.] // empty ]')"
  missing="$(jq -n --argjson map "$FIELD_MAP" --argjson names "$visible" '[ $names[] | select($map[.] == null) ]')"
  [ "$missing" != "[]" ] && echo "View $vname: fields not found: $missing — skipped in visibility" >&2
  existing_id="$(printf '%s' "$VIEWS_JSON" | jq -r --arg n "$vname" '[.[] | select(.name==$n)][0].id // empty')"
  if [ -z "$existing_id" ]; then
    echo "View to create: $vname ($vlayout)"
    if [ "$APPLY" -eq 1 ]; then
      vars="$(jq -n --arg projectId "$PROJECT_ID" --arg name "$vname" --arg layout "$vlayout" --argjson ids "$ids" '{projectId:$projectId,name:$name,layout:$layout,ids:$ids}')"
      if ! resp="$(gql "$CREATE_VIEW_Q" "$vars")"; then echo "project-apply: failed to create view $vname" >&2; exit 2; fi
      existing_id="$(printf '%s' "$resp" | jq -r '.data.createProjectV2View.projectV2View.id')"
      echo "  created: $vname"
    fi
  else
    echo "View already exists: $vname"
  fi
  if [ "$APPLY" -eq 1 ] && [ -n "$existing_id" ]; then
    vars="$(jq -n --arg viewId "$existing_id" --arg name "$vname" --arg layout "$vlayout" --arg filter "$vfilter" --argjson ids "$ids" '{viewId:$viewId,name:$name,layout:$layout,filter:$filter,ids:$ids}')"
    if ! resp="$(gql "$UPDATE_VIEW_Q" "$vars")"; then echo "project-apply: failed to update view $vname" >&2; exit 2; fi
    echo "  updated layout/filter/visible fields: $vname"
  fi
done <<EOF_VIEWS
$(printf '%s' "$DESIRED_VIEWS" | jq -c '.[]')
EOF_VIEWS

echo
if [ "$APPLY" -eq 1 ]; then
  echo "API part done. Manual finishing remains: sorting, grouping, Board columns, Roadmap axes, workflows, and the project README."
else
  echo "That was the plan only. To apply, rerun with --apply, then do the manual finishing."
fi
