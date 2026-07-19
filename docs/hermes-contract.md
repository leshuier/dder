# Hermes ↔ dder 契约

Hermes 独立仓库通过本契约操作 dder，**不直接散落改 wiki 规则**（复杂 ingest 仍遵循 `schema/schema.md`）。

Memory / Knowledge 边界见 [ADR-001-memory-vs-knowledge.md](ADR-001-memory-vs-knowledge.md)。

## 环境变量

| 变量 | 说明 | 示例 |
|------|------|------|
| `DDER_ROOT` | dder 根目录 | `/home/beta/code/dder` |
| `DDER_FORGEJO` | `1` 时错题路径启用 Forgejo（默认关） | `1` |
| `FORGEJO_URL` | 内网 Forgejo | `http://127.0.0.1:3000` |
| `FORGEJO_REPO` | Issue 仓库 | `family-growth/dder` |
| `FORGEJO_TOKEN` | API Token | `gitea_...` |

## CLI（Hermes 调用）

均在 `DDER_ROOT` 下执行：

```bash
# 错题：Memory 事件 → wiki 合成（默认无 Forgejo）
python3 scripts/mistake_pipeline.py --actor hermes --person 婵咪 --subject 数学 --text "题目与困惑"

# 可选工单
python3 scripts/mistake_pipeline.py --forgejo --actor hermes --person 婵咪 --subject 数学 --text "…"

python3 scripts/wiki_query.py "简爱"
python3 scripts/memory_event.py --person-id chanmi --kind observation --summary "晚间阅读" --actor hermes
python3 scripts/lint_wiki.py
```

### mistake_pipeline.py 输出（stdout JSON）

```json
{
  "ok": true,
  "person": "婵咪",
  "person_id": "chanmi",
  "memory_id": "urn:dder:memory:evt-…",
  "wiki": "wiki/people/婵咪/mistakes/math.md",
  "forgejo_issue": null,
  "reply": "已入库！…"
}
```

## 路径 A 消息格式（固定工序）

| 模式 | 示例 | intent |
|------|------|--------|
| 错题 | `婵咪 错题：…` | `mistake` → Memory + wiki |
| 共享 ingest | `/shared 简爱考试要点` | `encyclopedia_pipeline --kind reading` |
| 百科/知识点 | `百科 因式分解：…` | `encyclopedia_pipeline --kind concept` |
| Query | `媛咪 数学薄弱点` | `query`（路径 B） |

人名必须在 `registry/users.yaml` 的 `wiki_person` 或句首匹配婵咪/媛咪。

Agent **自己**跑 `mistake_pipeline.py`，勿让用户执行命令。  
`--text` 禁止占位（`?` / `…` / 空）；正文为空时只追问一次摘要。

## 本地冒烟（无飞书 Gateway）

```bash
bash scripts/install-hermes-dder-skill.sh
bash scripts/run-feishu-path-smoke.sh
python3 scripts/archive_memory_noise.py   # 归档 simulation / legacy-test
```

## Forgejo Issue（可选）

- 标题：`[{person}] {intent} — {摘要前 40 字}`
- 标签：`person:婵咪`、`type:mistake`、`domain:school`
- 关闭前 comment 含 wiki 路径 + `memory_id`
- Issue 号可写入 Memory 事件的 `forgejo_issue`（启用 Forgejo 时）

## 飞书回复卡片（最小字段）

- wiki 一句话摘要 + `memory_id`
- 若启用 Forgejo：Issue 链接
- 无成绩路径、无点豆绝对路径
