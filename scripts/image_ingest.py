#!/usr/bin/env python3
"""
飞书图片入库：从 Hermes 缓存或指定文件复制到 wiki assets，并写日志。

共享学习资料（单词表、教材页）→ wiki/domains/01-school/assets/
个人错题截图 → wiki/people/{人}/assets/
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
LOG = WIKI / "log.md"
HERMES_CACHE = Path.home() / ".hermes" / "cache" / "images"


def append_log(actor: str, summary: str, files: list[str]) -> None:
    block = (
        f"\n## [{date.today().isoformat()}] ingest | 图片 | {summary}\n"
        f"- actor: {actor}\n"
        f"- 更新: {', '.join(files)}\n"
    )
    LOG.write_text(
        (LOG.read_text(encoding="utf-8") if LOG.exists() else "# Wiki 日志\n") + block,
        encoding="utf-8",
    )


def dest_dir(person: str | None, *, shared: bool) -> Path:
    if shared or not person:
        d = WIKI / "domains" / "01-school" / "assets"
    else:
        d = WIKI / "people" / person / "assets"
    d.mkdir(parents=True, exist_ok=True)
    return d


def copy_image(src: Path, dest_dir: Path, name: str) -> Path:
    ext = src.suffix.lower() or ".jpg"
    if not name.lower().endswith(ext):
        name = f"{name}{ext}"
    dest = dest_dir / name
    shutil.copy2(src, dest)
    return dest


def list_recent_cache(since_minutes: int = 120) -> list[Path]:
    if not HERMES_CACHE.exists():
        return []
    cutoff = datetime.now().timestamp() - since_minutes * 60
    out = []
    for p in HERMES_CACHE.glob("img_*.jpg"):
        if p.stat().st_mtime >= cutoff:
            out.append(p)
    return sorted(out, key=lambda x: x.stat().st_mtime)


def run_ingest(
    *,
    actor: str = "hermes",
    person: str | None = None,
    shared: bool = False,
    sources: list[Path],
    prefix: str = "feishu",
    note: str = "",
) -> dict:
    d = dest_dir(person, shared=shared or not person)
    today = date.today().isoformat()
    copied: list[str] = []
    for i, src in enumerate(sources, 1):
        if not src.exists():
            raise SystemExit(f"文件不存在: {src}")
        name = f"{prefix}-{today}-{i}"
        dest = copy_image(src, d, name)
        rel = dest.relative_to(ROOT).as_posix()
        copied.append(rel)

    summary = note or f"飞书图片×{len(copied)}"
    append_log(actor, summary, copied)

    index_note = WIKI / "domains" / "01-school" / "assets" / "README.md"
    if not index_note.exists():
        index_note.parent.mkdir(parents=True, exist_ok=True)
        index_note.write_text(
            "# 学校域图片资源\n\n> 飞书发来的单词表、教材页、讲义截图。\n\n",
            encoding="utf-8",
        )
    for rel in copied:
        fname = Path(rel).name
        line = f"- [{today}] [[{fname}]] — {summary}\n"
        content = index_note.read_text(encoding="utf-8")
        if fname not in content:
            index_note.write_text(content + line, encoding="utf-8")

    base = copied[0].rsplit("/", 1)[0] if copied else ""
    reply = f"图片已保存到 {base}/\n" + "\n".join(copied)
    return {"ok": True, "files": copied, "dir": base, "reply": reply}


def main() -> None:
    parser = argparse.ArgumentParser(description="飞书图片入库")
    parser.add_argument("--actor", default="hermes")
    parser.add_argument("--person", default="", help="婵咪/媛咪；空则进共享 assets")
    parser.add_argument("--shared", action="store_true", help="强制学校域共享目录")
    parser.add_argument("--file", action="append", default=[], help="源图片，可多次")
    parser.add_argument("--from-cache", action="store_true", help="取 Hermes 缓存最近 2 小时")
    parser.add_argument("--cache-minutes", type=int, default=120)
    parser.add_argument("--prefix", default="feishu")
    parser.add_argument("--note", default="")
    args = parser.parse_args()

    sources = [Path(f) for f in args.file]
    if args.from_cache:
        sources.extend(list_recent_cache(args.cache_minutes))

    if not sources:
        raise SystemExit("请指定 --file 或 --from-cache")

    person = args.person.strip() or None
    result = run_ingest(
        actor=args.actor,
        person=person,
        shared=args.shared or not person,
        sources=sources,
        prefix=args.prefix,
        note=args.note,
    )
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
