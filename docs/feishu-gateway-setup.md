# 飞书 Gateway 端到端指南

> 前置：9Router 已运行，Hermes 模型已在 9Router Dashboard → CLI Tools → Hermes Agent → Apply 配置完成。  
> 官方文档：[Feishu / Lark](https://hermes-agent.nousresearch.com/docs/user-guide/messaging/feishu)

---

## 当前状态（自动检查项）

| 项 | 期望 |
|---|---|
| Hermes | `hermes --version` → v0.18.x |
| 9Router API | `curl http://127.0.0.1:20128/v1/models` 有 JSON |
| 模型对话 | `hermes -z "收到"` 有回复 |
| `dder-wiki` skill | `~/.hermes/skills/dder-wiki` → dder 目录 |
| 飞书凭据 | `~/.hermes/.env` 含 `FEISHU_APP_ID` 等 |
| Gateway | `hermes gateway status` → running |

---

## 第一步：飞书应用（需你在 WSL 终端操作）

在 **WSL Ubuntu** 打开终端，执行：

```bash
export PATH="$HOME/.local/bin:$HOME/.hermes/bin:$PATH"
hermes gateway setup
```

1. 选择 **Feishu / Lark**
2. 推荐 **扫码创建**（手机飞书 App 扫终端二维码）— 自动创建机器人并写入权限
3. 若扫码不可用，选手动：在 [飞书开放平台](https://open.feishu.cn/) 创建应用，复制 App ID / App Secret 填入

向导完成后，检查：

```bash
grep FEISHU ~/.hermes/.env | cut -d= -f1
# 应看到 FEISHU_APP_ID、FEISHU_APP_SECRET、FEISHU_CONNECTION_MODE 等
```

### 权限（手动创建时必查）

在开放平台 → 权限管理，至少开通：

- `im:message`
- `im:message:send_as_bot`
- `im:resource`
- `im:chat` / `im:chat:readonly`
- `im.message.receive_v1`（事件订阅）

**发布版本**：权限改完后要在「版本管理与发布」发布新版本，企业应用可能需管理员审批。

### 连接模式

保持 **WebSocket**（`FEISHU_CONNECTION_MODE=websocket`），无需公网 IP。

---

## 第二步：启动 Gateway

### 方式 A：前台（调试）

```bash
bash /mnt/e/code/dder/scripts/start-hermes-gateway.sh
```

或：

```bash
export PATH="$HOME/.local/bin:$HOME/.hermes/bin:$PATH"
cd /mnt/e/code/dder
hermes gateway run
```

### 方式 B：tmux 常驻（推荐）

```bash
export PATH="$HOME/.local/bin:$HOME/.hermes/bin:$PATH"
tmux new -s hermes-gateway
cd /mnt/e/code/dder
hermes gateway run
# Ctrl+B 然后 D 脱离；恢复：tmux attach -t hermes-gateway
```

### 方式 C：后台

```bash
mkdir -p ~/.hermes/logs
nohup bash -lc 'export PATH="$HOME/.local/bin:$HOME/.hermes/bin:$PATH"; cd /mnt/e/code/dder && hermes gateway run' \
  > ~/.hermes/logs/gateway.log 2>&1 &
hermes gateway status
```

---

## 第三步：连通性测试

1. 飞书搜索你的机器人，**单聊**发：`ping`
2. 应在 30 秒内收到回复
3. 若在群里测，需 **@机器人**

日志：

```bash
tail -f ~/.hermes/logs/gateway.log
# 或前台运行时直接看终端输出
```

---

## 第四步：获取飞书 open_id 并写入 registry

Gateway 收到你的第一条消息后，日志里会出现发送者的 `open_id`（形如 `ou_xxxxxxxx`）。

查找：

```bash
grep -i open_id ~/.hermes/logs/gateway.log | tail -5
```

在 Windows 或 WSL 更新 `registry/users.yaml`（把测试账号的 open_id 填到对应用户）：

```bash
# WSL 示例：家长账号测试
python3 /mnt/e/code/dder/scripts/set_feishu_open_id.py --user parent --open-id ou_xxxxxxxx
```

或手改 YAML：

```yaml
channels:
  feishu_open_id: "ou_xxxxxxxx"
```

---

## 第五步：F1 端到端验收（路径 A · 错题）

在飞书单聊或 @ 机器人发：

```
婵咪 错题：测试因式分解
```

期望结果：

| 检查项 | 路径 |
|---|---|
| 错题页更新 | `wiki/people/婵咪/mistakes/math.md` |
| 日志 | `wiki/log.md` 有当日条目 |
| 审计 | `wiki/events.jsonl` 有新行 |
| 飞书回复 | 一句话摘要（无成绩 raw 路径） |

本地复核：

```powershell
cd E:\code\dder
C:\src\depot_tools\python3.bat scripts\lint_wiki.py
```

若 Agent 未自动跑脚本，可在 Gateway 日志里看是否加载了 `dder-wiki` skill；必要时在飞书再发：

```
请按 dder-wiki skill 把刚才的错题入库
```

---

## 常见问题

| 现象 | 处理 |
|---|---|
| Gateway 起不来 | `hermes doctor`；确认 `websockets` 在 Hermes venv 内（`~/.hermes/hermes-agent/venv/bin/python -c "import websockets"`） |
| 飞书无回复 | 应用是否已发布；事件 `im.message.receive_v1` 是否订阅；WebSocket 模式是否选中 |
| `Unknown command /shared` | **正常** — `/` 开头是 Hermes 内置命令（`/new`、`/commands`）。dder 的 `/shared` 仅文档约定，飞书请发普通文字 |
| 日志里 `p2p_chat_create` / `processor not found` | **可忽略** — 首次打开与机器人的单聊时飞书会发此事件，Hermes 未注册处理器，不影响收消息 |
| `tools.registry` 一堆 WARNING | **正常** — 未装浏览器等可选工具时的提示，Gateway 对话不受影响 |
| 群里不回复 | 必须 @机器人；检查 `FEISHU_REQUIRE_MENTION` |
| 模型超时 | 确认 9Router 在跑：`curl http://127.0.0.1:20128/v1/models` |
| 错题未入库 | 确认 `terminal.cwd` 为 `/mnt/e/code/dder`；`platform_toolsets.feishu` 含 `hermes-feishu`；改后**重启 Gateway** |

---

## 完成后勾选

见 [mvp-checklist.md](mvp-checklist.md)：

- [ ] `hermes gateway setup` 完成
- [ ] 飞书 `ping` 有回复
- [ ] `registry/users.yaml` 已填 open_id
- [ ] F1 错题闭环通过
