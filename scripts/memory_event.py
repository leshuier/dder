#!/usr/bin/env python3
"""Append-only Memory SoT: memory/events.jsonl."""

from __future__ import annotations

import argparse
import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
MEMORY_DIR = ROOT / "memory"
EVENTS = MEMORY_DIR / "events.jsonl"

KINDS = frozenset({"mistake", "observation", "achievement"})
REQUIRED = ("id", "ts", "person_id", "kind", "summary", "actor")


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_event_id() -> str:
    return f"urn:dder:memory:evt-{uuid.uuid4().hex[:12]}"


def validate_event(row: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    for key in REQUIRED:
        if not row.get(key):
            errors.append(f"missing {key}")
    if row.get("kind") not in KINDS:
        errors.append(f"kind must be one of {sorted(KINDS)}")
    if row.get("id") and not str(row["id"]).startswith("urn:dder:memory:"):
        errors.append("id must start with urn:dder:memory:")
    ts = row.get("ts")
    if ts:
        try:
            datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
        except ValueError:
            errors.append("ts must be ISO-8601")
    wiki_paths = row.get("wiki_paths")
    if wiki_paths is not None and not isinstance(wiki_paths, list):
        errors.append("wiki_paths must be a list")
    return errors


def load_events(path: Path = EVENTS) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    rows: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        rows.append(json.loads(line))
    return rows


def find_by_idempotency(
    key: str, path: Path = EVENTS
) -> dict[str, Any] | None:
    for row in load_events(path):
        if row.get("idempotency_key") == key:
            return row
    return None


def append_event(
    *,
    person_id: str,
    kind: str,
    summary: str,
    actor: str,
    subject: str | None = None,
    status: str = "open",
    confidence: str | None = "练习中",
    wiki_paths: list[str] | None = None,
    forgejo_issue: int | None = None,
    tags: list[str] | None = None,
    simulation: bool = False,
    idempotency_key: str | None = None,
    event_id: str | None = None,
    ts: str | None = None,
    path: Path = EVENTS,
) -> dict[str, Any]:
    if idempotency_key:
        existing = find_by_idempotency(idempotency_key, path)
        if existing:
            return {"ok": True, "duplicate": True, "event": existing}

    row: dict[str, Any] = {
        "id": event_id or new_event_id(),
        "ts": ts or utc_now(),
        "person_id": person_id,
        "kind": kind,
        "summary": re.sub(r"\s+", " ", summary.strip()),
        "status": status,
        "actor": actor,
        "wiki_paths": wiki_paths or [],
        "forgejo_issue": forgejo_issue,
        "tags": tags or [],
        "simulation": bool(simulation),
    }
    if subject:
        row["subject"] = subject
    if confidence is not None:
        row["confidence"] = confidence
    if idempotency_key:
        row["idempotency_key"] = idempotency_key

    errors = validate_event(row)
    if errors:
        raise SystemExit("invalid memory event: " + "; ".join(errors))

    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    return {"ok": True, "duplicate": False, "event": row}


def main() -> None:
    parser = argparse.ArgumentParser(description="Append dder Memory event")
    parser.add_argument("--person-id", required=True, help="registry users.id")
    parser.add_argument("--kind", required=True, choices=sorted(KINDS))
    parser.add_argument("--summary", required=True)
    parser.add_argument("--actor", default="hermes")
    parser.add_argument("--subject", default="")
    parser.add_argument("--status", default="open")
    parser.add_argument("--confidence", default="练习中")
    parser.add_argument("--wiki-paths", default="", help="comma-separated")
    parser.add_argument("--forgejo-issue", type=int, default=None)
    parser.add_argument("--tags", default="", help="comma-separated")
    parser.add_argument("--simulation", action="store_true")
    parser.add_argument("--idempotency-key", default="")
    parser.add_argument("--id", default="", help="Optional stable event id")
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()

    wiki_paths = [p.strip() for p in args.wiki_paths.split(",") if p.strip()]
    tags = [t.strip() for t in args.tags.split(",") if t.strip()]
    draft = {
        "id": new_event_id(),
        "ts": utc_now(),
        "person_id": args.person_id,
        "kind": args.kind,
        "summary": args.summary,
        "status": args.status,
        "actor": args.actor,
        "wiki_paths": wiki_paths,
        "tags": tags,
        "simulation": args.simulation,
    }
    if args.subject:
        draft["subject"] = args.subject
    if args.confidence:
        draft["confidence"] = args.confidence

    if args.validate_only:
        errors = validate_event(draft)
        print(
            json.dumps(
                {"ok": not errors, "errors": errors, "event": draft},
                ensure_ascii=False,
            )
        )
        raise SystemExit(0 if not errors else 1)

    result = append_event(
        person_id=args.person_id,
        kind=args.kind,
        summary=args.summary,
        actor=args.actor,
        subject=args.subject or None,
        status=args.status,
        confidence=args.confidence,
        wiki_paths=wiki_paths,
        forgejo_issue=args.forgejo_issue,
        tags=tags,
        simulation=args.simulation,
        idempotency_key=args.idempotency_key or None,
        event_id=args.id or None,
    )
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
