#!/usr/bin/env python3
"""扫描 D:\\data 与 E:\\code\\点豆资料，生成补充资料 catalog。"""

from __future__ import annotations

import json
from datetime import datetime, timezone, timedelta
from pathlib import Path

TZ_CN = timezone(timedelta(hours=8))
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "raw" / "catalog" / "supplementary.json"
OUT_MD = ROOT / "wiki" / "domains" / "01-school" / "supplementary-catalog.md"

PATHS = {
    "data_home": Path(r"D:\data"),
    "diandou": Path(r"E:\code\点豆资料"),
}


def scan_dir(base: Path, exts: set[str], max_depth: int = 4) -> list[dict]:
    if not base.is_dir():
        return []
    out = []
    for f in base.rglob("*"):
        if not f.is_file():
            continue
        if f.suffix.lower() not in exts:
            continue
        try:
            rel = f.relative_to(base).as_posix()
            depth = len(rel.split("/"))
            if depth > max_depth:
                continue
            out.append({
                "name": f.name,
                "rel": rel,
                "size_kb": f.stat().st_size // 1024,
            })
        except ValueError:
            continue
    return sorted(out, key=lambda x: x["rel"])


def main() -> None:
    exts = {".md", ".pdf", ".epub", ".txt", ".jpg", ".jpeg", ".png"}
    catalog = {
        "generated_at": datetime.now(TZ_CN).isoformat(),
        "sources": {},
    }
    for key, path in PATHS.items():
        catalog["sources"][key] = {
            "path": str(path),
            "files": scan_dir(path, exts),
        }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "---",
        "title: 补充资料目录",
        "type: catalog",
        "domain: school",
        "updated: " + datetime.now(TZ_CN).strftime("%Y-%m-%d"),
        "---",
        "",
        "# 补充资料目录",
        "",
        "## D:\\data — 名著导读与阅读",
        "",
    ]
    for f in catalog["sources"].get("data_home", {}).get("files", []):
        if f["name"].endswith(".md") and "导读" in f["name"] or "简爱" in f["name"]:
            lines.append(f"- [{f['name']}](file:///D:/data/{f['rel']})")

    lines += ["", "## E:\\code\\点豆资料 — 学校与成绩", ""]
    dd = catalog["sources"].get("diandou", {}).get("files", [])
    lines.append(f"- 共 {len(dd)} 个文件（含成绩证书图片、田家炳中学资料）")
    folders = sorted({f["rel"].split("/")[0] for f in dd if "/" in f["rel"]})
    for fo in folders:
        lines.append(f"  - `{fo}/`")

    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"已写入 {OUT} 与 {OUT_MD}")


if __name__ == "__main__":
    main()
