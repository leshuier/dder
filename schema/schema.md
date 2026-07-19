# Wiki Schema — 成长知识库维护指南

> Agent 执行 Ingest / Query / Lint 时，**以本文档为准**。  
> 项目根：`E:\code\dder`

---

## 一、三层架构 + 编排

| 层 | 路径 | 谁写 | 说明 |
|---|---|---|---|
| **Raw** | `raw/` | 人类 / 扫描脚本 | 外部资料只读引用 + catalog |
| **Wiki** | `wiki/` | Agent / Hermes CLI | 结构化知识、画像、错题 |
| **Schema** | `schema/` | 人类 + Agent | 本文件 + `AGENTS.md` |
| **Work** | **Forgejo**（内网） | 人类 + Hermes | Issue/Milestone — **工作真相源** |
| **编排** | **Hermes**（`E:\code\hermes`） | 进程 | 飞书、Forgejo API、dder CLI |

详见 `docs/方案-总览.md`、`docs/hermes-contract.md`。

---

## 二、目录结构

```
E:\code\dder\
├── raw/
│   ├── sources.manifest.json    # 三处资料源 + 出版社规则
│   └── catalog/
│       ├── textbooks.json
│       └── supplementary.json
├── registry/                    # 主体：飞书 ↔ Forgejo ↔ wiki person
│   ├── users.yaml
│   └── groups.yaml
├── deploy/forgejo/              # 内网 Issue 看板
├── docs/方案-总览.md
│   ├── index.md                 # 内容索引（每次 ingest 必更新）
│   ├── log.md                   # 追加式日志
│   ├── overview.md              # 全局概览
│   ├── people/                  # 【双人个人区】
│   │   ├── README.md
│   │   ├── 婵咪/
│   │   │   ├── portrait/        # 画像
│   │   │   ├── mistakes/        # 错题（唯一路径）
│   │   │   └── achievements.md
│   │   └── 媛咪/
│   ├── domains/
│   │   ├── 01-school/           # 【共享学校域】
│   │   │   ├── sources/         # 资料摘要（名著、单元、讲义）
│   │   │   ├── concepts/        # 知识点
│   │   │   ├── summaries/       # 周复盘、月报
│   │   │   ├── reading/         # 名著 Wiki 摘要页
│   │   │   ├── subjects/        # 分科导航
│   │   │   └── textbooks-catalog.md
│   │   └── 02-health … 09-meta/
│   ├── projects/
│   ├── queries/
│   └── _archive/                # 已停用（微信 demo 等）
└── scripts/
```

---

## 三、双人规则

| 范围 | 路径 | 规则 |
|------|------|------|
| 共享 | `domains/01-school/sources|subjects|reading` | 可注明 `contributors: [婵咪, 媛咪]` |
| 个人 | `people/{婵咪\|媛咪}/` | **必填** `person` frontmatter |
| 指令 | 句首写名字 | `婵咪 错题：…`；共享用 `/shared` |

**错题唯一路径：** `people/{名字}/mistakes/`（禁止写入 `domains/01-school/mistakes/`）

---

## 四、页面类型与 Frontmatter

### 通用字段

```yaml
---
title: "页面标题"
type: source | concept | practice | summary | portrait | catalog | project | query
domain: school | health | habits | hobbies | creativity | home-life | social | inner | meta
person: 婵咪 | 媛咪          # 个人页必填；共享页省略
tags: []
confidence: 体验 | 练习中 | 已验证 | 需更新
created: YYYY-MM-DD
updated: YYYY-MM-DD
related: []
sources: []
---
```

### 五类成长页面

| 类型 | 目录 | 用途 |
|------|------|------|
| **source** | `domains/01-school/sources/` | 某本书/某次课/某份 raw 的摘要 |
| **concept** | `domains/01-school/concepts/` 或 `subjects/` | 知识点（因式分解、Unit 3） |
| **practice** | `people/*/mistakes/` | 错题、练习记录 |
| **summary** | `domains/01-school/summaries/` 或 `queries/` | 周复盘、月报、问答沉淀 |
| **portrait** | `people/*/portrait/` | 画像 |

模板见各目录 `_template.md`。

---

## 五、工作流

### A. Ingest（9 步 checklist）

1. **阅读** raw 或用户输入；未指定人则**追问**婵咪/媛咪
2. （可选）确认侧重点
3. **创建** `sources/` 摘要页（若有原始资料）
4. **更新** `concepts/` 或 `subjects/`
5. **更新** `people/{人}/mistakes/` 或 portrait
6. **更新** `reading/`（名著）或 `achievements/`（成绩）
7. **更新** `wiki/index.md`
8. **追加** `wiki/log.md`（含 person、更新文件列表）
9. 单次可触达 5–15 页

### B. Query

1. 读 `index.md` → `people/{人}/portrait/overview.md`
2. 读相关页；需要时读 `raw/catalog/`
3. 合成回答并引用
4. 有价值 → 沉淀 `queries/` 或 `summaries/`

### C. Lint

1. 矛盾（同人/跨页）
2. 过时（`confidence: 需更新`）
3. 孤儿页（index 无、无入链）
4. 缺失（重要科目无 concept）
5. 弱交叉引用
6. 跑 `scripts/lint_wiki.py`

---

## 六、命名约定

- 文件名：小写英文或拼音 + 连字符；中文标题放 `title`
- 日期：`YYYY-MM-DD`
- 标签：`#person/婵咪` 建议写入个人页 tags
- Obsidian：`[[wikilink]]` 用标题或相对路径

---

## 七、资料源

见 `raw/sources.manifest.json`：

- 教材：`E:\code\ubuntu-dd\ChinaTextbook\初中`（英语 **外研版-new**，语史政 **统编**，其余 **人教**）
- 点豆：`E:\code\点豆资料`
- 阅读：`D:\data`

更新 catalog：`python scripts/catalog_textbooks.py`

---

## 八、日志格式

```markdown
## [YYYY-MM-DD] ingest | 婵咪 | 数学错题-因式分解
- raw: （用户输入 / raw 路径）
- 更新: people/婵咪/mistakes/math.md, growth-edges, index
```

---

## 九、Obsidian

- Vault 根目录：`E:\code\dder\wiki`
- 启用 Properties、Graph、Templates
- 可选 Dataview 按 `person`、`type` 查询
