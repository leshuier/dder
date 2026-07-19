# AGENTS.md

本目录是由 LLM Agent 维护的 **双人成长 Wiki**（Obsidian Vault）。

> 完整技术手册：**[docs/agent-handbook.md](docs/agent-handbook.md)**  
> 项目简介（可复制给其他 AI）：**[docs/项目说明-给其他智能体.md](docs/项目说明-给其他智能体.md)**

## 快速定位

| 路径 | 用途 |
|------|------|
| `E:\code\dder` / `/mnt/e/code/dder` | 项目根（**非** GitHub 仓库，本地无 git） |
| `schema/schema.md` | ★ ingest/query 规约 |
| `wiki/encyclopedia.md` | ★ 百科索引（Obsidian） |
| `.hermes.md` | Hermes 飞书 Gateway 行为 |
| `skills/dder-wiki/SKILL.md` | Hermes skill 命令 |

## 三条执行路径

| 路径 | 触发词 | 命令 |
|------|--------|------|
| **A 错题** | `婵咪 数学 错题：…` | `scripts/mistake_pipeline.py` — 一条命令完成 Forgejo Issue + wiki 入库 |
| **A 百科** | `共享 …` / `百科 …` / `知识点 …` | `scripts/encyclopedia_pipeline.py` |
| **B 查询** | `查询 wiki：…` / `媛咪 数学薄弱点` | `scripts/wiki_query.py` + read_file |
| **C 图片** | 飞书发图片 | `scripts/image_ingest.py`（缓存在 `~/.hermes/cache/images/`，**必须跑脚本才进 wiki**） |

- **不要**分步执行（如先 wiki_ingest 再手动 forgejo_client）— pipeline 内部已编排
- 飞书回复用脚本 JSON 的 **`reply`** 字段（含 wiki 路径 + 工单链接）

## 双人规则

- 未指定人 → 追问婵咪/媛咪
- 错题只写 `people/{名字}/mistakes/`
- 每次 ingest 更新 `log.md`；百科更新 `encyclopedia.md`
- 共享内容写 `domains/01-school/concepts/` 或 `reading/`

## 核心约束

- **本地无 git**：不要 `git init`、`git commit`、`git push`，除非用户明确要求
- **禁止**索要 GitHub/Gitee 链接或 `git clone`
- 点豆成绩仅本地，勿在飞书全文复述
- 飞书勿用 `/shared`（不识别）；清会话用 `/new`
- 用户只给摘要时就原样入库，**不要**追问题目/答案

## 脚本

| 脚本 | 用途 |
|------|------|
| `mistake_pipeline.py` | 错题 + Forgejo Issue（一条命令，**优先于** wiki_ingest） |
| `encyclopedia_pipeline.py` | 百科 + Forgejo Issue + Forgejo Wiki |
| `wiki_ingest.py` | 错题入口（→ pipeline；**勿单独用**，除非无 Forgejo） |
| `wiki_query.py` | 检索 |
| `image_ingest.py` | 飞书图片入库 |
| `forgejo_wiki.py` | 同步百科到 Forgejo Wiki |
| `lint_wiki.py` | 健康检查 |

## Hermes / 飞书

- 运行时：Nous Hermes Agent（`~/.hermes`）
- 文档：`docs/nous-hermes-setup.md` · 契约：`docs/hermes-contract.md`
