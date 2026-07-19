#!/usr/bin/env python3
"""
百科 / 知识点 / 名著摘要入库（Forgejo 工单 + wiki + events）。

kind:
  concept — 知识点 → wiki/domains/01-school/concepts/{slug}.md
  reading — 名著/共享摘要 → wiki/domains/01-school/reading/{slug}.md
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from dder_common import ROOT, has_forgejo, load_env, run_py

WIKI = ROOT / "wiki"
LOG = WIKI / "log.md"
INDEX = WIKI / "index.md"
READING_GUIDES = WIKI / "domains" / "01-school" / "reading-guides.md"
ENCYCLOPEDIA = WIKI / "encyclopedia.md"

KIND_DIRS = {
    "concept": WIKI / "domains" / "01-school" / "concepts",
    "reading": WIKI / "domains" / "01-school" / "reading",
}

FORGEJO_LABELS = {
    "concept": "type:concept,domain:school",
    "reading": "type:reading,domain:school",
}


def slugify(title: str, kind: str) -> str:
    s = title.strip().lower()
    s = re.sub(r"\s+", "-", s)
    s = re.sub(r"[^\w\u4e00-\u9fff\-]", "", s, flags=re.UNICODE)
    if not s or re.fullmatch(r"[\u4e00-\u9fff\-]+", s):
        h = hashlib.md5(title.encode("utf-8")).hexdigest()[:8]
        return f"{kind}-{h}"
    return s[:80]


def append_log(actor: str, summary: str, files: list[str]) -> None:
    block = (
        f"\n## [{date.today().isoformat()}] ingest | 百科 | {summary}\n"
        f"- actor: {actor}\n"
        f"- 更新: {', '.join(files)}\n"
    )
    if LOG.exists():
        LOG.write_text(LOG.read_text(encoding="utf-8") + block, encoding="utf-8")
    else:
        LOG.write_text("# Wiki 日志\n" + block, encoding="utf-8")


def _ensure_encyclopedia_index(kind: str, title: str, rel: str) -> None:
    """维护 wiki/encyclopedia.md 总索引。"""
    today = date.today().isoformat()
    rel_link = rel.replace("wiki/", "")
    row = f"| {title} | [[{rel_link}]] | {today} |\n"
    section = "## 名著 / 阅读摘要" if kind == "reading" else "## 知识点"

    if ENCYCLOPEDIA.exists():
        content = ENCYCLOPEDIA.read_text(encoding="utf-8")
        if rel_link in content:
            return
    else:
        content = (
            "---\ntitle: 成长百科\ntype: catalog\ndomain: school\n"
            f"tags: [百科, 索引]\nupdated: {today}\n---\n\n"
            "# 成长百科\n\n"
            "> 飞书 `共享 …` / `百科 …` 入库的页面。\n\n"
            "## 名著 / 阅读摘要\n\n| 条目 | 页面 | 更新 |\n|------|------|------|\n\n"
            "## 知识点\n\n| 条目 | 页面 | 更新 |\n|------|------|------|\n"
        )

    if section in content:
        content = content.replace(
            f"{section}\n\n| 条目 | 页面 | 更新 |\n|------|------|------|\n",
            f"{section}\n\n| 条目 | 页面 | 更新 |\n|------|------|------|\n{row}",
            1,
        )
    ENCYCLOPEDIA.write_text(content, encoding="utf-8")


def _ensure_index_link(rel: str, title: str) -> None:
    if not INDEX.exists():
        return
    link = f"[{title}]({rel})"
    content = INDEX.read_text(encoding="utf-8")
    if link in content or rel in content:
        return
    marker = "## 学校域"
    row = f"| [{title}]({rel}) | 百科 · {title} |\n"
    if marker in content:
        content = content.replace(marker, f"{marker}\n\n| 页面 | 摘要 |\n|------|------|\n{row}", 1)
    else:
        content += f"\n## 百科\n\n| 页面 | 摘要 |\n|------|------|\n{row}"
    INDEX.write_text(content, encoding="utf-8")


def _ensure_reading_guide(title: str, rel: str) -> None:
    if not READING_GUIDES.exists():
        return
    content = READING_GUIDES.read_text(encoding="utf-8")
    row = f"| {title} | [[reading/{Path(rel).name}]] | ✅ 已入库 |\n"
    if title in content:
        return
    marker = "## Wiki 摘要页"
    if marker in content and "| 书名 |" in content:
        content = content.replace(
            "| 书名 | 页面 | 状态 |\n|------|------|------|\n",
            f"| 书名 | 页面 | 状态 |\n|------|------|------|\n{row}",
            1,
        )
        READING_GUIDES.write_text(content, encoding="utf-8")


def write_page(
    *,
    kind: str,
    title: str,
    text: str,
    slug: str | None = None,
    person: str | None = None,
    tags: list[str] | None = None,
) -> tuple[str, Path]:
    if kind not in KIND_DIRS:
        raise SystemExit(f"unsupported kind: {kind}")
    slug = slug or slugify(title, kind)
    rel = f"wiki/domains/01-school/{'concepts' if kind == 'concept' else 'reading'}/{slug}.md"
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)

    tag_list = tags or (["名著", "阅读"] if kind == "reading" else ["知识点"])
    today = date.today().isoformat()
    person_line = f"person: {person}\n" if person else ""
    body = text.strip()

    if kind == "concept":
        content = f"""---
title: "{title}"
type: concept
domain: school
tags: {json.dumps(tag_list, ensure_ascii=False)}
confidence: 练习中
created: {today}
updated: {today}
related: []
sources: []
{person_line}---

# {title}

## 核心要点

{body}

## 常见错法

-

## 关联

- 错题：[[../../people/婵咪/mistakes/_index.md]]
"""
    else:
        content = f"""---
title: "{title}"
type: concept
domain: school
tags: {json.dumps(tag_list, ensure_ascii=False)}
confidence: 练习中
created: {today}
updated: {today}
related:
  - "[[../reading-guides.md]]"
sources: []
---

# {title}

## 一句话

{body.splitlines()[0] if body else title}

## 要点

{body}

## 延伸

-
"""

    path.write_text(content, encoding="utf-8")
    return rel.replace("\\", "/"), path


def run_pipeline(
    *,
    actor: str,
    kind: str,
    title: str,
    text: str,
    slug: str | None = None,
    person: str | None = None,
    tags: list[str] | None = None,
) -> dict:
    load_env()
    title = title.strip()
    text = text.strip()
    summary = re.sub(r"\s+", " ", title)[:40]
    labels = FORGEJO_LABELS[kind]
    if person:
        labels += f",person:{person}"

    rel, path = write_page(
        kind=kind, title=title, text=text, slug=slug, person=person, tags=tags
    )
    files = [rel, "wiki/log.md", "wiki/encyclopedia.md"]
    append_log(actor, f"{kind}-{summary}", files)
    _ensure_encyclopedia_index(kind, title, rel)
    _ensure_index_link(rel.replace("wiki/", ""), title)
    if kind == "reading":
        _ensure_reading_guide(title, rel)
        files.append("wiki/domains/01-school/reading-guides.md")

    issue_number = None
    issue_url = None
    forgejo_wiki_url = None
    wiki_page = None
    wiki_sync: dict = {"ok": False}

    # 同步 Forgejo Wiki（家长浏览器可读正文）
    try:
        from forgejo_wiki import build_index_page, enable_wiki, sync_markdown_file, wiki_page_name, wiki_upsert

        enable_wiki()
        wiki_page = wiki_page_name(title, kind)
        wiki_sync = sync_markdown_file(path, wiki_page)
        forgejo_wiki_url = wiki_sync.get("html_url")
        wiki_upsert("百科", build_index_page(), "更新百科索引")
    except Exception as exc:  # noqa: BLE001
        wiki_sync = {"ok": False, "error": str(exc)}

    if has_forgejo():
        scope = person or "共享"
        issue_title = f"[{scope}] 百科 {kind} — {summary}"
        preview = text[:800]
        issue_body = (
            f"## 百科正文（摘要）\n\n{preview}\n\n"
            f"## 本地 wiki\n\n`{rel}`\n\n"
        )
        if forgejo_wiki_url:
            issue_body += f"## Forgejo Wiki\n\n[{wiki_page}]({forgejo_wiki_url})\n"
        elif wiki_page:
            issue_body += f"## Forgejo Wiki\n\n页名：`{wiki_page}`（仓库 → Wiki → 百科）\n"

        created = run_py(
            "forgejo_client.py",
            [
                "create",
                "--title",
                issue_title,
                "--labels",
                labels,
                "--body",
                issue_body,
            ],
        )
        issue_number = created.get("number")
        issue_url = created.get("html_url")
        close_body = issue_body + f"\n---\n✅ 已关闭 · deliverable: `{rel}`"
        run_py(
            "forgejo_client.py",
            ["comment", "--number", str(issue_number), "--body", f"wiki: {rel}"],
        )
        run_py(
            "forgejo_client.py",
            ["close", "--number", str(issue_number), "--body", close_body],
        )

    action = f"ingest_{kind}"
    event = run_py(
        "wiki_event.py",
        [
            "--actor",
            actor,
            "--action",
            action,
            "--summary",
            f"{kind} {summary}",
            "--files",
            ",".join(files),
        ]
        + (["--forgejo-issue", str(issue_number)] if issue_number else []),
    )

    reply = f"百科已入库！{title} → {rel}"
    if issue_url:
        reply += f"\n工单：{issue_url}"
    if forgejo_wiki_url:
        reply += f"\nForgejo Wiki：{forgejo_wiki_url}"

    return {
        "ok": True,
        "kind": kind,
        "title": title,
        "wiki": rel,
        "forgejo_issue": issue_number,
        "forgejo_url": issue_url,
        "forgejo_wiki_url": forgejo_wiki_url,
        "forgejo_wiki_page": wiki_page,
        "wiki_sync": wiki_sync,
        "reply": reply,
        "files": files,
        "event": event.get("event"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="百科 ingest + Forgejo 闭环")
    parser.add_argument("--actor", default="hermes")
    parser.add_argument("--kind", required=True, choices=["concept", "reading"])
    parser.add_argument("--title", required=True)
    parser.add_argument("--text", required=True)
    parser.add_argument("--slug", default="")
    parser.add_argument("--person", default="")
    parser.add_argument("--tags", default="", help="逗号分隔标签")
    args = parser.parse_args()

    tags = [t.strip() for t in args.tags.split(",") if t.strip()] or None
    result = run_pipeline(
        actor=args.actor,
        kind=args.kind,
        title=args.title,
        text=args.text,
        slug=args.slug or None,
        person=args.person.strip() or None,
        tags=tags,
    )
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
