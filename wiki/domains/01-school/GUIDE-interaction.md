# 与 AI 协作 — 快捷指令

> 适配 **成长 Wiki**（`E:\code\dder\wiki`）。Cursor Agent 可直接改文件，无需手动复制。

## 全局指令

**双人库：句首写名字** `婵咪` 或 `媛咪`（共享内容写 `/shared`）

| 输入 | 行为 |
|------|------|
| `婵咪 错题：…` | → `people/婵咪/mistakes/` |
| `媛咪 知识点：…` | → 该人 subjects / topics |
| `婵咪 /周复盘` | 只更新婵咪的 portrait + log |
| `/shared 名著…` | → `domains/01-school/reading/` |
| `练习：【爱好/技能】` | 写入 hobbies/creativity |
| `习惯：【】` | 更新 habits-radar |
| `感受：【】` | 写入 08-inner（可选） |
| `/问 【问题】` | 读 index + portrait + 相关域后回答 |
| `/周复盘` | 更新 portrait + log + 各领域摘要 |
| `/月报` | 综合报告 + values-goals |
| `/复习 【科】 【主题】` | 从错题+教材出题 |
| `看答案` / `我还是不会` | 在仅提示模式下给出分步解答 |

## 错题格式

```markdown
=== 错题分析 ===
题目：
卡点：
思路提示：（先不给完整答案）
分步解答：（请求「看答案」后补充）
同类题建议：
```

## 知识点格式

```markdown
=== 知识点拆解 ===
概念：
关键点：
记忆口诀/类比：
例题：
```

## 查询流程（Agent 版）

1. 读 `wiki/index.md` → `portrait/overview.md`
2. 读相关 domain / subject / mistakes
3. 需要时读 `raw/catalog/` 或教材 PDF 路径
4. 有价值的结果沉淀到 `wiki/queries/`

## 语气

亲切、鼓励；信息不足时追问，不瞎猜。

## 原方案

详见项目根目录 [[../../../../chat-deepseek.txt]]。
