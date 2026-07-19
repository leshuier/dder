#!/usr/bin/env python3
"""Diagnose 9router Cursor provider connectivity."""
import http.cookiejar
import json
import sqlite3
import urllib.error
import urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:20128"
DB = Path(r"C:\Users\shich\AppData\Roaming\Cursor\User\globalStorage\state.vscdb")


def opener_with_login(password="123456"):
    jar = http.cookiejar.CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    req = urllib.request.Request(
        f"{BASE}/api/auth/login",
        data=json.dumps({"password": password}).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with op.open(req, timeout=15) as r:
        login = json.loads(r.read().decode() or "{}")
    return op, login


def get_json(op, url, payload=None, method=None):
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode()
        headers["Content-Type"] = "application/json"
        method = method or "POST"
    req = urllib.request.Request(url, data=data, headers=headers, method=method or ("POST" if data else "GET"))
    with op.open(req, timeout=60) as r:
        body = r.read().decode("utf-8", errors="replace")
        return r.status, body


def load_cursor_token_preview():
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    cur = conn.cursor()
    row = cur.execute(
        "SELECT value FROM ItemTable WHERE key='cursorAuth/accessToken' LIMIT 1"
    ).fetchone()
    conn.close()
    if not row:
        return None
    val = row[0]
    if isinstance(val, bytes):
        val = val.decode()
    return val[:20] + "..." + val[-12:], len(val)


def main():
    report = {"base": BASE}
    try:
        op, login = opener_with_login()
        report["login"] = login
    except Exception as e:
        report["login_error"] = str(e)
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return

    endpoints = [
        "/api/auth/status",
        "/api/providers",
        "/api/oauth/cursor/import",
        "/api/providers/cursor/models",
        "/api/providers/cursor/test",
    ]
    for ep in endpoints:
        try:
            if ep.endswith("/import"):
                status, body = get_json(op, BASE + ep, method="GET")
            else:
                status, body = get_json(op, BASE + ep, method="GET")
            report[ep] = {"status": status, "body_preview": body[:1500]}
        except urllib.error.HTTPError as e:
            report[ep] = {"status": e.code, "body_preview": e.read().decode("utf-8", errors="replace")[:1500]}
        except Exception as e:
            report[ep] = {"error": str(e)}

    preview, length = load_cursor_token_preview()
    report["cursor_token"] = {"preview": preview, "length": length}

    # Try OpenAI-compatible models list (may need API key)
    for url in [f"{BASE}/v1/models", f"{BASE}/api/keys"]:
        try:
            status, body = get_json(op, url, method="GET")
            report[url] = {"status": status, "body_preview": body[:1200]}
        except urllib.error.HTTPError as e:
            report[url] = {"status": e.code, "body_preview": e.read().decode("utf-8", errors="replace")[:1200]}
        except Exception as e:
            report[url] = {"error": str(e)}

    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
