#!/usr/bin/env python3
"""Patch ~/.hermes/config.yaml for encyclopedia_pipeline triggers."""
from pathlib import Path

p = Path.home() / ".hermes" / "config.yaml"
text = p.read_text(encoding="utf-8")

ency = (
    '飞书消息含「共享」「百科」或「知识点」时，立即执行 '
    'python3 scripts/encyclopedia_pipeline.py（--kind reading 或 concept），'
    '回复用 JSON reply 字段（含工单链接）。'
)

if "encyclopedia_pipeline" not in text:
    text = text.replace(
        '    - "飞书查询类消息时，先 wiki_query.py，再 read_file，简短回答。"\n',
        f'    - "飞书查询类消息时，先 wiki_query.py，再 read_file，简短回答。"\n    - "{ency}"\n',
    )

old_cp = "查询：「查询 wiki：…」或「媛咪 数学薄弱点」→ 先 wiki_query.py，再 read_file，简短回答。"
new_cp = old_cp + "\n          百科：「共享 …」「百科 …」「知识点：…」→ encyclopedia_pipeline.py，回复用 reply。"
if old_cp in text and "encyclopedia_pipeline" not in text.split("channel_prompts")[-1]:
    text = text.replace(old_cp, new_cp)

p.write_text(text, encoding="utf-8")
print("ok")
