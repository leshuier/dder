# Hermes Gateway 配置片段（WSL 内 ~/.hermes/config.yaml）

飞书 F1 错题入库需要 Gateway 在 dder 工作区运行，并启用完整飞书工具集。

```yaml
terminal:
  cwd: /mnt/e/code/dder

platform_toolsets:
  feishu:
    - hermes-feishu
```

同时在 `~/.hermes/.env` 建议设置：

```bash
# 已弃用：请只用 config.yaml 的 terminal.cwd
# MESSAGING_CWD=/mnt/e/code/dder
```

修改 `~/.hermes/config.yaml` 后**重启 Gateway**（配置不会热加载）。

错题入库须用 **`scripts/mistake_pipeline.py`**（一条命令：Forgejo Issue + wiki + events），勿只跑 `wiki_ingest.py`。

建议先发 `/new` 清空旧会话（避免之前「找不到仓库」的上下文干扰），再发 F1 测试消息。

```bash
# 前台运行时 Ctrl+C 停止，再：
bash /mnt/e/code/dder/scripts/start-hermes-gateway.sh
```

验证 cwd：飞书发消息后，Gateway 日志或 Agent 回复中工作目录应为 dder。
