#!/usr/bin/env python3
"""
扫描 raw/exports 下的标准化 JSON，输出入库前统计报告（供 Agent / 用户参考）。

用法:
  python stats.py
  python stats.py --path raw/exports/2026-07-10/wxid_xxx/messages.json
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from datetime import datetime
from pathlib import Path


def analyze(path: Path) -> dict:
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    messages = data.get("messages") or []
    times = [m.get("time", "")[:10] for m in messages if m.get("time")]
    senders = Counter(m.get("sender") or "unknown" for m in messages)
    types = Counter(m.get("type") or "text" for m in messages)
    return {
        "file": str(path),
        "talker_id": data.get("talker_id"),
        "talker_name": data.get("talker_name"),
        "type": data.get("type"),
        "message_count": len(messages),
        "date_range": f"{min(times)} ~ {max(times)}" if times else "N/A",
        "top_senders": senders.most_common(5),
        "msg_types": dict(types),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="微信 raw 导出统计")
    parser.add_argument("--path", "-p", help="单个 messages.json；默认扫描全部 exports")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    if args.path:
        paths = [Path(args.path).resolve()]
    else:
        paths = sorted((root / "raw" / "exports").rglob("messages.json"))

    if not paths:
        print("未找到 messages.json。请先导出并运行 normalize_export.py。")
        return

    print(f"共 {len(paths)} 个导出文件\n")
    for p in paths:
        if not p.exists():
            print(f"[跳过] 不存在: {p}")
            continue
        s = analyze(p)
        print(f"## {s['talker_name']} ({s['talker_id']})")
        print(f"   文件: {p.relative_to(root)}")
        print(f"   类型: {s['type']} | 消息: {s['message_count']} | 范围: {s['date_range']}")
        print(f"   发言 Top5: {s['top_senders']}")
        print(f"   类型分布: {s['msg_types']}")
        print()


if __name__ == "__main__":
    main()
