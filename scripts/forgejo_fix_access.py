#!/usr/bin/env python3
"""修复 Forgejo hermes 用户权限并写入 WSL ~/.hermes/.env"""

from __future__ import annotations

import base64
import json
import pathlib
import subprocess
import urllib.error
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
CREDS = ROOT / "deploy" / "forgejo" / ".credentials.env"
BASE = "http://127.0.0.1:3000"


def load_creds() -> dict[str, str]:
    out: dict[str, str] = {}
    for line in CREDS.read_text(encoding="utf-8").splitlines():
        if "=" in line and not line.strip().startswith("#"):
            k, v = line.split("=", 1)
            out[k.strip()] = v.strip()
    return out


def admin_req(method: str, path: str, creds: dict[str, str], body: dict | None = None) -> tuple[int, str]:
    auth = base64.b64encode(
        f"{creds['FORGEJO_ADMIN_USER']}:{creds['FORGEJO_ADMIN_PASSWORD']}".encode()
    ).decode()
    headers = {"Authorization": f"Basic {auth}", "Accept": "application/json"}
    data = None
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(BASE + "/api/v1" + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, resp.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()


def patch_wsl_env(creds: dict[str, str]) -> None:
    keys = {
        "FORGEJO_URL": creds["FORGEJO_URL"],
        "FORGEJO_REPO": creds["FORGEJO_REPO"],
        "FORGEJO_TOKEN": creds["FORGEJO_TOKEN"],
        "DDER_ROOT": creds.get("DDER_ROOT", "/mnt/e/code/dder"),
    }
    lines = []
    for k, v in keys.items():
        lines.append(f"{k}={v}")
    payload = "\n".join(lines)
    script = f"""
set -e
touch ~/.hermes/.env
for kv in FORGEJO_URL FORGEJO_REPO FORGEJO_TOKEN DDER_ROOT; do
  sed -i "/^$kv=/d" ~/.hermes/.env
done
cat >> ~/.hermes/.env <<'EOF'
{payload}
EOF
grep -E '^(FORGEJO|DDER_ROOT)' ~/.hermes/.env
"""
    subprocess.run(["wsl", "bash", "-lc", script], check=True, timeout=30)


def main() -> None:
    creds = load_creds()
    print("add org member", admin_req("PUT", "/orgs/family-growth/members/hermes", creds))
    print(
        "add collaborator",
        admin_req(
            "PUT",
            "/repos/family-growth/dder/collaborators/hermes",
            creds,
            {"permission": "write"},
        ),
    )
    tok = creds["FORGEJO_TOKEN"]
    req = urllib.request.Request(
        BASE + "/api/v1/repos/family-growth/dder",
        headers={"Authorization": f"token {tok}", "Accept": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        print("token verify", resp.status, resp.read()[:100])
    patch_wsl_env(creds)
    print("hermes .env patched")


if __name__ == "__main__":
    main()
