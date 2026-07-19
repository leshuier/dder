#!/usr/bin/env python3
"""Forgejo API 客户端（Gitea API v1 兼容）。供 Hermes skill / 脚本调用。"""

from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


def _base() -> tuple[str, str, str]:
    url = _env("FORGEJO_URL", "http://127.0.0.1:3000").rstrip("/")
    repo = _env("FORGEJO_REPO", "family-growth/dder")
    token = _env("FORGEJO_TOKEN")
    if "/" not in repo:
        raise SystemExit("FORGEJO_REPO 格式应为 owner/repo")
    return url, repo, token


def _request(
    method: str,
    path: str,
    *,
    data: dict | None = None,
    token: str = "",
) -> Any:
    url, _, tok = _base()
    auth = token or tok
    if not auth:
        raise SystemExit("未设置 FORGEJO_TOKEN")

    full = f"{url}/api/v1{path}"
    body = None
    headers = {
        "Accept": "application/json",
        "Authorization": f"token {auth}",
    }
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(full, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="replace")
        raise SystemExit(f"Forgejo API {e.code}: {err}") from e


def _repo_path() -> str:
    _, repo, _ = _base()
    owner, name = repo.split("/", 1)
    return f"/repos/{owner}/{name}"


def cmd_ping(_: argparse.Namespace) -> None:
    url, repo, token = _base()
    if not token:
        print(json.dumps({"ok": False, "error": "FORGEJO_TOKEN not set"}, ensure_ascii=False))
        raise SystemExit(1)
    data = _request("GET", _repo_path())
    print(json.dumps({"ok": True, "url": url, "repo": repo, "name": data.get("name")}, ensure_ascii=False))


def _label_ids(names: list[str]) -> list[int]:
    if not names:
        return []
    existing = _request("GET", f"{_repo_path()}/labels")
    by_name = {lb.get("name"): lb.get("id") for lb in existing if lb.get("name")}
    ids: list[int] = []
    for name in names:
        lid = by_name.get(name)
        if lid is not None:
            ids.append(int(lid))
    return ids


def cmd_create(args: argparse.Namespace) -> None:
    label_names = [x.strip() for x in args.labels.split(",") if x.strip()]
    payload: dict[str, Any] = {
        "title": args.title,
        "body": args.body or "",
    }
    label_ids = _label_ids(label_names)
    if label_ids:
        payload["labels"] = label_ids
    if args.assignee:
        payload["assignees"] = [args.assignee]
    issue = _request("POST", f"{_repo_path()}/issues", data=payload)
    print(json.dumps({"ok": True, "number": issue.get("number"), "html_url": issue.get("html_url")}, ensure_ascii=False))


def cmd_comment(args: argparse.Namespace) -> None:
    issue = _request(
        "POST",
        f"{_repo_path()}/issues/{args.number}/comments",
        data={"body": args.body},
    )
    print(json.dumps({"ok": True, "id": issue.get("id")}, ensure_ascii=False))


def cmd_close(args: argparse.Namespace) -> None:
    state = "closed" if args.close else "open"
    issue = _request(
        "PATCH",
        f"{_repo_path()}/issues/{args.number}",
        data={"state": state, "body": args.body} if args.body else {"state": state},
    )
    print(json.dumps({"ok": True, "number": issue.get("number"), "state": issue.get("state")}, ensure_ascii=False))


def cmd_list(args: argparse.Namespace) -> None:
    qs = urllib.parse.urlencode({"state": args.state, "limit": args.limit})
    issues = _request("GET", f"{_repo_path()}/issues?{qs}")
    slim = [
        {"number": i.get("number"), "title": i.get("title"), "state": i.get("state")}
        for i in issues
    ]
    print(json.dumps({"ok": True, "issues": slim}, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Forgejo API helper")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ping = sub.add_parser("ping", help="测试连接")
    p_ping.set_defaults(func=cmd_ping)

    p_create = sub.add_parser("create", help="创建 Issue")
    p_create.add_argument("--title", required=True)
    p_create.add_argument("--body", default="")
    p_create.add_argument("--labels", default="")
    p_create.add_argument("--assignee", default="")
    p_create.set_defaults(func=cmd_create)

    p_comment = sub.add_parser("comment", help="评论 Issue")
    p_comment.add_argument("--number", type=int, required=True)
    p_comment.add_argument("--body", required=True)
    p_comment.set_defaults(func=cmd_comment)

    p_close = sub.add_parser("close", help="关闭或重开 Issue")
    p_close.add_argument("--number", type=int, required=True)
    p_close.add_argument("--body", default="")
    p_close.add_argument("--reopen", action="store_true")
    p_close.set_defaults(func=lambda a: cmd_close(argparse.Namespace(**{**vars(a), "close": not a.reopen})))

    p_list = sub.add_parser("list", help="列出 Issue")
    p_list.add_argument("--state", default="open", choices=["open", "closed", "all"])
    p_list.add_argument("--limit", type=int, default=20)
    p_list.set_defaults(func=cmd_list)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
