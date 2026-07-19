#!/usr/bin/env python3
"""Search wiki for Hermes Query path."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
ARCHIVE = WIKI / "_archive"


def search(query: str, limit: int = 8) -> list[dict]:
    terms = query.lower().split()
    hits: list[dict] = []
    for md in WIKI.rglob("*.md"):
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
    parser.add_argument("query", help="Keywords")
    parser.add_argument("--limit", type=int, default=8)
    args = parser.parse_args()

    hits = search(args.query, args.limit)
    out = {"ok": True, "query": args.query, "hits": hits}
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
