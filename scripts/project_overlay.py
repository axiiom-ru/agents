#!/usr/bin/env python3
"""project_overlay — reading and validating the optional project layer project.json.

Keeps the canon core (schema/bus.json, 46 base labels) fully free of concrete
agent, branch, and repository names; the target project connects its node roster,
branch prefixes, stack skill profile, and custom board fields through one
project.json file. Optionally sets memory_root (the exact memory layer root) or
memory_base (the memory CLI data base directory for root auto-discovery by
project.slug); scripts/memory-lint consumes it when the ZCODE_MEMORY_ROOT
environment variable is not set (scripts/preflight delegates to memory-lint).

project.json search order (when --project-config is not passed):
  1) AGENT_PROJECT_CONFIG environment variable (if non-empty);
  3) <canon_root>/../project.json (canon installed in a <repo>/workflow/ subdirectory).
If the file is not found — a clean default core configuration is returned.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

SLUG_RE = re.compile(r"^[a-z0-9](?:[a-z0-9_-]*[a-z0-9])?$")
TO_LABEL_RE = re.compile(r"^to:[a-z0-9](?:[a-z0-9_-]*[a-z0-9])?$")
HEX_COLOR_RE = re.compile(r"^[0-9A-Fa-f]{6}$")
BRANCH_PREFIX_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")

DEFAULT_POOL_LABEL = "to:pool"
DEFAULT_BRANCH_PREFIXES = ["work", "ext", "agent"]
CORE_RESERVED_IDS = {"owner", "coordinator", "pool"}
VALID_NODE_MODES = {"direct_gh", "isolated_branch"}

# Background hygiene agent roles (custodians). A watcher is a wrapper over
# existing scripts; no new node type in schema/bus.json.
# memory-gardener — memory layer hygiene: scripts/memory-lint.
VALID_CUSTODIAN_KINDS = {"schema-sentinel", "board-gardener", "doc-linter", "memory-gardener"}

GQL_COLOR_MAP = {
    "BLUE": "BLUE",
    "GREEN": "GREEN",
    "YELLOW": "YELLOW",
    "ORANGE": "ORANGE",
    "RED": "RED",
    "PURPLE": "PURPLE",
    "PINK": "PINK",
    "GRAY": "GRAY",
}


def resolve_overlay_path(canon_root: Path = ROOT, explicit_path: Path | str | None = None) -> Path | None:
    if explicit_path:
        p = Path(explicit_path)
        if not p.is_file():
            raise ValueError(f"project configuration file not found: {p}")
        return p.resolve()

    env_cfg = os.environ.get("AGENT_PROJECT_CONFIG", "").strip()
    if env_cfg:
        p = Path(env_cfg)
        if not p.is_file():
            raise ValueError(f"AGENT_PROJECT_CONFIG points to a missing file: {p}")
        return p.resolve()

    direct = canon_root / "project.json"
    if direct.is_file():
        return direct.resolve()

    if canon_root.name == "workflow":
        parent_cfg = canon_root.parent / "project.json"
        if parent_cfg.is_file():
            return parent_cfg.resolve()

    return None


def default_overlay() -> dict:
    return {
        "loaded": False,
        "path": None,
        "schema_version": "1.0",
        "project": {"slug": "", "repo": "", "canon_prefix": ""},
        "pool_label": DEFAULT_POOL_LABEL,
        "branch_prefixes": list(DEFAULT_BRANCH_PREFIXES),
        "roster": [],
        "env_skills": [],
        "custom_board_fields": [],
        "custodians": [],
        "memory_root": "",
        "memory_base": "",
        "memory_required": False,
        "regress": [],
        "banned_names": [],
        "owner_identities": [],
        "owner_names": [],
    }


def validate_and_normalize(raw: object, source: str = "project.json") -> dict:
    if not isinstance(raw, dict):
        raise ValueError(f"{source}: JSON root must be an object")

    out = default_overlay()
    out["loaded"] = True
    out["path"] = source
    out["schema_version"] = str(raw.get("schema_version", "1.0"))

    proj = raw.get("project", {})
    if proj is not None:
        if not isinstance(proj, dict):
            raise ValueError(f"{source}: field 'project' must be an object")
        out["project"] = {
            "slug": str(proj.get("slug", "")).strip(),
            "repo": str(proj.get("repo", "")).strip(),
            "canon_prefix": str(proj.get("canon_prefix", "")).strip().strip("/"),
        }

    pool_label = str(raw.get("pool_label", DEFAULT_POOL_LABEL)).strip()
    if not TO_LABEL_RE.match(pool_label):
        raise ValueError(f"{source}: invalid pool_label {pool_label!r} (expected to:<slug>)")
    out["pool_label"] = pool_label

    raw_prefixes = raw.get("branch_prefixes", DEFAULT_BRANCH_PREFIXES)
    if not isinstance(raw_prefixes, list) or not raw_prefixes:
        raise ValueError(f"{source}: branch_prefixes must be a non-empty list")
    prefixes: list[str] = []
    for bp in raw_prefixes:
        if not isinstance(bp, str) or not BRANCH_PREFIX_RE.match(bp.strip()):
            raise ValueError(f"{source}: invalid branch prefix {bp!r}")
        val = bp.strip()
        if val not in prefixes:
            prefixes.append(val)

    raw_roster = raw.get("roster", [])
    if not isinstance(raw_roster, list):
        raise ValueError(f"{source}: field 'roster' must be a list of nodes")
    seen_ids: set[str] = set()
    roster: list[dict] = []
    for idx, entry in enumerate(raw_roster, 1):
        if not isinstance(entry, dict):
            raise ValueError(f"{source}: roster[{idx}] must be an object")
        node_id = str(entry.get("id", "")).strip()
        if not SLUG_RE.match(node_id):
            raise ValueError(f"{source}: roster[{idx}].id={node_id!r} must match [a-z0-9][a-z0-9_-]*")
        if node_id in seen_ids:
            raise ValueError(f"{source}: duplicate roster node id: {node_id!r}")
        seen_ids.add(node_id)

        mode = str(entry.get("mode", "direct_gh")).strip()
        if mode not in VALID_NODE_MODES:
            raise ValueError(f"{source}: roster[{idx}].mode={mode!r} must be one of {sorted(VALID_NODE_MODES)}")

        color = str(entry.get("color", "C5DEF5")).strip().lstrip("#").upper()
        if not HEX_COLOR_RE.match(color):
            raise ValueError(f"{source}: roster[{idx}].color={color!r} must be 6-digit HEX")

        bpref = str(entry.get("branch_prefix", "")).strip()
        if bpref:
            if not BRANCH_PREFIX_RE.match(bpref):
                raise ValueError(f"{source}: roster[{idx}].branch_prefix={bpref!r} is invalid")
            if bpref not in prefixes:
                prefixes.append(bpref)

        desc = str(entry.get("description", f"Current addressee: node {node_id} ({mode})")).strip()
        board_color = str(entry.get("board_color", "GREEN" if mode == "direct_gh" else "PURPLE")).strip().upper()
        if board_color not in GQL_COLOR_MAP:
            board_color = "GREEN"

        roster.append({
            "id": node_id,
            "label": f"to:{node_id}",
            "name": str(entry.get("name", node_id)).strip() or node_id,
            "mode": mode,
            "branch_prefix": bpref,
            "color": color,
            "board_color": board_color,
            "description": desc,
        })

    out["branch_prefixes"] = prefixes
    out["roster"] = roster

    raw_skills = raw.get("env_skills", [])
    if not isinstance(raw_skills, list) or not all(isinstance(s, str) and s.strip() for s in raw_skills):
        raise ValueError(f"{source}: env_skills must be a list of strings")
    out["env_skills"] = [s.strip() for s in raw_skills]

    raw_fields = raw.get("custom_board_fields", [])
    if not isinstance(raw_fields, list):
        raise ValueError(f"{source}: custom_board_fields must be a list")
    fields: list[dict] = []
    for idx, f in enumerate(raw_fields, 1):
        if not isinstance(f, dict) or not isinstance(f.get("name"), str) or not f["name"].strip():
            raise ValueError(f"{source}: custom_board_fields[{idx}] must carry a string name")
        dtype = str(f.get("dataType", "SINGLE_SELECT")).strip().upper()
        if dtype not in {"SINGLE_SELECT", "TEXT", "NUMBER", "DATE"}:
            raise ValueError(f"{source}: custom_board_fields[{idx}].dataType={dtype!r} is not supported")
        item: dict = {"name": f["name"].strip(), "dataType": dtype}
        if dtype == "SINGLE_SELECT":
            opts = f.get("options", [])
            if not isinstance(opts, list) or not opts:
                raise ValueError(f"{source}: SINGLE_SELECT field {item['name']!r} requires non-empty options")
            norm_opts = []
            for opt in opts:
                if isinstance(opt, str) and opt.strip():
                    norm_opts.append({"name": opt.strip(), "color": "GRAY", "description": ""})
                elif isinstance(opt, dict) and isinstance(opt.get("name"), str) and opt["name"].strip():
                    c = str(opt.get("color", "GRAY")).strip().upper()
                    norm_opts.append({
                        "name": opt["name"].strip(),
                        "color": c if c in GQL_COLOR_MAP else "GRAY",
                        "description": str(opt.get("description", "")).strip(),
                    })
                else:
                    raise ValueError(f"{source}: invalid option in field {item['name']!r}")
            item["options"] = norm_opts
        fields.append(item)
    out["custom_board_fields"] = fields

    # Background hygiene agent roles (custodians): [{id, kind, check, cadence}].
    # check — a command line of an existing script/mode (run by scripts/custodian
    # from the canon root); cadence — human-readable frequency, not executed by the core.
    raw_custodians = raw.get("custodians", [])
    if not isinstance(raw_custodians, list):
        raise ValueError(f"{source}: field 'custodians' must be a list of roles")
    seen_custodian_ids: set[str] = set()
    custodians: list[dict] = []
    for idx, entry in enumerate(raw_custodians, 1):
        if not isinstance(entry, dict):
            raise ValueError(f"{source}: custodians[{idx}] must be an object")
        cid = str(entry.get("id", "")).strip()
        if not SLUG_RE.match(cid):
            raise ValueError(f"{source}: custodians[{idx}].id={cid!r} must match [a-z0-9][a-z0-9_-]*")
        if cid in seen_custodian_ids:
            raise ValueError(f"{source}: duplicate custodian role id: {cid!r}")
        seen_custodian_ids.add(cid)
        kind = str(entry.get("kind", "")).strip()
        if kind not in VALID_CUSTODIAN_KINDS:
            raise ValueError(
                f"{source}: custodians[{idx}].kind={kind!r} must be one of {sorted(VALID_CUSTODIAN_KINDS)}"
            )
        check = str(entry.get("check", "")).strip()
        if not check:
            raise ValueError(f"{source}: custodians[{idx}].check must be a non-empty command of an existing script")
        cadence = str(entry.get("cadence", "")).strip()
        custodians.append({"id": cid, "kind": kind, "check": check, "cadence": cadence})
    out["custodians"] = custodians

    # Memory layer: memory_root — the exact root (a directory with MEMORY.md);
    # memory_base — the memory CLI data base directory for auto-discovery
    # <base>/projects/<slug>-*/memory by project.slug. Consumed by scripts/memory-lint
    # (fixed resolve: --root > ZCODE_MEMORY_ROOT > memory_root > memory_base+slug);
    # scripts/preflight delegates the resolve to memory-lint entirely.
    memory_root = raw.get("memory_root", "")
    if not isinstance(memory_root, str):
        raise ValueError(f"{source}: memory_root must be a path string")
    out["memory_root"] = memory_root.strip()
    memory_base = raw.get("memory_base", "")
    if not isinstance(memory_base, str):
        raise ValueError(f"{source}: memory_base must be a path string (memory CLI data base directory)")
    out["memory_base"] = memory_base.strip()
    has_memory_watcher = any(c["kind"] == "memory-gardener" for c in custodians)
    memory_required = raw.get("memory_required", has_memory_watcher)
    if not isinstance(memory_required, bool):
        raise ValueError(f"{source}: memory_required must be boolean")
    if has_memory_watcher and not memory_required:
        raise ValueError(f"{source}: watcher-memory is declared, so memory_required must be true")
    out["memory_required"] = memory_required

    raw_regress = raw.get("regress", [])
    if not isinstance(raw_regress, list) or not all(isinstance(cmd, str) and cmd.strip() for cmd in raw_regress):
        raise ValueError(f"{source}: regress must be a list of non-empty commands")
    out["regress"] = [cmd.strip() for cmd in raw_regress]
    out["banned_names"] = [str(x) for x in (raw.get("banned_names") or []) if str(x).strip()]
    out["owner_identities"] = [str(x).strip() for x in (raw.get("owner_identities") or []) if str(x).strip()]
    out["owner_names"] = [str(x).strip() for x in (raw.get("owner_names") or []) if str(x).strip()]
    return out


def load_overlay(canon_root: Path = ROOT, explicit_path: Path | str | None = None) -> dict:
    cfg_path = resolve_overlay_path(canon_root, explicit_path)
    if cfg_path is None:
        return default_overlay()
    try:
        raw = json.loads(cfg_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"failed to read {cfg_path}: {exc}") from exc
    return validate_and_normalize(raw, str(cfg_path))


def overlay_labels(overlay: dict) -> list[dict]:
    """Extra labels on top of the 46 base labels of schema/bus.json."""
    extra: list[dict] = []
    seen = {"to:owner", "to:coordinator", "to:pool"}
    pool_lbl = overlay.get("pool_label", DEFAULT_POOL_LABEL)
    if pool_lbl not in seen:
        extra.append({
            "name": pool_lbl,
            "color": "1F6FEB",
            "description": f"Current addressee: project executor pool ({pool_lbl})",
        })
        seen.add(pool_lbl)
    for node in overlay.get("roster", []):
        lbl = node["label"]
        if lbl not in seen:
            extra.append({
                "name": lbl,
                "color": node["color"],
                "description": node["description"],
            })
            seen.add(lbl)
    return extra


def validate_claim_as(slug: str, overlay: dict) -> str | None:
    """Returns an error text or None when the slug is valid."""
    if not SLUG_RE.match(slug):
        return f"--claim-as={slug!r} must be a valid slug [a-z0-9][a-z0-9_-]*"
    roster = overlay.get("roster", [])
    if not overlay.get("loaded") or not roster:
        return None
    pool_id = overlay.get("pool_label", DEFAULT_POOL_LABEL).split(":", 1)[1]
    allowed = {n["id"] for n in roster} | CORE_RESERVED_IDS | {pool_id}
    if slug not in allowed:
        roster_ids = ", ".join(sorted(n["id"] for n in roster))
        return (
            f"--claim-as={slug!r} is absent from the project.json roster ({overlay.get('path')}); "
            f"valid nodes: {roster_ids}"
        )
    return None


def branch_regex(overlay: dict | None = None) -> re.Pattern[str]:
    """BRANCH_RE is generated from the overlay branch_prefixes.

    Valid forms: `<prefix>/<NN>-<slug>` and the unnumbered `<prefix>/<slug>`
    (the canonical audit delivery `audit/<slug>`). The unnumbered form captures no
    number — the issue link lives in the commit subjects (see extract_issue_refs).
    """
    prefixes = (overlay or {}).get("branch_prefixes") or DEFAULT_BRANCH_PREFIXES
    escaped = "|".join(re.escape(p) for p in prefixes)
    return re.compile(rf"^(?:{escaped})/(?:(\d+)(?:-.*)?|[A-Za-z][\w.-]*)$")


def merge_board_fields(core_fields: list[dict], overlay: dict) -> list[dict]:
    merged = json.loads(json.dumps(core_fields))
    if not overlay.get("loaded"):
        return merged

    for field in merged:
        if field.get("name") == "Addressee" and field.get("dataType") == "SINGLE_SELECT":
            opts = field.setdefault("options", [])
            existing_descs = {o.get("description") for o in opts}
            pool_lbl = overlay.get("pool_label", DEFAULT_POOL_LABEL)
            if pool_lbl not in existing_descs:
                opts.append({"name": f"Pool ({pool_lbl})", "color": "GREEN", "description": pool_lbl})
                existing_descs.add(pool_lbl)
            for node in overlay.get("roster", []):
                if node["label"] not in existing_descs:
                    opts.append({
                        "name": node["name"],
                        "color": node["board_color"],
                        "description": node["label"],
                    })
                    existing_descs.add(node["label"])

    existing_names = {f.get("name") for f in merged}
    for cfield in overlay.get("custom_board_fields", []):
        if cfield["name"] not in existing_names:
            merged.append(cfield)
            existing_names.add(cfield["name"])
    return merged


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=ROOT, help="Canon root")
    p.add_argument("--project-config", type=Path, help="Explicit project.json path")
    p.add_argument("--emit-labels-tsv", action="store_true", help="Print the extra roster labels as name\\tcolor\\tdescription")
    p.add_argument("--check-claim-as", default="", help="Validate --claim-as against the project.json roster")
    p.add_argument("--pool-label", action="store_true", help="Print the active project pool_label (default to:pool)")
    p.add_argument("--merge-board-fields-json", default="", help="JSON of base board fields to enrich from project.json")
    args = p.parse_args(argv)

    try:
        overlay = load_overlay(args.root.resolve(), args.project_config)
    except ValueError as exc:
        print(f"project_overlay: {exc}", file=sys.stderr)
        return 2

    if args.check_claim_as:
        err = validate_claim_as(args.check_claim_as, overlay)
        if err:
            print(err, file=sys.stderr)
            return 2
        return 0

    if args.pool_label:
        print(overlay["pool_label"])
        return 0

    if args.emit_labels_tsv:
        for item in overlay_labels(overlay):
            desc = item["description"].replace("\t", " ").replace("\n", " ")
            print(f"{item['name']}\t{item['color']}\t{desc}")
        return 0

    if args.merge_board_fields_json:
        core = json.loads(args.merge_board_fields_json)
        print(json.dumps(merge_board_fields(core, overlay), ensure_ascii=False))
        return 0

    print(json.dumps(overlay, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
