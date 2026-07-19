# Forgejo 内网部署

家庭常开机 Docker 运行 Forgejo，作为 Issue / Milestone 工作层。

## 快速启动

```powershell
cd E:\code\dder\deploy\forgejo
.\start.ps1
```

**全自动配置（推荐）：**

```powershell
C:\src\depot_tools\python3.bat E:\code\dder\scripts\forgejo_bootstrap.py
C:\src\depot_tools\python3.bat E:\code\dder\scripts\forgejo_fix_access.py
```

凭据写入 `deploy/forgejo/.credentials.env`（已 gitignore），Hermes `~/.hermes/.env` 自动注入 `FORGEJO_*`。

或手动：

```powershell
copy .env.example .env
docker compose up -d
```

浏览器打开：`http://localhost:3000`（或 `.env` 中的局域网 IP）

## 初始化（首次）

1. 完成安装向导，创建管理员账号
2. 创建组织 **`family-growth`**
3. 创建仓库 **`dder`**（可 push 现有 dder 内容）、**`hermes`**
4. 预设标签：`person:婵咪`、`person:媛咪`、`domain:school`、`type:mistake`、`type:lint`
5. 生成 **Access Token**（`repo` + `write:issue`）→ 填入 Hermes `.env` 的 `FORGEJO_TOKEN`

## 环境变量

见 `.env.example`。

## 备份

```powershell
.\backup.ps1
```

默认备份到 `deploy/forgejo/backups/`，含数据卷归档说明。

## Hermes 连接

```env
FORGEJO_URL=http://127.0.0.1:3000
FORGEJO_REPO=family-growth/dder
FORGEJO_TOKEN=gitea_xxx
```

API 文档：Forgejo 兼容 Gitea API v1 — `GET /api/v1/repos/{owner}/{repo}/issues`

## 双机说明

- Forgejo 与 Hermes、dder 可同机；dder 路径 `DDER_ROOT=E:\code\dder`
- NAS 跑 Docker 时，Windows 上 Hermes 用局域网 IP 访问 `FORGEJO_URL`
