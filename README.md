# 成长 Wiki（dder）

**婵咪 / 媛咪** 双人共用的本地成长知识库 + 追加式 Memory 事件。  
Obsidian 打开 `wiki/`；事件真相源为 `memory/events.jsonl`。

仓库：https://github.com/leshuier/dder  
本机示例根目录：`/home/beta/code/dder`（也可用环境变量 `DDER_ROOT`）。

## 快速开始

1. Obsidian 打开 `$DDER_ROOT/wiki`
2. 边界说明：[docs/ADR-001-memory-vs-knowledge.md](docs/ADR-001-memory-vs-knowledge.md)
3. 总方案：[docs/方案-总览.md](docs/方案-总览.md) · MVP：[docs/mvp-checklist.md](docs/mvp-checklist.md)
4. 内网 Forgejo（**可选**）：`deploy/forgejo/README.md`
5. 跟 Agent / 飞书：`婵咪 错题：…`（经 Hermes）

## 三层真相源

```
memory/           Memory SoT — events.jsonl（追加式成长事件）
raw/              外部资料只读 + catalog
schema/           Wiki / Memory 操作系统
registry/         主体注册（users.yaml）
wiki/             Knowledge SoT — 合成 Wiki（Obsidian）
  people/         婵咪、媛咪 · 画像、错题合成页、成绩
  domains/        生活域 + 01-school
  log.md          人读时间线
```

Forgejo Issue = 可选工单，**不是**记忆事实源。

## 资料源（本机路径按环境调整）

| 典型路径 | 内容 |
|------|------|
| 初中教材 PDF | ChinaTextbook 等 |
| 点豆资料 | 学校、成绩（本地隐私，勿提交） |

**版本**：英语 **外研版-new**；语文/历史/道法 **统编**；其余主科 **人教**。

## 相关仓库与上下文

| 仓库 / 路径 | 用途 |
|------|------|
| `../work-family`（本机 `/home/test/code/work-family`） | 个人资料 / 教材 / 方案总库；乐园总宗旨见 `docs/dder-games-mission.md`，各馆方案见 `docs/plans/`，教材图谱在 `jiaocai-wiki/` |
| `playground/dder-games/` | 婵咪媛咪乐园静态小游戏（独立仓 `leshuier/dder-games`），push 即发布 |

- 分工：**work-family = 原始资料/教材/规划**；**dder = Knowledge SoT + Memory**；**dder-games = 互动游戏实现**
- 改游戏或新增专题前，先对齐 `work-family/docs/dder-games-mission.md` 的专题清单与成功标准

## 常用命令

```bash
cd "$DDER_ROOT"   # 例：/home/beta/code/dder
python3 scripts/catalog_textbooks.py
python3 scripts/search_wiki.py "简爱"
python3 scripts/lint_wiki.py
python3 scripts/mistake_pipeline.py --actor hermes --person 婵咪 --subject 数学 --text "移项漏变号"
```

## Agent 协作

- 入口：[AGENTS.md](AGENTS.md)
- 规约：[schema/schema.md](schema/schema.md)
- 学校指令：[wiki/domains/01-school/GUIDE-interaction.md](wiki/domains/01-school/GUIDE-interaction.md)

## 趣味页

[playground/growth-gacha.html](playground/growth-gacha.html) — 成长扭蛋机

## 方法论

[llm-wiki.md](llm-wiki.md)（Knowledge 层）；Memory 见 ADR-001。
