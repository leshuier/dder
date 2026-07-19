#!/usr/bin/env python3
"""Archive simulation / legacy-test Memory events out of the active SoT."""

from __future__ import annotations

import argparse
import json
import shutil
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVENTS = ROOT / "memory" / "events.jsonl"
ARCHIVE_DIR = ROOT / "memory" / "archive"


def is_noise(row: dict) -> bool:
    tags = row.get("tags") or []
    if row.get("simulation") is True:
        return True
    if "legacy-test" in tags:
        return True
    return False


def main() -> None:
    parser = argparse.ArgumentParser(description="Archive noisy Memory events")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    if not EVENTS.exists():
        raise SystemExit("missing memory/events.jsonl")

    rows = [
        json.loads(line)
        for line in EVENTS.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    clean = [r for r in rows if not is_noise(r)]
    noise = [r for r in rows if is_noise(r)]

    print(
        json.dumps(
            {
                "total": len(rows),
                "clean": len(clean),
                "noise": len(noise),
                "dry_run": args.dry_run,
            },
            ensure_ascii=False,
            indent=2,
        )
    )

    if args.dry_run or not noise:
        return

    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    stamp = date.today().isoformat()
    archive_path = ARCHIVE_DIR / f"events-noise-{stamp}.jsonl"
    # append if re-run same day
    with archive_path.open("a", encoding="utf-8") as f:
        for row in noise:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

    backup = EVENTS.with_suffix(".jsonl.bak")
    shutil.copy2(EVENTS, backup)
    EVENTS.write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in clean),
        encoding="utf-8",
    )
    print(
        json.dumps(
            {
                "ok": True,
                "archived_to": str(archive_path.relative_to(ROOT)),
                "backup": str(backup.relative_to(ROOT)),
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
