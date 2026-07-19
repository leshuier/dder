#!/usr/bin/env python3
"""Basic wiki + Memory health checks for dder growth wiki."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

from memory_event import EVENTS, KINDS, load_events, validate_event  # noqa: E402
from registry_users import known_person_ids  # noqa: E402

WIKI = ROOT / "wiki"
INDEX = WIKI / "index.md"
ARCHIVE = WIKI / "_archive"
DEPRECATED_MISTAKES = WIKI / "domains" / "01-school" / "mistakes"
MEMORY_README = ROOT / "memory" / "README.md"

LINK_RE = re.compile(r"\[[^\]]+\]\(([^)]+)\)")


def collect_md_files() -> list[Path]:
    files: list[Path] = []
    for p in WIKI.rglob("*.md"):
        if ARCHIVE in p.parents:
            continue
        files.append(p)
    return files


def lint_memory() -> list[str]:
    issues: list[str] = []
    if not EVENTS.exists():
        issues.append("missing memory/events.jsonl (run migrate_memory_events.py or ingest)")
        return issues

    person_ids = known_person_ids()
    for i, row in enumerate(load_events(), start=1):
        for err in validate_event(row):
            issues.append(f"memory/events.jsonl L{i}: {err}")
        if row.get("person_id") not in person_ids:
            issues.append(
                f"memory/events.jsonl L{i}: unknown person_id {row.get('person_id')}"
            )
        if row.get("kind") == "mistake":
            paths = row.get("wiki_paths") or []
            if not paths:
                issues.append(f"memory/events.jsonl L{i}: mistake missing wiki_paths")
            else:
                for rel in paths:
                    if not (ROOT / rel).exists():
                        issues.append(
                            f"memory/events.jsonl L{i}: wiki_path missing on disk: {rel}"
                        )
            event_id = row.get("id")
            tags = row.get("tags") or []
            if event_id and paths:
                wiki = ROOT / paths[0]
                if wiki.exists() and event_id not in wiki.read_text(encoding="utf-8"):
                    # migrated / ops-audit rows may lack anchors until re-synth
                    if "legacy-migrated" not in tags and "legacy-ops-audit" not in tags:
                        issues.append(
                            f"memory/events.jsonl L{i}: event id not found in {paths[0]}"
                        )
    return issues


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
            # optional media under assets/ may be local-only
            if "/assets/" in target or target.startswith("./assets/"):
                continue
            if target not in rel_paths and not (WIKI / target).exists():
                issues.append(f"Broken link in {rel}: {target}")

    issues.extend(lint_memory())

    if issues:
        print("lint_wiki: issues found\n")
        for i in issues:
            print(f"  - {i}")
        return 1

    n_events = len(load_events()) if EVENTS.exists() else 0
    print(
        f"lint_wiki: OK ({len(md_files)} pages, {n_events} memory events, kinds={sorted(KINDS)})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
