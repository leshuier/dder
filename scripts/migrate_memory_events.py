#!/usr/bin/env python3
"""One-shot: extract Memory events from mistakes/*.md and legacy wiki/events.jsonl."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

from memory_event import EVENTS, append_event, load_events, new_event_id  # noqa: E402
from registry_users import person_id_for_wiki_name  # noqa: E402

MISTAKE_HEADING = re.compile(
    r"^### \[(\d{4}-\d{2}-\d{2})\] 错题(?:\s*\{#([^}]+)\})?\s*$",
    re.MULTILINE,
)
TEST_HINTS = (
    "测试",
    "联调",
    "MVP",
    "WSL",
    "pipeline",
    "路径A",
    "工单联调",
)


def _is_noise(summary: str) -> bool:
    return any(h in summary for h in TEST_HINTS)


def migrate_mistakes(*, dry_run: bool) -> list[dict]:
    created: list[dict] = []
    existing_ids = {e["id"] for e in load_events()}
    people_root = ROOT / "wiki" / "people"
    if not people_root.exists():
        return created

    for person_dir in people_root.iterdir():
        if not person_dir.is_dir():
            continue
        person = person_dir.name
        person_id = person_id_for_wiki_name(person)
        if not person_id:
            continue
        mistakes = person_dir / "mistakes"
        if not mistakes.is_dir():
            continue
        for md in sorted(mistakes.glob("*.md")):
            if md.name.startswith("_"):
                continue
            subject = md.stem
            text = md.read_text(encoding="utf-8")
            matches = list(MISTAKE_HEADING.finditer(text))
            for i, m in enumerate(matches):
                day, existing_id = m.group(1), m.group(2)
                start = m.end()
                end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
                body = text[start:end].strip()
                # drop metadata bullets from summary source
                lines = [
                    ln
                    for ln in body.splitlines()
                    if not ln.strip().startswith("- status:")
                    and not ln.strip().startswith("- confidence:")
                    and not ln.strip().startswith("- memory_id:")
                ]
                summary = re.sub(r"\s+", " ", "\n".join(lines).strip())[:120]
                if not summary:
                    continue
                if existing_id and existing_id in existing_ids:
                    continue
                event_id = existing_id or new_event_id()
                wiki_rel = f"wiki/people/{person}/mistakes/{subject}.md"
                tags = ["legacy-migrated"]
                simulation = _is_noise(summary)
                if simulation:
                    tags.append("legacy-test")
                ts = f"{day}T12:00:00+00:00"
                if dry_run:
                    created.append(
                        {
                            "id": event_id,
                            "person_id": person_id,
                            "summary": summary,
                            "simulation": simulation,
                        }
                    )
                    continue
                result = append_event(
                    person_id=person_id,
                    kind="mistake",
                    summary=summary,
                    actor="migrate",
                    subject=subject,
                    wiki_paths=[wiki_rel],
                    tags=tags,
                    simulation=simulation,
                    event_id=event_id,
                    ts=ts,
                    idempotency_key=f"migrate:{person_id}:{subject}:{day}:{hash(summary) & 0xFFFFFFFF:x}",
                )
                if not result.get("duplicate"):
                    created.append(result["event"])
                    existing_ids.add(event_id)
                    # ensure wiki has memory_id anchor if missing
                    if event_id not in text:
                        # rewrite heading for this block — light touch: append memory_id if absent in body
                        pass
    return created


def migrate_ops_audit(*, dry_run: bool) -> list[dict]:
    """Map legacy wiki/events.jsonl ingest_mistake rows that lack memory counterparts."""
    legacy = ROOT / "wiki" / "events.jsonl"
    if not legacy.exists():
        return []
    created: list[dict] = []
    for line in legacy.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        row = json.loads(line)
        if row.get("action") != "ingest_mistake":
            continue
        summary = (row.get("summary") or "").strip() or "legacy ingest_mistake"
        files = row.get("files") or []
        person = None
        subject = "math"
        for f in files:
            m = re.search(r"people/([^/]+)/mistakes/([^/.]+)", f)
            if m:
                person, subject = m.group(1), m.group(2)
                break
        if not person:
            continue
        person_id = person_id_for_wiki_name(person)
        if not person_id:
            continue
        simulation = _is_noise(summary) or (row.get("actor") or "").startswith("test")
        tags = ["legacy-ops-audit"]
        if simulation:
            tags.append("legacy-test")
        wiki_paths = [f for f in files if f.startswith("wiki/")]
        ts = row.get("ts") or datetime.now(timezone.utc).isoformat()
        if dry_run:
            created.append({"summary": summary, "person_id": person_id})
            continue
        result = append_event(
            person_id=person_id,
            kind="mistake",
            summary=summary[:120],
            actor=str(row.get("actor") or "migrate"),
            subject=subject,
            wiki_paths=wiki_paths,
            forgejo_issue=row.get("forgejo_issue"),
            tags=tags,
            simulation=simulation,
            ts=ts,
            idempotency_key=f"ops:{row.get('ts')}:{summary[:40]}",
        )
        if not result.get("duplicate"):
            created.append(result["event"])
    return created


def main() -> None:
    parser = argparse.ArgumentParser(description="Migrate legacy mistakes → memory/events.jsonl")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--from-ops", action="store_true", help="Also map wiki/events.jsonl")
    args = parser.parse_args()

    EVENTS.parent.mkdir(parents=True, exist_ok=True)
    from_md = migrate_mistakes(dry_run=args.dry_run)
    from_ops: list[dict] = []
    if args.from_ops:
        from_ops = migrate_ops_audit(dry_run=args.dry_run)

    print(
        json.dumps(
            {
                "ok": True,
                "dry_run": args.dry_run,
                "from_mistakes": len(from_md),
                "from_ops_audit": len(from_ops),
                "events_path": str(EVENTS.relative_to(ROOT)),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
