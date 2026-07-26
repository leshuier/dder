#!/usr/bin/env python3
"""
错题分析脚本 — 统计薄弱点、趋势、排名。

数据源：
1. memory/events.jsonl — Memory SoT（追加式事件，含 kind=mistake）
2. wiki/events.jsonl — wiki 操作事件（含 ingest_mistake）
3. wiki/people/{name}/mistakes/ — 错题合成页

输出 JSON，供 Hermes Agent 回复「婵咪 数学薄弱点」类查询使用。

用法:
  python3 scripts/analyze_mistakes.py --person 婵咪
  python3 scripts/analyze_mistakes.py --person 媛咪 --subject math
  python3 scripts/analyze_mistakes.py --summary         # 简短摘要文本
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MEMORY_EVENTS = ROOT / "memory" / "events.jsonl"
WIKI_EVENTS = ROOT / "wiki" / "events.jsonl"
MISTAKES_DIR = ROOT / "wiki" / "people"


def load_memory_events() -> list[dict]:
    if not MEMORY_EVENTS.exists():
        return []
    with MEMORY_EVENTS.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def load_wiki_events() -> list[dict]:
    if not WIKI_EVENTS.exists():
        return []
    with WIKI_EVENTS.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def parse_mistake_summary(summary: str) -> dict:
    """从错题摘要中提取知识点关键词。"""
    # 常见数学知识点关键词
    topics = {
        "移项": "移项变号",
        "因式分解": "因式分解",
        "二次": "二次方程/函数",
        "几何": "几何证明",
        "辅助线": "几何证明",
        "应用题": "应用题",
        "审题": "审题",
        "方程": "方程",
        "函数": "函数",
        "符号": "符号运算",
    }
    found = []
    for keyword, topic in topics.items():
        if keyword in summary:
            found.append(topic)
    return {"topics": found or ["其他"], "raw": summary}


def analyze_person(
    person: str | None = None,
    subject: str | None = None,
    exclude_simulation: bool = True,
) -> dict:
    mem_events = load_memory_events()
    wiki_events = load_wiki_events()

    # 过滤 memory events
    mistakes = []
    for e in mem_events:
        if e.get("kind") != "mistake":
            continue
        if exclude_simulation and e.get("simulation"):
            continue
        if person and e.get("person_id") != person:
            continue
        if subject and e.get("subject") != subject:
            continue
        mistakes.append(e)

    # 按人分组
    by_person = defaultdict(list)
    for m in mistakes:
        pid = m.get("person_id", "unknown")
        by_person[pid].append(m)

    # 构建分析结果
    result: dict = {
        "total_mistakes": len(mistakes),
        "people": {},
    }

    # 从 wiki events 获取额外统计
    wiki_ingest_count = 0
    for e in wiki_events:
        if e.get("action") == "ingest_mistake":
            wiki_ingest_count += 1

    result["wiki_ingest_count"] = wiki_ingest_count

    for pid, evts in sorted(by_person.items()):
        # 按科目统计
        by_subject = Counter()
        by_topic = Counter()
        by_date = Counter()
        details = []

        for m in evts:
            subj = m.get("subject", "unknown")
            by_subject[subj] += 1

            summary = m.get("summary", "")
            parsed = parse_mistake_summary(summary)
            for t in parsed["topics"]:
                by_topic[t] += 1

            ts = m.get("ts", "")
            day = ts[:10] if ts else "unknown"
            by_date[day] += 1

            details.append({
                "id": m.get("id"),
                "date": ts[:10] if ts else "",
                "subject": subj,
                "summary": summary[:80],
                "topics": parsed["topics"],
                "confidence": m.get("confidence", ""),
                "status": m.get("status", ""),
            })

        # 按日期排序（最新的在前）
        details.sort(key=lambda x: x["date"], reverse=True)

        # 薄弱点 = 高频知识点
        weak_areas = [
            {"topic": t, "count": c}
            for t, c in by_topic.most_common()
        ]

        person_info = {
            "total": len(evts),
            "by_subject": dict(by_subject),
            "weak_areas": weak_areas,
            "recent": details[:5],
            "first_seen": min(by_date.keys()) if by_date else "",
            "last_seen": max(by_date.keys()) if by_date else "",
        }
        result["people"][pid] = person_info

    return result


def format_summary(result: dict) -> str:
    """生成人读的简短摘要。"""
    lines = []
    total = result["total_mistakes"]
    lines.append(f"共 {total} 条错题记录")

    for pid, info in sorted(result.get("people", {}).items()):
        name = {"chanmi": "婵咪", "yuanmi": "媛咪"}.get(pid, pid)
        lines.append(f"\n## {name}")
        lines.append(f"错题 {info['total']} 条，涉及 {len(info['by_subject'])} 个科目")
        lines.append(f"首条: {info['first_seen']}，最近: {info['last_seen']}")

        if info["weak_areas"]:
            top = info["weak_areas"][:5]
            areas = ", ".join(f"{t['topic']}({t['count']}次)" for t in top)
            lines.append(f"薄弱点: {areas}")

        if info["recent"]:
            lines.append("最近错题:")
            for d in info["recent"][:3]:
                lines.append(f"  · {d['date']} {d['summary']}")

    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="错题统计分析")
    parser.add_argument("--person", default="", help="按人过滤（chanmi/yuanmi）")
    parser.add_argument("--subject", default="", help="按科目过滤（如 math）")
    parser.add_argument("--summary", action="store_true", help="输出人读摘要而非 JSON")
    parser.add_argument("--no-simulation", action="store_true", default=True,
                        help="排除 simulation 事件（默认排除）")
    args = parser.parse_args()

    result = analyze_person(
        person=args.person or None,
        subject=args.subject or None,
        exclude_simulation=args.no_simulation,
    )

    if args.summary:
        print(format_summary(result))
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
