# dder 智能体手册（Agent Handbook）

> **读者**：接手的 LLM Agent、Cursor Agent、Hermes Gateway、自动化脚本维护者。  
> **项目根**：`E:\code\dder`（WSL：`/mnt/e/code/dder`）  
> **更新**：2026-07-11 · Phase 1.5

---

## 0. 30 秒读懂

**婵咪 / 媛咪** 家庭成长 Wiki。家长/孩子通过 **飞书** 发消息 → **Nous Hermes Agent** 编排 → 写入本地 **wiki/**，并在内网 **Forgejo** 留工单（Issue）与百科正文（Wiki 页）。

```
飞书消息
   ↓
Hermes Gateway（WSL，~/.hermes/config.yaml，cwd=/mnt/e/code/dder）
   ↓
┌──────────────────┬─────────────────────┐
│ 路径 A（脚本）    │ 路径 B（读 wiki 回答）│
│ mistake_pipeline │ wiki_query + read_file│
│ encyclopedia_…   │                     │
└────────┬─────────┴─────────────────────┘
         ↓
   wiki/（Obsidian 真相源）
         ↓ API 同步（非 git push）
   Forgejo Issues + Forgejo Wiki
```

**禁止**：向用户索要 GitHub 链接、`git clone`、把本项目当成远程开源仓库。  
**本地尚无 git 仓库**（2026-07-11）：未 `git init`，Forgejo Code 仓几乎为空；知识在磁盘 + Forgejo Wiki/Issues。

---

## 1. 四层职责（必须分清）

| 层 | 真相源 | 路径/服务 | Agent 写什么 |
|----|--------|-----------|--------------|
| **知识** | dder wiki | `wiki/` | 错题、百科、画像、索引 |
| **原始资料** | 只读 | `raw/`、`D:\data`、`点豆` | **不移动、不覆盖** |
| **规约** | schema | `schema/schema.md` | 遵循，不擅自发明页面类型 |
| **工作流** | Forgejo | `http://localhost:3000/family-growth/dder` | Issue 工单 + Wiki 百科页（API 写入） |
| **编排** | Hermes | `~/.hermes/` | 读 `.hermes.md`、skill，调 `scripts/` |

**Forgejo 三种视图（易混淆）**：

| Forgejo 标签 | 内容从哪来 | 家长看什么 |
|--------------|------------|------------|
| **Issues** | `mistake_pipeline` / `encyclopedia_pipeline` 建单 | 工单列表、摘要、wiki 路径 |
| **Wiki** | `forgejo_wiki.py` 从 `wiki/` 同步 | **百科正文**（点「百科」索引） |
| **Code** | git push（**尚未做**） | 空/README |

---

## 2. 目录结构（Agent 常触碰）

```
E:\code\dder\
├── AGENTS.md                 # 入口（简版）
├── .hermes.md                # Hermes Gateway 工作区说明（飞书行为）
├── docs/agent-handbook.md    # 本文件（完整说明）
├── schema/schema.md          # ★ 一切 ingest/query 规约
├── skills/dder-wiki/SKILL.md # Hermes skill（命令与触发词）
├── registry/users.yaml       # 人名 ↔ 飞书 open_id ↔ Forgejo 用户
├── scripts/                  # ★ CLI 管道（路径 A 必用）
├── wiki/
│   ├── index.md              # 总索引
│   ├── encyclopedia.md       # ★ 百科总索引（Obsidian 入口）
│   ├── log.md                # 入库日志
│   ├── events.jsonl          # 审计（含 forgejo_issue）
│   ├── people/
│   │   ├── 婵咪/mistakes/    # 错题（个人）
│   │   └── 媛咪/mistakes/
│   └── domains/01-school/
│       ├── concepts/         # 知识点（百科）
│       ├── reading/          # 名著/共享摘要（百科）
│       └── reading-guides.md
├── raw/                      # catalog JSON，只读引用
└── deploy/forgejo/           # Docker Compose；凭据 .credentials.env（gitignore）
```

---

## 3. 双人规则

| 规则 | 说明 |
|------|------|
| 主体 | **婵咪**、**媛咪**；句首无人名 → 追问 |
| 错题 | **只写** `wiki/people/{人}/mistakes/{科目}.md` |
| 共享百科 | 写 `domains/01-school/concepts/` 或 `reading/`；**无** `person` 或加 `contributors` |
| 教材版本 | 英语外研版-new；语数外政史统编/人教见 `raw/sources.manifest.json` |
| 隐私 | 点豆成绩路径**勿**在飞书全文复述 |

家长飞书 `open_id` 已绑：`registry/users.yaml`（婵咪/媛咪待绑）。

---

## 4. 三条执行路径

### 路径 A · 错题（固定管道，禁止长篇推理）

**触发**（飞书普通文字，**不要**用 `/shared`）：

```
婵咪 数学 错题：因式分解符号搞反
媛咪 物理 错题：浮力公式用错
```

**一条命令**（内部含 Forgejo Issue + wiki + events）：

```bash
cd /mnt/e/code/dder
python3 scripts/wiki_ingest.py \
  --actor hermes --person 婵咪 --intent mistake \
  --subject 数学 --text "用户原文"
# 注：wiki_ingest --intent mistake 已委托 mistake_pipeline
```

或：

```bash
python3 scripts/mistake_pipeline.py --actor hermes --person 婵咪 --subject 数学 --text "…"
```

**飞书回复**：用 stdout JSON 的 **`reply`** 字段（含 wiki 路径 + `工单：http://…`）。

**去重**：pipeline 检测 wiki 已有相同正文则 `duplicate: true`，不重复追加。

---

### 路径 A · 百科 / 知识点 / 名著摘要

**触发**：

```
共享 水浒传人物：宋江…武松…林冲…
百科 因式分解：定义与常见错法
媛咪 知识点：一元一次方程：移项变号
```

**一条命令**：

```bash
# 名著 / 共享 → reading
python3 scripts/encyclopedia_pipeline.py \
  --kind reading --title "水浒传三大人物定位" --text "正文…"

# 知识点 → concept（可选 --person 媛咪）
python3 scripts/encyclopedia_pipeline.py \
  --kind concept --title "因式分解" --text "正文…"
```

**副作用**：写 wiki 页 → 更新 `encyclopedia.md` / `index.md` / `log.md` → Forgejo Issue（带摘要）→ **Forgejo Wiki 同步**（`forgejo_wiki.py`）。

**Obsidian 入口**：`wiki/encyclopedia.md`  
**Forgejo 入口**：仓库 → **Wiki** → 页「百科」

深度 ingest（读 `D:\data`、写 `sources/` 双层）仍走 `schema/schema.md` 九步，见 skill § Ingest 完整流程。

---

### 路径 B · Query / 讲题

**触发**：

```
查询 wiki：简爱
媛咪 数学薄弱点
水浒传 宋江
```

**步骤**：

1. `python3 scripts/wiki_query.py "关键词"`
2. `read_file` 命中页（个人题优先 `people/{人}/`）
3. 飞书回复 3～8 句，附 1～2 个 wiki 路径

**飞书内置命令**：`/new` 清会话。`/shared` 在飞书**无效**（会 Unknown command）。

---

## 5. 脚本速查

| 脚本 | 用途 | 何时调用 |
|------|------|----------|
| `mistake_pipeline.py` | 错题 + Forgejo + events | 路径 A 错题 |
| `wiki_ingest.py` | 错题入口（→ pipeline） | Hermes 常调此名 |
| `encyclopedia_pipeline.py` | 百科 + Forgejo + Wiki 同步 | 路径 A 百科 |
| `wiki_query.py` | 关键词检索（JSON） | 路径 B 第一步 |
| `wiki_event.py` | 追加 `events.jsonl` | pipeline 内部 |
| `forgejo_client.py` | Issue CRUD | pipeline 内部；调试 `ping`/`list` |
| `forgejo_wiki.py` | 同步 wiki → Forgejo Wiki | `sync-all` / pipeline 内部 |
| `forgejo_ensure_labels.py` | 补 Forgejo 标签 | 首次部署 |
| `lint_wiki.py` | 健康检查 | 验收 |
| `start-9router-bg.sh` | 9Router 后台 | 模型挂掉时 |
| `start-hermes-gateway-bg.sh` | Gateway 后台 | 改 config 后重启 |

环境加载：`scripts/dder_common.py` 的 `load_env()` 读 `~/.hermes/.env` 与 `deploy/forgejo/.credentials.env`。

---

## 6. 运行时环境（Hermes 飞书）

| 项 | 值 |
|----|-----|
| Hermes | Nous v0.18.2，WSL `~/.hermes/bin/hermes` |
| 工作区 cwd | `/mnt/e/code/dder`（`config.yaml` → `terminal.cwd`） |
| 模型 | 9Router `http://127.0.0.1:20128/v1`，模型 `personal-agent`；需 `--tray` 常驻 |
| Skill | `~/.hermes/skills/dder-wiki` → `skills/dder-wiki/` |
| Forgejo | `FORGEJO_URL=http://127.0.0.1:3000`，`FORGEJO_REPO=family-growth/dder` |
| 凭据 | `deploy/forgejo/.credentials.env`（**勿提交**） |

Gateway 改 `config.yaml` 后需重启；建议用户发 `/new` 减轻会话上下文。

---

## 7. Wiki 页面类型（schema 摘要）

| type | 目录 | 用途 |
|------|------|------|
| `practice` | `people/*/mistakes/` | 错题 |
| `concept` | `domains/01-school/concepts/` | 知识点 |
| `concept`/`source` | `domains/01-school/reading/` | 名著摘要（实际 frontmatter 多为 concept） |
| `catalog` | `encyclopedia.md`、`reading-guides.md` | 索引 |
| `portrait` | `people/*/portrait/` | 画像 |

**没有**单独的 `百科` type；百科 = `concept` + `reading` + `encyclopedia.md` 索引。

每次 ingest 更新：`wiki/log.md`；重要页更新 `wiki/index.md` 或 `encyclopedia.md`。

---

## 8. Forgejo 约定

**Issue**

- 标题：`{人} {科} 错题：…` 或 `[共享] 百科 {kind} — {摘要}`
- 标签：`person:婵咪`、`type:mistake`、`type:concept`、`type:reading`、`domain:school`
- 关闭前 comment：`wiki: wiki/people/…` 或 `wiki/domains/…`
- 号写入 `wiki/events.jsonl` → `forgejo_issue`

**Wiki**

- 索引页名：**百科**
- 条目页名：**百科-{标题}**（如 `百科-水浒传三大人物定位`）
- 同步：`python3 scripts/forgejo_wiki.py sync-all`

**API 用户**：`hermes`（Issue）；Wiki 启用/写入用 `parent` 管理员（`FORGEJO_ADMIN_*`）。

---

## 9. 飞书话术总表

| 意图 | 示例 | Agent 动作 |
|------|------|------------|
| 错题 | `婵咪 数学 错题：…` | `mistake_pipeline` / `wiki_ingest` |
| 百科 | `共享 简爱：…` / `百科 因式分解：…` | `encyclopedia_pipeline --kind reading\|concept` |
| 知识点 | `媛咪 知识点：…` | `encyclopedia_pipeline --kind concept --person 媛咪` |
| 查询 | `查询 wiki：简爱` / `媛咪 数学薄弱点` | `wiki_query` + read_file |
| 新会话 | `/new` | Hermes 内置 |
| ~~共享~~ | ~~`/shared 简爱`~~ | **勿用**，飞书不认 |

---

## 10. 当前阶段与缺口（2026-07-11）

**Phase 1.5** · 日常运行 + Query + 百科

| 已验收 | 未做 / 待稳 |
|--------|-------------|
| F1 飞书错题 → wiki + Issue | git init / push 到 Forgejo Code |
| F3 Query（简爱、水浒、薄弱点） | 开机自启 9Router + Gateway |
| 百科 pipeline + Forgejo Wiki | 婵咪/媛咪 open_id |
| `encyclopedia.md` 导航 | `backup.ps1` 定期备份 |
| Forgejo Issues 带摘要 | 清理联调测试数据 |
| | 二期：浏览器 ingest、讲题增强、双人 Hermes 实例 |

**进度约 80%**：主链路可用，差长期运维与 git 同步。

---

## 11. Agent 行为清单

### 必须做

- 错题/百科：**先跑脚本**，再用 `reply` 回复飞书
- 工作目录在 dder 根；WSL 用 `python3 scripts/…`
- 用户给摘要就原样入库，**勿**追问题目/答案（错题）
- Query 先 `wiki_query.py`，再读文件
- 遵守 `schema/schema.md` frontmatter

### 禁止做

- `git clone`、索要 GitHub URL
- 飞书发 `/shared`（应用自然语言「共享 …」）
- 只 `read_file` 就声称已入库（百科/错题必须跑 pipeline）
- 把点豆成绩全文贴到飞书
- 写错题到 `domains/`（只能 `people/*/mistakes/`）
- 未经用户要求执行 `git commit` / `git push`

### 故障时

| 现象 | 处理 |
|------|------|
| `model provider failed` | `bash scripts/start-9router-bg.sh` |
| 无工单链接 | 确认 `FORGEJO_TOKEN`；用 pipeline 勿分步 ingest |
| Forgejo Wiki 空 | `python3 scripts/forgejo_wiki.py sync-all` |
| Gateway 无响应 | `start-hermes-gateway-bg.sh`；用户 `/new` |

---

## 12. 文档地图（按任务选读）

| 任务 | 读什么 |
|------|--------|
| 第一次接手 | 本文件 → `schema/schema.md` → `.hermes.md` |
| 飞书/Hermes 部署 | `docs/nous-hermes-setup.md`、`docs/feishu-gateway-setup.md` |
| Forgejo | `docs/forgejo-setup.md`、`deploy/forgejo/README.md` |
| 日常运维 | `docs/phase-1.5-daily-ops.md` |
| 验收清单 | `docs/mvp-checklist.md` |
| 总架构 | `docs/方案-总览.md` |
| CLI 契约 | `docs/hermes-contract.md` |
| 飞书命令细节 | `skills/dder-wiki/SKILL.md` |

---

## 13. 验收命令（接手后自检）

```bash
# WSL，在 /mnt/e/code/dder
export PATH="$HOME/.local/bin:$HOME/.hermes/bin:$PATH"
source scripts/hermes-wsl-env.sh

curl -s http://127.0.0.1:20128/v1/models | head -c 80    # 9Router
hermes gateway status                                       # Gateway
python3 scripts/forgejo_client.py ping                    # Forgejo API
python3 scripts/wiki_query.py "水浒传"                      # Query
python3 scripts/lint_wiki.py                                # Wiki 健康
ls wiki/encyclopedia.md wiki/people/婵咪/mistakes/math.md   # 关键页存在
```

---

## 14. 版本与维护

- 自研编排仓 `E:\code\hermes` **已废弃**；生产用 Nous Hermes + 本仓库 skill/scripts。
- 改 pipeline 行为时同步更新：`.hermes.md`、`skills/dder-wiki/SKILL.md`、本文件。
- 进展记录：`进展.md`（人类可读里程碑）。

---

*本文档面向 Agent；人类家长请从 `wiki/index.md`、`wiki/encyclopedia.md` 与 Forgejo 浏览器入手。*
