#!/usr/bin/env python3
"""Forgejo 仓库 Wiki 同步（百科正文在 Wiki 页，Issue 做工单）。"""

from __future__ import annotations

import argparse
import base64
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from dder_common import ROOT, load_env

WIKI_ROOT = ROOT / "wiki"
ENCYCLOPEDIA = WIKI_ROOT / "encyclopedia.md"


def _admin_auth_header() -> str:
    import base64
    import os

    user = os.environ.get("FORGEJO_ADMIN_USER", "parent").strip()
    password = os.environ.get("FORGEJO_ADMIN_PASSWORD", "").strip()
    if not password:
        raise SystemExit("未设置 FORGEJO_ADMIN_PASSWORD，无法启用 Wiki")
    return "Basic " + base64.b64encode(f"{user}:{password}".encode()).decode()


def _api(method: str, path: str, data: dict | None = None, *, admin: bool = False) -> dict | list:
    import os

    url = os.environ["FORGEJO_URL"].rstrip("/")
    token = os.environ["FORGEJO_TOKEN"]
    if not path.startswith("/"):
        owner, name = os.environ["FORGEJO_REPO"].split("/", 1)
        path = f"/repos/{owner}/{name}/{path.lstrip('/')}"
    full = f"{url}/api/v1{path}"

    headers = {"Accept": "application/json"}
    if admin:
        headers["Authorization"] = _admin_auth_header()
    else:
        headers["Authorization"] = f"token {token}"
    body = None
    if data is not None:
        body = json.dumps(data).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(full, data=body, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="replace")
        raise SystemExit(f"Forgejo Wiki API {e.code}: {err}") from e


def _repo_path() -> str:
    import os

    owner, name = os.environ["FORGEJO_REPO"].split("/", 1)
    return f"/repos/{owner}/{name}"


def _repo_api(subpath: str) -> str:
    return f"{_repo_path()}{subpath}"


def enable_wiki() -> bool:
    info = _api("GET", _repo_path())
    if info.get("has_wiki"):
        return False
    _api("PATCH", _repo_path(), {"has_wiki": True}, admin=True)
    return True


def _strip_frontmatter(text: str) -> str:
    if text.startswith("---"):
        end = text.find("\n---", 3)
        if end != -1:
            return text[end + 4 :].lstrip("\n")
    return text


def wiki_page_name(title: str, kind: str = "") -> str:
    prefix = "百科"
    safe = re.sub(r'[\\/:*?"<>|]', "-", title.strip()).strip(".-")[:60]
    return f"{prefix}-{safe}" if safe else f"{prefix}-{kind}"


def wiki_upsert(title: str, content: str, message: str = "sync from dder") -> dict:
    encoded = base64.b64encode(content.encode("utf-8")).decode("ascii")
    page = urllib.parse.quote(title, safe="")
    repo_wiki = _repo_api("/wiki")
    try:
        _api("GET", f"{repo_wiki}/page/{page}", admin=True)
        data = _api(
            "PATCH",
            f"{repo_wiki}/page/{page}",
            {"content_base64": encoded, "message": message},
            admin=True,
        )
        action = "updated"
    except SystemExit as e:
        if "404" not in str(e):
            raise
        data = _api(
            "POST",
            f"{repo_wiki}/new",
            {"title": title, "content_base64": encoded, "message": message},
            admin=True,
        )
        action = "created"
    return {
        "ok": True,
        "action": action,
        "title": title,
        "html_url": data.get("html_url") if isinstance(data, dict) else None,
    }


def sync_markdown_file(md_path: Path, wiki_title: str | None = None) -> dict:
    text = md_path.read_text(encoding="utf-8")
    title = wiki_title or wiki_page_name(
        re.search(r'^title:\s*"(.+)"', text, re.M).group(1)
        if re.search(r'^title:\s*"(.+)"', text, re.M)
        else md_path.stem
    )
    body = _strip_frontmatter(text)
    footer = f"\n\n---\n_sync: `{md_path.relative_to(ROOT).as_posix()}`_"
    return wiki_upsert(title, body + footer, f"sync {md_path.name}")


def build_index_page() -> str:
    lines = [
        "# 成长百科",
        "",
        "> dder wiki 同步至 Forgejo Wiki。Obsidian 权威副本在本地 `wiki/`。",
        "",
        "## 名著 / 阅读",
        "",
    ]
    reading = WIKI_ROOT / "domains" / "01-school" / "reading"
    for p in sorted(reading.glob("*.md")):
        if p.name in ("README.md", "_template.md"):
            continue
        m = re.search(r'^title:\s*"(.+)"', p.read_text(encoding="utf-8"), re.M)
        t = m.group(1) if m else p.stem
        wn = wiki_page_name(t, "reading")
        lines.append(f"- [{t}]({wn})")
    lines += ["", "## 知识点", ""]
    concepts = WIKI_ROOT / "domains" / "01-school" / "concepts"
    for p in sorted(concepts.glob("*.md")):
        if p.name.startswith("_"):
            continue
        m = re.search(r'^title:\s*"(.+)"', p.read_text(encoding="utf-8"), re.M)
        t = m.group(1) if m else p.stem
        wn = wiki_page_name(t, "concept")
        lines.append(f"- [{t}]({wn})")
    return "\n".join(lines) + "\n"


def sync_all_encyclopedia() -> dict:
    load_env()
    enabled = enable_wiki()
    results = []
    if enabled:
        results.append({"enabled_wiki": True})

    index = wiki_upsert("百科", build_index_page(), "百科索引")
    results.append(index)

    for folder, kind in [
        (WIKI_ROOT / "domains" / "01-school" / "reading", "reading"),
        (WIKI_ROOT / "domains" / "01-school" / "concepts", "concept"),
    ]:
        for p in sorted(folder.glob("*.md")):
            if p.name.startswith("_") or p.name == "README.md":
                continue
            results.append(sync_markdown_file(p))

    print(json.dumps({"ok": True, "synced": results}, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Forgejo Wiki 百科同步")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_all = sub.add_parser("sync-all", help="启用 Wiki 并同步全部百科页")
    p_all.set_defaults(func=lambda _: sync_all_encyclopedia())

    p_one = sub.add_parser("sync-file", help="同步单个 markdown")
    p_one.add_argument("--file", required=True, help="相对 dder 根或绝对路径")
    p_one.add_argument("--title", default="", help="Wiki 页名，默认 百科-{title}")
    p_one.set_defaults(
        func=lambda a: (
            load_env(),
            enable_wiki(),
            print(
                json.dumps(
                    sync_markdown_file(
                        Path(a.file) if Path(a.file).is_absolute() else ROOT / a.file,
                        a.title or None,
                    ),
                    ensure_ascii=False,
                )
            ),
        )
    )

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
