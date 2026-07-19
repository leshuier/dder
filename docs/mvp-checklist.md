# MVP 验收清单

> 总方案：`docs/方案-总览.md`  
> Windows 环境：`docs/windows-setup.md`  
> Nous Hermes：`docs/nous-hermes-setup.md`

## 基础设施

- [x] **WSL2 + Ubuntu** 已安装（VERSION 2）
- [x] `dder-wiki` skill 已链到 `~/.hermes/skills/`
- [x] Nous Hermes Agent v0.18.2 已安装（WSL）
- [x] 9Router + Hermes 模型（Dashboard Apply，`personal-agent`）
- [x] Docker Desktop 已安装，Forgejo 容器已启动（`http://localhost:3000`）
- [x] 内网 `http://localhost:3000` 可用（bootstrap 已完成）
- [x] 组织 `family-growth`、仓库 `dder`、预设标签
- [x] Hermes Token 已写入 `~/.hermes/.env`
- [ ] 运行过一次 `deploy/forgejo/backup.ps1`

## dder 契约

- [x] `python scripts/lint_wiki.py` 通过（58 页）
- [x] `python scripts/wiki_ingest.py --help` 可用
- [x] `python scripts/wiki_query.py "简爱"` 有命中
- [x] `registry/users.yaml` 已填飞书 open_id（家长 `ou_9d12231c05b8001218331736caac5d6d`；婵咪/媛咪待绑）
- [x] `python scripts/wiki_event.py` 可追加 events.jsonl

## Nous Hermes Agent

- [x] WSL 内官方 `install.sh` 完成（v0.18.2）
- [x] `dder-wiki` skill 已链接
- [x] 工作区 `/mnt/e/code/dder` 脚本可用
- [x] 9Router 模型路由（`hermes -z "收到"` 已验证）
- [x] `hermes gateway setup` → 飞书 WebSocket
- [x] 飞书发消息收到回复（2026-07-11 测通）

## 端到端 F1（路径 A · 错题）

- [x] 飞书：`婵咪 错题：测试因式分解`（2026-07-11 自动入库成功）
- [x] `wiki/people/婵咪/mistakes/math.md` 有新增记录
- [x] `wiki/log.md` 已更新
- [x] `wiki/events.jsonl` 含记录
- [x] （可选）Forgejo 出现对应 Issue 并关闭 — `mistake_pipeline.py` 已验证 Issue #2
- [x] 飞书收到确认

## 已废弃（勿验收）

- ~~`E:\code\hermes` 自研编排仓~~ → 见 `docs/方案-总览.md`，逻辑已迁入 skill

## 二期（本期不做）

- [ ] 远端浏览器 ingest
- [ ] 路径 B Agent 讲题默认开启
- [ ] work/ Markdown 与 Forgejo 同步
- [ ] 双人独立 Hermes 实例（`hermes-multi-user-skill`）

## Phase 1.5（当前）

- [x] F1 飞书错题自动入库
- [ ] 百科入库（`encyclopedia_pipeline.py`）飞书验收
- [ ] Gateway 后台常驻（`scripts/start-hermes-gateway-bg.sh`）
- [ ] F3 飞书 Query：`查询 wiki：简爱` 或 `媛咪 数学薄弱点`
- [ ] 真实错题积累一周（Obsidian 可读）
