#!/usr/bin/env python3
"""
错题闭环（Memory-first）：append Memory → wiki 合成 → 可选 Forgejo → ops audit。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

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


def _forgejo_enabled(cli_flag: bool) -> bool:
    if not cli_flag and os.environ.get("DDER_FORGEJO", "").strip() not in (
        "1",
        "true",
        "yes",
    ):
        return False
    return bool(os.environ.get("FORGEJO_TOKEN", "").strip())


def _wiki_rel(person: str, subject: str) -> str:
    subj = SUBJECT_FILE.get(subject, subject)
    if subj not in SUBJECT_FILE.values():
        subj = "math"
    return f"wiki/people/{person}/mistakes/{subj}.md"


def _wiki_path(person: str, subject: str) -> Path:
    return ROOT / _wiki_rel(person, subject)


_PLACEHOLDER_TEXT = frozenset(
    {
        "",
        "?",
        "？",
        ".",
        "..",
        "...",
        "…",
        "错题",
        "正文",
        "摘要",
        "todo",
        "tbd",
        "n/a",
        "na",
        "none",
        "null",
    }
)


def _reject_placeholder_text(text: str) -> None:
    cleaned = re.sub(r"\s+", " ", (text or "").strip())
    if cleaned.lower() in _PLACEHOLDER_TEXT or len(cleaned) < 2:
        raise SystemExit(
            "refuse placeholder --text; need a real mistake summary "
            f"(got {text!r})"
        )


def _already_exact_body_in_wiki(person: str, subject: str, text: str) -> bool:
    """True only if a wiki body line equals text exactly (not a substring hit)."""
    path = _wiki_path(person, subject)
    if not path.exists():
        return False
    needle = text.strip()
    return any(line.strip() == needle for line in path.read_text(encoding="utf-8").splitlines())


def _duplicate_reply(*, wiki_path: str, memory_id: str | None = None) -> str:
    mid = f"（{memory_id}）" if memory_id else ""
    return f"这条之前已入库，未重复追加。wiki: {wiki_path}{mid}"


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


def _idempotency_key(person_id: str, subject: str, text: str) -> str:
    digest = hashlib.sha256(f"{person_id}|{subject}|{text.strip()}".encode()).hexdigest()[:16]
    return f"mistake:{person_id}:{subject}:{digest}"


def run_pipeline(
    *,
    actor: str,
    person: str,
    subject: str,
    text: str,
    skip_if_exists: bool = True,
    use_forgejo: bool = False,
) -> dict:
    load_env()
    from registry_users import person_id_for_wiki_name
    from memory_event import append_event, find_by_idempotency
    from wiki_ingest import ingest_mistake

    person = person.strip()
    subject = subject.strip() or "数学"
    text = text.strip()
    _reject_placeholder_text(text)
    summary = re.sub(r"\s+", " ", text)[:40]
    subj_file = SUBJECT_FILE.get(subject, subject)
    if subj_file not in SUBJECT_FILE.values():
        subj_file = "math"
    wiki_path = _wiki_rel(person, subject)

    person_id = person_id_for_wiki_name(person)
    if not person_id:
        raise SystemExit(f"unknown person (not in registry): {person}")

    idem = _idempotency_key(person_id, subj_file, text)
    existing = find_by_idempotency(idem)
    if skip_if_exists and existing:
        return {
            "ok": True,
            "duplicate": True,
            "person": person,
            "person_id": person_id,
            "subject": subject,
            "wiki": wiki_path,
            "memory_id": existing.get("id"),
            "forgejo_issue": existing.get("forgejo_issue"),
            "forgejo_url": None,
            "reply": _duplicate_reply(
                wiki_path=wiki_path, memory_id=existing.get("id")
            ),
            "memory": existing,
        }

    if skip_if_exists and _already_exact_body_in_wiki(person, subject, text):
        return {
            "ok": True,
            "duplicate": True,
            "person": person,
            "person_id": person_id,
            "subject": subject,
            "wiki": wiki_path,
            "forgejo_issue": None,
            "forgejo_url": None,
            "reply": _duplicate_reply(wiki_path=wiki_path),
        }

    memory = append_event(
        person_id=person_id,
        kind="mistake",
        summary=summary,
        actor=actor,
        subject=subj_file,
        wiki_paths=[wiki_path],
        idempotency_key=idem,
    )
    if memory.get("duplicate"):
        event = memory["event"]
        return {
            "ok": True,
            "duplicate": True,
            "person": person,
            "person_id": person_id,
            "subject": subject,
            "wiki": wiki_path,
            "memory_id": event.get("id"),
            "forgejo_issue": event.get("forgejo_issue"),
            "forgejo_url": None,
            "reply": _duplicate_reply(
                wiki_path=wiki_path, memory_id=event.get("id")
            ),
            "memory": event,
        }
    event = memory["event"]
    event_id = event["id"]

    ingest = ingest_mistake(
        person,
        subject,
        text,
        actor,
        event_id=event_id,
    )

    issue_number = None
    issue_url = None
    if _forgejo_enabled(use_forgejo):
        title = f"{person} {subject} 错题：{summary}"
        labels = f"person:{person},type:mistake,domain:school"
        created = _run_py(
            "forgejo_client.py",
            ["create", "--title", title, "--labels", labels],
        )
        issue_number = created.get("number")
        issue_url = created.get("html_url")
        if issue_number:
            _run_py(
                "forgejo_client.py",
                [
                    "comment",
                    "--number",
                    str(issue_number),
                    "--body",
                    f"wiki: {wiki_path}\nmemory: {event_id}",
                ],
            )
            _run_py("forgejo_client.py", ["close", "--number", str(issue_number)])
            # patch forgejo_issue on a follow-up ops note only
            _run_py(
                "wiki_event.py",
                [
                    "--actor",
                    actor,
                    "--action",
                    "ingest_mistake",
                    "--summary",
                    f"{person} {subject} {summary}",
                    "--files",
                    f"{wiki_path},wiki/log.md,memory/events.jsonl",
                    "--forgejo-issue",
                    str(issue_number),
                ],
            )
    else:
        # ops audit (non-Memory SoT)
        _run_py(
            "wiki_event.py",
            [
                "--actor",
                actor,
                "--action",
                "ingest_mistake",
                "--summary",
                f"{person} {subject} {summary}",
                "--files",
                f"{wiki_path},wiki/log.md,memory/events.jsonl",
            ],
        )

    reply = f"已入库！{person}·{subject}·{summary} → {wiki_path}（{event_id}）"
    if issue_url:
        reply += f"\n工单：{issue_url}"

    return {
        "ok": True,
        "duplicate": bool(memory.get("duplicate")),
        "person": person,
        "person_id": person_id,
        "subject": subject,
        "wiki": wiki_path,
        "memory_id": event_id,
        "forgejo_issue": issue_number,
        "forgejo_url": issue_url,
        "reply": reply,
        "ingest": ingest,
        "memory": event,
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="错题 Memory-first ingest（Forgejo 默认关闭）"
    )
    parser.add_argument("--actor", default="hermes")
    parser.add_argument("--person", required=True)
    parser.add_argument("--subject", default="数学")
    parser.add_argument("--text", required=True)
    parser.add_argument("--force", action="store_true", help="即使 wiki 已有相同正文也追加")
    parser.add_argument(
        "--forgejo",
        action="store_true",
        help="启用 Forgejo Issue（亦可用 DDER_FORGEJO=1）",
    )
    args = parser.parse_args()

    result = run_pipeline(
        actor=args.actor,
        person=args.person,
        subject=args.subject,
        text=args.text,
        skip_if_exists=not args.force,
        use_forgejo=args.forgejo,
    )
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
