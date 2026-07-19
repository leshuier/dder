#!/usr/bin/env python3
"""扫描 ChinaTextbook 初中目录，生成教材 catalog（人教 + 外研版-new）。"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone, timedelta
from pathlib import Path

TZ_CN = timezone(timedelta(hours=8))
ROOT = Path(__file__).resolve().parent.parent
TEXTBOOK_ROOT = Path(r"E:\code\ubuntu-dd\ChinaTextbook\初中")
MANIFEST = ROOT / "raw" / "sources.manifest.json"
OUT_JSON = ROOT / "raw" / "catalog" / "textbooks.json"
OUT_MD = ROOT / "wiki" / "domains" / "01-school" / "textbooks-catalog.md"

RJ = "人教版-人民教育出版社"
WY_NEW = "外研版-new"


def load_publisher_rules() -> dict[str, str]:
    if MANIFEST.exists():
        with MANIFEST.open(encoding="utf-8") as f:
            return json.load(f).get("publisher_rules", {})
    return {}


def scan_subject(subject_dir: Path, preferred: str | None) -> dict:
    pubs = [p for p in subject_dir.iterdir() if p.is_dir()]
    pub_names = [p.name for p in pubs]
    chosen = None
    if preferred and (subject_dir / preferred).is_dir():
        chosen = subject_dir / preferred
    elif pubs:
        chosen = pubs[0]
    files = []
    grades = []
    if chosen:
        for f in chosen.rglob("*"):
            if f.is_file() and f.suffix.lower() in {".pdf", ".epub", ".md", ".txt", ".doc", ".docx"}:
                rel = f.relative_to(chosen).as_posix()
                files.append({"name": f.name, "rel": rel, "size_kb": f.stat().st_size // 1024})
        grades = sorted({p.name for p in chosen.iterdir() if p.is_dir()})
    return {
        "subject": subject_dir.name,
        "preferred_publisher": preferred,
        "available_publishers": pub_names,
        "active_publisher": chosen.name if chosen else None,
        "grades": grades,
        "file_count": len(files),
        "files_sample": files[:12],
        "files_all": files,
    }


def main() -> None:
    rules = load_publisher_rules()
    if not TEXTBOOK_ROOT.is_dir():
        print(f"教材根目录不存在: {TEXTBOOK_ROOT}")
        return

    subjects = []
    for sub in sorted(TEXTBOOK_ROOT.iterdir()):
        if not sub.is_dir():
            continue
        pref = rules.get(sub.name)
        if sub.name == "英语":
            pref = WY_NEW
        elif not pref:
            pref = RJ if (sub / RJ).is_dir() else None
        subjects.append(scan_subject(sub, pref))

    catalog = {
        "generated_at": datetime.now(TZ_CN).isoformat(),
        "root": str(TEXTBOOK_ROOT),
        "rules": {"default": RJ, "english": WY_NEW, "by_subject": rules},
        "subject_count": len(subjects),
        "subjects": subjects,
    }

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(catalog, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = [
        "---",
        "title: 教材目录",
        "type: catalog",
        "domain: school",
        "tags: [教材, 人教版, 外研版]",
        f"updated: {datetime.now(TZ_CN).strftime('%Y-%m-%d')}",
        "---",
        "",
        "# 教材目录（自动生成）",
        "",
        f"> 扫描路径：`{TEXTBOOK_ROOT}`  ",
        f"> 规则：**英语 → 外研版-new**；其余科目优先 **人教版**  ",
        f"> 生成：`scripts/catalog_textbooks.py`  ",
        "",
        "## 科目一览",
        "",
        "| 科目 | 采用版本 | 册次 | 文件数 |",
        "|------|----------|------|--------|",
    ]
    for s in subjects:
        grades = "、".join(s["grades"]) if s["grades"] else "—"
        lines.append(
            f"| {s['subject']} | {s['active_publisher'] or '—'} | {grades} | {s['file_count']} |"
        )

    lines += ["", "## 英语（外研版-new）文件", ""]
    eng = next((x for x in subjects if x["subject"] == "英语"), None)
    if eng:
        wy = [f for f in eng["files_all"] if WY_NEW in str(eng.get("active_publisher", ""))]
        for f in eng["files_all"][:20]:
            lines.append(f"- `{f['name']}` ({f['size_kb']} KB)")

    lines += ["", "## 其他科目样例", ""]
    for s in subjects:
        if s["subject"] in ("英语",):
            continue
        if s["files_sample"]:
            lines.append(f"### {s['subject']}")
            for f in s["files_sample"][:5]:
                lines.append(f"- {f['name']}")
            lines.append("")

    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"已写入 {OUT_JSON}")
    print(f"已写入 {OUT_MD}")
    print(f"科目: {len(subjects)}")


if __name__ == "__main__":
    main()
