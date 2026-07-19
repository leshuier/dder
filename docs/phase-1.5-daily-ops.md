# Phase 1.5 · 日常运行

> MVP（F1 错题闭环）已完成。本阶段：稳定运行 + 扩展 Query。

## 每日检查（可选）

```bash
# WSL 内
bash /mnt/e/code/dder/scripts/start-9router-bg.sh   # 9Router 未跑时先启
hermes gateway status          # 应在跑
curl -s http://127.0.0.1:20128/v1/models | head -c 80   # 9Router
```

## Gateway 常驻（推荐）

**方式 A — 后台（无需 tmux）**

```bash
bash /mnt/e/code/dder/scripts/start-hermes-gateway-bg.sh
tail -f ~/.hermes/logs/gateway.log
```

**方式 B — tmux**（需 `sudo apt install tmux`）

```bash
bash /mnt/e/code/dder/scripts/start-hermes-gateway-tmux.sh
tmux attach -t hermes-gateway
```

重启（改 config 后）：

```bash
pkill -f 'hermes gateway run'
bash /mnt/e/code/dder/scripts/start-hermes-gateway-bg.sh
```

## 飞书怎么用

| 场景 | 示例（普通文字，除 /new 外不要加 /） |
|------|--------------------------------------|
| 错题 | `婵咪 数学 错题：因式分解算错符号` |
| 查 wiki | `查询 wiki：简爱` |
| 个人 | `媛咪 数学薄弱点` |
| 新会话 | `/new` |

## F3 验收（路径 B）

飞书发：`查询 wiki：简爱` 或 `媛咪 数学薄弱点`

期望：Agent 跑 `wiki_query.py`，读命中页，飞书 3～8 句摘要。

## Obsidian

Windows 打开库：`E:\code\dder\wiki`（或整个 `E:\code\dder`）

重点目录：

- `people/婵咪/`、`people/媛咪/` — 个人成长
- `domains/01-school/` — 共享教材名著

## 下一步里程碑

1. F3 Query 飞书验收
2. 婵咪/媛咪真实错题积累一周
3. （有 Docker）Forgejo + Issue 卡片
