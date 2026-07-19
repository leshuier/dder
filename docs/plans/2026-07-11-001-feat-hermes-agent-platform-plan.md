---
title: "feat: Hermes + Forgejo 内网 + dder 成长知识库"
date: 2026-07-11
type: feat
artifact_contract: ce-unified-plan/v1
artifact_readiness: implementation-ready
product_contract_source: ce-plan-bootstrap
execution: code
deepened: 2026-07-11
revised: 2026-07-11
superseded_note: "编排层已改为 Nous Hermes Agent，见 docs/方案-总览.md"
---

> **2026-07-11 修订：** 本文档中「自研 `hermes/` 独立仓库」已 **superseded**。生产运行时改为 **[NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent)** + `dder/skills/dder-wiki`。Forgejo / registry / `wiki_*.py` 契约仍有效。安装见 `docs/nous-hermes-setup.md`、`docs/windows-setup.md`。

## Goal Capsule

在**已有家庭硬件**上部署内网 **Forgejo** 作为 Issue/Milestone 协作台，**Hermes** 独立仓库作智能体编排（飞书、远端浏览器），**dder** 作 LLM Wiki 知识编译层。飞书消息 → Forgejo Issue → Agent Ingest → `wiki/` → 关 Issue → 飞书回执。

**权威层级：** Product Contract > Planning Contract KTD > Implementation Units。

**停止条件（最小 MVP）：** 内网 Forgejo 可建 Issue；飞书发「婵咪 错题：…」后 Forgejo 出现对应 Issue 并关闭，dder `wiki/` 有错题更新，`events.jsonl` 有审计记录，飞书收到摘要卡片。

---

## Product Contract

### Summary

- **硬件：** 用户确认**已有**常开内网机器（PC/NAS），无新增硬件成本。
- **工作层：** 内网 **Forgejo**（非 GitLab 全家桶）— Issue、Label、Milestone、指派、Web 看板。
- **知识层：** dder `wiki/` + `raw/` + `schema/`（Obsidian 照旧）。
- **编排层：** Hermes — 飞书长连接、Gitea API、dder CLI、可选 Playwright。
- **Markdown `work/`：** 可选镜像/缓存，供 Agent 离线读；**主工作流以 Forgejo Issue 为准**。

### Requirements

- R1. **Forgejo 内网部署（第一期）**：Docker 运行 Forgejo，创建 `family-growth` 组织与 `dder` 仓库；内网 HTTP(S) 可访问。
- R2. **Hermes 独立部署**：`hermes/` 通过 `DDER_ROOT` + `FORGEJO_URL` + `FORGEJO_TOKEN` 连接双后端。
- R3. **主体解析**：`registry/users.yaml` 映射飞书 open_id、Forgejo 用户名、wiki person（婵咪/媛咪/家长）。
- R4. **飞书通道**：长连接收 IM；斜杠命令 `/issue list`、`/issue show #12`；回复文本/卡片（含 Forgejo Issue 链接）。
- R5. **知识库操作**：Hermes 调用 dder CLI 做 Query / Ingest / Lint（`schema/schema.md` 九步）。
- R6. **Issue 生命周期**：Forgejo Issue 为 canonical；标签 `person:婵咪`、`domain:school`、`type:mistake`；关闭时 body 含 wiki deliverable 链接。
- R7. **审计**：`wiki/events.jsonl` 记录 actor、forgejo_issue、action、files_touched。
- R8. **隐私**：成绩/inner 相关 Issue 用 private 仓库或受限标签；飞书回复脱敏。
- R9. **可扩展**：Channel 抽象；二期浏览器 ingest、MR 式 draft 审核。
- R10. **成本约束**：不引入 GitLab CE、不采购云 Forge；LLM 为唯一可变月支出。

### Actors

| ID | 主体 | 说明 |
|----|------|------|
| A1 | 婵咪 / 媛咪 | 学业主用户；飞书 + Forgejo 指派 |
| A2 | 家长 | 内网 Forgejo Web 看板、飞书发起 Epic |
| A3 | Hermes Agent | 编排、API、Wiki 编译 |
| A4 | dder Wiki | 知识产物 |
| A5 | Forgejo | 内网 Issue/Milestone 中枢 |

### Key Flows

- F1. 飞书「婵咪 错题：因式分解…」→ Hermes 建 Forgejo Issue → ingest → `people/婵咪/mistakes/math.md` → 关 Issue → 飞书卡片（含内网 Issue URL）。
- F2. 家长内网打开 Forgejo → 看 Milestone「期中前」下开放 Issue。
- F3. 飞书「媛咪 数学薄弱点」→ Query dder → 回复（可选沉淀 `queries/`）。
- F4. 定时 Lint → 有孤儿页则 Hermes 建 Forgejo Issue 标 `type:lint`。

### Acceptance Examples

- AE1. 飞书错题消息 60s 内：Forgejo Issue 状态 closed，body 含 wiki 链接，飞书收到确认。
- AE2. 内网浏览器打开 Forgejo，无需公网即可登录并看到 `family-growth/dder` Issues。
- AE3. `registry/users.yaml` 中飞书 ID 与 Forgejo 用户映射后，Issue assignee 正确。

### Scope Boundaries

**In scope（第一期 MVP）**

- U0 Forgejo Docker 部署与备份说明
- registry、Hermes 脚手架、飞书通道、Forgejo API 集成、dder CLI、错题 F1 闭环

**Deferred for later**

- 远端浏览器 ingest（U6 降为二期）
- dder HTTP API、GitHub 镜像、MR 人工审核 UI、Forgejo Actions CI

**Outside this product's identity**

- GitLab CE 全家桶；飞书文档替代 Obsidian Wiki

### Deferred to Follow-Up Work

- `work/issues/*.md` 与 Forgejo 双向同步
- Cursor SDK Cloud 替代 Hermes 内置 Agent 循环
- `playground/growth-gacha.html` 与 Issue 联动

---

## Planning Contract

### 工作层定案（Forgejo + dder + Hermes）

| 层 | 载体 | 职责 |
|----|------|------|
| 工作 | **Forgejo Issues** | 谁、做什么、状态、里程碑、内网看板 |
| 知识 | **dder wiki/** | LLM 编译、交叉引用、Obsidian |
| 通道 | **Hermes** | 飞书、Agent、浏览器、API 胶水 |
| 事实 | **dder raw/** | 教材、名著、inbox（只读引用） |

**不部署 GitLab 的原因不变：** 运维与内存成本高；Forgejo 覆盖家庭所需的 80%「GitLab 感」。

### 成本与部署假设（硬件已有）

| 类别 | 估算 | 备注 |
|------|------|------|
| 硬件一次性 | **¥0** | 用户确认已有 |
| 软件授权 | **¥0** | Forgejo、Hermes、dder 均开源/自研 |
| 电费 | **¥10～30/月** | 常开一台内网机 |
| 首年搭建时间 | **1～2 周末** | 含 Forgejo + 飞书 + F1 闭环 |
| 日常运维 | **~30 分钟/月** | 备份、小版本升级、看日志 |
| 可变支出 | **LLM/API** | Cursor 套餐内则近 ¥0；重度 ingest 另计 |

**推荐拓扑（硬件已有）：**

```
常开内网机
├── Docker: Forgejo     → http://git.home（或局域网 IP）
├── 进程: Hermes        → 飞书 WS + Forgejo API + dder CLI
└── 目录: E:\code\dder  → wiki/（Obsidian）+ registry/
```

### Key Technical Decisions

- KTD1. **Issue 主存储 = Forgejo API**；`work/` Markdown 二期可选镜像。
- KTD2. **Forgejo 部署**：Docker Compose 单容器 MVP；数据卷持久化；每周 `forgejo dump` 或卷备份。
- KTD3. **仓库结构**：组织 `family-growth`，仓库 `dder`（git 跟踪 wiki 变更）+ `hermes`（独立仓，可 mirror 到同一 Forgejo）。
- KTD4. **飞书**：长连接 WS，免公网 webhook。
- KTD5. **Hermes 配置**：`DDER_ROOT`、`FORGEJO_URL`、`FORGEJO_TOKEN`、`FEISHU_*`、`AGENT_BACKEND`。
- KTD6. **Issue 编号**：Forgejo 原生 `#12`；飞书消息可引用 `#12` 或完整 URL。
- KTD7. **Agent**：MVP 优先 Cursor 套餐内 / mock；简单建 Issue 不调 LLM。

### High-Level Technical Design

```mermaid
flowchart TB
  subgraph intranet [内网 常开机]
    FJ[Forgejo Docker]
    HM[Hermes]
    DD[dder 目录]
  end
  FS[飞书 IM]
  OBS[Obsidian]
  FS --> HM
  HM --> FJ
  HM --> DD
  FJ -->|Issue URL| FS
  DD --> OBS
  A2[家长浏览器] --> FJ
```

### Assumptions

- **硬件已有**，可常开，能跑 Docker（Windows Docker Desktop 或 NAS Linux 均可）。
- dder 与 Hermes 能访问同一 `DDER_ROOT`（本机路径或 SMB）。
- 飞书自建应用权限可开通。
- 内网 DNS 或 hosts 可解析 Forgejo 主机名（如 `git.home`）。

### Sequencing（最小 MVP 路径）

| 阶段 | 单元 | 时间估 | 产出 |
|------|------|--------|------|
| **0** | U0 Forgejo | 半天 | 内网 Issue 看板可用 |
| **1** | U1 registry + schema | 1 天 | 用户映射契约 |
| **2** | U2 dder CLI | 1 天 | ingest/query/event |
| **3** | U3 Hermes 脚手架 | 0.5 天 | 配置与启动 |
| **4** | U4 飞书 + U5 Forgejo 集成 | 1～2 天 | 消息建 Issue |
| **5** | U7 Agent 闭环 | 1 天 | F1 错题端到端 |
| **6** | U8 文档验收 | 0.5 天 | deploy 文档 + AE1 |

**二期：** U6 远端浏览器、Markdown work 镜像、Lint 自动建 Issue。

---

## Implementation Units

### U0. Forgejo 内网部署（第一期必做）

**Goal:** 在家庭常开机上用 Docker 跑通 Forgejo，创建组织与 dder 仓库。

**Requirements:** R1, AE2

**Dependencies:** 无

**Files:**

- `deploy/forgejo/docker-compose.yml`
- `deploy/forgejo/.env.example`
- `deploy/forgejo/README.md`
- `deploy/forgejo/backup.ps1`

**Approach:**

- 镜像 `codeberg.org/forgejo/forgejo:9`（或当前 stable）
- 端口映射 `3000:3000`；卷 `forgejo-data`
- 初始化：管理员账号、`family-growth` 组织、`dder` 仓库（可 push 现有 dder 内容）
- 标签预设：`person:婵咪`、`person:媛咪`、`domain:school`、`type:mistake`
- 备份：每周复制数据卷或 `forgejo admin dump`

**Test scenarios:**

- Covers AE2. 内网 `http://<lan-ip>:3000` 可登录并创建 Issue。
- 重启容器后 Issue 数据仍在。
- `backup.ps1` 生成可恢复的归档。

**Verification:** 人工 AE2；README 含 Windows Docker 步骤。

---

### U1. dder 主体注册与 schema 扩展

**Goal:** `registry/users.yaml` 统一飞书、Forgejo、wiki 主体；schema 写明 Forgejo 为主工作层。

**Requirements:** R3, R6, AE3

**Dependencies:** U0

**Files:**

- `registry/users.yaml`
- `registry/groups.yaml`
- `schema/schema.md`
- `scripts/lint_wiki.py`

**Approach:**

- 字段：`id`, `display_name`, `wiki_person`, `forgejo_username`, `channels.feishu_open_id`, `roles`, `visibility_default`
- schema 新增：Work OS 章（Forgejo Issue 为主；Markdown `work/` 为可选镜像）
- lint：registry 完整性；不强制本地 `work/issues/` 存在

**Test scenarios:**

- Covers AE3. 样例用户含 `forgejo_username` 与 `feishu_open_id`。
- lint 对未知 wiki_person 报错。

**Verification:** `python scripts/lint_wiki.py` 通过。

---

### U2. dder 事件流与 Ingest CLI 契约

**Goal:** Hermes 稳定调用面；event 含 `forgejo_issue` 字段。

**Requirements:** R5, R7

**Dependencies:** U1

**Files:**

- `wiki/events.jsonl`
- `scripts/wiki_ingest.py`
- `scripts/wiki_query.py`
- `scripts/wiki_event.py`
- `docs/hermes-contract.md`

**Approach:**

- `wiki_event.py` JSONL 字段：`ts`, `actor`, `action`, `forgejo_issue`, `files`, `summary`
- 契约文档增加 `FORGEJO_URL` 引用说明（Issue 链接格式）

**Test scenarios:**

- ingest 错题后 index/log 更新。
- event 行含 `forgejo_issue: 12`。

**Verification:** 三 CLI `--help` 与契约一致；各跑通示例。

---

### U3. Hermes 仓库脚手架

**Goal:** 独立 `hermes/` 项目，配置含 Forgejo。

**Requirements:** R2, R10

**Dependencies:** U2

**Files（`hermes/` 仓库）:**

- `README.md`, `pyproject.toml`, `hermes/config.py`, `hermes/main.py`, `.env.example`, `tests/test_config.py`

**Approach:**

- 依赖：`httpx`（Gitea API）、`lark-oapi` 或 `lark-channel-sdk`、`pydantic`
- 配置项：`DDER_ROOT`, `FORGEJO_URL`, `FORGEJO_TOKEN`, `FORGEJO_REPO`, `FEISHU_*`, `AGENT_BACKEND`
- 浏览器相关依赖标为 optional extra `[browser]`

**Test scenarios:**

- 缺 `FORGEJO_URL` 或 `DDER_ROOT` 启动失败并提示。

**Verification:** `pytest tests/test_config.py` 通过。

---

### U4. Feishu 通道适配器

**Goal:** 收消息、解析主体与意图、回复含 Forgejo 链接。

**Requirements:** R4, F1

**Dependencies:** U3

**Files:**

- `hermes/channels/base.py`, `feishu.py`, `feishu_commands.py`, `tests/test_feishu_commands.py`

**Approach:**

- 解析：`婵咪 错题：…`、`/shared`、`#12`
- 命令：`/issue list`, `/issue show 12`, `/help`
- 卡片字段：Issue 标题、状态、内网 URL、wiki 摘要

**Test scenarios:**

- 单元测试提取 `person=婵咪`, `intent=mistake`。
- 未映射用户提示绑定 registry。

**Verification:** 单测通过；飞书测试群 echo（人工）。

---

### U5. Forgejo API 与编排闭环

**Goal:** Hermes 通过 Gitea API 建/关 Issue，并驱动 dder ingest。

**Requirements:** R6, R7, AE1

**Dependencies:** U0, U4

**Files:**

- `hermes/tools/forgejo.py`
- `hermes/tools/dder_files.py`
- `hermes/orchestrator.py`
- `tests/test_forgejo.py`
- `tests/test_orchestrator.py`

**Approach:**

- API：create issue、add labels、assign、comment、close
- orchestrator：消息 → create issue → `wiki_ingest.py` → comment deliverable → close → 飞书卡片
- Issue body 模板：意图、raw 引用、deliverable wiki 链接

**Test scenarios:**

- Covers AE1. mock Forgejo + fixture dder：Issue closed且 comment 含 mistakes 路径。
- API 失败时 Issue 保持 open 并飞书报错。

**Verification:** 集成测试通过；人工 F1 一次。

---

### U6. 远端浏览器工具（二期）

**Goal:** Playwright CDP 抓取 → `raw/inbox/` → ingest。

**Requirements:** R9（二期）

**Dependencies:** U3

**Status:** **Deferred** — MVP 不阻塞；F2 名著 ingest 先用 `D:\data` 本地路径。

**Files:** `hermes/tools/browser.py`, `tests/test_browser.py`

**Verification:** 二期验收。

---

### U7. Agent 编排与工具注册

**Goal:** Query/Ingest/Lint 走 Agent；建 Issue 可不走 LLM。

**Requirements:** R5

**Dependencies:** U5

**Files:**

- `hermes/agent/runtime.py`, `tools.py`, `prompts/system.md`, `tests/test_agent_tools.py`

**Approach:**

- 工具：`forgejo_create`, `dder_query`, `dder_ingest`, `dder_lint`
- 简单意图（错题关键词）走 orchestrator 硬编码路径，省 token
- 复杂 Query 才调 `AGENT_BACKEND`

**Test scenarios:**

- mock：错题消息不调用 LLM 仍完成 F1。
- Query 调用 `dder_query`。

**Verification:** 单测 + 飞书 F1 人工。

---

### U8. 文档、备份与 MVP 验收

**Goal:** 可复现部署；最小 MVP 清单勾选。

**Requirements:** R1–R8

**Dependencies:** U0–U5, U7

**Files:**

- `deploy/forgejo/README.md`（合并细节）
- `hermes/docs/deploy-windows.md`
- `hermes/docs/feishu-app-setup.md`
- `dder/docs/hermes-integration.md`
- `dder/docs/mvp-checklist.md`
- `dder/进展.md`

**Approach:**

- Hermes Windows 任务计划程序自启
- `mvp-checklist.md` 逐步勾选（见下节）

**Verification:** AE1–AE3 演示；进展.md 更新。

---

## 最小 MVP 清单

`dder/docs/mvp-checklist.md` 内容要点：

- [ ] **U0** 内网 `http://<host>:3000` 打开 Forgejo，创建测试 Issue
- [ ] **U1** `registry/users.yaml` 至少婵咪、媛咪、一名家长、hermes-agent
- [ ] **U2** `wiki_ingest.py` 跑通样例错题
- [ ] **U3–U4** Hermes 启动，飞书发「ping」收到回复
- [ ] **U5** 飞书发「婵咪 错题：测试」→ Forgejo 出现 Issue → 关闭 → wiki 有更新
- [ ] **U7** 飞书收到含 Issue 链接与摘要的卡片
- [ ] **备份** 跑过一次 `deploy/forgejo/backup.ps1`
- [ ] **二期** 浏览器 ingest（明确标为未做）

---

## Verification Contract

| 检查 | 命令 / 动作 |
|------|-------------|
| Forgejo | 内网 Web 登录；API `GET /api/v1/repos/family-growth/dder/issues` |
| dder lint | `python scripts/lint_wiki.py` |
| dder CLI | `python scripts/wiki_ingest.py --help` |
| hermes | `pytest` |
| E2E | 飞书 F1 错题闭环（AE1） |
| 备份 | `deploy/forgejo/backup.ps1` 产出归档 |
| 隐私 | 飞书卡片无成绩 raw 路径 |

---

## Definition of Done

**第一期 MVP（硬件已有路径）：**

- [ ] Forgejo Docker 内网可访问，dder 仓库已创建
- [ ] registry 映射飞书 ↔ Forgejo ↔ wiki person
- [ ] Hermes 飞书收消息 + Forgejo 建/关 Issue
- [ ] 错题 F1 端到端：Issue → wiki → 飞书确认
- [ ] `events.jsonl` 含 `forgejo_issue`
- [ ] `mvp-checklist.md` 全部勾选
- [ ] 备份与部署文档齐全

**明确不在第一期 DoD：**

- [ ] 远端浏览器（U6）
- [ ] Markdown `work/` 双向同步

---

## System-Wide Impact

| 受影响方 | 影响 |
|----------|------|
| 家长 | 内网 Forgejo 浏览器看板 + 飞书入口 |
| 婵咪/媛咪 | 飞书为主入口；Obsidian 仍读 wiki |
| 运维 | 多一个 Docker 容器；需月备份 |

---

## Risks & Dependencies

| 风险 | 缓解 |
|------|------|
| Windows Docker 资源 | Forgejo 限 512MB～1GB；与 Hermes 同机足够 |
| 内网-only 外网不可达 | 符合设计；飞书走 Hermes 出站 |
| Forgejo 与 wiki 脱节 | 关 Issue 前必须有 wiki 链接 comment |
| LLM 成本 | 错题路径不调 LLM；仅 Query 用 Agent |
| 单点故障 | 卷备份 + dder git push 到 Forgejo |

---

## Open Questions

| ID | 问题 | 阻塞？ |
|----|------|--------|
| OQ1 | Forgejo 跑在 Windows Docker 还是 NAS Linux？ | 否 — U0 README 写双方案 |
| OQ2 | Agent 后端 Cursor 套餐 vs mock？ | 否 — MVP 错题可不经过 LLM |
| OQ3 | dder git 是否 monorepo 含 wiki 全量？ | 否 — 建议 wiki 入仓便于 MR 历史 |

---

## Sources & Research

- 对话：第一性原理四本体、Forgejo 内网方案、硬件已有、成本评估
- 计划前一版：`docs/plans/2026-07-11-001-feat-hermes-agent-platform-plan.md`
- 现有：`schema/schema.md`、`AGENTS.md`
- 外部：Forgejo Docker 文档、Feishu 长连接 SDK、Gitea API v1（Forgejo 兼容）

---

## Appendix

### 目录增量（dder）

```
deploy/forgejo/
registry/
docs/hermes-contract.md
docs/mvp-checklist.md
docs/hermes-integration.md
scripts/wiki_ingest.py
scripts/wiki_query.py
scripts/wiki_event.py
wiki/events.jsonl
```

### hermes 仓库（与 dder 平级，可托管在同一 Forgejo）

```
hermes/
├── hermes/
│   ├── channels/
│   ├── tools/forgejo.py
│   ├── agent/
│   └── orchestrator.py
├── tests/
└── docs/
```
