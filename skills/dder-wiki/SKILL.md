---
name: dder-wiki
description: 婵咪/媛咪成长 Wiki + Memory 维护 — ingest 错题、query wiki、遵循 schema。工作区为 dder 仓库时使用。
version: 1.2.0
author: family
license: MIT
metadata:
  hermes:
    tags: [dder, wiki, memory, 成长, 错题]
    related_skills: []
---

# dder 成长 Wiki Skill

## When to Use

- 用户消息含 **婵咪** 或 **媛咪** + **错题**
- 用户要求 ingest / 入库 / 更新 wiki
- 用户查询 wiki 内容（某科薄弱点、名著摘要等）
- 需要跑 `lint_wiki.py` 健康检查

## 双人规则

- 未指定人 → 追问「婵咪还是媛咪？」
- 共享内容（教材、名著）→ 写 `domains/01-school/`，可标 contributors
- 错题：**Memory 事件** + `people/{名字}/mistakes/` 合成页

## 路径 A · 错题（Memory-first）

工作区即本仓（`$DDER_ROOT`，例 `/home/beta/code/dder`）。本仓为 git SoT（`leshuier/dder`）；勿索要无关 clone。

用户只给摘要时，**直接用该文本入库**，不要追问题目/答案。

1. 解析：人名、科目（缺省=数学）、错题正文
2. 在 dder 根目录执行（**一条命令**）：

```bash
python3 scripts/mistake_pipeline.py --actor hermes --person {人} --subject {科目} --text "{正文}"
```

顺序：`memory/events.jsonl` → wiki 合成页（含 `memory_id`）→ ops `wiki/events.jsonl`。  
Forgejo **默认关闭**；需要工单时加 `--forgejo`（或 `DDER_FORGEJO=1`）。

飞书回复：使用脚本 JSON 的 **`reply`** 字段。

## 路径 A · 百科 / 知识点 / 名著

```bash
python3 scripts/encyclopedia_pipeline.py --kind reading --title "{标题}" --text "{正文}"
python3 scripts/encyclopedia_pipeline.py --kind concept --title "{名}" --text "{正文}" --person {人}
```

## 路径 C · 图片/截图入库

```bash
python3 scripts/image_ingest.py --from-cache --shared --prefix english-vocab --note "描述"
python3 scripts/image_ingest.py --file ~/.hermes/cache/images/img_xxx.jpg --person 婵咪 --prefix math-mistake
```

## 路径 B · Query / 讲题

1. `python3 scripts/wiki_query.py "{关键词}"`
2. `read_file` 读命中页
3. 飞书简短回复 + wiki 路径

## 规范文件

- `AGENTS.md` — 入口
- `docs/ADR-001-memory-vs-knowledge.md` — Memory vs Knowledge
- `schema/schema.md` — 操作系统
- `registry/users.yaml` — 主体映射
- `docs/hermes-contract.md` — CLI 契约

## Verification

- `python3 scripts/lint_wiki.py` 通过
- `memory/events.jsonl` 有对应事件；`wiki/log.md` 有当日条目
