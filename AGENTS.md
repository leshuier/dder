# AGENTS.md

本目录是由 LLM Agent 维护的 **双人成长 Wiki + Memory 事件库**（Obsidian Vault + 追加式记忆）。

> 完整技术手册：**[docs/agent-handbook.md](docs/agent-handbook.md)**  
> Memory / Knowledge 边界：**[docs/ADR-001-memory-vs-knowledge.md](docs/ADR-001-memory-vs-knowledge.md)**  
> 项目简介：**[docs/项目说明-给其他智能体.md](docs/项目说明-给其他智能体.md)**

## 快速定位

| 路径 | 用途 |
|------|------|
| `$DDER_ROOT`（例：`/home/beta/code/dder`） | 项目根；**本仓即 git SoT**（`https://github.com/leshuier/dder`） |
| `schema/schema.md` | ★ ingest/query 规约 |
| `memory/events.jsonl` | ★ Memory SoT（追加式事件） |
| `wiki/` | ★ Knowledge SoT（合成 Wiki） |
| `registry/users.yaml` | 主体：飞书 ↔ Forgejo ↔ wiki person |
| `.hermes.md` | Hermes 飞书 Gateway 行为 |
| `skills/dder-wiki/SKILL.md` | Hermes skill 命令 |

## 相关仓库与上下文

| 路径（本机） | 角色 |
|------|------|
| `/home/test/code/work-family` | 个人资料 / 教材 / 方案总库。**乐园宗旨**：`docs/dder-games-mission.md`（2026-12-15 教育讨论沉淀）；各馆方案：`docs/plans/`；教材知识图谱：`jiaocai-wiki/`（独立仓）；教材照片：`jiaocai/` |
| `playground/dder-games/` | 婵咪媛咪乐园静态小游戏实现（独立仓 `leshuier/dder-games`），push `main` 即发布；页脚标专题类型 |
| 本仓其余部分 | Knowledge SoT + Memory + 飞书/Hermes；**不要**把 work-family 的教材 PDF / 照片 / 大文件复制进本仓 |

- 改游戏 / 列新专题前，先读 `work-family/docs/dder-games-mission.md` 的专题清单与成功标准
- 三处边界：**work-family = 原始资料与规划；dder = Knowledge/Memory；dder-games = 互动实现**
- 本机路径仅作上下文；文档里不要写死隐私绝对路径

## Git / 隐私

- **允许**在本仓 `git commit` / `push`（用户要求时）
- **禁止**提交密钥、`deploy/forgejo/.credentials.env`、点豆成绩绝对路径全文、隐私 raw
- 勿在飞书复述本地隐私路径

## 三条执行路径

| 路径 | 触发词 | 命令 |
|------|--------|------|
| **A 错题** | `婵咪 数学 错题：…` | `scripts/mistake_pipeline.py` — Memory 事件 + wiki 合成（Forgejo **默认关**，需 `--forgejo`） |
| **A 百科** | `共享 …` / `百科 …` / `知识点 …` | `scripts/encyclopedia_pipeline.py` |
| **B 查询** | `查询 wiki：…` / `媛咪 数学薄弱点` | `scripts/wiki_query.py` + read_file |
| **C 图片** | 飞书发图片 | `scripts/image_ingest.py` |

- **不要**分步执行漏掉 Memory 写入 — 错题优先 `mistake_pipeline.py`
- 飞书回复用脚本 JSON 的 **`reply`** 字段

## 双人规则

- 未指定人 → 追问婵咪/媛咪
- 错题：Memory 事件 + `people/{名字}/mistakes/` 合成页
- 每次 ingest 更新 `wiki/log.md`；百科更新 `encyclopedia.md`
- 共享内容写 `domains/01-school/concepts/` 或 `reading/`

## 核心约束

- 点豆成绩仅本地，勿在飞书全文复述
- 飞书勿用 `/shared`（不识别）；清会话用 `/new`
- 用户只给摘要时就原样入库，**不要**追问题目/答案

## 脚本

| 脚本 | 用途 |
|------|------|
| `mistake_pipeline.py` | 错题：Memory → wiki（可选 Forgejo） |
| `memory_event.py` | 追加/校验 Memory 事件 |
| `encyclopedia_pipeline.py` | 百科 + 可选 Forgejo |
| `wiki_query.py` | 检索 |
| `image_ingest.py` | 飞书图片入库 |
| `lint_wiki.py` | 健康检查（含 Memory） |
| `migrate_memory_events.py` | 历史 mistakes → Memory |

## Hermes / 飞书

- 运行时：Nous Hermes Agent（`~/.hermes`）
- 文档：`docs/nous-hermes-setup.md` · 契约：`docs/hermes-contract.md`
