#!/usr/bin/env python3
"""Extract 9router Cursor provider fields from Windows Cursor state.vscdb."""
import json
import sqlite3
from pathlib import Path

DB = Path(r"C:\Users\shich\AppData\Roaming\Cursor\User\globalStorage\state.vscdb")
TOKEN_KEYS = ("cursorAuth/accessToken", "cursorAuth/token")
MACHINE_KEYS = (
    "storage.serviceMachineId",
    "storage.machineId",
    "telemetry.machineId",
)


def parse_value(raw):
    if raw is None:
        return None
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8", errors="replace")
    try:
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, str) else json.dumps(parsed, ensure_ascii=False)
    except json.JSONDecodeError:
        return raw


def main():
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    cur = conn.cursor()

    token = None
    for key in TOKEN_KEYS:
        row = cur.execute("SELECT value FROM ItemTable WHERE key=? LIMIT 1", (key,)).fetchone()
        if row and row[0]:
            token = parse_value(row[0])
            token_key = key
            break
    else:
        token_key = None

    machine = None
    for key in MACHINE_KEYS:
        row = cur.execute("SELECT value FROM ItemTable WHERE key=? LIMIT 1", (key,)).fetchone()
        if row and row[0]:
            machine = parse_value(row[0])
            machine_key = key
            break
    else:
        machine_key = None

    conn.close()

    print("db:", DB)
    print("token_key:", token_key or "(not found)")
    print("machine_key:", machine_key or "(not found)")
    print("machineId:", machine or "(not found)")
    if token:
        print("accessToken_len:", len(token))
        print("accessToken_preview:", token[:20] + "..." + token[-12:])
        print("\n--- paste into 9router /dashboard/providers/cursor ---")
        print("Machine ID:", machine)
        print("Access Token:", token)
    else:
        print("accessToken: (not found — ensure Cursor is logged in)")


if __name__ == "__main__":
    main()
