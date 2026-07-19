#!/usr/bin/env python3
"""
将各种微信导出 JSON 标准化为 wiki 使用的统一格式，写入 raw/exports/。

用法:
  python normalize_export.py --input path/to/export.json
  python normalize_export.py --input export.json --talker-id xxx@chatroom --talker-name "某群"
  python normalize_export.py --input export.json --output-dir E:/code/dder/raw/exports/2026-07-10
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path

TZ_CN = timezone(timedelta(hours=8))


def load_json(path: Path) -> dict | list:
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def guess_talker(data: dict | list) -> tuple[str, str, str]:
    """从常见导出格式推断 talker_id, talker_name, chat_type。"""
    if isinstance(data, dict):
        tid = data.get("talker_id") or data.get("talker") or data.get("wxid") or "unknown"
        name = data.get("talker_name") or data.get("nickname") or data.get("name") or tid
        ctype = data.get("type") or ("group" if "@chatroom" in str(tid) else "contact")
        return str(tid), str(name), str(ctype)
    return "unknown", "unknown", "contact"


def extract_messages(data: dict | list) -> list[dict]:
    """兼容多种导出结构的 messages 列表。"""
    if isinstance(data, list):
        raw_msgs = data
    elif isinstance(data, dict):
        raw_msgs = data.get("messages") or data.get("msg_list") or data.get("data") or []
    else:
        raw_msgs = []

    out = []
    for i, m in enumerate(raw_msgs):
        if not isinstance(m, dict):
            continue
        msg_id = m.get("id") or m.get("msgId") or m.get("localId") or f"msg_{i:06d}"
        t = m.get("time") or m.get("createTime") or m.get("timestamp") or ""
        if isinstance(t, (int, float)):
            # 毫秒或秒时间戳
            ts = t / 1000 if t > 1e12 else t
            t = datetime.fromtimestamp(ts, tz=TZ_CN).isoformat()
        sender = m.get("sender") or m.get("nickname") or m.get("senderName") or ""
        sender_id = m.get("sender_id") or m.get("senderWxid") or m.get("wxid") or ""
        mtype = m.get("type") or m.get("msgType") or "text"
        content = m.get("content") or m.get("text") or m.get("msg") or ""
        if isinstance(content, dict):
            content = content.get("text") or json.dumps(content, ensure_ascii=False)
        out.append({
            "id": str(msg_id),
            "time": str(t),
            "sender": str(sender),
            "sender_id": str(sender_id),
            "type": str(mtype),
            "content": str(content),
        })
    return out


def safe_dirname(talker_id: str) -> str:
    return re.sub(r'[<>:"/\\|?*]', "_", talker_id)


def main() -> None:
    parser = argparse.ArgumentParser(description="标准化微信导出 JSON")
    parser.add_argument("--input", "-i", required=True, help="输入 JSON 文件")
    parser.add_argument("--output-dir", "-o", help="输出目录（默认 raw/exports/今天/）")
    parser.add_argument("--talker-id", help="覆盖 talker_id")
    parser.add_argument("--talker-name", help="覆盖显示名")
    parser.add_argument("--type", choices=["group", "contact"], help="覆盖会话类型")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    input_path = Path(args.input).resolve()
    data = load_json(input_path)

    tid, tname, ctype = guess_talker(data)
    if args.talker_id:
        tid = args.talker_id
    if args.talker_name:
        tname = args.talker_name
    if args.type:
        ctype = args.type

    messages = extract_messages(data)
    today = datetime.now(TZ_CN).strftime("%Y-%m-%d")
    out_base = Path(args.output_dir) if args.output_dir else root / "raw" / "exports" / today
    out_dir = out_base / safe_dirname(tid)
    out_dir.mkdir(parents=True, exist_ok=True)

    normalized = {
        "talker_id": tid,
        "talker_name": tname,
        "type": ctype,
        "exported_at": datetime.now(TZ_CN).isoformat(),
        "source_file": str(input_path),
        "message_count": len(messages),
        "messages": messages,
    }

    out_file = out_dir / "messages.json"
    with out_file.open("w", encoding="utf-8") as f:
        json.dump(normalized, f, ensure_ascii=False, indent=2)

    print(f"已写入: {out_file}")
    print(f"  talker: {tname} ({tid})")
    print(f"  消息数: {len(messages)}")
    print(f"\n下一步: 对 Agent 说「入库 {out_file.relative_to(root).as_posix()}」")


if __name__ == "__main__":
    main()
