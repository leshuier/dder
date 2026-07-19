#!/usr/bin/env python3
"""Import Windows Cursor subscription into local 9router."""
import http.cookiejar
import json
import sqlite3
import urllib.error
import urllib.request
from pathlib import Path

DB = Path(r"C:\Users\shich\AppData\Roaming\Cursor\User\globalStorage\state.vscdb")
BASE = "http://127.0.0.1:20128"
LOGIN_API = f"{BASE}/api/auth/login"
IMPORT_API = f"{BASE}/api/oauth/cursor/import"
PROVIDERS_API = f"{BASE}/api/providers"
TOKEN_KEYS = ("cursorAuth/accessToken", "cursorAuth/token")
MACHINE_KEYS = ("storage.serviceMachineId", "storage.machineId", "telemetry.machineId")
DEFAULT_PASSWORD = "123456"


def parse_value(raw):
    if raw is None:
        return None
    if isinstance(raw, bytes):
        raw = raw.decode("utf-8", errors="replace")
    try:
        parsed = json.loads(raw)
        return parsed if isinstance(parsed, str) else str(parsed)
    except json.JSONDecodeError:
        return raw


def load_cursor_creds():
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    cur = conn.cursor()
    token = None
    for key in TOKEN_KEYS:
        row = cur.execute("SELECT value FROM ItemTable WHERE key=? LIMIT 1", (key,)).fetchone()
        if row and row[0]:
            token = parse_value(row[0])
            break
    machine = None
    for key in MACHINE_KEYS:
        row = cur.execute("SELECT value FROM ItemTable WHERE key=? LIMIT 1", (key,)).fetchone()
        if row and row[0]:
            machine = parse_value(row[0])
            break
    conn.close()
    if not token:
        raise SystemExit("未找到 cursorAuth/accessToken，请先在 Cursor 登录")
    if not machine:
        raise SystemExit("未找到 machineId")
    return token.strip(), machine.strip()


def make_opener():
    jar = http.cookiejar.CookieJar()
    return urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar)), jar


def request_json(opener, url, payload=None, method=None):
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
        method = method or "POST"
    req = urllib.request.Request(url, data=data, headers=headers, method=method or ("POST" if data else "GET"))
    with opener.open(req, timeout=30) as resp:
        body = resp.read().decode("utf-8")
        return json.loads(body) if body else {}


def login_9router(opener, password=DEFAULT_PASSWORD):
    for body in ({"password": password}, {"password": password, "remember": True}):
        try:
            result = request_json(opener, LOGIN_API, body)
            if result.get("success") or result.get("ok") or "error" not in result:
                return result
        except urllib.error.HTTPError as e:
            if e.code not in (400, 401):
                raise
    raise SystemExit("9router 登录失败，请确认控制台密码（默认 123456）")


def main():
    access_token, machine_id = load_cursor_creds()
    opener, _jar = make_opener()
    login_9router(opener)

    result = request_json(
        opener,
        IMPORT_API,
        {"accessToken": access_token, "machineId": machine_id},
    )
    if not result.get("success"):
        raise SystemExit(f"导入未成功: {result}")

    conn = result.get("connection", {})
    providers = request_json(opener, PROVIDERS_API)
    cursor_rows = [
        p for p in (providers if isinstance(providers, list) else providers.get("providers", []))
        if p.get("provider") == "cursor" or p.get("id") == "cursor"
    ]
    print(json.dumps({
        "ok": True,
        "provider": conn.get("provider", "cursor"),
        "connection_id": conn.get("id"),
        "email": conn.get("email"),
        "machineId": machine_id,
        "cursor_connections": len(cursor_rows) if cursor_rows else "check dashboard",
    }, ensure_ascii=False, indent=2))
    print("\n已连接。打开 http://127.0.0.1:20128/dashboard/providers/cursor 查看状态。")
    print("可用模型前缀: cu/  例如 cu/claude-4.6-opus-max")


if __name__ == "__main__":
    main()
