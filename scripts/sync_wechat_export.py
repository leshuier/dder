#!/usr/bin/env python3
"""
将 wechat-decrypt 的 exported_chats/*.json 批量同步到 dder 知识库 raw 层并 ingest。

用法:
  python scripts/sync_wechat_export.py
  python scripts/sync_wechat_export.py --source E:/code/wechat-decrypt/exported_chats
  python scripts/sync_wechat_export.py --limit 5
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

# 复用 normalize 逻辑
sys.path.insert(0, str(Path(__file__).resolve().parent))
from normalize_export import extract_messages, guess_talker, safe_dirname  # noqa: E402

TZ_CN = timezone(timedelta(hours=8))
PYTHON = r"C:\src\depot_tools\python3.bat"


def find_export_dir(root: Path, source: str | None) -> Path | None:
    candidates = []
    if source:
        candidates.append(Path(source))
    candidates += [
        Path(r"E:\code\wechat-decrypt\exported_chats"),
        root.parent / "wechat-decrypt" / "exported_chats",
    ]
    for c in candidates:
        if c.exists() and any(c.glob("*.json")):
            return c.resolve()
    return None


def to_normalized(src_file: Path, out_dir: Path) -> Path | None:
    with src_file.open(encoding="utf-8") as f:
        data = json.load(f)
    tid, tname, ctype = guess_talker(data)
    messages = extract_messages(data)
    if not messages:
        return None
    out_path = out_dir / safe_dirname(tid) / "messages.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    normalized = {
        "talker_id": tid,
        "talker_name": tname,
        "type": ctype,
        "exported_at": datetime.now(TZ_CN).isoformat(),
        "source_file": str(src_file),
        "message_count": len(messages),
        "messages": messages,
    }
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(normalized, f, ensure_ascii=False, indent=2)
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="同步 wechat-decrypt 导出到知识库")
    parser.add_argument("--source", "-s", help="exported_chats 目录")
    parser.add_argument("--limit", "-n", type=int, default=0, help="最多处理 N 个会话（0=全部）")
    parser.add_argument("--skip-ingest", action="store_true", help="只写入 raw，不运行 ingest")
    args = parser.parse_args()

    root = Path(__file__).resolve().parent.parent
    export_dir = find_export_dir(root, args.source)
    if not export_dir:
        print("未找到 exported_chats 目录。")
        print("请先运行: cd E:\\code\\wechat-decrypt && python main.py export")
        sys.exit(1)

    today = datetime.now(TZ_CN).strftime("%Y-%m-%d")
    out_base = root / "raw" / "exports" / today
    json_files = sorted(
        p for p in export_dir.glob("*.json")
        if not p.name.startswith("_") and not p.name.endswith("_transcribed.json")
    )
    if args.limit:
        json_files = json_files[: args.limit]

    print(f"来源: {export_dir}")
    print(f"目标: {out_base}")
    print(f"文件: {len(json_files)} 个\n")

    written = []
    for jf in json_files:
        try:
            out = to_normalized(jf, out_base)
            if out:
                written.append(out)
                print(f"  OK {jf.name} -> {out.relative_to(root)} ({out.stat().st_size // 1024} KB)")
        except Exception as e:
            print(f"  FAIL {jf.name}: {e}")

    if not written:
        print("\n没有成功写入任何会话。")
        sys.exit(1)

    if args.skip_ingest:
        print(f"\n已写入 {len(written)} 个会话到 raw/。运行 ingest --all 完成入库。")
        return

    print("\n运行 ingest --all ...")
    subprocess.run([PYTHON, str(root / "scripts" / "ingest.py"), "--all"], check=False)
    print(f"\n完成: {len(written)} 个会话已同步并入库。")


if __name__ == "__main__":
    main()
