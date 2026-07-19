#!/usr/bin/env python3
"""
Path A ingest for Hermes — fixed pipeline, no LLM.

MVP: intent=mistake appends to people/{person}/mistakes/{subject}.md
"""

from __future__ import annotations

import argparse
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIKI = ROOT / "wiki"
LOG = WIKI / "log.md"

SUBJECT_MAP = {
    "数学": "math",
    "语文": "chinese",
    "英语": "english",
    "物理": "physics",
    "化学": "chemistry",
    "math": "math",
    "chinese": "chinese",
    "english": "english",
    "physics": "physics",
    "chemistry": "chemistry",
}


def append_log(actor: str, person: str, summary: str, files: list[str]) -> None:
    block = (
        f"\n## [{date.today().isoformat()}] ingest | {person} | {summary}\n"
        f"- actor: {actor}\n"
        f"- 更新: {', '.join(files)}\n"
    )
    if LOG.exists():
        LOG.write_text(LOG.read_text(encoding="utf-8") + block, encoding="utf-8")
    else:
        LOG.write_text("# Wiki 日志\n" + block, encoding="utf-8")


def ingest_mistake(person: str, subject: str, text: str, actor: str) -> dict:
    subj_file = SUBJECT_MAP.get(subject, subject)
    if subj_file not in SUBJECT_MAP.values():
        subj_file = "math"
    rel = f"wiki/people/{person}/mistakes/{subj_file}.md"
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)

    entry = (
        f"\n### [{date.today().isoformat()}] 错题\n\n"
        f"{text.strip()}\n\n"
        f"- status: open\n"
        f"- confidence: 练习中\n"
    )
    if path.exists():
        content = path.read_text(encoding="utf-8")
        if not content.endswith("\n"):
            content += "\n"
        path.write_text(content + entry, encoding="utf-8")
    else:
        header = (
            f"---\ntitle: \"{person} · {subj_file} 错题\"\n"
            f"type: practice\nperson: {person}\nupdated: {date.today().isoformat()}\n---\n\n"
            f"# {person} · {subj_file} 错题\n"
        )
        path.write_text(header + entry, encoding="utf-8")

    files = [rel.replace("\\", "/"), "wiki/log.md"]
    title = re.sub(r"\s+", " ", text.strip())[:40]
    append_log(actor, person, f"错题-{title}", files)
    return {"ok": True, "person": person, "intent": "mistake", "files": files}


def main() -> None:
    parser = argparse.ArgumentParser(description="dder wiki ingest (Path A)")
    parser.add_argument("--actor", default="hermes")
    parser.add_argument("--person", required=True)
    parser.add_argument("--intent", required=True, choices=["mistake"])
    parser.add_argument("--subject", default="数学")
    parser.add_argument("--text", required=True)
    args = parser.parse_args()

    if args.intent == "mistake":
        from mistake_pipeline import run_pipeline

        result = run_pipeline(
            actor=args.actor,
            person=args.person,
            subject=args.subject,
            text=args.text,
        )
    else:
        result = {"ok": False, "error": "unsupported intent"}

    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
