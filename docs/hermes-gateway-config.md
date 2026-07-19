# Hermes Gateway 配置片段（~/.hermes/config.yaml）

飞书错题入库需要 Gateway 的 **terminal cwd = dder 根目录**，并加载 `dder-wiki` skill。

```yaml
terminal:
  cwd: /home/beta/code/dder   # 绝对路径；勿用 "."（会落在 hermes-agent 安装目录）
```

```bash
# 安装 / 刷新 skill
bash /home/beta/code/dder/scripts/install-hermes-dder-skill.sh

# 改 config 后必须重启（不热加载）
systemctl --user restart hermes-gateway.service
```

错题用 **`scripts/mistake_pipeline.py`**（Memory → wiki；Forgejo 默认关）。

建议先发 `/new` 清空旧会话，再发：`婵咪 数学 错题：移项漏变号`  
（「错题：」后必须有摘要；Agent 会自己跑 pipeline，无需你执行脚本。）

本机无 Gateway 冒烟：

```bash
bash /home/beta/code/dder/scripts/run-feishu-path-smoke.sh
```
