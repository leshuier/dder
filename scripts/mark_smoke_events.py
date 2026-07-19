#!/usr/bin/env python3
"""Tag engineering-smoke Memory events as simulation/legacy-test for archive."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVENTS = ROOT / "memory" / "events.jsonl"

SMOKE_HINTS = (
    "write-bridge",
    "mistake-bridge",
    "飞书路径冒烟",
    "合理性改造验收",
    "UCA write-bridge",
    "UCA mistake-bridge",
    "MVP联调",
    "legacy ingest_mistake",
)


def is_smoke(row: dict) -> bool:
    summary = (row.get("summary") or "").strip()
    tags = row.get("tags") or []
    if "legacy-test" in tags or row.get("simulation") is True:
        return False  # already noise
    if summary in {"?", "？"}:
        return True
    return any(h in summary for h in SMOKE_HINTS)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--and-archive", action="store_true")
    args = parser.parse_args()

    rows = [
        json.loads(line)
        for line in EVENTS.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    changed = 0
    for row in rows:
        if not is_smoke(row):
            continue
        changed += 1
        row["simulation"] = True
        tags = list(row.get("tags") or [])
        for t in ("legacy-test", "eng-smoke"):
            if t not in tags:
                tags.append(t)
        row["tags"] = tags

    print(json.dumps({"matched": changed, "dry_run": args.dry_run}, ensure_ascii=False))
    if args.dry_run or changed == 0:
        return

    EVENTS.write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
        encoding="utf-8",
    )
    if args.and_archive:
        import subprocess
        import sys

        subprocess.check_call(
            [sys.executable, str(ROOT / "scripts" / "archive_memory_noise.py")],
            cwd=ROOT,
        )


if __name__ == "__main__":
    main()
