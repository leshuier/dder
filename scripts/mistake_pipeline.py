#!/usr/bin/env python3
"""
错题完整闭环（路径 A + Forgejo）：建 Issue → 入库 → 评论 → 关闭 → 写 events。
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"

SUBJECT_FILE = {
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


def load_env() -> None:
    """确保 Agent 子进程能读到 Forgejo 凭据。"""
    for path in (
        Path.home() / ".hermes" / ".env",
        ROOT / "deploy" / "forgejo" / ".credentials.env",
    ):
        if not path.exists():
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key, val = key.strip(), val.strip()
            if key and key not in os.environ:
                os.environ[key] = val


def _has_forgejo() -> bool:
    return bool(os.environ.get("FORGEJO_TOKEN", "").strip())


def _wiki_rel(person: str, subject: str) -> str:
    subj = SUBJECT_FILE.get(subject, subject)
    if subj not in SUBJECT_FILE.values():
        subj = "math"
    return f"wiki/people/{person}/mistakes/{subj}.md"


def _wiki_path(person: str, subject: str) -> Path:
    return ROOT / _wiki_rel(person, subject)


def _already_in_wiki(person: str, subject: str, text: str) -> bool:
    path = _wiki_path(person, subject)
    if not path.exists():
        return False
    return text.strip() in path.read_text(encoding="utf-8")


def _run_py(script: str, args: list[str]) -> dict:
    import subprocess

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


def run_pipeline(
    *,
    actor: str,
    person: str,
    subject: str,
    text: str,
    skip_if_exists: bool = True,
) -> dict:
    load_env()
    person = person.strip()
    subject = subject.strip() or "数学"
    text = text.strip()
    summary = re.sub(r"\s+", " ", text)[:40]
    wiki_path = _wiki_rel(person, subject)

    if skip_if_exists and _already_in_wiki(person, subject, text):
        return {
            "ok": True,
            "duplicate": True,
            "person": person,
            "subject": subject,
            "wiki": wiki_path,
            "forgejo_issue": None,
            "forgejo_url": None,
            "reply": f"已入库，未重复追加。wiki: {wiki_path}",
        }

    issue_number = None
    issue_url = None

    if _has_forgejo():
        title = f"{person} {subject} 错题：{summary}"
        labels = f"person:{person},type:mistake,domain:school"
        created = _run_py(
            "forgejo_client.py",
            ["create", "--title", title, "--labels", labels],
        )
        issue_number = created.get("number")
        issue_url = created.get("html_url")

    from wiki_ingest import ingest_mistake

    ingest = ingest_mistake(person, subject, text, actor)

    if issue_number:
        _run_py(
            "forgejo_client.py",
            ["comment", "--number", str(issue_number), "--body", f"wiki: {wiki_path}"],
        )
        _run_py("forgejo_client.py", ["close", "--number", str(issue_number)])

    event = _run_py(
        "wiki_event.py",
        [
            "--actor",
            actor,
            "--action",
            "ingest_mistake",
            "--summary",
            f"{person} {subject} {summary}",
            "--files",
            f"{wiki_path},wiki/log.md",
        ]
        + (["--forgejo-issue", str(issue_number)] if issue_number else []),
    )

    reply = f"已入库！{person}·{subject}·{summary} → {wiki_path}"
    if issue_url:
        reply += f"\n工单：{issue_url}"

    return {
        "ok": True,
        "duplicate": False,
        "person": person,
        "subject": subject,
        "wiki": wiki_path,
        "forgejo_issue": issue_number,
        "forgejo_url": issue_url,
        "reply": reply,
        "ingest": ingest,
        "event": event.get("event"),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="错题 ingest + Forgejo 闭环")
    parser.add_argument("--actor", default="hermes")
    parser.add_argument("--person", required=True)
    parser.add_argument("--subject", default="数学")
    parser.add_argument("--text", required=True)
    parser.add_argument("--force", action="store_true", help="即使 wiki 已有相同正文也追加")
    args = parser.parse_args()

    result = run_pipeline(
        actor=args.actor,
        person=args.person,
        subject=args.subject,
        text=args.text,
        skip_if_exists=not args.force,
    )
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
