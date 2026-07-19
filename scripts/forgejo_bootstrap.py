#!/usr/bin/env python3
"""一键初始化 Forgejo：安装向导 → 组织/仓库/标签/用户 → Hermes Token。"""

from __future__ import annotations

import json
import secrets
import string
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEPLOY = ROOT / "deploy" / "forgejo"
CREDS_FILE = DEPLOY / ".credentials.env"

BASE = "http://127.0.0.1:3000"
ORG = "family-growth"
REPO = "dder"
ADMIN_USER = "parent"
ADMIN_EMAIL = "parent@dder.local"
BOT_USER = "hermes"
LABELS = [
    ("person:婵咪", "#e74c3c"),
    ("person:媛咪", "#3498db"),
    ("domain:school", "#2ecc71"),
    ("type:mistake", "#f39c12"),
    ("type:lint", "#9b59b6"),
    ("type:concept", "#3498db"),
    ("type:reading", "#1abc9c"),
]
EXTRA_USERS = [
    ("chanmi", "chanmi@dder.local", "婵咪"),
    ("yuanmi", "yuanmi@dder.local", "媛咪"),
]


def _pw(n: int = 20) -> str:
    alphabet = string.ascii_letters + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(n))


def _http(
    method: str,
    url: str,
    *,
    data: dict | None = None,
    json_body: dict | None = None,
    headers: dict | None = None,
    auth: tuple[str, str] | None = None,
) -> tuple[int, str]:
    hdrs = dict(headers or {})
    body = None
    if json_body is not None:
        body = json.dumps(json_body).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
    elif data is not None:
        body = urllib.parse.urlencode(data).encode("utf-8")
        hdrs["Content-Type"] = "application/x-www-form-urlencoded"
    if auth:
        import base64

        token = base64.b64encode(f"{auth[0]}:{auth[1]}".encode()).decode()
        hdrs["Authorization"] = f"Basic {token}"
    req = urllib.request.Request(url, data=body, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode("utf-8", errors="replace")


def _api_ready() -> bool:
    code, body = _http("GET", f"{BASE}/api/v1/version")
    return code == 200 and "version" in body


def install(admin_pass: str) -> None:
    if _api_ready():
        print("Forgejo 已安装，跳过 install")
        return
    form = {
        "db_type": "sqlite3",
        "db_path": "/data/gitea/gitea.db",
        "app_name": "Family Growth",
        "repo_root_path": "/data/git/repositories",
        "lfs_root_path": "/data/git/lfs",
        "run_user": "git",
        "domain": "localhost:3000",
        "ssh_port": "22",
        "http_port": "3000",
        "app_url": "http://localhost:3000/",
        "log_root_path": "/data/gitea/log",
        "disable_registration": "on",
        "admin_name": ADMIN_USER,
        "admin_email": ADMIN_EMAIL,
        "admin_passwd": admin_pass,
        "admin_confirm_passwd": admin_pass,
    }
    code, body = _http("POST", f"{BASE}/", data=form)
    if code not in (200, 302):
        raise SystemExit(f"install failed {code}: {body[:500]}")
    for _ in range(30):
        if _api_ready():
            print("Forgejo install OK")
            return
        time.sleep(2)
    raise SystemExit("install timeout waiting for API")


def api(method: str, path: str, auth: tuple[str, str], body: dict | None = None) -> dict:
    code, text = _http(
        method,
        f"{BASE}/api/v1{path}",
        json_body=body,
        auth=auth,
        headers={"Accept": "application/json"},
    )
    if code >= 400:
        raise SystemExit(f"API {method} {path} -> {code}: {text[:400]}")
    return json.loads(text) if text else {}


def ensure_user(auth: tuple[str, str], username: str, email: str, password: str) -> None:
    code, _ = _http("GET", f"{BASE}/api/v1/users/{username}", auth=auth, headers={"Accept": "application/json"})
    if code == 200:
        print(f"user exists: {username}")
        return
    api(
        "POST",
        "/admin/users",
        auth,
        {
            "username": username,
            "email": email,
            "password": password,
            "must_change_password": False,
            "send_notify": False,
        },
    )
    print(f"user created: {username}")


def ensure_org(auth: tuple[str, str]) -> None:
    code, _ = _http("GET", f"{BASE}/api/v1/orgs/{ORG}", auth=auth, headers={"Accept": "application/json"})
    if code == 200:
        print(f"org exists: {ORG}")
        return
    api("POST", "/orgs", auth, {"username": ORG, "full_name": "家庭成长", "description": "婵咪媛咪成长 Wiki"})
    print(f"org created: {ORG}")


def ensure_repo(auth: tuple[str, str]) -> None:
    code, _ = _http(
        "GET", f"{BASE}/api/v1/repos/{ORG}/{REPO}", auth=auth, headers={"Accept": "application/json"}
    )
    if code == 200:
        print(f"repo exists: {ORG}/{REPO}")
        return
    api(
        "POST",
        f"/orgs/{ORG}/repos",
        auth,
        {"name": REPO, "description": "dder 成长 Wiki", "private": True, "auto_init": True},
    )
    print(f"repo created: {ORG}/{REPO}")


def ensure_labels(auth: tuple[str, str]) -> None:
    existing = api("GET", f"/repos/{ORG}/{REPO}/labels", auth)
    names = {x.get("name") for x in existing}
    for name, color in LABELS:
        if name in names:
            continue
        api("POST", f"/repos/{ORG}/{REPO}/labels", auth, {"name": name, "color": color.lstrip("#")})
        print(f"label: {name}")


def create_token(auth: tuple[str, str], bot_user: str) -> str:
    tok = api(
        "POST",
        f"/users/{bot_user}/tokens",
        auth,
        {"name": "hermes-agent", "scopes": ["all"]},
    )
    token = tok.get("sha1") or tok.get("token")
    if not token:
        raise SystemExit(f"token create failed: {tok}")
    return token


def write_credentials(admin_pass: str, user_passwords: dict[str, str], forgejo_token: str) -> None:
    lines = [
        f"FORGEJO_URL={BASE}",
        f"FORGEJO_REPO={ORG}/{REPO}",
        f"FORGEJO_TOKEN={forgejo_token}",
        f"FORGEJO_ADMIN_USER={ADMIN_USER}",
        f"FORGEJO_ADMIN_PASSWORD={admin_pass}",
        f"DDER_ROOT=/mnt/e/code/dder",
        "",
        "# 额外用户密码（chanmi/yuanmi/hermes）",
    ]
    for u, p in user_passwords.items():
        lines.append(f"FORGEJO_USER_{u.upper()}_PASSWORD={p}")
    CREDS_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"credentials -> {CREDS_FILE}")


def patch_hermes_env(forgejo_token: str) -> None:
    hermes_env = Path.home() / ".hermes" / ".env"
    # WSL path when run from Windows - also try via wsl
    wsl_env = None
    try:
        import subprocess

        r = subprocess.run(
            ["wsl", "bash", "-lc", "echo $HOME/.hermes/.env"],
            capture_output=True,
            text=True,
            timeout=15,
            check=True,
        )
        wsl_env = Path(r.stdout.strip())
    except Exception:
        pass

    targets = [p for p in [hermes_env, wsl_env] if p and p.exists()]
    if not wsl_env:
        # create via wsl
        try:
            import subprocess

            subprocess.run(
                [
                    "wsl",
                    "bash",
                    "-lc",
                    f"mkdir -p ~/.hermes && touch ~/.hermes/.env",
                ],
                check=True,
                timeout=15,
            )
            r = subprocess.run(
                ["wsl", "bash", "-lc", "echo $HOME/.hermes/.env"],
                capture_output=True,
                text=True,
                timeout=15,
                check=True,
            )
            targets = [Path(r.stdout.strip())]
        except Exception as e:
            print(f"warn: cannot patch WSL .env: {e}")
            return

    keys = {
        "FORGEJO_URL": BASE,
        "FORGEJO_REPO": f"{ORG}/{REPO}",
        "FORGEJO_TOKEN": forgejo_token,
        "DDER_ROOT": "/mnt/e/code/dder",
    }
    for env_path in targets:
        text = env_path.read_text(encoding="utf-8") if env_path.exists() else ""
        for k, v in keys.items():
            line = f"{k}={v}"
            if f"{k}=" in text:
                lines = []
                for ln in text.splitlines():
                    if ln.startswith(f"{k}="):
                        lines.append(line)
                    else:
                        lines.append(ln)
                text = "\n".join(lines)
            else:
                text = text.rstrip() + ("\n" if text else "") + line + "\n"
        # write via wsl if path is linux style
        if str(env_path).startswith("/"):
            import subprocess

            payload = text.replace("'", "'\\''")
            subprocess.run(
                ["wsl", "bash", "-lc", f"cat > {env_path} <<'EOF'\n{text}\nEOF"],
                check=True,
                timeout=15,
            )
        else:
            env_path.write_text(text, encoding="utf-8")
        print(f"patched {env_path}")


def main() -> None:
    admin_pass = _pw()
    user_pass = _pw()
    user_passwords: dict[str, str] = {}

    print("=== Forgejo bootstrap ===")
    install(admin_pass)
    auth = (ADMIN_USER, admin_pass)

    ensure_org(auth)
    ensure_repo(auth)
    ensure_labels(auth)

    for username, email, _ in EXTRA_USERS:
        ensure_user(auth, username, email, user_pass)
        user_passwords[username] = user_pass

    ensure_user(auth, BOT_USER, "hermes@dder.local", user_pass)
    user_passwords[BOT_USER] = user_pass

    # token 建在 hermes 用户下，用 admin 代建
    token = create_token(auth, BOT_USER)

    write_credentials(admin_pass, user_passwords, token)
    patch_hermes_env(token)

    # verify
    import os

    os.environ["FORGEJO_URL"] = BASE
    os.environ["FORGEJO_REPO"] = f"{ORG}/{REPO}"
    os.environ["FORGEJO_TOKEN"] = token
    code, body = _http(
        "GET",
        f"{BASE}/api/v1/repos/{ORG}/{REPO}",
        headers={"Authorization": f"token {token}", "Accept": "application/json"},
    )
    print(f"verify repo: {code} {body[:120]}")
    print("DONE")
    print(f"Web UI: {BASE}  admin={ADMIN_USER}  password in {CREDS_FILE}")


if __name__ == "__main__":
    main()
