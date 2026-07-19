# ADR-001：Memory vs Knowledge（dder SoT 边界）

状态：Accepted  
日期：2026-07-19  
关联：UCA-200 MemoryEvent · UCA providers/dder

## 背景

初期 dder 把「错题入库、Wiki 合成、Forgejo 工单、审计日志」绑在一条路径上，导致：

- 无法区分 **已发生事实（Memory）** 与 **合成知识（Knowledge）**
- `wiki/events.jsonl` 记的是 ops（谁跑了 ingest），不是语义记忆
- 对接 UCA Family/Memory Provider 时缺少稳定、可引用的事件 id

## 决策

dder 仓库内明确三层真相源：

| 层 | 路径 | 角色 |
|----|------|------|
| **Memory SoT** | `memory/events.jsonl` | 追加式成长事件（错题/观察/成就）；可投影为 UCA `MemoryEvent` |
| **Knowledge SoT** | `wiki/` | LLM Wiki 合成（画像、错题汇总页、概念、名著）；由 Memory/raw 驱动 |
| **Work（可选）** | Forgejo Issues | 工单看板；**不是**记忆事实源；默认不进错题关键路径 |

错题路径：**先 append Memory 事件，再更新** `wiki/people/{人}/mistakes/{科}.md` **合成页（含事件 id 锚点）**。Forgejo 仅在 `--forgejo` / `DDER_FORGEJO=1` 且配置 Token 时启用。

Identity：`registry/users.yaml` 的 `id`（如 `chanmi`）映射 UCA URN `urn:uca:dder:identity:{id}`。

## 不做

- 不把 8 生活域一次性「UCA 化」
- 不把 wiki/业务库镜像进 UCA
- 不把 dder 改成 HTTP 服务（Hermes CLI / 进程内 Adapter 即可）

## 后果

- 旧 `wiki/events.jsonl` 保留为 **ops audit**（可选继续写），语义记忆以 `memory/events.jsonl` 为准
- 历史 mistakes Markdown 经迁移脚本尽力抽出事件；联调噪声标 `simulation` / `legacy-test`
