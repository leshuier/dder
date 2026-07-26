#!/usr/bin/env python3
"""
dder wiki 查询入口 — 支持全文搜索 + 薄弱点分析。

查询模式（自动识别）：
  1. 薄弱点模式：包含「薄弱/弱项/分析」+ 人名 → 调用 analyze_mistakes
  2. 全文搜索：其他 → 关键词子串匹配全部 wiki 页面

用法:
  python3 scripts/wiki_query.py "一元一次方程"
  python3 scripts/wiki_query.py "婵咪 数学薄弱点"
  python3 scripts/wiki_query.py "媛咪 薄弱点"
  python3 scripts/wiki_query.py "查询 wiki：简爱"
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
ARCHIVE = WIKI / "_archive"

# 人名映射
PERSON_NAMES = {
    "婵咪": "chanmi",
    "媛咪": "yuanmi",
    "chanmi": "chanmi",
    "yuanmi": "yuanmi",
}

# 薄弱点类查询关键词
WEAK_KEYWORDS = ["薄弱", "弱项", "弱", "分析", "短板", "待加强", "不足", "薄弱点"]

# 科目映射
SUBJECT_ALIAS = {
    "数学": "math",
    "math": "math",
    "语文": "chinese",
    "chinese": "chinese",
    "英语": "english",
    "english": "english",
    "物理": "physics",
    "physics": "physics",
    "化学": "chemistry",
    "chemistry": "chemistry",
}


def detect_person(query: str) -> str | None:
    """从查询中提取人名。"""
    for cn, pid in PERSON_NAMES.items():
        if cn in query:
            return pid
    return None


def detect_subject(query: str) -> str | None:
    """从查询中提取科目。"""
    for alias, subj in SUBJECT_ALIAS.items():
        if alias in query:
            return subj
    return None


def is_weakness_query(query: str) -> bool:
    """判断是否薄弱点分析类查询。"""
    return any(kw in query for kw in WEAK_KEYWORDS)


def clean_query(query: str) -> str:
    """清理查询前缀（如「查询 wiki：xxx」→「xxx」）。"""
    for prefix in ["查询 wiki：", "查询wiki：", "查询 wiki:", "查询wiki:", "查询：", "查询:"]:
        if query.startswith(prefix):
            return query[len(prefix):].strip()
    return query.strip()


def run_weakness_analysis(person_id: str, subject: str | None) -> dict:
    """调用 analyze_mistakes 模块进行薄弱点分析。"""
    # 动态导入 analyze_mistakes 的 analyze_person 函数
    sys.path.insert(0, str(ROOT / "scripts"))
    try:
        from analyze_mistakes import analyze_person, format_summary
    except ImportError:
        return {
            "ok": False,
            "error": "analyze_mistakes 模块不可用",
            "mode": "weakness",
        }

    result = analyze_person(person=person_id, subject=subject, exclude_simulation=True)

    # 生成人读摘要
    summary_text = format_summary(result)

    # 按人提取关键数据
    person_data = result.get("people", {}).get(person_id, {})
    weak_areas = person_data.get("weak_areas", [])

    return {
        "ok": True,
        "mode": "weakness",
        "person": person_id,
        "subject": subject,
        "total_mistakes": result.get("total_mistakes", 0),
        "person_total": person_data.get("total", 0),
        "by_subject": person_data.get("by_subject", {}),
        "weak_areas": weak_areas[:8],  # 最多 8 个
        "recent": person_data.get("recent", [])[:3],
        "first_seen": person_data.get("first_seen", ""),
        "last_seen": person_data.get("last_seen", ""),
        "summary_text": summary_text,
    }


def search_wiki(query: str, limit: int = 8) -> list[dict]:
    """全文关键词搜索 wiki 页面。"""
    terms = query.lower().split()
    if not terms:
        return []

    hits: list[dict] = []
    for md in sorted(WIKI.rglob("*.md")):
        if ARCHIVE in md.parents or md.name.startswith("_"):
            continue
        text = md.read_text(encoding="utf-8", errors="ignore")
        lower = text.lower()
        if not all(t in lower for t in terms):
            continue
        idx = lower.find(terms[0])
        snippet = re.sub(r"\s+", " ", text[max(0, idx - 60) : idx + 120]).strip()
        hits.append(
            {
                "path": md.relative_to(ROOT).as_posix(),
                "snippet": snippet[:200],
            }
        )
        if len(hits) >= limit:
            break
    return hits


def main() -> None:
    parser = argparse.ArgumentParser(description="Query dder wiki")
    parser.add_argument("query", help="搜索关键词（支持薄弱点分析）")
    parser.add_argument("--limit", type=int, default=8, help="搜索结果上限")
    parser.add_argument("--force", choices=["search", "weakness"],
                        help="强制指定查询模式")
    args = parser.parse_args()

    query = clean_query(args.query)

    # 判断查询模式
    person_id = detect_person(query)
    subject = detect_subject(query)
    weakness_mode = is_weakness_query(query) if args.force is None else (args.force == "weakness")

    if weakness_mode and person_id:
        # 薄弱点分析模式
        result = run_weakness_analysis(person_id, subject)
        result["query"] = query
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return

    if args.force == "weakness" and not person_id:
        out = {"ok": False, "error": "薄弱点查询需指定人名（如 婵咪/媛咪）", "query": query}
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return

    # 全文搜索模式
    hits = search_wiki(query, args.limit)
    out = {"ok": True, "mode": "search", "query": query, "hits": hits}
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
