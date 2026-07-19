# Hermes ↔ dder 契约

Hermes 独立仓库通过本契约操作 dder，**不直接散落改 wiki 规则**（复杂 ingest 仍遵循 `schema/schema.md`）。

## 环境变量

| 变量 | 说明 | 示例 |
|------|------|------|
| `DDER_ROOT` | dder 根目录 | `E:\code\dder` |
| `FORGEJO_URL` | 内网 Forgejo | `http://127.0.0.1:3000` |
| `FORGEJO_REPO` | Issue 仓库 | `family-growth/dder` |
| `FORGEJO_TOKEN` | API Token | `gitea_...` |

## CLI（Hermes 调用）

均在 `DDER_ROOT` 下执行：

```powershell
python scripts/wiki_ingest.py --actor hermes --person 婵咪 --intent mistake --subject math --text "题目与困惑"
python scripts/wiki_query.py "简爱"
python scripts/wiki_event.py --actor hermes --action ingest --forgejo-issue 12 --files "people/婵咪/mistakes/math.md"
python scripts/lint_wiki.py
```

### wiki_ingest.py 输出（stdout JSON）

```json
{
  "ok": true,
  "person": "婵咪",
  "intent": "mistake",
  "files": ["wiki/people/婵咪/mistakes/math.md", "wiki/log.md", "wiki/index.md"]
}
```

## 路径 A 消息格式（固定工序）

| 模式 | 示例 | intent |
|------|------|--------|
| 错题 | `婵咪 错题：…` | `mistake` |
| 共享 ingest | `/shared 简爱考试要点` | `ingest_shared` → `encyclopedia_pipeline --kind reading` |
| 百科/知识点 | `百科 因式分解：…` / `媛咪 知识点：…` | `encyclopedia_pipeline --kind concept` |
| Query | `媛咪 数学薄弱点` | `query`（走路径 B） |

人名必须在 `registry/users.yaml` 的 `wiki_person` 或句首匹配婵咪/媛咪。

## Forgejo Issue 约定

- 标题：`[{person}] {intent} — {摘要前 40 字}`
- 标签：`person:婵咪`、`type:mistake`、`domain:school`
- 关闭前 comment 必须含 wiki 相对路径链接
- Issue 号写入 `wiki/events.jsonl` 的 `forgejo_issue`

## 飞书回复卡片（最小字段）

- Issue 标题、状态、`{FORGEJO_URL}/{owner}/{repo}/issues/{n}`
- wiki 一句话摘要（无成绩路径、无点豆绝对路径）
