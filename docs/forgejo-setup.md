# Forgejo 部署与 Hermes 对接

> 部署包：`deploy/forgejo/` · API 脚本：`scripts/forgejo_client.py`

## 前置：Docker Desktop

本机当前若无 `docker` 命令，先安装：

```powershell
winget install Docker.DockerDesktop
```

安装后 **重启 Windows**，打开 Docker Desktop，等托盘图标显示 **Running**。

## 1. 启动 Forgejo

```powershell
cd E:\code\dder\deploy\forgejo
.\start.ps1
```

或：

```powershell
docker compose up -d
```

浏览器：**http://localhost:3000**

## 2. 首次初始化（Web 向导）

1. 创建管理员账号
2. 创建组织 **`family-growth`**
3. 创建仓库 **`dder`**（可把现有 `E:\code\dder` push 上去，也可先空仓库）
4. 仓库 → Labels，添加：
   - `person:婵咪`、`person:媛咪`
   - `domain:school`
   - `type:mistake`、`type:lint`
5. 用户设置 → Applications → **Generate Token**
   - 权限：`read:repository`、`write:issue`（或 `repo` 全读写）
   - 复制 token（`gitea_...`）

## 3. Hermes 环境变量（WSL）

编辑 `~/.hermes/.env`：

```bash
FORGEJO_URL=http://127.0.0.1:3000
FORGEJO_REPO=family-growth/dder
FORGEJO_TOKEN=gitea_你的token
DDER_ROOT=/mnt/e/code/dder
```

验证：

```bash
export FORGEJO_URL=http://127.0.0.1:3000
export FORGEJO_REPO=family-growth/dder
export FORGEJO_TOKEN=gitea_xxx
python3 /mnt/e/code/dder/scripts/forgejo_client.py ping
python3 /mnt/e/code/dder/scripts/forgejo_client.py list
```

改 `.env` 后重启 Gateway：

```bash
pkill -f 'hermes gateway run'
bash /mnt/e/code/dder/scripts/start-hermes-gateway-bg.sh
```

## 4. 错题 + Issue 闭环（F1+Forgejo）

（错题见 `mistake_pipeline.py`）

## 5. 百科 + Issue 闭环

飞书：`共享 简爱考试要点：…` / `百科 因式分解：…` / `媛咪 知识点：…`

```bash
python3 scripts/encyclopedia_pipeline.py --kind reading --title "简爱考试要点" --text "正文"
python3 scripts/encyclopedia_pipeline.py --kind concept --title "因式分解" --text "正文" --person 媛咪
python3 scripts/forgejo_ensure_labels.py   # 首次或缺标签时
```

顺序：Forgejo create → 写 `concepts/` 或 `reading/` → 更新 index/log → comment → close → `wiki_event.py`

标签：`type:concept`、`type:reading`、`domain:school`

## 6. Forgejo Wiki 百科正文（浏览器阅读）

百科正文同步到仓库 **Wiki** 页（非 Issue）。家长浏览器：

1. 打开 http://localhost:3000/family-growth/dder
2. 点顶栏 **Wiki**
3. 进入 **百科** 索引 → 各条目（如 **百科-水浒传三大人物定位**）

同步命令：

```bash
python3 scripts/forgejo_wiki.py sync-all   # 全量同步
python3 scripts/forgejo_wiki.py sync-file --file wiki/domains/01-school/reading/water-margin-trio.md
```

入库时 `encyclopedia_pipeline.py` 会自动 sync；Issue 里也会带摘要 + Wiki 链接。

## 4b. 错题命令参考

飞书发：`婵咪 数学 错题：…`

Hermes 应按 skill 执行：

1. `forgejo_client.py create` — 建 Issue
2. `wiki_ingest.py` — 写 wiki
3. `forgejo_client.py comment` — 附 wiki 路径
4. `forgejo_client.py close` — 关 Issue
5. `wiki_event.py --forgejo-issue N` — 审计
6. 飞书回复含 Issue 链接

手动示例：

```bash
cd /mnt/e/code/dder
python3 scripts/forgejo_client.py create \
  --title "[婵咪] mistake — 测试因式分解" \
  --labels "person:婵咪,type:mistake,domain:school"
# 记下 number
python3 scripts/wiki_ingest.py --actor hermes --person 婵咪 --intent mistake --subject 数学 --text "测试"
python3 scripts/forgejo_client.py comment --number 1 --body "wiki: wiki/people/婵咪/mistakes/math.md"
python3 scripts/forgejo_client.py close --number 1
python3 scripts/wiki_event.py --actor hermes --action ingest_mistake --forgejo-issue 1 \
  --files "wiki/people/婵咪/mistakes/math.md"
```

## 5. 备份

```powershell
cd E:\code\dder\deploy\forgejo
.\backup.ps1
```

## WSL 访问 Windows 上的 Forgejo

Docker Desktop 映射 `3000:3000` 后，WSL 内用 **`http://127.0.0.1:3000`** 即可（WSL2 localhost 转发）。

若不通，试 Windows 局域网 IP：`http://<你的IP>:3000`。

## 故障

| 现象 | 处理 |
|------|------|
| `docker: command not found` | 安装 Docker Desktop 并重启 |
| Forgejo 页面打不开 | `docker compose ps`；Docker Desktop 是否在 Running |
| API 401 | Token 过期或权限不足，重新生成 |
| Hermes 连不上 | 确认 `FORGEJO_URL`、重启 Gateway |
