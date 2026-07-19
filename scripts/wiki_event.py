#!/usr/bin/env python3
"""Append structured events for Hermes / audit."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVENTS = ROOT / "wiki" / "events.jsonl"


def main() -> None:
    parser = argparse.ArgumentParser(description="Append wiki event")
    parser.add_argument("--actor", required=True)
    parser.add_argument("--action", required=True)
    parser.add_argument("--forgejo-issue", type=int, default=None)
    parser.add_argument("--files", default="", help="Comma-separated paths")
    parser.add_argument("--summary", default="")
    args = parser.parse_args()

    row = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "actor": args.actor,
        "action": args.action,
        "forgejo_issue": args.forgejo_issue,
        "files": [f.strip() for f in args.files.split(",") if f.strip()],
        "summary": args.summary,
    }
    EVENTS.parent.mkdir(parents=True, exist_ok=True)
    with EVENTS.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps({"ok": True, "event": row}, ensure_ascii=False))


if __name__ == "__main__":
    main()
