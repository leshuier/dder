# 成长 Wiki（dder）

**婵咪 / 媛咪** 双人共用的本地成长知识库。Obsidian 打开 `wiki/` 目录。

## 快速开始

1. Obsidian 打开 `E:\code\dder\wiki`
2. 总方案：[docs/方案-总览.md](docs/方案-总览.md) · MVP：[docs/mvp-checklist.md](docs/mvp-checklist.md)
3. 内网 Forgejo：`deploy/forgejo/README.md`
4. 跟 Agent / 飞书：`婵咪 错题：…`（经 Hermes，见 `E:\code\hermes`）

## 三层结构

```
raw/              外部资料只读 + catalog（不复制 PDF）
schema/           Wiki 操作系统（schema.md）
wiki/
  people/         婵咪、媛咪 · 画像、错题、成绩
  domains/        8 大生活域 + 01-school（教材、sources、reading）
  index.md        总索引
  log.md          时间线
  _archive/       已停用（微信 demo 等）
```

## 资料源

| 路径 | 内容 |
|------|------|
| `E:\code\ubuntu-dd\ChinaTextbook\初中` | 初中教材 PDF |
| `E:\code\点豆资料` | 学校、成绩（本地隐私） |
| `D:\data` | 名著沉浸式导读 |

**版本**：英语 **外研版-new**；语文/历史/道法 **统编**；其余主科 **人教**。

## 常用命令

```powershell
cd E:\code\dder
C:\src\depot_tools\python3.bat scripts\catalog_textbooks.py
C:\src\depot_tools\python3.bat scripts\catalog_supplementary.py
C:\src\depot_tools\python3.bat scripts\search_wiki.py "简爱"
C:\src\depot_tools\python3.bat scripts\lint_wiki.py
```

## Agent 协作

- 入口：[AGENTS.md](AGENTS.md)
- 规约：[schema/schema.md](schema/schema.md)
- 学校指令：[wiki/domains/01-school/GUIDE-interaction.md](wiki/domains/01-school/GUIDE-interaction.md)

## 趣味页

[playground/growth-gacha.html](playground/growth-gacha.html) — 成长扭蛋机

## 方法论

[llm-wiki.md](llm-wiki.md)
