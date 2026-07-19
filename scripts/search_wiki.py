#!/usr/bin/env python3
"""
简易 Wiki 全文搜索（BM25 可后续接入；当前为关键词子串匹配）。

用法:
  python search_wiki.py 关键词
  python search_wiki.py "微信 导出" --dir wiki
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path


def search(dir_path: Path, query: str, context: int = 80) -> list[tuple[Path, str]]:
    terms = query.lower().split()
    hits = []
    for md in dir_path.rglob("*.md"):
        if md.name.startswith("_"):
            continue
        text = md.read_text(encoding="utf-8", errors="ignore")
        lower = text.lower()
        if not all(t in lower for t in terms):
            continue
        # 取首个匹配附近上下文
        idx = lower.find(terms[0])
        snippet = text[max(0, idx - context): idx + context + len(terms[0])]
        snippet = re.sub(r"\s+", " ", snippet).strip()
        hits.append((md, snippet))
    return hits


def main() -> None:
    parser = argparse.ArgumentParser(description="搜索 wiki Markdown")
    parser.add_argument("query", help="搜索关键词（空格分隔，全部匹配）")
    parser.add_argument("--dir", "-d", default="wiki", help="搜索目录")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    wiki = root / args.dir
    if not wiki.exists():
        print(f"目录不存在: {wiki}")
        return

    results = search(wiki, args.query)
    if not results:
        print("无匹配")
        return

    print(f"找到 {len(results)} 个页面:\n")
    for path, snippet in results:
        rel = path.relative_to(root)
        print(f"- {rel}")
        print(f"  …{snippet}…\n")


if __name__ == "__main__":
    main()
