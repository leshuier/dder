#!/usr/bin/env python3
"""
从 raw/exports 下的 messages.json 自动生成 Wiki 骨架页，并更新 log / registry。

用法:
  python scripts/ingest.py raw/exports/2026-07-10/demo-tech-group@chatroom/messages.json
  python scripts/ingest.py --all
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import urlparse

TZ_CN = timezone(timedelta(hours=8))
NOISE = {"好", "收到", "嗯", "哦", "OK", "ok", "👍", "好的", "哈哈", "哈哈哈"}


def load_config(root: Path) -> dict:
    cfg_path = root / "scripts" / "config.json"
    if cfg_path.exists():
        with cfg_path.open(encoding="utf-8") as f:
            return json.load(f)
    return {}


def slugify(name: str, suffix: str = "") -> str:
    s = name.strip().lower()
    s = re.sub(r"\s+", "-", s)
    s = re.sub(r"[^\w\u4e00-\u9fff\-]", "", s, flags=re.UNICODE)
    if not s:
        s = "unnamed"
    if suffix:
        s = f"{s}-{suffix}"
    return s[:80]


def parse_date(s: str) -> str:
    return s[:10] if s else ""


def is_noise(content: str) -> bool:
    c = content.strip()
    return len(c) <= 2 or c in NOISE


def extract_links(text: str) -> list[str]:
    return re.findall(r"https?://[^\s\])\"']+", text)


def extract_topics(messages: list[dict]) -> list[str]:
    """简单关键词 → 主题候选。"""
    keywords = {
        "LLM Wiki": ["llm wiki", "wiki", "知识库", "rag"],
        "微信导出": ["导出", "db_storage", "backup", "wechat-decrypt", "rmfh"],
        "Obsidian": ["obsidian", "graph view"],
        "隐私与安全": ["隐私", "脱敏", "git"],
    }
    blob = " ".join(m.get("content", "") for m in messages).lower()
    found = []
    for topic, kws in keywords.items():
        if any(k in blob for k in kws):
            found.append(topic)
    return found


def analyze(data: dict) -> dict:
    messages = data.get("messages") or []
    substantive = [m for m in messages if not is_noise(m.get("content", ""))]
    times = [parse_date(m.get("time", "")) for m in messages if m.get("time")]
    times = [t for t in times if t]
    senders = Counter(m.get("sender") or "unknown" for m in messages)
    links = []
    for m in messages:
        links.extend(extract_links(m.get("content", "")))
    return {
        "message_count": len(messages),
        "substantive_count": len(substantive),
        "date_range": f"{min(times)} ~ {max(times)}" if times else "N/A",
        "top_senders": senders.most_common(10),
        "links": list(dict.fromkeys(links)),
        "topics": extract_topics(messages),
        "substantive": substantive,
    }


def frontmatter(meta: dict) -> str:
    lines = ["---"]
    for k, v in meta.items():
        if isinstance(v, list):
            lines.append(f"{k}: [{', '.join(json.dumps(x, ensure_ascii=False) for x in v)}]")
        else:
            lines.append(f"{k}: {json.dumps(v, ensure_ascii=False) if isinstance(v, str) else v}")
    lines.append("---")
    return "\n".join(lines)


def write_source_page(root: Path, data: dict, raw_rel: str, stats: dict, export_date: str) -> Path:
    tid = data["talker_id"]
    suffix = tid.replace("@chatroom", "")[-8:]
    path = root / "wiki" / "sources" / f"{export_date}-{suffix}.md"
    path.parent.mkdir(parents=True, exist_ok=True)

    bullets = []
    for m in stats["substantive"][:8]:
        t = m.get("time", "")[:16].replace("T", " ")
        bullets.append(f"- **{m.get('sender')}** ({t})：{m.get('content', '')[:200]}")

    body = f"""{frontmatter({
        "title": f"来源：{data['talker_name']} ({export_date})",
        "type": "source",
        "tags": ["微信", data.get("type", "group")],
        "sources": [raw_rel.replace(chr(92), '/')],
        "related": [f"../groups/{slugify(data['talker_name'])}.md"],
        "created": export_date,
        "updated": export_date,
        "message_count": stats["message_count"],
        "date_range": stats["date_range"],
    })}

# 来源摘要：{data["talker_name"]}

> Raw: `{raw_rel}`

## 统计

| 字段 | 值 |
|------|-----|
| 类型 | {data.get("type", "unknown")} |
| 消息总数 | {stats["message_count"]} |
| 有效消息 | {stats["substantive_count"]} |
| 时间范围 | {stats["date_range"]} |
| 导出时间 | {data.get("exported_at", "")} |

## 要点摘录

{chr(10).join(bullets) if bullets else "_（无有效消息）_"}

## 提取的链接

{chr(10).join(f"- {u}" for u in stats["links"]) if stats["links"] else "- _无_"}

## 候选主题

{chr(10).join(f"- [[../topics/{slugify(t)}.md|{t}]]" for t in stats["topics"]) if stats["topics"] else "- _待 Agent 补充_"}

## 关联实体

- [[../groups/{slugify(data["talker_name"])}.md|{data["talker_name"]}]]
"""
    path.write_text(body, encoding="utf-8")
    return path


def write_entity_page(root: Path, data: dict, stats: dict, export_date: str, raw_rel: str) -> Path:
    ctype = data.get("type", "contact")
    folder = "groups" if ctype == "group" else "contacts"
    path = root / "wiki" / folder / f"{slugify(data['talker_name'])}.md"
    path.parent.mkdir(parents=True, exist_ok=True)

    sender_rows = "\n".join(
        f"| {name} | — | {count} 条 |" for name, count in stats["top_senders"][:8]
    )
    topic_links = "\n".join(f"- [[../topics/{slugify(t)}.md|{t}]]" for t in stats["topics"])

    body = f"""{frontmatter({
        "title": data["talker_name"],
        "type": "group" if ctype == "group" else "contact",
        "tags": ["微信"],
        "sources": [raw_rel.replace(chr(92), '/')],
        "related": [f"../topics/{slugify(t)}.md" for t in stats["topics"]],
        "created": export_date,
        "updated": export_date,
        "message_count": stats["message_count"],
        "date_range": stats["date_range"],
    })}

# {data["talker_name"]}

## 概要

{"群聊" if ctype == "group" else "私聊"}会话，本批次共 {stats["message_count"]} 条消息（{stats["date_range"]}）。

## 活跃成员

| 昵称 | 角色/专长 | 本批消息数 |
|------|-----------|------------|
{sender_rows}

## 关键话题

{topic_links if topic_links else "- _待补充_"}

## 来源记录

| 导出批次 | 消息数 | 时间范围 |
|----------|--------|----------|
| `{raw_rel}` | {stats["message_count"]} | {stats["date_range"]} |

## 待 Agent 补充

- [ ] 重要结论与决策
- [ ] 跨批次合并（若有多次导出）
"""
    path.write_text(body, encoding="utf-8")
    return path


def write_topic_pages(root: Path, topics: list[str], export_date: str, entity_name: str) -> list[Path]:
    paths = []
    for topic in topics:
        path = root / "wiki" / "topics" / f"{slugify(topic)}.md"
        if path.exists():
            continue
        body = f"""{frontmatter({
            "title": topic,
            "type": "topic",
            "tags": ["主题"],
            "sources": [],
            "related": [],
            "created": export_date,
            "updated": export_date,
        })}

# {topic}

## 概述

_（Agent 填写：该主题在聊天记录中的整体脉络）_

## 演进时间线

| 日期 | 事件/讨论要点 | 来源会话 |
|------|---------------|----------|
| {export_date} | 首次从 {entity_name} 导出中识别 | [[../groups/{slugify(entity_name)}.md]] |

## 当前共识

_待综合多来源后更新_

## 相关页面

- [[../groups/{slugify(entity_name)}.md|{entity_name}]]
"""
        path.write_text(body, encoding="utf-8")
        paths.append(path)
    return paths


def append_log(root: Path, export_date: str, data: dict, raw_rel: str, stats: dict, pages: list[str]) -> None:
    log = root / "wiki" / "log.md"
    entry = f"""
## [{export_date}] ingest | {data["talker_name"]}

- raw: `{raw_rel}`
- 消息: {stats["message_count"]} 条（有效 {stats["substantive_count"]}），{stats["date_range"]}
- 页面: {", ".join(pages)}
"""
    with log.open("a", encoding="utf-8") as f:
        f.write(entry)


def update_registry(root: Path, entries: list[dict]) -> None:
    reg_path = root / "wiki" / "registry.json"
    registry = {"pages": []}
    if reg_path.exists():
        with reg_path.open(encoding="utf-8") as f:
            registry = json.load(f)
    existing = {(p["path"], p.get("updated")) for p in registry.get("pages", [])}
    for e in entries:
        key = (e["path"], e.get("updated"))
        registry["pages"] = [p for p in registry.get("pages", []) if p["path"] != e["path"]]
        registry["pages"].append(e)
    reg_path.write_text(json.dumps(registry, ensure_ascii=False, indent=2), encoding="utf-8")


def regenerate_index(root: Path) -> None:
    reg_path = root / "wiki" / "registry.json"
    if not reg_path.exists():
        return
    with reg_path.open(encoding="utf-8") as f:
        registry = json.load(f)
    pages = registry.get("pages", [])
    by_type = {}
    for p in pages:
        by_type.setdefault(p["type"], []).append(p)

    def table(rows: list[dict], cols: list[str]) -> str:
        if not rows:
            return "| _（暂无）_ | | |\n"
        lines = []
        for r in sorted(rows, key=lambda x: x.get("title", "")):
            cells = [r.get(c, "") for c in cols]
            lines.append("| " + " | ".join(str(c) for c in cells) + " |")
        return "\n".join(lines) + "\n"

    today = datetime.now(TZ_CN).strftime("%Y-%m-%d")
    index = f"""# Wiki 索引

> 由 `scripts/ingest.py` + registry.json 自动生成。最后更新：{today}

## 概览

| 页面 | 摘要 |
|------|------|
| [overview.md](overview.md) | 知识库全局概览与综合观点 |

## 来源（Sources）

| 页面 | 摘要 | 日期 |
|------|------|------|
{table(by_type.get("source", []), ["link", "summary", "date"])}

## 联系人（Contacts）

| 页面 | 摘要 | 消息量 |
|------|------|--------|
{table(by_type.get("contact", []), ["link", "summary", "message_count"])}

## 群聊（Groups）

| 页面 | 摘要 | 消息量 |
|------|------|--------|
{table(by_type.get("group", []), ["link", "summary", "message_count"])}

## 主题（Topics）

| 页面 | 摘要 | 相关来源数 |
|------|------|-----------|
{table(by_type.get("topic", []), ["link", "summary", "source_count"])}

## 探索问答（Queries）

| 页面 | 摘要 | 日期 |
|------|------|------|
{table(by_type.get("query", []), ["link", "summary", "date"])}

## 元文档

| 页面 | 摘要 |
|------|------|
| [../进展.md](../进展.md) | 项目进展与下一步清单 |
| [../微信备份分析.md](../微信备份分析.md) | 微信 PC 备份格式分析 |
| [../llm-wiki.md](../llm-wiki.md) | LLM Wiki 方法论 |
| [../AGENTS.md](../AGENTS.md) | Agent 维护规范 |
"""
    (root / "wiki" / "index.md").write_text(index, encoding="utf-8")


def ingest_file(root: Path, raw_path: Path) -> None:
    raw_path = raw_path.resolve()
    with raw_path.open(encoding="utf-8") as f:
        data = json.load(f)
    try:
        raw_rel = raw_path.relative_to(root).as_posix()
    except ValueError:
        raw_rel = str(raw_path)

    # export date from path or today
    parts = raw_path.parts
    export_date = datetime.now(TZ_CN).strftime("%Y-%m-%d")
    for i, p in enumerate(parts):
        if re.match(r"\d{4}-\d{2}-\d{2}", p):
            export_date = p
            break

    stats = analyze(data)
    source = write_source_page(root, data, raw_rel, stats, export_date)
    entity = write_entity_page(root, data, stats, export_date, raw_rel)
    topics = write_topic_pages(root, stats["topics"], export_date, data["talker_name"])

    pages_created = [str(source.relative_to(root)), str(entity.relative_to(root))]
    pages_created += [str(p.relative_to(root)) for p in topics]

    append_log(root, export_date, data, raw_rel, stats, pages_created)

    reg_entries = [
        {
            "path": str(source.relative_to(root)),
            "link": f"[{source.name}](sources/{source.name})",
            "title": data["talker_name"],
            "type": "source",
            "summary": f"{stats['message_count']} 条，{stats['date_range']}",
            "date": export_date,
        },
        {
            "path": str(entity.relative_to(root)),
            "link": f"[{data['talker_name']}]({entity.parent.name}/{entity.name})",
            "title": data["talker_name"],
            "type": data.get("type", "group"),
            "summary": f"{'群聊' if data.get('type')=='group' else '私聊'}会话",
            "message_count": stats["message_count"],
        },
    ]
    for t, p in zip(stats["topics"], topics):
        reg_entries.append({
            "path": str(p.relative_to(root)),
            "link": f"[{t}](topics/{p.name})",
            "title": t,
            "type": "topic",
            "summary": "主题页（待充实）",
            "source_count": 1,
        })
    update_registry(root, reg_entries)
    regenerate_index(root)

    print(f"入库完成: {data['talker_name']}")
    print(f"  消息: {stats['message_count']} 条，{stats['date_range']}")
    print(f"  生成: {len(pages_created)} 个页面")
    for p in pages_created:
        print(f"    - {p}")


def main() -> None:
    parser = argparse.ArgumentParser(description="微信 raw 导出入库到 wiki")
    parser.add_argument("path", nargs="?", help="messages.json 路径")
    parser.add_argument("--all", action="store_true", help="入库 raw/exports 下全部 messages.json")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    if args.all:
        paths = sorted((root / "raw" / "exports").rglob("messages.json"))
    elif args.path:
        paths = [Path(args.path)]
        if not paths[0].is_absolute():
            paths = [root / paths[0]]
    else:
        parser.error("请指定 path 或 --all")

    if not paths:
        print("未找到 messages.json")
        return
    for p in paths:
        if p.exists():
            ingest_file(root, p)
        else:
            print(f"[跳过] 不存在: {p}")


if __name__ == "__main__":
    main()
