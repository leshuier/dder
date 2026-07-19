#!/usr/bin/env python3
"""
Path A wiki synthesis for mistakes — Knowledge view driven by Memory events.

Prefer scripts/mistake_pipeline.py (Memory-first). This module only updates
wiki synthesis pages + log.md.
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


def ingest_mistake(
    person: str,
    subject: str,
    text: str,
    actor: str,
    *,
    event_id: str | None = None,
    status: str = "open",
    confidence: str = "练习中",
) -> dict:
    subj_file = SUBJECT_MAP.get(subject, subject)
    if subj_file not in SUBJECT_MAP.values():
        subj_file = "math"
    rel = f"wiki/people/{person}/mistakes/{subj_file}.md"
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)

    heading = f"### [{date.today().isoformat()}] 错题"
    if event_id:
        heading += f" {{#{event_id}}}"

    entry = (
        f"\n{heading}\n\n"
        f"{text.strip()}\n\n"
        f"- status: {status}\n"
        f"- confidence: {confidence}\n"
    )
    if event_id:
        entry += f"- memory_id: `{event_id}`\n"

    if path.exists():
        content = path.read_text(encoding="utf-8")
        if event_id and event_id in content:
            return {
                "ok": True,
                "person": person,
                "intent": "mistake",
                "files": [rel.replace("\\", "/")],
                "duplicate": True,
            }
        if not content.endswith("\n"):
            content += "\n"
        path.write_text(content + entry, encoding="utf-8")
    else:
        header = (
            f"---\ntitle: \"{person} · {subj_file} 错题\"\n"
            f"type: practice\nperson: {person}\n"
            f"updated: {date.today().isoformat()}\n---\n\n"
            f"# {person} · {subj_file} 错题\n"
        )
        path.write_text(header + entry, encoding="utf-8")

    files = [rel.replace("\\", "/"), "wiki/log.md"]
    title = re.sub(r"\s+", " ", text.strip())[:40]
    append_log(actor, person, f"错题-{title}", files)
    return {
        "ok": True,
        "person": person,
        "intent": "mistake",
        "files": files,
        "event_id": event_id,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="dder wiki ingest (Path A synthesis)")
    parser.add_argument("--actor", default="hermes")
    parser.add_argument("--person", required=True)
    parser.add_argument("--intent", required=True, choices=["mistake"])
    parser.add_argument("--subject", default="数学")
    parser.add_argument("--text", required=True)
    parser.add_argument(
        "--direct",
        action="store_true",
        help="Write wiki only (no memory_pipeline). Prefer mistake_pipeline.",
    )
    parser.add_argument("--event-id", default="", help="Memory event id anchor")
    args = parser.parse_args()

    if args.intent == "mistake" and not args.direct:
        from mistake_pipeline import run_pipeline

        result = run_pipeline(
            actor=args.actor,
            person=args.person,
            subject=args.subject,
            text=args.text,
        )
    elif args.intent == "mistake":
        result = ingest_mistake(
            args.person,
            args.subject,
            args.text,
            args.actor,
            event_id=args.event_id or None,
        )
    else:
        result = {"ok": False, "error": "unsupported intent"}

    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
