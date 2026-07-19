#!/usr/bin/env python3
"""Basic wiki health checks for dder growth wiki."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
INDEX = WIKI / "index.md"
ARCHIVE = WIKI / "_archive"
DEPRECATED_MISTAKES = WIKI / "domains" / "01-school" / "mistakes"

LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
WIKILINK_RE = re.compile(r"\[\[([^\]]+)\]\]")


def collect_md_files() -> list[Path]:
    files: list[Path] = []
    for p in WIKI.rglob("*.md"):
        if ARCHIVE in p.parents:
            continue
        files.append(p)
    return files


def main() -> int:
    issues: list[str] = []
    md_files = collect_md_files()
    rel_paths = {p.relative_to(WIKI).as_posix() for p in md_files}

    if DEPRECATED_MISTAKES.exists():
        issues.append(f"DEPRECATED path still exists: {DEPRECATED_MISTAKES.relative_to(ROOT)}")

    index_text = INDEX.read_text(encoding="utf-8") if INDEX.exists() else ""
    for bad in ("domains/01-school/mistakes", "wiki/sources/", "topics/微信导出"):
        if bad in index_text:
            issues.append(f"index.md still references deprecated: {bad}")

    for path in md_files:
        text = path.read_text(encoding="utf-8", errors="replace")
        rel = path.relative_to(WIKI).as_posix()

        if rel.startswith("people/") and "/portrait/" not in rel and "/mistakes/" not in rel:
            if "person:" not in text and path.name != "README.md":
                issues.append(f"Missing person: frontmatter in {rel}")

        for m in LINK_RE.finditer(text):
            target = m.group(1).split("#")[0]
            if not target or target.startswith(("http", "file:", "../")):
                continue
            if target not in rel_paths and not (WIKI / target).exists():
                issues.append(f"Broken link in {rel}: {target}")

    if issues:
        print("lint_wiki: issues found\n")
        for i in issues:
            print(f"  - {i}")
        return 1

    print(f"lint_wiki: OK ({len(md_files)} pages checked)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
