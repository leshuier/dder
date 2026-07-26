#!/usr/bin/env python3
"""
自动更新 portrait 画像页 — 基于 memory events + wiki events 填充数据。

工作原理：
- 读取 memory/events.jsonl 和 wiki/events.jsonl
- 按人（婵咪/媛咪）聚合错题、阅读、百科等事件
- 更新各 portrait 页面的数据驱动段落
- 保留模板中已有的手工填写内容不被覆盖

用法:
  python3 scripts/update_portrait.py                    # 更新所有人
  python3 scripts/update_portrait.py --person chanmi    # 只更新婵咪
  python3 scripts/update_portrait.py --dry-run          # 预览变更不写入
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MEMORY_EVENTS = ROOT / "memory" / "events.jsonl"
WIKI_EVENTS = ROOT / "wiki" / "events.jsonl"
PEOPLE_DIR = ROOT / "wiki" / "people"

PERSON_IDS = {"chanmi": "婵咪", "yuanmi": "媛咪"}
PERSON_NAMES = {v: k for k, v in PERSON_IDS.items()}

PERSON_GRADE = {
    "婵咪": "初一",
    "媛咪": "初二",
}

TOPIC_ALIAS = {
    "移项": "移项变号",
    "因式分解": "因式分解",
    "二次": "二次方程/函数",
    "几何": "几何证明",
    "辅助线": "几何证明",
    "应用题": "应用题",
    "审题": "审题漏单位",
    "方程": "方程",
    "函数": "函数",
    "符号": "符号运算",
}


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def extract_topics(summary: str) -> list[str]:
    found = set()
    for keyword, topic in TOPIC_ALIAS.items():
        if keyword in summary:
            found.add(topic)
    return list(found) if found else ["其他"]


def build_person_data(person_cn: str) -> dict:
    """聚合一个人的所有事件数据。"""
    person_id = PERSON_NAMES.get(person_cn, person_cn)
    mem = load_jsonl(MEMORY_EVENTS)
    wiki_ev = load_jsonl(WIKI_EVENTS)

    mistakes = []
    readings = []
    concepts = []
    all_summaries = []

    for e in mem:
        if e.get("simulation"):
            continue
        pid = e.get("person_id", "")
        if pid != person_id and person_cn not in str(e):
            continue
        all_summaries.append(e)

        if e.get("kind") == "mistake":
            topics = extract_topics(e.get("summary", ""))
            mistakes.append({
                "id": e.get("id", ""),
                "date": (e.get("ts") or "")[:10],
                "subject": e.get("subject", "unknown"),
                "summary": e.get("summary", ""),
                "topics": topics,
                "confidence": e.get("confidence", ""),
                "status": e.get("status", ""),
            })

    for e in wiki_ev:
        summary = e.get("summary", "")
        if person_cn not in summary and person_id not in str(e):
            continue
        action = e.get("action", "")
        if action == "ingest_reading":
            readings.append(summary)
        elif action == "ingest_concept":
            concepts.append(summary)

    # 按科目统计错题
    by_subject = Counter()
    by_topic = Counter()
    by_date = Counter()
    for m in mistakes:
        by_subject[m["subject"]] += 1
        for t in m["topics"]:
            by_topic[t] += 1
        by_date[m["date"]] += 1

    mistakes.sort(key=lambda x: x["date"], reverse=True)

    return {
        "person_id": person_id,
        "person_cn": person_cn,
        "mistakes": mistakes,
        "mistake_count": len(mistakes),
        "by_subject": dict(by_subject),
        "weak_areas": [{"topic": t, "count": c} for t, c in by_topic.most_common()],
        "by_date": dict(sorted(by_date.items())),
        "readings": readings,
        "concepts": concepts,
        "all_events": all_summaries,
        "first_seen": min(by_date.keys()) if by_date else "",
        "last_seen": max(by_date.keys()) if by_date else "",
    }


def update_learning_profile(person_cn: str, data: dict, dry_run: bool) -> bool:
    """更新学习画像页。"""
    path = PEOPLE_DIR / person_cn / "portrait" / "learning-profile.md"
    if not path.exists():
        print(f"  SKIP: {path} 不存在")
        return False

    content = path.read_text(encoding="utf-8")
    today = date.today().isoformat()

    # 更新 frontmatter updated
    content = re.sub(
        r'^updated: .*',
        f'updated: {today}',
        content,
        flags=re.MULTILINE,
    )
    # 移除 confidence: 需更新
    content = re.sub(
        r'^confidence: 需更新\n?',
        '',
        content,
        flags=re.MULTILINE,
    )

    # 填充学习风格段落（如果仍是 _待填写_ 或空）
    style_placeholder = r'（_待填写_）|（待填写）|_（待填写）_|_待填_|（待补充）'
    if re.search(style_placeholder, content):
        insight = _generate_learning_style_insight(data)
        content = re.sub(
            r'- .*（_?待填[写]?_?）.*',
            f'- {insight}',
            content,
        )

    # 更新各科水平表格
    for subject_display, subject_key in [("数学", "math"), ("语文", "chinese"), ("英语", "english"),
                                           ("物理", "physics"), ("化学", "chemistry")]:
        if subject_key in data["by_subject"]:
            count = data["by_subject"][subject_key]
            # 找到该科行，如果有空白的「近期目标」则填充
            pattern = rf'\| {subject_display} \|.*\| \|'
            if re.search(pattern, content):
                target = _suggest_target(subject_display, data["weak_areas"])
                repl = f'| {subject_display} | 累计 {count} 条错题记录 | {target} |'
                content = re.sub(pattern, repl, content)

    # 添加数据驱动章节（如果还没有）
    data_section = _build_learning_data_section(data)
    if "## 数据概览" not in content:
        content += f"\n\n{data_section}"
    else:
        content = re.sub(
            r'## 数据概览\n.*?(?=\n## |\Z)',
            data_section,
            content,
            flags=re.DOTALL,
        )

    if dry_run:
        print(f"  [DRY-RUN] 将更新: {path}")
        return True

    path.write_text(content, encoding="utf-8")
    print(f"  ✅ 已更新: {path}")
    return True


def update_overview(person_cn: str, data: dict, dry_run: bool) -> bool:
    """更新成长概览页。"""
    path = PEOPLE_DIR / person_cn / "portrait" / "overview.md"
    if not path.exists():
        return False

    content = path.read_text(encoding="utf-8")
    today = date.today().isoformat()

    # 更新年级
    grade = PERSON_GRADE.get(person_cn, "")
    if grade:
        content = re.sub(
            r'- \*\*年级\*\*：_\(如：.*?\)_',
            f'- **年级**：{grade}',
            content,
        )

    content = re.sub(r'^updated: .*', f'updated: {today}', content, flags=re.MULTILINE)

    # 更新最近活动段落
    recent_block = _build_recent_activity(data)
    if "## 最近活动" not in content:
        content += f"\n\n{recent_block}"
    else:
        content = re.sub(
            r'## 最近活动\n.*?(?=\n## |\Z)',
            recent_block,
            content,
            flags=re.DOTALL,
        )

    if dry_run:
        print(f"  [DRY-RUN] 将更新: {path}")
        return True
    path.write_text(content, encoding="utf-8")
    print(f"  ✅ 已更新: {path}")
    return True


def update_interests(person_cn: str, data: dict, dry_run: bool) -> bool:
    """更新兴趣地图页。"""
    path = PEOPLE_DIR / person_cn / "portrait" / "interests-map.md"
    if not path.exists():
        return False

    content = path.read_text(encoding="utf-8")
    today = date.today().isoformat()

    content = re.sub(r'^updated: .*', f'updated: {today}', content, flags=re.MULTILINE)
    content = re.sub(r'^confidence: 需更新\n?', '', content, flags=re.MULTILINE)

    # 填充阅读列表（如果有 reading 事件）
    if data["readings"]:
        reading_section = "## 阅读\n\n| 书名 | 来源 | 入库时间 |\n|------|------|----------|\n"
        for r in data["readings"][-10:]:  # 最多 10 条
            # 提取书名
            title = r.replace("reading ", "").strip()
            reading_section += f"| {title} | 百科入库 | {today} |\n"

        if "## 阅读" in content:
            content = re.sub(
                r'## 阅读\n.*?(?=\n## |\Z)',
                reading_section,
                content,
                flags=re.DOTALL,
            )
        else:
            content += f"\n\n{reading_section}"

    if dry_run:
        print(f"  [DRY-RUN] 将更新: {path}")
        return True
    path.write_text(content, encoding="utf-8")
    print(f"  ✅ 已更新: {path}")
    return True


def update_growth_edges(person_cn: str, data: dict, dry_run: bool) -> bool:
    """更新成长短板页。"""
    path = PEOPLE_DIR / person_cn / "portrait" / "growth-edges.md"
    if not path.exists():
        return False

    content = path.read_text(encoding="utf-8")
    today = date.today().isoformat()
    content = re.sub(r'^updated: .*', f'updated: {today}', content, flags=re.MULTILINE)

    # 从薄弱点生成卡点表格
    if data["weak_areas"]:
        rows = ""
        for wa in data["weak_areas"][:5]:
            rows += f"| 数学·{wa['topic']} | 出现 {wa['count']} 次 | 针对性练习 |\n"

        table = f"## 错题驱动\n\n| 领域 | 卡点 | 下一步 |\n|------|------|--------|\n{rows}"
        if "## 错题驱动" not in content:
            # 放在手工表格后面
            content = content.rstrip() + f"\n\n{table}\n"
        else:
            content = re.sub(
                r'## 错题驱动\n.*?(?=\n## |\Z)',
                table,
                content,
                flags=re.DOTALL,
            )

    if dry_run:
        print(f"  [DRY-RUN] 将更新: {path}")
        return True
    path.write_text(content, encoding="utf-8")
    print(f"  ✅ 已更新: {path}")
    return True


def _generate_learning_style_insight(data: dict) -> str:
    """根据数据生成学习风格描述。"""
    parts = []
    total = data["mistake_count"]
    if total > 0:
        parts.append(f"累计 {total} 条错题记录")
    subjects = list(data["by_subject"].keys())
    if subjects:
        parts.append(f"涉及科目: {', '.join(subjects)}")
    if data["weak_areas"]:
        top = data["weak_areas"][0]
        parts.append(f"当前最需加强: {top['topic']}")
    return "；".join(parts) if parts else "（待积累更多数据）"


def _suggest_target(subject: str, weak_areas: list[dict]) -> str:
    """生成学习目标建议。"""
    for wa in weak_areas:
        if wa["count"] >= 2:
            return f"加强 {wa['topic']}"
    return "巩固基础"


def _build_learning_data_section(data: dict) -> str:
    """生成数据驱动的学习概览段落。"""
    lines = ["## 数据概览", ""]
    lines.append(f"- 错题总数：{data['mistake_count']} 条")
    lines.append(f"- 涉及科目：{', '.join(data['by_subject'].keys()) if data['by_subject'] else '暂无'}")
    lines.append(f"- 首条记录：{data['first_seen']}")
    lines.append(f"- 最近记录：{data['last_seen']}")
    if data["weak_areas"]:
        areas = ", ".join(f"{w['topic']}({w['count']}次)" for w in data["weak_areas"][:5])
        lines.append(f"- 薄弱知识点：{areas}")
    if data["readings"]:
        lines.append(f"- 阅读书目：{len(data['readings'])} 本")
    lines.append("")
    return "\n".join(lines)


def _build_recent_activity(data: dict) -> str:
    """生成最近活动段落。"""
    lines = ["## 最近活动", ""]
    lines.append(f"数据更新至 {date.today().isoformat()}")
    lines.append("")
    if data["mistakes"]:
        lines.append(f"共 {data['mistake_count']} 条错题记录")
        lines.append("最近错题：")
        for m in data["mistakes"][:3]:
            lines.append(f"- {m['date']} {m['summary'][:40]}")
    return "\n".join(lines)


def update_person(person_cn: str, dry_run: bool) -> None:
    """更新一个人的所有 portrait 页面。"""
    data = build_person_data(person_cn)
    if data["mistake_count"] == 0 and not data["readings"]:
        print(f"  ⚠️  {person_cn} 暂无有效事件数据，可能跳过")
        # 仍尝试更新

    print(f"\n{'='*50}")
    print(f"  {person_cn} — {data['mistake_count']} 条错题, {len(data['readings'])} 条阅读")
    print(f"{'='*50}")

    update_learning_profile(person_cn, data, dry_run)
    update_overview(person_cn, data, dry_run)
    update_interests(person_cn, data, dry_run)
    update_growth_edges(person_cn, data, dry_run)


def main() -> None:
    parser = argparse.ArgumentParser(description="自动更新 portrait 画像页")
    parser.add_argument("--person", default="", help="指定更新某人（chanmi/yuanmi），默认全部")
    parser.add_argument("--dry-run", action="store_true", help="预览变更不写入")
    args = parser.parse_args()

    if args.person:
        cn = PERSON_IDS.get(args.person, args.person)
        update_person(cn, args.dry_run)
    else:
        for cn in PERSON_IDS.values():
            update_person(cn, args.dry_run)

    print(f"\n{'='*50}")
    if args.dry_run:
        print("  DRY-RUN 完成 — 未写入任何文件")
    else:
        print("  全部更新完成 ✅")
    print(f"{'='*50}")


if __name__ == "__main__":
    main()
