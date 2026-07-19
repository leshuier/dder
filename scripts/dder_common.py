#!/usr/bin/env python3
"""dder 脚本共用：环境变量、子进程调用。"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"


def load_env() -> None:
    for path in (
        Path.home() / ".hermes" / ".env",
        ROOT / "deploy" / "forgejo" / ".credentials.env",
    ):
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip().rstrip("\r")
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key, val = key.strip(), val.strip().rstrip("\r")
            if key and key not in os.environ:
                os.environ[key] = val


def has_forgejo() -> bool:
    return bool(os.environ.get("FORGEJO_TOKEN", "").strip())


def run_py(script: str, args: list[str]) -> dict:
    proc = subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        env=os.environ.copy(),
    )
    if proc.returncode != 0:
        raise SystemExit(proc.stderr.strip() or proc.stdout.strip() or f"failed: {script}")
    out = proc.stdout.strip()
    return json.loads(out) if out.startswith("{") else {"raw": out}
