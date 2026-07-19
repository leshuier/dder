#!/usr/bin/env python3
"""更新 registry/users.yaml 中某用户的 feishu_open_id。"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REGISTRY = ROOT / "registry" / "users.yaml"


def main() -> None:
    parser = argparse.ArgumentParser(description="设置 registry/users.yaml 的 feishu_open_id")
    parser.add_argument("--user", required=True, help="users.yaml 中的 id，如 parent / chanmi / yuanmi")
    parser.add_argument("--open-id", required=True, help="飞书 open_id，形如 ou_xxx")
    args = parser.parse_args()

    if not args.open_id.startswith("ou_"):
        raise SystemExit("open_id 通常以 ou_ 开头，请确认来自 Gateway 日志")

    text = REGISTRY.read_text(encoding="utf-8")
    pattern = (
        rf"(  - id: {re.escape(args.user)}\n"
        r"(?:.*\n)*?"
        r"    channels:\n"
        r"      feishu_open_id: )\"?[^\"\n]*\"?"
    )
    new_text, n = re.subn(pattern, rf'\1"{args.open_id}"', text, count=1)
    if n != 1:
        raise SystemExit(f"未找到用户 id={args.user} 或 YAML 结构不符，请手改 {REGISTRY}")

    REGISTRY.write_text(new_text, encoding="utf-8")
    print(f"已更新 {args.user} -> feishu_open_id: {args.open_id}")


if __name__ == "__main__":
    main()
