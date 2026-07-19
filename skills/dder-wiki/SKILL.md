---
name: dder-wiki
description: 婵咪/媛咪成长 Wiki 维护 — ingest 错题、query wiki、遵循 schema。工作区为 dder 仓库时使用。
version: 1.1.0
author: family
license: MIT
metadata:
  hermes:
    tags: [dder, wiki, 成长, 错题]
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
- 错题 **只写** `people/{名字}/mistakes/`

## 路径 A · 错题（优先脚本，不必长篇推理）

**禁止**询问 Git 仓库链接或要求 clone；仓库即当前工作区 `/mnt/e/code/dder`。

用户只给摘要（如「测试因式分解」）时，**直接用该文本入库**，不要追问题目、错误答案、正确答案。

1. 解析：人名、科目（缺省=数学）、错题正文
2. 在 dder 根目录执行（**一条命令**，含 Forgejo 工单）：

**Linux / WSL / macOS：**

```bash
python3 scripts/mistake_pipeline.py --actor hermes --person {人} --subject {科目} --text "{正文}"
```

**Windows（本机 Python）：**

```bat
C:\src\depot_tools\python3.bat scripts\mistake_pipeline.py --actor hermes --person {人} --subject {科目} --text "{正文}"
```

`mistake_pipeline.py` 内部顺序：Forgejo create → `wiki_ingest.py` → comment wiki 路径 → close → `wiki_event.py`（无 Token 时仅 wiki）。

或调用 `skills/dder-wiki/scripts/ingest-mistake.bat {人} {科目} "正文"`（若已更新为 pipeline）

~~旧分步命令（勿用，易漏工单）：~~

```bash
python scripts/wiki_ingest.py ...
python3 scripts/forgejo_client.py create ...
```

飞书回复：使用脚本 JSON 的 **`reply`** 字段（含工单链接）。

## 路径 A · 百科 / 知识点 / 名著（Forgejo + wiki）

触发：`共享 {标题}：{正文}`、`百科 {标题}：{正文}`、`{人} 知识点：{名}：{正文}`

**一条命令**（勿手工分步）：

```bash
# 名著 / 共享摘要
python3 scripts/encyclopedia_pipeline.py --kind reading --title "{标题}" --text "{正文}"

# 知识点（个人加 --person）
python3 scripts/encyclopedia_pipeline.py --kind concept --title "{名}" --text "{正文}" --person {人}
```

写入 `domains/01-school/reading/` 或 `concepts/`，更新 index/log/reading-guides，Forgejo Issue 自动关闭。

飞书回复：使用 JSON **`reply`**（含 wiki 路径 + 工单链接）。

## 路径 C · 图片/截图入库

飞书图片 Hermes 只缓存在 `~/.hermes/cache/images/`，**必须跑脚本**才进 wiki：

```bash
# 共享（单词表、教材页）— 未指定婵咪/媛咪时
python3 scripts/image_ingest.py --from-cache --shared --prefix english-vocab --note "描述"

# 个人错题截图
python3 scripts/image_ingest.py --file ~/.hermes/cache/images/img_xxx.jpg --person 婵咪 --prefix math-mistake
```

| 类型 | wiki 目录 |
|------|-----------|
| 共享学习资料 | `wiki/domains/01-school/assets/` |
| 个人 | `wiki/people/{人}/assets/` |

索引：`wiki/domains/01-school/assets/README.md`。飞书回复用 `reply` 字段。

## 路径 B · Query / 讲题

飞书消息 **不要以 `/` 开头**（`/shared` 等为 Obsidian 约定）。

1. 先执行：`python3 scripts/wiki_query.py "{关键词}"`
2. 用 `read_file` 读命中页 + 必要时 `schema/schema.md`，综合回答
3. 飞书回复简短（3～8 句），附 1～2 个 wiki 路径
4. 有价值 → 可沉淀 `wiki/queries/` 或更新 portrait

**触发示例**：`媛咪 数学薄弱点`、`查询 wiki：简爱`、`婵咪 简爱 人物`

## Ingest 完整流程（名著/资料 · 深度九步）

简单入库用 **`encyclopedia_pipeline.py`**（上节）。需读 `D:\data` raw、写 `sources/` 双层页时，再遵循 `schema/schema.md` 九步。

## 规范文件

- `AGENTS.md` — 入口
- `schema/schema.md` — 操作系统
- `registry/users.yaml` — 飞书 open_id 映射
- `docs/hermes-contract.md` — CLI 契约

## Verification

- `python scripts/lint_wiki.py` 通过
- `wiki/log.md` 有当日条目