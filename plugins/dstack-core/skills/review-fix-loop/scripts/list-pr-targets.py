#!/usr/bin/env python3
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import math
import re
import subprocess
import sys
from urllib.parse import quote, urlencode

DEFAULT_TIMEOUT_S = 60.0
DEFAULT_MERGED_LIMIT = 20
GITHUB_PAGE_SIZE = 50
GITLAB_PER_PAGE = 100
CI_BOT_LOGINS = frozenset({"codecov"})

GITHUB_LIST_QUERY = """
query ListPRs(
  $owner: String!,
  $repo: String!,
  $state: PullRequestState!,
  $base: String,
  $first: Int!,
  $endCursor: String
) {
  repository(owner: $owner, name: $repo) {
    pullRequests(
      states: [$state],
      baseRefName: $base,
      first: $first,
      orderBy: {field: UPDATED_AT, direction: DESC},
      after: $endCursor
    ) {
      nodes {
        number
        title
        url
        state
        isDraft
        mergeable
        baseRefName
        baseRefOid
        headRefName
        headRefOid
        isCrossRepository
        maintainerCanModify
        updatedAt
        mergedAt
        mergeCommit { oid }
        author { login }
        baseRepository { nameWithOwner }
        headRepository { nameWithOwner }
        reviewThreads(first: 50) {
          totalCount
          pageInfo { hasNextPage }
          nodes { isResolved }
        }
        comments(first: 50) {
          totalCount
          pageInfo { hasNextPage }
          nodes {
            author { login }
            body
            createdAt
          }
        }
        reviews(first: 50) {
          totalCount
          pageInfo { hasNextPage }
          nodes {
            author { login }
            body
            state
            submittedAt
          }
        }
      }
      pageInfo {
        hasNextPage
        endCursor
      }
    }
  }
}
"""

GITHUB_OPEN_FOLLOWUPS_QUERY = """
query OpenFollowups($owner: String!, $repo: String!, $endCursor: String) {
  repository(owner: $owner, name: $repo) {
    pullRequests(
      states: [OPEN],
      first: 50,
      orderBy: {field: UPDATED_AT, direction: DESC},
      after: $endCursor
    ) {
      nodes {
        number
        title
        url
        headRefName
        baseRefName
      }
      pageInfo {
        hasNextPage
        endCursor
      }
    }
  }
}
"""


class HelperError(Exception):
    def __init__(self, code: str, message: str, details: dict | None = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details if isinstance(details, dict) else {}


def emit_error(err: HelperError, context: dict | None = None) -> None:
    payload: dict = {"error": err.code, "message": err.message}
    if context:
        payload.update(context)
    payload.update(err.details)
    print(json.dumps(payload, indent=2, sort_keys=True), file=sys.stderr)


def check_repo(raw: str | None) -> str:
    repo = (raw or "").strip()
    if not repo or "://" in repo or any(ch.isspace() for ch in repo):
        raise HelperError("usage", f"repository must look like OWNER/REPO: {raw!r}")
    parts = repo.split("/")
    if len(parts) != 2 or not all(parts):
        raise HelperError("usage", f"repository must look like OWNER/REPO: {raw!r}")
    for segment in parts:
        if not all(ch.isalnum() or ch in "._-" for ch in segment):
            raise HelperError("usage", f"repository segment has an illegal character: {segment!r}")
    return repo


def check_host(raw: str | None) -> str:
    host = (raw or "").strip()
    if not host:
        raise HelperError("usage", "host must not be empty")
    if "://" in host or "/" in host or "@" in host or any(ch.isspace() for ch in host):
        raise HelperError("usage", f"host must be a bare hostname, not a URL or path: {raw!r}")
    return host


def check_project(raw: str | None) -> str:
    project = (raw or "").strip()
    if not project or "/" not in project or project.startswith("/") or project.endswith("/"):
        raise HelperError("usage", f"project must look like GROUP/PROJECT: {raw!r}")
    for segment in project.split("/"):
        if not segment or not all(ch.isalnum() or ch in "._-" for ch in segment):
            raise HelperError("usage", f"project segment is invalid in {raw!r}: {segment!r}")
    return project


def check_limit(raw: object, state: str) -> int:
    if raw is None:
        return 0 if state == "open" else DEFAULT_MERGED_LIMIT
    if type(raw) is bool:
        raise HelperError("usage", f"limit must be a non-negative integer: {raw!r}")
    try:
        limit = int(raw)
    except (TypeError, ValueError) as err:
        raise HelperError("usage", f"limit must be a non-negative integer: {raw!r}") from err
    if limit < 0:
        raise HelperError("usage", f"limit must be >= 0: {raw!r}")
    return limit


def parse_iso_timestamp(raw: object, field_name: str = "timestamp", error_code: str = "usage") -> datetime:
    if not isinstance(raw, str) or not raw.strip():
        raise HelperError(error_code, f"{field_name} must be a non-empty ISO-8601 string: {raw!r}")
    text = raw.strip()
    if text.endswith(("Z", "z")):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError as err:
        raise HelperError(error_code, f"invalid ISO-8601 {field_name}: {raw!r}") from err
    if dt.tzinfo is None:
        raise HelperError(error_code, f"{field_name} must include timezone offset or Z: {raw!r}")
    return dt.astimezone(timezone.utc)


def check_since(raw: str | None) -> tuple[str | None, datetime | None]:
    if raw is None:
        return None, None
    dt = parse_iso_timestamp(raw, "since")
    return dt.isoformat(), dt


def check_optional_filter(raw: str | None, name: str) -> str | None:
    if raw is None:
        return None
    val = raw.strip()
    if not val:
        raise HelperError("usage", f"--{name} must not be empty when specified")
    return val


def check_include_all_open(include_all_open: bool, state: str) -> bool:
    if include_all_open and state != "open":
        raise HelperError("usage", "--include-all-open is only valid with --state open")
    return bool(include_all_open)


def check_include_forks(include_forks: bool, state: str) -> bool:
    if include_forks and state != "open":
        raise HelperError("usage", "--include-forks is only valid with --state open")
    return bool(include_forks)


def check_timeout(raw: object) -> float:
    if type(raw) is bool:
        raise HelperError("usage", f"timeout must be a positive number of seconds: {raw!r}")
    try:
        timeout_s = float(raw)
    except (TypeError, ValueError) as err:
        raise HelperError("usage", f"timeout must be a positive number of seconds: {raw!r}") from err
    if not math.isfinite(timeout_s) or timeout_s <= 0:
        raise HelperError("usage", f"timeout must be a positive finite number of seconds: {raw!r}")
    return timeout_s


def _run(argv: list[str], timeout_s: float, label: str, input_text: str | None = None) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            argv,
            input=input_text,
            stdin=subprocess.DEVNULL if input_text is None else None,
            capture_output=True,
            text=True,
            timeout=timeout_s,
            check=False,
        )
    except subprocess.TimeoutExpired as err:
        raise HelperError("timeout", f"command timed out after {timeout_s:g}s: {label}", {"endpoint": label}) from err
    except UnicodeDecodeError as err:
        raise HelperError("subprocess_failed", f"output not UTF-8 for {label}", {"endpoint": label}) from err
    except OSError as err:
        raise HelperError("subprocess_failed", f"failed to run {argv[0]} for {label}: {err}", {"endpoint": label}) from err


def _run_json(argv: list[str], timeout_s: float, label: str, input_text: str | None = None) -> object:
    proc = _run(argv, timeout_s, label, input_text=input_text)
    if proc.returncode != 0:
        raise HelperError(
            "subprocess_failed",
            f"command failed (exit {proc.returncode}): {label}",
            {"endpoint": label, "exit": proc.returncode, "stderr": (proc.stderr or "")[:2000]},
        )
    if not (proc.stdout or "").strip():
        raise HelperError("malformed_payload", f"empty output from {label}", {"endpoint": label})
    try:
        return json.loads(proc.stdout)
    except json.JSONDecodeError as err:
        raise HelperError("malformed_payload", f"invalid JSON from {label}: {err}", {"endpoint": label}) from err


def resolve_github_repo(explicit_repo: str | None, timeout_s: float) -> str:
    if explicit_repo is not None:
        return check_repo(explicit_repo)
    proc = _run(["gh", "repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner"], timeout_s, "gh repo view")
    if proc.returncode != 0 or not (proc.stdout or "").strip():
        raise HelperError(
            "repo_unresolved",
            "could not resolve GitHub OWNER/REPO from current directory; pass --repo OWNER/REPO",
            {"stderr": (proc.stderr or "")[:1000]},
        )
    return check_repo(proc.stdout.strip())


def _github_graphql(query: str, variables: dict, timeout_s: float, label: str) -> dict:
    body = json.dumps({"query": query, "variables": variables})
    payload = _run_json(["gh", "api", "graphql", "--input", "-"], timeout_s, label, input_text=body)
    if not isinstance(payload, dict):
        raise HelperError("malformed_payload", f"expected JSON object from {label}", {"endpoint": label})
    errors = payload.get("errors")
    if isinstance(errors, list) and errors:
        raise HelperError("graphql_error", f"GraphQL errors from {label}", {"endpoint": label, "errors": errors[:5]})
    data = payload.get("data")
    if not isinstance(data, dict):
        raise HelperError("malformed_payload", f"missing data object from {label}", {"endpoint": label})
    return data


def _conn_truncated(conn: dict, nodes: list) -> bool:
    page_info = conn.get("pageInfo") or {}
    if page_info.get("hasNextPage") is True:
        return True
    total = conn.get("totalCount")
    if type(total) is int and total > len(nodes):
        return True
    return False


def _is_non_author_actionable_entry(entry: dict, pr_author_login: str | None, state: str, merged_at: datetime | None, time_key: str) -> bool:
    if not isinstance(entry, dict):
        return False
    body = entry.get("body")
    if not isinstance(body, str) or not body.strip():
        return False
    author_obj = entry.get("author")
    actor = author_obj.get("login") if isinstance(author_obj, dict) else None
    if isinstance(actor, str):
        actor_lower = actor.lower()
        if actor_lower in CI_BOT_LOGINS:
            return False
        if pr_author_login is not None and actor_lower == pr_author_login.lower():
            return False
    if state == "merged" and merged_at is not None:
        ts_raw = entry.get(time_key)
        if not isinstance(ts_raw, str) or not ts_raw.strip():
            return True
        try:
            entry_dt = parse_iso_timestamp(ts_raw, time_key)
        except HelperError:
            return True
        return entry_dt >= merged_at
    return True


def classify_github_actionable(node: dict, state: str) -> tuple[bool, list[str]]:
    reasons: list[str] = []
    pr_author_obj = node.get("author")
    pr_author_login = pr_author_obj.get("login") if isinstance(pr_author_obj, dict) else None
    merged_at: datetime | None = None
    if state == "merged" and isinstance(node.get("mergedAt"), str) and node["mergedAt"].strip():
        try:
            merged_at = parse_iso_timestamp(node["mergedAt"], "mergedAt")
        except HelperError:
            merged_at = None

    threads_conn = node.get("reviewThreads") or {}
    thread_nodes = threads_conn.get("nodes") or []
    if any(isinstance(t, dict) and t.get("isResolved") is False for t in thread_nodes):
        reasons.append("unresolved_threads")
    elif _conn_truncated(threads_conn, thread_nodes):
        reasons.append("truncated_review_threads")

    comments_conn = node.get("comments") or {}
    comment_nodes = comments_conn.get("nodes") or []
    if any(_is_non_author_actionable_entry(c, pr_author_login, state, merged_at, "createdAt") for c in comment_nodes):
        reasons.append("post_merge_comments" if state == "merged" else "top_level_comments")
    elif _conn_truncated(comments_conn, comment_nodes):
        reasons.append("truncated_comments")

    reviews_conn = node.get("reviews") or {}
    review_nodes = reviews_conn.get("nodes") or []
    if any(_is_non_author_actionable_entry(r, pr_author_login, state, merged_at, "submittedAt") for r in review_nodes):
        reasons.append("post_merge_reviews" if state == "merged" else "review_bodies")
    elif _conn_truncated(reviews_conn, review_nodes):
        reasons.append("truncated_reviews")

    if state == "open" and node.get("mergeable") == "CONFLICTING":
        reasons.append("merge_conflicts")

    return len(reasons) > 0, reasons


def classify_gitlab_actionable(mr: dict, state: str = "open") -> tuple[bool, list[str]]:
    reasons: list[str] = []
    blocking_resolved = mr.get("blocking_discussions_resolved")
    if blocking_resolved is False:
        reasons.append("unresolved_discussions")
    user_notes = mr.get("user_notes_count")
    if type(user_notes) is int and user_notes > 0:
        reasons.append("notes_present")
    if state == "open" and (mr.get("detailed_merge_status") == "conflict" or mr.get("has_conflicts") is True):
        reasons.append("merge_conflicts")
    if blocking_resolved is None and user_notes is None:
        reasons.append("incomplete_metadata")
    return len(reasons) > 0, reasons


def match_existing_followups(target_id: int, open_items: list[dict], provider: str) -> list[dict]:
    if provider == "github":
        branch_re = re.compile(rf"^followup/pr-{target_id}(?:-|$)")
        title_re = re.compile(rf"follow-?up.*#{target_id}(?!\d)", re.IGNORECASE)
        branch_key = "head_ref"
    else:
        branch_re = re.compile(rf"^followup/mr-{target_id}(?:-|$)")
        title_re = re.compile(rf"follow-?up.*!{target_id}(?!\d)", re.IGNORECASE)
        branch_key = "head_ref"

    hits: list[dict] = []
    for item in open_items:
        branch = item.get(branch_key) or ""
        title = item.get("title") or ""
        if branch_re.search(branch) or title_re.search(title):
            hits.append(item)
    return hits


def _same_repo(child: dict, parent: dict, provider: str) -> bool:
    if provider == "github":
        base_repo = child.get("base_repo")
        head_repo = parent.get("head_repo")
        return bool(base_repo and head_repo and base_repo.lower() == head_repo.lower())
    target_pid = child.get("target_project_id")
    source_pid = parent.get("source_project_id")
    return type(target_pid) is int and type(source_pid) is int and target_pid == source_pid


def build_execution_waves(targets: list[dict], state: str, provider: str) -> list[dict]:
    if not targets:
        return []
    if state == "merged":
        branch_prefix = "pr" if provider == "github" else "mr"
        for t in targets:
            t["depends_on"] = []
            t["wave"] = 0
            t["suggested_followup_branch"] = f"followup/{branch_prefix}-{t['id']}-review"
        return [{"wave": 0, "target_ids": sorted(t["id"] for t in targets)}]

    parents_by_id: dict[int, list[int]] = {}
    children_by_id: dict[int, list[int]] = {t["id"]: [] for t in targets}
    in_degree: dict[int, int] = {}

    for child in targets:
        cid = child["id"]
        deps: list[int] = []
        for candidate in targets:
            pid = candidate["id"]
            if pid == cid:
                continue
            if child.get("base_ref") == candidate.get("head_ref") and _same_repo(child, candidate, provider):
                deps.append(pid)
        deps.sort()
        parents_by_id[cid] = deps
        in_degree[cid] = len(deps)
        for pid in deps:
            children_by_id[pid].append(cid)

    target_by_id = {t["id"]: t for t in targets}
    waves: list[dict] = []
    ready = sorted(tid for tid, deg in in_degree.items() if deg == 0)
    placed = 0
    wave_idx = 0

    while ready:
        waves.append({"wave": wave_idx, "target_ids": ready})
        next_ready: list[int] = []
        for tid in ready:
            target_by_id[tid]["depends_on"] = parents_by_id[tid]
            target_by_id[tid]["wave"] = wave_idx
            placed += 1
            for cid in children_by_id[tid]:
                in_degree[cid] -= 1
                if in_degree[cid] == 0:
                    next_ready.append(cid)
        ready = sorted(next_ready)
        wave_idx += 1

    if placed != len(targets):
        remaining = sorted(tid for tid, deg in in_degree.items() if deg > 0)
        raise HelperError(
            "dependency_cycle",
            "cycle detected in open PR/MR base-to-head stack",
            {"cycle_target_ids": remaining},
        )
    return waves


def _is_cross_repo_target(item: dict) -> bool:
    if item.get("is_cross_repository") is True:
        return True
    base_repo = item.get("base_repo")
    if base_repo is not None:
        head_repo = item.get("head_repo")
        return not head_repo or head_repo.lower() != base_repo.lower()
    target_pid = item.get("target_project_id")
    if target_pid is not None:
        source_pid = item.get("source_project_id")
        return source_pid is None or source_pid != target_pid
    return False


def bucket_target(
    item: dict,
    is_draft: bool,
    is_act: bool,
    include_drafts: bool,
    actionable: list[dict],
    skipped_clean: list[dict],
    skipped_drafts: list[dict],
    state: str = "open",
    include_all_open: bool = False,
    skipped_untrusted_forks: list[dict] | None = None,
    include_forks: bool = False,
) -> None:
    if state == "open" and _is_cross_repo_target(item):
        item["untrusted_fork_head"] = True
        if not include_forks:
            if skipped_untrusted_forks is not None:
                skipped_untrusted_forks.append(item)
            return
        item["sandbox_required"] = True
    if is_draft and not include_drafts:
        skipped_drafts.append(item)
    elif is_act:
        actionable.append(item)
    elif state == "open" and include_all_open:
        item["actionable_reasons"] = ["ci_inspection_pending"]
        actionable.append(item)
    else:
        skipped_clean.append(item)


def compute_coverage(
    total_scanned: int,
    actionable: list,
    skipped_clean: list,
    skipped_drafts: list,
    truncated_by_limit: bool,
    stopped_by_since: bool,
    skipped_untrusted_forks: list | None = None,
) -> dict:
    return {
        "total_scanned": total_scanned,
        "actionable_count": len(actionable),
        "skipped_clean_count": len(skipped_clean),
        "skipped_draft_count": len(skipped_drafts),
        "skipped_untrusted_forks_count": len(skipped_untrusted_forks or []),
        "complete": not truncated_by_limit,
        "truncated_by_limit": truncated_by_limit,
        "stopped_by_since": stopped_by_since,
    }


def _normalize_github_target(node: dict, state: str, reasons: list[str]) -> dict:
    author_obj = node.get("author")
    base_repo_obj = node.get("baseRepository")
    head_repo_obj = node.get("headRepository")
    merge_commit_obj = node.get("mergeCommit")
    base_repo = base_repo_obj.get("nameWithOwner") if isinstance(base_repo_obj, dict) else None
    head_repo = head_repo_obj.get("nameWithOwner") if isinstance(head_repo_obj, dict) else None
    is_cross = bool(node.get("isCrossRepository")) or (
        base_repo is not None and (head_repo is None or head_repo.lower() != base_repo.lower())
    )
    return {
        "id": node["number"],
        "number": node["number"],
        "title": node.get("title") or "",
        "url": node.get("url") or "",
        "state": state,
        "is_draft": bool(node.get("isDraft")),
        "mergeable": node.get("mergeable"),
        "author": author_obj.get("login") if isinstance(author_obj, dict) else None,
        "base_ref": node.get("baseRefName") or "",
        "base_oid": node.get("baseRefOid"),
        "base_repo": base_repo,
        "head_ref": node.get("headRefName") or "",
        "head_oid": node.get("headRefOid"),
        "head_repo": head_repo,
        "is_cross_repository": is_cross,
        "maintainer_can_modify": node.get("maintainerCanModify"),
        "updated_at": node.get("updatedAt"),
        "merged_at": node.get("mergedAt"),
        "merge_commit_oid": merge_commit_obj.get("oid") if isinstance(merge_commit_obj, dict) else None,
        "actionable_reasons": reasons,
    }


def _fetch_github_open_followups(owner: str, repo_name: str, timeout_s: float) -> list[dict]:
    items: list[dict] = []
    cursor: str | None = None
    while True:
        data = _github_graphql(
            GITHUB_OPEN_FOLLOWUPS_QUERY,
            {"owner": owner, "repo": repo_name, "endCursor": cursor},
            timeout_s,
            "gh graphql OpenFollowups",
        )
        repo_obj = data.get("repository")
        if not isinstance(repo_obj, dict) or not isinstance(repo_obj.get("pullRequests"), dict):
            raise HelperError("malformed_payload", "missing repository.pullRequests in OpenFollowups response")
        prs = repo_obj["pullRequests"]
        for node in prs.get("nodes") or []:
            if isinstance(node, dict):
                items.append({
                    "id": node["number"],
                    "number": node["number"],
                    "title": node.get("title") or "",
                    "url": node.get("url") or "",
                    "head_ref": node.get("headRefName") or "",
                    "base_ref": node.get("baseRefName") or "",
                })
        page_info = prs.get("pageInfo") or {}
        if page_info.get("hasNextPage") is False:
            break
        if page_info.get("hasNextPage") is not True or not page_info.get("endCursor"):
            raise HelperError("incomplete_fetch", "OpenFollowups pagination missing valid pageInfo")
        cursor = page_info["endCursor"]
    return items


def fetch_github_targets(
    repo_slug: str,
    state: str,
    limit: int,
    since_dt: datetime | None,
    base: str | None,
    author: str | None,
    include_drafts: bool,
    timeout_s: float,
    include_all_open: bool = False,
    include_forks: bool = False,
) -> dict:
    owner, repo_name = repo_slug.split("/")
    gh_state = "OPEN" if state == "open" else "MERGED"
    actionable: list[dict] = []
    skipped_clean: list[dict] = []
    skipped_drafts: list[dict] = []
    skipped_untrusted_forks: list[dict] = []

    cursor: str | None = None
    total_scanned = 0
    truncated_by_limit = False
    stopped_by_since = False

    while True:
        remaining = (limit - total_scanned) if limit > 0 else GITHUB_PAGE_SIZE
        if limit > 0 and remaining <= 0:
            break
        first = min(GITHUB_PAGE_SIZE, remaining)
        data = _github_graphql(
            GITHUB_LIST_QUERY,
            {
                "owner": owner,
                "repo": repo_name,
                "state": gh_state,
                "base": base,
                "first": first,
                "endCursor": cursor,
            },
            timeout_s,
            f"gh graphql ListPRs({gh_state})",
        )
        repo_obj = data.get("repository")
        if not isinstance(repo_obj, dict) or not isinstance(repo_obj.get("pullRequests"), dict):
            raise HelperError("malformed_payload", "missing repository.pullRequests in ListPRs response")
        prs = repo_obj["pullRequests"]
        nodes = prs.get("nodes")
        if not isinstance(nodes, list):
            raise HelperError("malformed_payload", "pullRequests.nodes is not a list")
        page_info = prs.get("pageInfo") or {}
        has_next = page_info.get("hasNextPage")
        if has_next not in (True, False):
            raise HelperError("incomplete_fetch", "pullRequests.pageInfo.hasNextPage missing")

        for idx, node in enumerate(nodes):
            if not isinstance(node, dict) or type(node.get("number")) is not int:
                raise HelperError("malformed_payload", "pull request node missing integer number")
            if since_dt is not None:
                updated_raw = node.get("updatedAt")
                if isinstance(updated_raw, str) and updated_raw.strip():
                    if parse_iso_timestamp(updated_raw, "updatedAt", "malformed_payload") < since_dt:
                        stopped_by_since = True
                        break
            total_scanned += 1
            pr_author = ((node.get("author") or {}).get("login")) if isinstance(node.get("author"), dict) else None
            base_ok = (not base) or (node.get("baseRefName") == base)
            author_ok = (not author) or (bool(pr_author) and pr_author.lower() == author.lower())
            if base_ok and author_ok:
                is_draft = bool(node.get("isDraft"))
                is_act, reasons = classify_github_actionable(node, state)
                item = _normalize_github_target(node, state, reasons)
                bucket_target(
                    item,
                    is_draft,
                    is_act,
                    include_drafts,
                    actionable,
                    skipped_clean,
                    skipped_drafts,
                    state=state,
                    include_all_open=include_all_open,
                    skipped_untrusted_forks=skipped_untrusted_forks,
                    include_forks=include_forks,
                )

            if limit > 0 and total_scanned >= limit:
                has_more_on_page = idx + 1 < len(nodes)
                truncated_by_limit = has_more_on_page or bool(has_next)
                break

        if stopped_by_since or (limit > 0 and total_scanned >= limit) or not has_next:
            break
        cursor = page_info.get("endCursor")
        if not cursor:
            raise HelperError("incomplete_fetch", "hasNextPage is true without endCursor")

    if state == "merged":
        open_items = _fetch_github_open_followups(owner, repo_name, timeout_s)
        for item in actionable + skipped_clean + skipped_drafts:
            item["existing_followup_prs"] = match_existing_followups(item["number"], open_items, "github")

    waves = build_execution_waves(actionable, state, "github")
    return {
        "provider": "github",
        "state": state,
        "target_repo": repo_slug,
        "filters": {
            "limit": limit,
            "since": since_dt.isoformat() if since_dt else None,
            "base": base,
            "author": author,
            "include_drafts": include_drafts,
            "include_all_open": include_all_open,
            "include_forks": include_forks,
        },
        "actionable_targets": actionable,
        "skipped_clean": skipped_clean,
        "skipped_drafts": skipped_drafts,
        "skipped_untrusted_forks": skipped_untrusted_forks,
        "execution_waves": waves,
        "coverage": compute_coverage(
            total_scanned,
            actionable,
            skipped_clean,
            skipped_drafts,
            truncated_by_limit,
            stopped_by_since,
            skipped_untrusted_forks,
        ),
    }


def _fetch_gitlab_mr_page(host: str, project: str, query_params: dict, timeout_s: float) -> list:
    base_path = f"projects/{quote(project, safe='')}/merge_requests"
    endpoint = f"{base_path}?{urlencode(query_params)}"
    payload = _run_json(["glab", "api", "--hostname", host, endpoint, "-X", "GET", "--output", "json"], timeout_s, endpoint)
    if not isinstance(payload, list):
        raise HelperError("malformed_payload", f"expected JSON array from {endpoint}", {"endpoint": endpoint})
    return payload


def _normalize_gitlab_target(mr: dict, state: str, reasons: list[str]) -> dict:
    author_obj = mr.get("author")
    target_pid = mr.get("target_project_id")
    source_pid = mr.get("source_project_id")
    is_cross = (source_pid is None and target_pid is not None) or (
        source_pid is not None and target_pid is not None and source_pid != target_pid
    )
    return {
        "id": mr["iid"],
        "iid": mr["iid"],
        "title": mr.get("title") or "",
        "url": mr.get("web_url") or "",
        "state": state,
        "is_draft": bool(mr.get("draft") or mr.get("work_in_progress")),
        "detailed_merge_status": mr.get("detailed_merge_status"),
        "has_conflicts": bool(mr.get("has_conflicts")),
        "author": author_obj.get("username") if isinstance(author_obj, dict) else None,
        "base_ref": mr.get("target_branch") or "",
        "head_ref": mr.get("source_branch") or "",
        "head_sha": mr.get("sha"),
        "target_project_id": target_pid,
        "source_project_id": source_pid,
        "is_cross_repository": is_cross,
        "updated_at": mr.get("updated_at"),
        "merged_at": mr.get("merged_at"),
        "merge_commit_sha": mr.get("merge_commit_sha"),
        "actionable_reasons": reasons,
    }


def _fetch_gitlab_open_followups(host: str, project: str, timeout_s: float) -> list[dict]:
    items: list[dict] = []
    page = 1
    while True:
        rows = _fetch_gitlab_mr_page(
            host,
            project,
            {"state": "opened", "order_by": "updated_at", "sort": "desc", "per_page": GITLAB_PER_PAGE, "page": page},
            timeout_s,
        )
        for mr in rows:
            if isinstance(mr, dict) and type(mr.get("iid")) is int:
                items.append({
                    "id": mr["iid"],
                    "iid": mr["iid"],
                    "title": mr.get("title") or "",
                    "url": mr.get("web_url") or "",
                    "head_ref": mr.get("source_branch") or "",
                    "base_ref": mr.get("target_branch") or "",
                })
        if len(rows) < GITLAB_PER_PAGE:
            break
        page += 1
    return items


def _gitlab_per_page(limit: int) -> int:
    if 0 < limit < GITLAB_PER_PAGE:
        return limit + 1
    return GITLAB_PER_PAGE


def fetch_gitlab_targets(
    host: str,
    project: str,
    state: str,
    limit: int,
    since_dt: datetime | None,
    base: str | None,
    author: str | None,
    include_drafts: bool,
    timeout_s: float,
    include_all_open: bool = False,
    include_forks: bool = False,
) -> dict:
    gl_state = "opened" if state == "open" else "merged"
    actionable: list[dict] = []
    skipped_clean: list[dict] = []
    skipped_drafts: list[dict] = []
    skipped_untrusted_forks: list[dict] = []

    page = 1
    total_scanned = 0
    truncated_by_limit = False
    stopped_by_since = False
    per_page = _gitlab_per_page(limit)

    while True:
        if limit > 0 and total_scanned >= limit:
            break
        params: dict = {
            "state": gl_state,
            "order_by": "updated_at",
            "sort": "desc",
            "per_page": per_page,
            "page": page,
        }
        if base:
            params["target_branch"] = base
        if author:
            params["author_username"] = author
        if since_dt is not None:
            params["updated_after"] = since_dt.isoformat()

        rows = _fetch_gitlab_mr_page(host, project, params, timeout_s)
        if not rows:
            break

        for idx, mr in enumerate(rows):
            if not isinstance(mr, dict) or type(mr.get("iid")) is not int:
                raise HelperError("malformed_payload", "merge request entry missing integer iid")
            if since_dt is not None:
                updated_raw = mr.get("updated_at")
                if isinstance(updated_raw, str) and updated_raw.strip():
                    if parse_iso_timestamp(updated_raw, "updated_at", "malformed_payload") < since_dt:
                        stopped_by_since = True
                        break
            total_scanned += 1
            mr_author = ((mr.get("author") or {}).get("username")) if isinstance(mr.get("author"), dict) else None
            base_ok = (not base) or (mr.get("target_branch") == base)
            author_ok = (not author) or (bool(mr_author) and mr_author.lower() == author.lower())
            if base_ok and author_ok:
                is_draft = bool(mr.get("draft") or mr.get("work_in_progress"))
                is_act, reasons = classify_gitlab_actionable(mr, state)
                item = _normalize_gitlab_target(mr, state, reasons)
                bucket_target(
                    item,
                    is_draft,
                    is_act,
                    include_drafts,
                    actionable,
                    skipped_clean,
                    skipped_drafts,
                    state=state,
                    include_all_open=include_all_open,
                    skipped_untrusted_forks=skipped_untrusted_forks,
                    include_forks=include_forks,
                )

            if limit > 0 and total_scanned >= limit:
                has_more_on_page = idx + 1 < len(rows)
                if has_more_on_page:
                    truncated_by_limit = True
                elif len(rows) == GITLAB_PER_PAGE:
                    probe = _fetch_gitlab_mr_page(host, project, {**params, "per_page": 1, "page": total_scanned + 1}, timeout_s)
                    truncated_by_limit = len(probe) > 0
                break

        if stopped_by_since or (limit > 0 and total_scanned >= limit) or len(rows) < per_page:
            break
        page += 1

    if state == "merged":
        open_items = _fetch_gitlab_open_followups(host, project, timeout_s)
        for item in actionable + skipped_clean + skipped_drafts:
            item["existing_followup_mrs"] = match_existing_followups(item["iid"], open_items, "gitlab")

    waves = build_execution_waves(actionable, state, "gitlab")
    return {
        "provider": "gitlab",
        "state": state,
        "host": host,
        "project": project,
        "filters": {
            "limit": limit,
            "since": since_dt.isoformat() if since_dt else None,
            "base": base,
            "author": author,
            "include_drafts": include_drafts,
            "include_all_open": include_all_open,
            "include_forks": include_forks,
        },
        "actionable_targets": actionable,
        "skipped_clean": skipped_clean,
        "skipped_drafts": skipped_drafts,
        "skipped_untrusted_forks": skipped_untrusted_forks,
        "execution_waves": waves,
        "coverage": compute_coverage(
            total_scanned,
            actionable,
            skipped_clean,
            skipped_drafts,
            truncated_by_limit,
            stopped_by_since,
            skipped_untrusted_forks,
        ),
    }


def _expect_helper_error(fn, expected_code: str, label: str) -> None:
    try:
        fn()
    except HelperError as err:
        if err.code != expected_code:
            raise AssertionError(f"{label}: expected error {expected_code!r}, got {err.code!r}") from err
        return
    raise AssertionError(f"{label}: expected HelperError({expected_code!r}), succeeded instead")


def run_self_check() -> int:
    checks_run = 0

    gh_stack = [
        {"id": 9, "base_ref": "main", "head_ref": "feat-a", "base_repo": "acme/app", "head_repo": "fork-user/app"},
        {"id": 10, "base_ref": "main", "head_ref": "feat-a", "base_repo": "acme/app", "head_repo": "acme/app"},
        {"id": 11, "base_ref": "feat-a", "head_ref": "feat-b", "base_repo": "acme/app", "head_repo": "acme/app"},
        {"id": 12, "base_ref": "feat-b", "head_ref": "feat-c", "base_repo": "acme/app", "head_repo": "acme/app"},
        {"id": 16, "base_ref": "fork-only", "head_ref": "feat-y", "base_repo": "acme/app", "head_repo": "acme/app"},
        {"id": 17, "base_ref": "main", "head_ref": "fork-only", "base_repo": "acme/app", "head_repo": "fork-user/app"},
    ]
    waves = build_execution_waves(gh_stack, "open", "github")
    assert waves == [
        {"wave": 0, "target_ids": [9, 10, 16, 17]},
        {"wave": 1, "target_ids": [11]},
        {"wave": 2, "target_ids": [12]},
    ], f"unexpected waves: {waves}"
    by_id = {item["id"]: item for item in gh_stack}
    assert by_id[11]["depends_on"] == [10], "stacked child must depend only on same-repo parent #10, not fork #9"
    assert by_id[16]["depends_on"] == [], "in-repo branch matching a fork head_ref must not form a false parent edge"
    checks_run += 1

    gl_stack = [
        {"id": 3, "base_ref": "main", "head_ref": "s-1", "target_project_id": 77, "source_project_id": 999},
        {"id": 4, "base_ref": "s-1", "head_ref": "s-2", "target_project_id": 77, "source_project_id": 77},
    ]
    gl_waves = build_execution_waves(gl_stack, "open", "gitlab")
    assert gl_waves == [{"wave": 0, "target_ids": [3, 4]}]
    assert gl_stack[1]["depends_on"] == []
    checks_run += 1

    cyclic = [
        {"id": 1, "base_ref": "b", "head_ref": "a", "base_repo": "acme/app", "head_repo": "acme/app"},
        {"id": 2, "base_ref": "a", "head_ref": "b", "base_repo": "acme/app", "head_repo": "acme/app"},
    ]
    _expect_helper_error(lambda: build_execution_waves(cyclic, "open", "github"), "dependency_cycle", "cycle detection")
    checks_run += 1

    merged_targets = [{"id": 51, "number": 51}, {"id": 12, "number": 12}]
    merged_waves = build_execution_waves(merged_targets, "merged", "github")
    assert merged_waves == [{"wave": 0, "target_ids": [12, 51]}]
    assert merged_targets[0]["suggested_followup_branch"] == "followup/pr-51-review"
    checks_run += 1

    clean_open_pr = {
        "author": {"login": "alice"},
        "reviewThreads": {"totalCount": 1, "pageInfo": {"hasNextPage": False}, "nodes": [{"isResolved": True}]},
        "comments": {
            "totalCount": 3,
            "pageInfo": {"hasNextPage": False},
            "nodes": [
                {"author": {"login": "alice"}, "body": "author note", "createdAt": "2026-12-01T10:00:00Z"},
                {"author": {"login": "codecov"}, "body": "coverage ok", "createdAt": "2026-12-01T10:01:00Z"},
                {"author": {"login": "bob"}, "body": "   ", "createdAt": "2026-12-01T10:02:00Z"},
            ],
        },
        "reviews": {"totalCount": 1, "pageInfo": {"hasNextPage": False}, "nodes": [{"author": {"login": "bob"}, "body": "", "state": "APPROVED"}]},
    }
    act, reasons = classify_github_actionable(clean_open_pr, "open")
    assert not act and reasons == [], f"clean open PR flagged unexpectedly: {reasons}"
    checks_run += 1

    truncated_threads_pr = {
        **clean_open_pr,
        "reviewThreads": {"totalCount": 51, "pageInfo": {"hasNextPage": True}, "nodes": [{"isResolved": True}]},
    }
    act, reasons = classify_github_actionable(truncated_threads_pr, "open")
    assert act and "truncated_review_threads" in reasons
    checks_run += 1

    ghost_pr = {
        "author": None,
        "reviewThreads": {"totalCount": 0, "pageInfo": {"hasNextPage": False}, "nodes": []},
        "comments": {
            "totalCount": 1,
            "pageInfo": {"hasNextPage": False},
            "nodes": [{"author": None, "body": "fix null check", "createdAt": "2026-12-01T10:00:00Z"}],
        },
        "reviews": {"totalCount": 0, "pageInfo": {"hasNextPage": False}, "nodes": []},
    }
    act, reasons = classify_github_actionable(ghost_pr, "open")
    assert act and "top_level_comments" in reasons
    checks_run += 1

    pre_merge_only = {
        "author": {"login": "alice"},
        "mergedAt": "2026-12-02T12:00:00Z",
        "reviewThreads": {"totalCount": 1, "pageInfo": {"hasNextPage": False}, "nodes": [{"isResolved": True}]},
        "comments": {
            "totalCount": 1,
            "pageInfo": {"hasNextPage": False},
            "nodes": [{"author": {"login": "bob"}, "body": "looks good", "createdAt": "2026-12-02T11:59:59Z"}],
        },
        "reviews": {
            "totalCount": 1,
            "pageInfo": {"hasNextPage": False},
            "nodes": [{"author": {"login": "bob"}, "body": "nit pre-merge", "state": "COMMENTED", "submittedAt": "2026-12-02T11:00:00Z"}],
        },
    }
    act, reasons = classify_github_actionable(pre_merge_only, "merged")
    assert not act and reasons == [], f"pre-merge clean PR flagged: {reasons}"
    checks_run += 1

    post_merge_equal_ts = {
        **pre_merge_only,
        "comments": {
            "totalCount": 1,
            "pageInfo": {"hasNextPage": False},
            "nodes": [{"author": {"login": "bob"}, "body": "bug found in prod", "createdAt": "2026-12-02T12:00:00Z"}],
        },
    }
    act, reasons = classify_github_actionable(post_merge_equal_ts, "merged")
    assert act and "post_merge_comments" in reasons
    checks_run += 1

    unresolved_merged = {
        **pre_merge_only,
        "reviewThreads": {"totalCount": 1, "pageInfo": {"hasNextPage": False}, "nodes": [{"isResolved": False}]},
    }
    act, reasons = classify_github_actionable(unresolved_merged, "merged")
    assert act and "unresolved_threads" in reasons
    checks_run += 1

    open_candidates = [
        {"number": 100, "title": "Fix bug", "url": "u1", "head_ref": "followup/pr-42-review", "base_ref": "main"},
        {"number": 101, "title": "Follow-up for #420", "url": "u2", "head_ref": "followup/pr-420-review", "base_ref": "main"},
        {"number": 102, "title": "Follow-up for #42 review comments", "url": "u3", "head_ref": "misc-branch", "base_ref": "main"},
        {"number": 103, "title": "Follow-up for #4", "url": "u4", "head_ref": "followup/pr-4", "base_ref": "main"},
    ]
    hits_42 = [h["number"] for h in match_existing_followups(42, open_candidates, "github")]
    assert hits_42 == [100, 102], f"unexpected follow-up hits for #42: {hits_42}"
    hits_4 = [h["number"] for h in match_existing_followups(4, open_candidates, "github")]
    assert hits_4 == [103], f"unexpected follow-up hits for #4: {hits_4}"
    gl_open = [
        {"iid": 9, "title": "Follow-up for !42", "url": "g1", "head_ref": "other", "base_ref": "main"},
        {"iid": 10, "title": "Follow-up for !420", "url": "g2", "head_ref": "followup/mr-420-review", "base_ref": "main"},
    ]
    gl_hits = [h["iid"] for h in match_existing_followups(42, gl_open, "gitlab")]
    assert gl_hits == [9], f"unexpected GitLab follow-up hits: {gl_hits}"
    checks_run += 1

    _expect_helper_error(lambda: check_host("https://gitlab.com"), "usage", "host URL rejection")
    _expect_helper_error(lambda: check_project("noslash"), "usage", "project without slash rejection")
    _expect_helper_error(lambda: check_repo("bad"), "usage", "repo without slash rejection")
    _expect_helper_error(lambda: parse_iso_timestamp("2026-12-01T10:00:00"), "usage", "naive timestamp rejection")
    _expect_helper_error(lambda: check_limit(-1, "open"), "usage", "negative limit rejection")
    _expect_helper_error(lambda: check_include_all_open(True, "merged"), "usage", "--include-all-open merged rejection")
    assert check_include_all_open(True, "open") is True and check_include_all_open(False, "merged") is False
    checks_run += 1

    cov_limit = compute_coverage(20, [1], [2], [], truncated_by_limit=True, stopped_by_since=False)
    assert cov_limit["truncated_by_limit"] is True and cov_limit["complete"] is False
    cov_since = compute_coverage(12, [1], [], [2], truncated_by_limit=False, stopped_by_since=True)
    assert cov_since["stopped_by_since"] is True and cov_since["truncated_by_limit"] is False and cov_since["complete"] is True
    assert check_limit(None, "open") == 0 and check_limit(None, "merged") == DEFAULT_MERGED_LIMIT
    assert _gitlab_per_page(0) == GITLAB_PER_PAGE and _gitlab_per_page(20) == 21 and _gitlab_per_page(150) == GITLAB_PER_PAGE
    gl_act, gl_reasons = classify_gitlab_actionable({"blocking_discussions_resolved": True, "user_notes_count": 0})
    assert not gl_act and gl_reasons == []
    gl_act2, gl_reasons2 = classify_gitlab_actionable({"blocking_discussions_resolved": False, "user_notes_count": 0})
    assert gl_act2 and "unresolved_discussions" in gl_reasons2
    gh_conflict_pr = {**clean_open_pr, "mergeable": "CONFLICTING"}
    gh_conf_act, gh_conf_reasons = classify_github_actionable(gh_conflict_pr, "open")
    assert gh_conf_act and "merge_conflicts" in gh_conf_reasons
    gh_mergeable_act, gh_mergeable_reasons = classify_github_actionable({**clean_open_pr, "mergeable": "MERGEABLE"}, "open")
    assert not gh_mergeable_act and gh_mergeable_reasons == []
    gl_conf_act, gl_conf_reasons = classify_gitlab_actionable(
        {"blocking_discussions_resolved": True, "user_notes_count": 0, "detailed_merge_status": "conflict", "has_conflicts": True},
        "open",
    )
    assert gl_conf_act and "merge_conflicts" in gl_conf_reasons
    b_act: list[dict] = []
    b_clean: list[dict] = []
    b_drafts: list[dict] = []
    bucket_target({"id": 1}, is_draft=True, is_act=True, include_drafts=False, actionable=b_act, skipped_clean=b_clean, skipped_drafts=b_drafts)
    bucket_target({"id": 2}, is_draft=True, is_act=True, include_drafts=True, actionable=b_act, skipped_clean=b_clean, skipped_drafts=b_drafts)
    assert [x["id"] for x in b_drafts] == [1] and [x["id"] for x in b_act] == [2] and b_clean == []
    watch_act: list[dict] = []
    watch_clean: list[dict] = []
    watch_drafts: list[dict] = []
    clean_root = {
        "id": 50,
        "base_ref": "main",
        "head_ref": "feat-clean",
        "base_repo": "acme/app",
        "head_repo": "acme/app",
        "actionable_reasons": [],
    }
    clean_draft = {
        "id": 51,
        "base_ref": "main",
        "head_ref": "feat-draft",
        "base_repo": "acme/app",
        "head_repo": "acme/app",
        "actionable_reasons": [],
    }
    feedback_child = {
        "id": 52,
        "base_ref": "feat-clean",
        "head_ref": "feat-child",
        "base_repo": "acme/app",
        "head_repo": "acme/app",
        "actionable_reasons": ["unresolved_threads"],
    }
    bucket_target(dict(clean_root), is_draft=False, is_act=False, include_drafts=False, actionable=b_act[:0], skipped_clean=watch_clean, skipped_drafts=watch_drafts, state="open", include_all_open=False)
    assert [x["id"] for x in watch_clean] == [50]
    bucket_target(clean_root, is_draft=False, is_act=False, include_drafts=False, actionable=watch_act, skipped_clean=watch_clean, skipped_drafts=watch_drafts, state="open", include_all_open=True)
    bucket_target(clean_draft, is_draft=True, is_act=False, include_drafts=False, actionable=watch_act, skipped_clean=watch_clean, skipped_drafts=watch_drafts, state="open", include_all_open=True)
    bucket_target(feedback_child, is_draft=False, is_act=True, include_drafts=False, actionable=watch_act, skipped_clean=watch_clean, skipped_drafts=watch_drafts, state="open", include_all_open=True)
    assert [x["id"] for x in watch_act] == [50, 52]
    assert clean_root["actionable_reasons"] == ["ci_inspection_pending"]
    assert [x["id"] for x in watch_drafts] == [51] and clean_draft["actionable_reasons"] == []
    watch_waves = build_execution_waves(watch_act, "open", "github")
    assert watch_waves == [{"wave": 0, "target_ids": [50]}, {"wave": 1, "target_ids": [52]}]
    checks_run += 1

    fork_ro = {
        "id": 60,
        "base_ref": "main",
        "head_ref": "evil",
        "base_repo": "acme/app",
        "head_repo": "contrib/app",
        "is_cross_repository": True,
        "maintainer_can_modify": False,
        "actionable_reasons": ["unresolved_threads"],
    }
    fork_rw = {
        "id": 61,
        "base_ref": "main",
        "head_ref": "fork-clean",
        "base_repo": "acme/app",
        "head_repo": "contrib/app",
        "is_cross_repository": True,
        "maintainer_can_modify": True,
        "actionable_reasons": [],
    }
    same_repo_open = {
        "id": 62,
        "base_ref": "main",
        "head_ref": "local-fix",
        "base_repo": "acme/app",
        "head_repo": "acme/app",
        "is_cross_repository": False,
        "actionable_reasons": [],
    }
    f_act: list[dict] = []
    f_clean: list[dict] = []
    f_drafts: list[dict] = []
    f_skipped_forks: list[dict] = []
    bucket_target(dict(fork_ro), is_draft=False, is_act=True, include_drafts=False, actionable=f_act, skipped_clean=f_clean, skipped_drafts=f_drafts, state="open", include_all_open=True, skipped_untrusted_forks=f_skipped_forks, include_forks=False)
    bucket_target(dict(fork_rw), is_draft=False, is_act=False, include_drafts=False, actionable=f_act, skipped_clean=f_clean, skipped_drafts=f_drafts, state="open", include_all_open=True, skipped_untrusted_forks=f_skipped_forks, include_forks=False)
    bucket_target(dict(same_repo_open), is_draft=False, is_act=False, include_drafts=False, actionable=f_act, skipped_clean=f_clean, skipped_drafts=f_drafts, state="open", include_all_open=True, skipped_untrusted_forks=f_skipped_forks, include_forks=False)
    assert [x["id"] for x in f_skipped_forks] == [60, 61] and all(x.get("untrusted_fork_head") is True for x in f_skipped_forks)
    assert [x["id"] for x in f_act] == [62]
    assert build_execution_waves(f_act, "open", "github") == [{"wave": 0, "target_ids": [62]}]

    sb_act: list[dict] = []
    sb_forks: list[dict] = []
    bucket_target(dict(fork_ro), is_draft=False, is_act=True, include_drafts=False, actionable=sb_act, skipped_clean=[], skipped_drafts=[], state="open", include_all_open=True, skipped_untrusted_forks=sb_forks, include_forks=True)
    assert [x["id"] for x in sb_act] == [60] and sb_forks == []
    assert sb_act[0].get("untrusted_fork_head") is True and sb_act[0].get("sandbox_required") is True

    m_act: list[dict] = []
    m_forks: list[dict] = []
    bucket_target(dict(fork_ro), is_draft=False, is_act=True, include_drafts=False, actionable=m_act, skipped_clean=[], skipped_drafts=[], state="merged", include_all_open=False, skipped_untrusted_forks=m_forks, include_forks=False)
    assert [x["id"] for x in m_act] == [60] and m_forks == []
    _expect_helper_error(lambda: check_include_forks(True, "merged"), "usage", "--include-forks merged rejection")
    assert check_include_forks(True, "open") is True and check_include_forks(False, "merged") is False
    gl_fork = _normalize_gitlab_target({"iid": 7, "target_project_id": 10, "source_project_id": 20}, "open", [])
    gl_missing_src = _normalize_gitlab_target({"iid": 8, "target_project_id": 10}, "open", [])
    gl_same = _normalize_gitlab_target({"iid": 9, "target_project_id": 10, "source_project_id": 10}, "open", [])
    assert gl_fork["is_cross_repository"] is True and gl_missing_src["is_cross_repository"] is True and gl_same["is_cross_repository"] is False
    checks_run += 1

    print(f"PASS: list-pr-targets self-check passed ({checks_run} adversarial test groups)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Auto-fetch open or merged PR/MR targets and build stacked/parallel execution waves")
    parser.add_argument("--provider", choices=("github", "gitlab"), help="Forge provider")
    parser.add_argument("--state", choices=("open", "merged"), help="PR/MR lifecycle state to fetch")
    parser.add_argument("--repo", help="GitHub OWNER/REPO (defaults to current repository checkout)")
    parser.add_argument("--host", help="GitLab bare hostname (required for --provider gitlab)")
    parser.add_argument("--project", help="GitLab GROUP/PROJECT path (required for --provider gitlab)")
    parser.add_argument("--limit", help="Max records to scan (default 0/all for open, 20 for merged)")
    parser.add_argument("--since", help="Only scan targets updated at or after ISO-8601 timestamp (timezone required)")
    parser.add_argument("--base", help="Filter by target base branch")
    parser.add_argument("--author", help="Filter by author login/username (case-insensitive)")
    parser.add_argument("--include-drafts", action="store_true", help="Include draft PRs/MRs instead of moving to skipped_drafts")
    parser.add_argument("--include-all-open", action="store_true", help="Keep feedback-free open PRs/MRs in actionable_targets and execution_waves for CI watch")
    parser.add_argument("--include-forks", action="store_true", help="Include cross-repository fork PRs/MRs (only valid with --state open and a sandboxed executor)")
    parser.add_argument("--timeout", default=DEFAULT_TIMEOUT_S, help=f"Subprocess timeout seconds (default {DEFAULT_TIMEOUT_S:g})")
    parser.add_argument("--self-check", action="store_true", help="Run offline adversarial invariants and exit")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.self_check:
        try:
            return run_self_check()
        except (AssertionError, HelperError) as err:
            print(f"FAIL: {err}", file=sys.stderr)
            return 1

    if not args.provider or not args.state:
        emit_error(HelperError("usage", "--provider and --state are required unless --self-check is passed"))
        return 2

    try:
        limit = check_limit(args.limit, args.state)
        _, since_dt = check_since(args.since)
        base = check_optional_filter(args.base, "base")
        author = check_optional_filter(args.author, "author")
        include_all_open = check_include_all_open(args.include_all_open, args.state)
        include_forks = check_include_forks(args.include_forks, args.state)
        timeout_s = check_timeout(args.timeout)

        if args.provider == "github":
            repo_slug = resolve_github_repo(args.repo, timeout_s)
            result = fetch_github_targets(
                repo_slug,
                args.state,
                limit,
                since_dt,
                base,
                author,
                args.include_drafts,
                timeout_s,
                include_all_open=include_all_open,
                include_forks=include_forks,
            )
        else:
            host = check_host(args.host)
            project = check_project(args.project)
            result = fetch_gitlab_targets(
                host,
                project,
                args.state,
                limit,
                since_dt,
                base,
                author,
                args.include_drafts,
                timeout_s,
                include_all_open=include_all_open,
                include_forks=include_forks,
            )
        print(json.dumps(result, indent=2, sort_keys=True))
    except HelperError as err:
        emit_error(err, {"provider": args.provider, "state": args.state})
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
