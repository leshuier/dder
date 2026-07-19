#!/usr/bin/env python3
"""确保 Forgejo 仓库有所需标签（可重复执行）。"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from dder_common import load_env, run_py

# 与 forgejo_bootstrap.py 保持一致
LABELS = [
    ("person:婵咪", "e74c3c"),
    ("person:媛咪", "9b59b6"),
    ("domain:school", "3498db"),
    ("type:mistake", "f39c12"),
    ("type:lint", "9b59b6"),
    ("type:concept", "3498db"),
    ("type:reading", "1abc9c"),
]


def main() -> None:
    load_env()
    import os
    import urllib.error
    import urllib.request

    url = os.environ.get("FORGEJO_URL", "http://127.0.0.1:3000").rstrip("/")
    repo = os.environ.get("FORGEJO_REPO", "family-growth/dder")
    token = os.environ.get("FORGEJO_TOKEN", "")
    owner, name = repo.split("/", 1)
    base = f"{url}/api/v1/repos/{owner}/{name}/labels"
    headers = {"Authorization": f"token {token}", "Accept": "application/json"}

    req = urllib.request.Request(base, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        existing = {lb["name"] for lb in json.loads(resp.read())}

    created = []
    for label, color in LABELS:
        if label in existing:
            continue
        body = json.dumps({"name": label, "color": color.lstrip("#")}).encode()
        req = urllib.request.Request(
            base,
            data=body,
            headers={**headers, "Content-Type": "application/json"},
            method="POST",
        )
        try:
            urllib.request.urlopen(req, timeout=30)
            created.append(label)
        except urllib.error.HTTPError as e:
            print(e.read().decode(), file=sys.stderr)

    print(json.dumps({"ok": True, "created": created}, ensure_ascii=False))


if __name__ == "__main__":
    main()
