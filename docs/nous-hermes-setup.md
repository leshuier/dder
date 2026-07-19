# Nous Hermes Agent × dder 对接指南

> 官方仓库：[NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent)  
> 中文文档：[hermes-agent.nousresearch.com/docs/zh-Hans](https://hermes-agent.nousresearch.com/docs/zh-Hans/)

---

## 1. 安装 Hermes（WSL2）

```bash
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash -s -- --non-interactive --skip-setup --skip-browser
export PATH="$HOME/.hermes/bin:$PATH"
```

---

## 2. 模型路由：9Router（推荐，在 9Router 里配）

**不在 Hermes 里手填 OpenRouter。** 用 [9Router](https://github.com/decolua/9router) 作本地 OpenAI 兼容网关，在 **9Router 控制台** 一键写入 Hermes 配置。

### 2.1 启动 9Router

Windows 或 WSL 均可（Hermes 在 WSL 时，9Router 也建议跑在 WSL，避免跨网络）：

```bash
npm install -g 9router
9router
# 控制台: http://127.0.0.1:20128/dashboard
# API:     http://127.0.0.1:20128/v1
```

先在 **Providers** 里连接至少一个模型源（Kiro 免费、Codex OAuth、GLM 等）。

### 2.2 在 9Router 里配置 Hermes（一键 Apply）

```
Dashboard → CLI Tools → Hermes Agent → 选 Model / Combo → Apply
```

9Router 会自动写入 WSL 里的 `~/.hermes/config.yaml`（类似 OpenClaw 的 Apply 流程）。

**建议：**

- 地址用 **`127.0.0.1`**，不要用 `localhost`（避免 IPv6 解析问题）
- API Key 从 9Router 控制台 **复制**，不要自造
- 模型名用 9Router 前缀，例如 `kr/claude-sonnet-4.5`、`cx/gpt-5.4`

### 2.3 验证

```bash
export PATH="$HOME/.hermes/bin:$PATH"
hermes config | head -30
curl -s http://127.0.0.1:20128/v1/models | head -c 200
hermes
```

### 2.4 若 Apply 后 Hermes 报「Unknown provider」

见 [hermes-agent#13849](https://github.com/NousResearch/hermes-agent/issues/13849)：

1. 删掉 `config.yaml` 里格式错误的 `custom_providers` 键
2. 确保 provider 写在 `providers:` 段，且 `model.provider` 为 `custom:9router`

```yaml
providers:
  9router:
    base_url: http://127.0.0.1:20128/v1
    api_key: <从9Router控制台复制>
    api_mode: openai

model:
  provider: custom:9router
  default: kr/claude-sonnet-4.5   # 或你在9Router选的模型
```

---

## 3. 飞书 Gateway

**详细步骤见 [feishu-gateway-setup.md](feishu-gateway-setup.md)**（扫码、启动、open_id、F1 验收）。

```bash
source /mnt/e/code/dder/scripts/hermes-wsl-env.sh
hermes gateway setup    # 选 Feishu → WebSocket（扫码推荐）
cd /mnt/e/code/dder && hermes gateway run
```

或：

```bash
bash /mnt/e/code/dder/scripts/start-hermes-gateway.sh
```

---

## 4. 工作区指向 dder

在 WSL 中挂载 Windows 盘符，或把 dder 放在 Linux 路径：

```bash
# 示例：WSL 访问 Windows
export DDER=/mnt/e/code/dder
cd $DDER
hermes
```

Hermes 会读取（按优先级）：

- `.hermes.md` / `HERMES.md`
- `AGENTS.md` ← **已有**
- `schema/schema.md` ← ingest 规约

建议在 dder 根目录增加 `.hermes.md` 摘要（见下方模板）。

---

## 5. 安装 dder-wiki Skill

将 `dder/skills/dder-wiki/` 链到 Hermes skills 目录：

```bash
ln -s /mnt/e/code/dder/skills/dder-wiki ~/.hermes/skills/dder-wiki
```

或在 Hermes 对话中说：「安装 dder 目录下的 dder-wiki skill」。

---

## 6. MCP（可选增强）

编辑 `~/.hermes/config.yaml`：

```yaml
mcp_servers:
  filesystem:
    command: npx
    args:
      - "-y"
      - "@modelcontextprotocol/server-filesystem"
      - /mnt/e/code/dder
```

浏览器：可用内置 browser toolset 或 Puppeteer MCP（见官方 MCP 文档）。

Forgejo：可用 GitHub 兼容 API 的 MCP/脚本，或 skill 内调用 `httpx`。

---

## 7. 双人实例（婵咪 / 媛咪）

参考：[hermes-multi-user-skill](https://github.com/ajmeese7/hermes-multi-user-skill)

```
~/.hermes/              # 家长或默认
~/.hermes-chanmi/       # 婵咪
~/.hermes-yuanmi/       # 媛咪
```

各实例独立：记忆、飞书连接、SOUL.md。

`registry/users.yaml` 中维护 `feishu_open_id` ↔ 实例映射。

---

## 8. 验证

1. `hermes gateway` 运行中
2. 飞书给机器人发：`婵咪 错题：数学 测试`
3. 检查 `E:\code\dder\wiki\people\婵咪\mistakes\math.md`
4. （可选）Forgejo 出现对应 Issue

---

## 9. 与自研 E:\code\hermes 的关系

**不要用**自研 `E:\code\hermes` Python 包作为主运行时。  
dder 内 `scripts/wiki_*.py` 供 Skill 或 Hermes 终端调用即可。
