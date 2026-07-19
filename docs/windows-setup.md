# Windows 上运行 Nous Hermes Agent

> Hermes 官方支持 Linux / macOS / **WSL2**。纯 Windows 原生尚未是一等公民。

## 推荐：WSL2 + Ubuntu

### 1. 启用 WSL 功能（已完成 2026-07-11）

已通过 DISM 启用：

- `Microsoft-Windows-Subsystem-Linux` ✅
- `VirtualMachinePlatform` ✅

**需要重启 Windows 后**才能继续安装 Ubuntu。

### 2. 重启后完成安装

**管理员 PowerShell：**

```powershell
cd E:\code\dder
.\scripts\install-wsl-finish.ps1
```

或手动：

```powershell
wsl --update
wsl --set-default-version 2
wsl --install -d Ubuntu
```

首次运行 `wsl -d Ubuntu` 会提示创建 Linux 用户名和密码。

### 3. 在 WSL 内安装 Hermes

```bash
curl -fsSL https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh | bash
hermes onboard
```

### 3. 访问 Windows 上的 dder

WSL 内路径：

```bash
export DDER=/mnt/e/code/dder
cd $DDER
```

### 4. 安装 dder-wiki Skill

**在 WSL 内：**

```bash
mkdir -p ~/.hermes/skills
ln -sf /mnt/e/code/dder/skills/dder-wiki ~/.hermes/skills/dder-wiki
```

**或在 Windows 用脚本（会打印 WSL 命令）：**

```powershell
cd E:\code\dder
.\scripts\install-hermes-skill.ps1
```

### 5. 飞书 Gateway（WSL 内）

```bash
hermes gateway setup   # 选 Feishu → WebSocket
hermes gateway
```

`~/.hermes/.env` 示例：

```bash
FEISHU_APP_ID=cli_xxx
FEISHU_APP_SECRET=xxx
FEISHU_DOMAIN=feishu
FEISHU_CONNECTION_MODE=websocket
```

### 6. 在 dder 目录启动对话

```bash
cd /mnt/e/code/dder
hermes
```

或 Gateway 后台跑时，直接在飞书 @ 机器人。

---

## Forgejo（本机无 Docker 时）

当前环境 **未检测到 Docker**。可选：

1. 安装 [Docker Desktop](https://www.docker.com/products/docker-desktop/) 后运行 `deploy/forgejo/docker-compose.yml`
2. **二期** 暂用 wiki + Hermes，Issue 后补 Forgejo
3. NAS 上跑 Forgejo，Hermes 用内网 URL 调 API

---

## 不用 WSL 的过渡方案

- **Cursor / 本对话**：继续用 Agent 直接改 `E:\code\dder\wiki`
- **dder CLI**：`scripts/wiki_ingest.py` 手动或计划任务
- 等 WSL 就绪后再接飞书 Gateway

---

## 验证清单

见 [mvp-checklist.md](mvp-checklist.md)
