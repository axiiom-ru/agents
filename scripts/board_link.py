#!/usr/bin/env python3
"""board_link — the machine link work<->issue<->board.

Pure functions (tested without git/gh):
  preflight_gate(...) -> (warnings, failures)  # the warning channel is separate from failures

CLI:
  --audit-prs            open PRs <-> issue: an issue link in the body (canon 'Issue: #NN',
                         tolerant of 'Refs #NN' etc. — see ISSUE_LINE_RE), the issue open,
                         with a status:* label; a PR number classifies as PR, not issue;
                         violations listed, exit 1 when non-empty.
  --stale-report [HOURS] stalled issues (status:in-progress) without a <prefix>/NN-* branch
                         (prefixes — branch_prefixes project.json) and without an open PR
                         referencing the issue (see --audit-prs), updatedAt older than N hours
                         (default 48); a report + a 📣 PING marker suggestion; always exit 0.
  --hygiene [--fix]      local replay of the closed-issue label-cleanup policy.
                         Closed issues with active labels (status:{inbox,ready,in-progress,
                         review,rejected}, phase:*, launch-ready, blocked-external,
                         needs-human) + to:* (worker routing — report only).
                         --fix removes only the "remove" list (gh issue edit --remove-label),
                         never touches type:* and to:*, no autoclose.
                         The report always prints; exit 1 = drift (read-only) or a failed
                         --remove-label.
  --audit-delivered N    checks the delivery letter, range/head SHA, and the PREFLIGHT
                         receipt before the issue moves to status:review.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from project_overlay import DEFAULT_BRANCH_PREFIXES, branch_regex, load_overlay  # noqa: E402

# Fallback when the overlay is unavailable; the working version always comes from
# branch_prefixes project.json (see active_branch_re / allowed_branch_prefixes).
BRANCH_RE = re.compile(
    rf"^(?:{'|'.join(re.escape(p) for p in DEFAULT_BRANCH_PREFIXES)})"
    rf"/(?:(\d+)(?:-.*)?|[A-Za-z][\w.-]*)$"
)
REF_RE = re.compile(r"#(\d+)")
# The canonical PR<->issue link line is `Issue: #NN`, but the parser is tolerant:
# `Refs/Resolves/Fixes #NN` forms, a PR-template line with a suffix (`- Issue: #NN ·
# commit range: ...`), and a `#NN` marker line at line start are accepted. Only the
# TEXT PARSING is relaxed: target validation (an open issue with a status:* label)
# in --audit-prs is unchanged.
ISSUE_REF_KEYWORD = (
    r"(?:issue|refs?|resolves?|closes?|fixes?|related|linked|"
    r"linked|refs|implements)"
)
ISSUE_LINE_RE = re.compile(
    rf"(?:{ISSUE_REF_KEYWORD}\W{{0,20}}?#(\d+)\b)|(?:^[ \t]*[-*>·]*[ \t]*#(\d+)\b)",
    re.M | re.I | re.UNICODE,
)


def extract_pr_issue_refs(body: str | None) -> list[int]:
    """Issue numbers from a PR body (tolerant parse): no duplicates, appearance order."""
    refs: list[int] = []
    for first, second in ISSUE_LINE_RE.findall(body or ""):
        n = int(first or second)
        if n not in refs:
            refs.append(n)
    return refs
REMOTE_BRANCH_RE = re.compile(r"refs/heads/(\S+)$")

# Regulatory files/directories: editing them is NEVER trivial.
REGULATORY_FILES = {
    "AGENTS.md",
    "BOARD.md",
    "WORKFLOW.md",
    "PROTOCOL.md",
    "OPS.md",
    "STATUS.md",
    "BUS.md",
    "DEBT.md",
}
# Directories where any *.md is regulatory: docs/ (AGENT-RULES, COORDINATOR-RULES,
# KNOWLEDGE-BASE, decisions/), agents/ (role cards, README, collegium).
REGULATORY_DIRS = (
    "docs/",
    "schema/",
    "agents/",
    "workflow/docs/",
    "workflow/schema/",
    "workflow/agents/",
)
# In skills/, only each skill SKILL.md is regulatory (READMEs and auxiliary files
# stay regular *.md — otherwise the trivial mechanics lose meaning).
REGULATORY_SKILL_SUFFIX = "/SKILL.md"

TRIVIAL_MAX_ADDED_LINES = 20
MAX_SUBJECTS = 500  # budget of the fallback search over commit subjects
STALE_DEFAULT_HOURS = 48
ISSUE_JQ = '{state: .state, is_pr: (has("pull_request")), labels: [.labels[].name]}'

# Server-side closed-issue label cleanup is unavailable; the local --hygiene mode
# replays its strip policy, except to:* — worker routing on closed tasks lands in
# the report only, --fix never removes it (minimal intervention).
HYGIENE_STRIP_EXACT = {
    "launch-ready", "needs-human",
    "status:inbox", "status:ready", "status:in-progress",
    "status:blocked", "status:review", "status:rejected",
}
HYGIENE_STRIP_PREFIX = "phase:"
HYGIENE_REPORT_PREFIX = "to:"
HYGIENE_ISSUE_JQ = '{number: .number, title: .title, state: .state, labels: [.labels[].name]}'


def active_branch_re(canon_root: Path = ROOT) -> re.Pattern[str]:
    try:
        return branch_regex(load_overlay(canon_root))
    except ValueError:
        return BRANCH_RE


def allowed_branch_prefixes(canon_root: Path = ROOT) -> list[str]:
    """Allowed branch prefixes — the single source is project.json branch_prefixes."""
    try:
        return list(load_overlay(canon_root).get("branch_prefixes") or DEFAULT_BRANCH_PREFIXES)
    except ValueError:
        return list(DEFAULT_BRANCH_PREFIXES)


def branch_prefix_gate(branch: str, prefixes: list[str] | None = None) -> str | None:
    """Prefix gate: the branch must start with an overlay prefix.

    Not the main protection (preflight holds that separately): `main` and detached
    HEAD (`HEAD`) never reach here. Returns a failure text or None.
    """
    if not prefixes:
        prefixes = allowed_branch_prefixes()
    b = (branch or "").strip()
    if not b or b in ("main", "HEAD"):
        return None
    if any(b == p or b.startswith(f"{p}/") for p in prefixes):
        return None
    return (
        f"branch '{b}' is outside the project.json branch_prefixes "
        f"({', '.join(prefixes)}) — use <prefix>/<NN>-<slug>"
    )


def extract_issue_refs(branch: str, commit_subjects: list[str], branch_re: re.Pattern[str] | None = None) -> int | None:
    """NN from the branch name (<prefix>/NN-*, overlay-aware), else the first `#NN` in commit subjects.

    The unnumbered <prefix>/<slug> form (e.g. audit/<slug>) carries no number — the
    issue link is searched in commit subjects.
    """
    pat = branch_re or active_branch_re()
    m = pat.match(branch or "")
    if m and m.group(1):
        return int(m.group(1))
    for subject in (commit_subjects or [])[:MAX_SUBJECTS]:
        m = REF_RE.search(subject)
        if m:
            return int(m.group(1))
    return None


def classify_changes(files: list[str], added_lines: int) -> str:
    """trivial: plain *.md only (not regulatory, not docs/, schema/, agents/,
    skills/*/SKILL.md) and <= 20 lines."""
    files = [f for f in (files or []) if f]
    if not files:
        return "substantive"
    for f in files:
        if not f.endswith(".md"):
            return "substantive"
        base_name = Path(f).name
        if f in REGULATORY_FILES or (f.startswith("workflow/") and base_name in REGULATORY_FILES):
            return "substantive"
        if f.startswith(REGULATORY_DIRS):
            return "substantive"
        if f.startswith("skills/") and f.endswith(REGULATORY_SKILL_SUFFIX):
            return "substantive"  # skills/<name>/SKILL.md (L-03, audit #69)
    if added_lines > TRIVIAL_MAX_ADDED_LINES:
        return "substantive"
    return "trivial"


def count_added_nonblank(diff_text: str) -> int:
    """Count of added non-empty lines in a unified diff."""
    total = 0
    for line in diff_text.splitlines():
        if line.startswith("+") and not line.startswith("+++") and line[1:].strip():
            total += 1
    return total


def parse_gh_time(text: str) -> datetime:
    """GitHub ISO time ('...Z' or '+03:00') -> timezone-aware datetime in UTC."""
    t = (text or "").strip()
    if t.endswith("Z"):
        t = t[:-1] + "+00:00"
    dt = datetime.fromisoformat(t)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def stale_entries(
    issues: list[dict],
    remote_branches: list[str],
    pr_refs: set[int],
    now: datetime,
    hours: int,
) -> list[dict]:
    """Stalled issues: in-progress without a branch/PR, older than hours (future time is not stale)."""
    pat = active_branch_re()
    prefixes = allowed_branch_prefixes()
    out: list[dict] = []
    for it in issues or []:
        n = int(it["number"])
        has_branch = False
        for b in remote_branches or []:
            m = pat.match(b)
            if m and m.group(1) and int(m.group(1)) == n:
                has_branch = True
                break
        if has_branch or n in (pr_refs or set()):
            continue
        age_hours = (now - parse_gh_time(it["updatedAt"])).total_seconds() / 3600.0
        if age_hours <= hours:
            continue
        reasons = []
        if not has_branch:
            reasons.append(
                "no remote branch <prefix>/NN-* (allowed prefixes: "
                + ", ".join(prefixes) + ")"
            )
        if n not in (pr_refs or set()):
            reasons.append("no open PR referencing the issue ('Issue: #NN', tolerant)")
        out.append({"number": n, "age_hours": round(age_hours, 1), "reason": "; ".join(reasons)})
    return sorted(out, key=lambda e: -e["age_hours"])


def hygiene_findings(issues: list[dict]) -> list[dict]:
    """--hygiene core: closed issues with active labels.

    For each closed issue returns:
      remove      - labels the server cleanup would strip (active status:*);
      report_only - to:* labels (worker routing): report only, fix never touches.
    Open issues and clean closed ones (only status:done/type:*/size:*) are excluded.
    """
    out: list[dict] = []
    for it in issues or []:
        if str(it.get("state") or "").lower() != "closed":  # gh api: closed, gh issue list: CLOSED
            continue
        # gh api --jq returns names as strings; gh issue list --json labels as {name,...} objects
        labels = [
            str(label.get("name") if isinstance(label, dict) else label)
            for label in it.get("labels", [])
        ]
        remove = sorted(
            label for label in labels
            if label in HYGIENE_STRIP_EXACT or label.startswith(HYGIENE_STRIP_PREFIX)
        )
        report_only = sorted(
            label for label in labels if label.startswith(HYGIENE_REPORT_PREFIX)
        )
        if remove or report_only:
            out.append({
                "number": int(it["number"]),
                "title": (it.get("title") or "").strip(),
                "remove": remove,
                "report_only": report_only,
            })
    return sorted(out, key=lambda e: e["number"])


def cmd_hygiene(fix: bool, run_gh=None) -> int:
    """--hygiene: report label drift on closed issues; --fix strips only removable labels.

    run_gh is a test injection (default _gh); the report always prints, no autoclose,
    type:*/to:* untouched.
    """
    gh = run_gh or _gh
    res = gh(["issue", "list", "--state", "closed",
              "--json", "number,title,state,labels", "--limit", "300"])
    if res.returncode != 0:
        print(f"board_link: gh issue list failed: {res.stderr.strip()}", file=sys.stderr)
        return 1
    try:
        issues = json.loads(res.stdout or "[]")
    except ValueError:
        print("board_link: unexpected gh issue list response (not JSON)", file=sys.stderr)
        return 1

    findings = hygiene_findings(issues)
    if not findings:
        print("board_link: hygiene — no label drift on closed issues")
        return 0

    print(f"board_link: hygiene — closed issues with active labels ({len(findings)}):")
    for f in findings:
        parts = []
        if f["remove"]:
            parts.append("remove: " + ", ".join(f["remove"]))
        if f["report_only"]:
            parts.append("routing (manual): " + ", ".join(f["report_only"]))
        print(f"  - #{f['number']} «{f['title']}» — {'; '.join(parts)}")

    failed: list[str] = []
    if fix:
        for f in findings:
            for label in f["remove"]:
                rm = gh(["issue", "edit", str(f["number"]), "--remove-label", label])
                if rm.returncode != 0:
                    failed.append(f"#{f['number']}: --remove-label {label}: {rm.stderr.strip()}")
                else:
                    print(f"  - removed: #{f['number']} — {label}")
        if failed:
            print("board_link: hygiene --fix — not all labels removed:", file=sys.stderr)
            for msg in failed:
                print(f"  - {msg}", file=sys.stderr)
            return 1
        print("board_link: hygiene --fix — status/phase labels removed "
              "(to:* and type:* untouched, no autoclose)")
        return 0
    print("board_link: hygiene — a run with --fix will remove the removable labels "
          "(to:* report-only, type:* untouched)")
    return 1


def preflight_gate(
    branch: str,
    commit_subjects: list[str],
    files: list[str],
    added_lines: int,
    *,
    scope_known: bool = True,
    strict: bool = False,
    allow_trivial: bool = False,
    gh_lookup=None,
) -> tuple[list[str], list[str]]:
    """The branch<->issue gate for preflight.

    Returns (warnings, failures): the warning channel is separate from failures and the
    receipt. gh_lookup(ref) -> {"state", "labels", "is_pr"} or {"error": str}; None = gh
    unavailable. An empty commit range (subjects == []) is silently skipped, even strict.

    Submission-path enforcement: an issue with size:M/L without phase:action means
    implementation before the CONCLUSION gate — a failure (the delivery is not
    recognized). size:S (Fast-Track, single source agents/collegium.md §3) needs no
    gate. A hotfix is declared by the coordinator only — then an explicit --trivial,
    marked. gh unavailable/error — a warning, never an error.
    """
    warnings: list[str] = []
    failures: list[str] = []
    if not scope_known:
        warnings.append("board-link: no origin; the branch-issue check is skipped")
        return warnings, failures
    if not [s for s in (commit_subjects or []) if s.strip()]:
        return warnings, failures  # empty base..HEAD — silently skipped, even strict

    ref = extract_issue_refs(branch, commit_subjects)
    kind = classify_changes(files, added_lines)
    if kind == "trivial":
        return warnings, failures  # bypass BEFORE any gh calls
    if allow_trivial:
        warnings.append("board-link: explicit bypass (--trivial) — branch-issue check skipped")
        return warnings, failures

    if ref is None:
        msg = "board-link: the branch and commit subjects reference no issue — open an issue or use --trivial"
        if strict:
            failures.append(msg)
        else:
            warnings.append(msg)
        return warnings, failures

    if gh_lookup is None:
        warnings.append(f"board-link: issue #{ref} not verified (gh/network unavailable)")
        return warnings, failures
    info = gh_lookup(ref)
    if info.get("error"):
        warnings.append(f"board-link: issue #{ref} not verified ({info['error']})")
    elif info.get("is_pr"):
        warnings.append(f"board-link: #{ref} points to a PR, not an issue")
    elif info.get("state") != "open":
        warnings.append(f"board-link: issue #{ref} is not open (state={info.get('state')})")
    elif not any(str(label).startswith("status:") for label in info.get("labels", [])):
        warnings.append(f"board-link: issue #{ref} has no status:* label")
    if (
        info.get("state") == "open"
        and any(str(label).startswith("status:") for label in info.get("labels", []))
    ):
        labels = [str(label) for label in info.get("labels", [])]
        if any(label in ("size:M", "size:L") for label in labels) and "phase:action" not in labels:
            failures.append(
                f"board-link: issue #{ref} size:M/L without phase:action — "
                "implementation before the CONCLUSION gate is not recognized; "
                "ask the coordinator to open phase:action "
                "(a hotfix is declared by the coordinator only — then an explicit --trivial)"
            )
    return warnings, failures


def audit_pr_findings(prs: list[dict], lookup) -> list[str]:
    """--audit-prs core: PR<->issue link violations against 'Issue: #NN'."""
    findings: list[str] = []
    for pr in prs or []:
        num = pr.get("number")
        title = (pr.get("title") or "").strip()
        refs = sorted(set(extract_pr_issue_refs(pr.get("body"))))
        if not refs:
            findings.append(f"PR #{num} \"{title}\": no 'Issue: #NN' line")
            continue
        for n in refs:
            info = lookup(n) or {"error": "no data"}
            if info.get("error"):
                findings.append(f"PR #{num}: issue #{n} could not be verified ({info['error']})")
            elif info.get("is_pr"):
                findings.append(f"PR #{num}: 'Issue: #{n}' points to a PR, not an issue")
            elif info.get("state") != "open":
                findings.append(f"PR #{num}: issue #{n} is not open (state={info.get('state')})")
            elif not any(str(label).startswith("status:") for label in info.get("labels", [])):
                findings.append(f"PR #{num}: issue #{n} has no status:* label")
    return findings


def soft_run(argv: list[str], cwd: Path = ROOT) -> subprocess.CompletedProcess[str]:
    """subprocess without a crash when the binary is missing from PATH (soft-check, never error)."""
    try:
        return subprocess.run(argv, cwd=cwd, text=True, capture_output=True, check=False)
    except FileNotFoundError:
        return subprocess.CompletedProcess(
            argv, returncode=127, stdout="",
            stderr=f"{argv[0]} unavailable (not found in PATH)",
        )


def _gh(argv: list[str]) -> subprocess.CompletedProcess[str]:
    return soft_run(["gh", *argv])


def _git(argv: list[str]) -> subprocess.CompletedProcess[str]:
    return soft_run(argv)


def _issue_lookup_from_gh(repo: str):
    def lookup(ref: int) -> dict:
        if not repo:
            return {"error": "cannot determine the repository (gh repo view)"}
        res = _gh(["api", f"repos/{repo}/issues/{ref}", "--jq", ISSUE_JQ])
        if res.returncode != 0:
            first = (res.stderr.strip().splitlines() or ["gh api failed"])[0]
            return {"error": first}
        try:
            return json.loads(res.stdout)
        except ValueError:
            return {"error": "unexpected gh api response"}
    return lookup


def cmd_audit_prs() -> int:
    res = _gh(["pr", "list", "--state", "open", "--json", "number,title,body", "--limit", "200"])
    if res.returncode != 0:
        print(f"board_link: gh pr list failed: {res.stderr.strip()}", file=sys.stderr)
        return 1
    prs = json.loads(res.stdout or "[]")
    repo_res = _gh(["repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner"])
    lookup = _issue_lookup_from_gh(repo_res.stdout.strip() if repo_res.returncode == 0 else "")
    findings = audit_pr_findings(prs, lookup)
    if findings:
        print("board_link: PR-issue violations:")
        for f in findings:
            print(f"  - {f}")
        return 1
    print("board_link: PR-issue — no violations")
    return 0


def cmd_stale_report(hours: int) -> int:
    issues: list[dict] = []
    res = _gh(["issue", "list", "--state", "open", "--label", "status:in-progress",
               "--json", "number,title,updatedAt", "--limit", "200"])
    if res.returncode != 0:
        print(f"board_link: gh unavailable, the report is incomplete: {res.stderr.strip()}", file=sys.stderr)
    else:
        issues = json.loads(res.stdout or "[]")

    pr_refs: set[int] = set()
    pres = _gh(["pr", "list", "--state", "open", "--json", "number,body", "--limit", "200"])
    if pres.returncode == 0:
        for pr in json.loads(pres.stdout or "[]"):
            pr_refs.update(extract_pr_issue_refs(pr.get("body")))

    branches: list[str] = []
    br = _git(["git", "ls-remote", "--heads", "origin"])
    if br.returncode == 0:
        for line in br.stdout.splitlines():
            m = REMOTE_BRANCH_RE.search(line.strip())
            if m:
                branches.append(m.group(1))

    entries = stale_entries(issues, branches, pr_refs, datetime.now(timezone.utc), hours)
    if not entries:
        print("board_link: no stalled issues (status:in-progress without a branch/PR)")
        return 0
    print(f"board_link: stalled issues (status:in-progress, older than {hours}h, no branch/PR):")
    for e in entries:
        print(f"  - #{e['number']} — {e['age_hours']}h — {e['reason']} — post a 📣 PING marker")
    return 0


def validate_delivery_mail(issue: int, mail_path: Path) -> list[str]:
    """Checks the local DELIVERED letter before the card moves to status:review."""
    if not mail_path.is_file():
        return [f"delivery letter not found: {mail_path}"]
    text = mail_path.read_text(encoding="utf-8")
    first = text.splitlines()[0] if text.splitlines() else ""
    errors: list[str] = []
    if not first.startswith(f"📬 DELIVERED #{issue} —"):
        errors.append(f"the first line must be `📬 DELIVERED #{issue} — ...`")
    if not re.search(rf"(?m)^Relates #{issue}\s*$", text):
        errors.append(f"the letter must carry `Relates #{issue}`")
    if not re.search(r"(?mi)^Branch:\s*\S+", text):
        errors.append("the letter must carry a `Branch:` line")
    if not re.search(r"(?mi)^Range:\s*[0-9a-f]{40}\.\.[0-9a-f]{40}\s*$", text) :
        errors.append("the letter must carry the full SHA range (Range: 40hex..40hex)")
    if not re.search(r"(?mi)^HEAD SHA:\s*[0-9a-f]{40}\s*$", text):
        errors.append("the letter must carry the full HEAD SHA (40 hex chars)")
    range_match = re.search(r"(?mi)^Range:\s*([0-9a-f]{40})\.\.([0-9a-f]{40})\s*$", text)
    head_match = re.search(r"(?mi)^HEAD SHA:\s*([0-9a-f]{40})\s*$", text)
    if range_match and head_match and range_match.group(2) != head_match.group(1):
        errors.append("the range end must match the HEAD SHA")
    receipt = re.search(r"(?im)^.*PREFLIGHT(?: OK| FAILED| BLOCKED).*\bbranch=([^\s|]+).*\bhead=([0-9a-f]{40}).*$", text)
    if not re.search(r"(?i)PREFLIGHT(?: OK| FAILED| BLOCKED)", text):
        errors.append("the letter must carry a PREFLIGHT receipt line")
    elif not receipt:
        errors.append("the PREFLIGHT receipt must carry branch= and a full head=")
    elif receipt and head_match:
        branch_match = re.search(r"(?mi)^Branch:\\s*(\\S+)", text)
        if branch_match and receipt.group(1) != branch_match.group(1):
            errors.append("the receipt branch must match the Branch: line")
        if receipt.group(2) != head_match.group(1):
            errors.append("the receipt head must match the HEAD SHA")
    if errors:
        return errors
    return []


def _positive_issue(text: str) -> int:
    try:
        value = int(text.removeprefix("#"))
    except ValueError:
        raise argparse.ArgumentTypeError("ISSUE must be a positive issue number")
    if value <= 0:
        raise argparse.ArgumentTypeError("ISSUE must be a positive issue number")
    return value


def validate_delivery_tip(issue: int, mail_path: Path) -> list[str]:
    """Bind the receipt to this branch and reject post-review code drift."""
    text = mail_path.read_text(encoding="utf-8") if mail_path.is_file() else ""
    branch_match = re.search(r"(?mi)^Branch:\\s*(\\S+)", text)
    range_match = re.search(r"(?mi)^Range:\s*([0-9a-f]{40})\.\.([0-9a-f]{40})\s*$", text)
    head_match = re.search(r"(?mi)^HEAD SHA:\s*([0-9a-f]{40})\s*$", text)
    if not branch_match or not range_match or not head_match:
        return []  # Format errors are reported by validate_delivery_mail.
    branch, base, ranged_head = branch_match.group(1), range_match.group(1), range_match.group(2)
    head = head_match.group(1)
    errors: list[str] = []
    current = _git(["git", "branch", "--show-current"])
    tip = _git(["git", "rev-parse", "HEAD"])
    if current.returncode != 0 or tip.returncode != 0:
        return ["cannot check the current branch/HEAD via git"]
    if current.stdout.strip() != branch:
        errors.append(f"the letter names branch {branch}; the current branch is {current.stdout.strip()}")
    if ranged_head != head:
        errors.append("the range end must match the HEAD SHA")
    ancestor = _git(["git", "merge-base", "--is-ancestor", base, head])
    if ancestor.returncode != 0:
        errors.append("the range start is not an ancestor of the claimed HEAD SHA")
    present = _git(["git", "cat-file", "-e", f"{head}^{{commit}}"])
    if present.returncode != 0:
        errors.append("the claimed HEAD SHA is absent from local history")
    drift = _git(["git", "diff", "--name-only", f"{head}..{tip.stdout.strip()}"])
    expected_mail = f"docs/audit/{issue}-MAIL.md"
    if drift.returncode != 0:
        errors.append("cannot check changes after the verified HEAD SHA")
    else:
        changed = {line.strip() for line in drift.stdout.splitlines() if line.strip()}
        if changed - {expected_mail}:
            errors.append("code changed after the verified HEAD SHA: " + ", ".join(sorted(changed - {expected_mail})))
    return errors


def cmd_audit_delivered(issue: int, mail_path: Path | None = None) -> int:
    path = mail_path or ROOT / "docs" / "audit" / f"{issue}-MAIL.md"
    errors = validate_delivery_mail(issue, path)
    if not errors:
        errors.extend(validate_delivery_tip(issue, path))
    if errors:
        for error in errors:
            print(f"board_link: DELIVERED FAIL: {error}", file=sys.stderr)
        return 1
    print(f"board_link: DELIVERED OK — #{issue}: {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}")
    print("Moving to status:review is allowed only now, after the letter check.")
    return 0


def _positive_hours(text: str) -> int:
    try:
        value = int(text)
    except ValueError:
        raise argparse.ArgumentTypeError(f"HOURS must be a positive integer; got: {text!r}")
    if value <= 0:
        raise argparse.ArgumentTypeError(f"HOURS must be a positive integer; got: {text!r}")
    return value


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="board_link — the machine link work<->issue<->board")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--audit-prs", action="store_true", help="Check open PRs for an issue link (canon 'Issue: #NN', tolerant parse) and the issue status")
    group.add_argument("--stale-report", dest="stale_report", metavar="HOURS", type=_positive_hours,
                       nargs="?", const=STALE_DEFAULT_HOURS, default=None,
                       help=f"Report stalled in-progress issues older than HOURS hours (default {STALE_DEFAULT_HOURS})")
    group.add_argument("--hygiene", action="store_true",
                       help="Report closed issues with active labels (the local cleanup replay)")
    group.add_argument("--audit-delivered", metavar="ISSUE", type=_positive_issue,
                       help="Check the 📬 DELIVERED #ISSUE letter before status:review")
    parser.add_argument("--fix", action="store_true",
                        help="With --hygiene: strip status/phase labels from closed issues (to:*/type:* untouched)")
    args = parser.parse_args(argv)

    if args.audit_prs:
        return cmd_audit_prs()
    if args.audit_delivered is not None:
        return cmd_audit_delivered(args.audit_delivered)
    if args.hygiene:
        return cmd_hygiene(fix=args.fix)
    return cmd_stale_report(int(args.stale_report))


if __name__ == "__main__":
    raise SystemExit(main())
