#!/usr/bin/env python3
"""为已关闭的百科 Issue 补写正文（摘要 + wiki 路径）。"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from dder_common import ROOT, load_env, run_py
from forgejo_wiki import _strip_frontmatter, wiki_page_name

ISSUE_FILES = {
    6: ROOT / "wiki/domains/01-school/concepts/concept-9b2ca5ef.md",
    7: ROOT / "wiki/domains/01-school/reading/reading-f02467f3.md",
    8: ROOT / "wiki/domains/01-school/reading/water-margin-trio.md",
}


def main() -> None:
    load_env()
    for num, path in ISSUE_FILES.items():
        if not path.exists():
            continue
        text = _strip_frontmatter(path.read_text(encoding="utf-8"))
        m = re.search(r'^title:\s*"(.+)"', path.read_text(encoding="utf-8"), re.M)
        title = m.group(1) if m else path.stem
        rel = path.relative_to(ROOT).as_posix()
        wp = wiki_page_name(title, "reading" if "reading" in rel else "concept")
        body = (
            f"## {title}\n\n{text[:1200]}\n\n"
            f"## 本地 wiki\n\n`wiki/{rel}`\n\n"
            f"## Forgejo Wiki\n\n页名：[{wp}](http://127.0.0.1:3000/family-growth/dder/wiki/{wp})\n"
        )
        # reopen then close with body — use patch via urllib
        import os
        import urllib.request

        url = os.environ["FORGEJO_URL"].rstrip("/")
        repo = os.environ["FORGEJO_REPO"]
        token = os.environ["FORGEJO_TOKEN"]
        owner, name = repo.split("/", 1)
        api = f"{url}/api/v1/repos/{owner}/{name}/issues/{num}"
        req = urllib.request.Request(
            api,
            data=json.dumps({"body": body}).encode(),
            headers={
                "Authorization": f"token {token}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            method="PATCH",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            print(num, resp.status, title)


if __name__ == "__main__":
    main()
