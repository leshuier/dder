#!/usr/bin/env python3
"""Query Cursor state.vscdb for machine id and related keys."""
import json
import sqlite3
import sys
from pathlib import Path

DB = Path(r"C:\Users\shich\AppData\Roaming\Cursor\User\globalStorage\state.vscdb")
PATTERNS = ("machine", "telemetry", "device", "sqm", "mac")


def main() -> int:
    if not DB.exists():
        print(f"DB not found: {DB}", file=sys.stderr)
        return 1

    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [r[0] for r in cur.fetchall()]
    print("tables:", tables)

    for table in tables:
        cur.execute(f"PRAGMA table_info({table})")
        cols = [r[1] for r in cur.fetchall()]
        print(f"\n== {table} columns: {cols}")

        if "key" in cols and "value" in cols:
            like = " OR ".join(["key LIKE ?"] * len(PATTERNS))
            params = [f"%{p}%" for p in PATTERNS]
            cur.execute(f"SELECT key, value FROM {table} WHERE {like}", params)
            rows = cur.fetchall()
            if rows:
                print(f"-- matches in {table} ({len(rows)}):")
                for key, value in rows:
                    preview = value
                    if isinstance(value, bytes):
                        preview = value[:200]
                    elif isinstance(value, str) and len(value) > 300:
                        preview = value[:300] + "..."
                    print(f"  key: {key}")
                    print(f"  value: {preview}")
                    try:
                        if isinstance(value, str):
                            parsed = json.loads(value)
                            print(f"  json: {json.dumps(parsed, ensure_ascii=False)[:500]}")
                    except json.JSONDecodeError:
                        pass
                    print()

    conn.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
