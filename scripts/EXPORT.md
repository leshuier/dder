# 微信数据导出指南

本机已识别加密数据库：

```
C:\Users\shich\Documents\xwechat_files\wxid_9si8o3e8yf2p22_ff30\db_storage\
├── message\message_0.db, message_1.db, ...
├── contact\contact.db
└── session\session.db
```

**前提**：微信 PC 版保持登录（`Weixin.exe` 运行中）。

---

## 推荐工具：wechat-decrypt

仓库：<https://github.com/ylytdeng/wechat-decrypt>

### 1. 克隆并安装

```powershell
cd E:\code
git clone https://github.com/ylytdeng/wechat-decrypt.git
cd wechat-decrypt
# 按仓库 README 安装依赖（通常 pip install -r requirements.txt）
```

### 2. 提取密钥并解密

微信运行中执行（具体命令以仓库文档为准）：

```powershell
# 示例流程
python find_all_keys.py          # 从内存提取密钥
python decrypt_db.py             # 解密 db_storage
python export_all_chats.py E:\code\dder\raw\_staging  # 导出 JSON
```

### 3. 标准化到本仓库 raw 层

```powershell
cd E:\code\dder
C:\src\depot_tools\python3.bat scripts\normalize_export.py --input "E:\code\dder\raw\_staging\某会话.json"
C:\src\depot_tools\python3.bat scripts\stats.py
C:\src\depot_tools\python3.bat scripts\ingest.py --all
```

### 4. Agent 深度入库

脚本生成骨架页后，对 Agent 说：

```
请阅读 wiki/sources/ 和 raw 原文，充实主题页与 overview，并做一次 lint
```

---

## 替代工具

| 工具 | 特点 |
|------|------|
| [weixin-decrypte-script](https://github.com/ZedeX/weixin-decrypte-script) | REST API，适合程序化 |
| WeChatMsg / MemoTrace | 图形界面，适合初次尝试 |

---

## 不要使用的数据源

| 路径 | 原因 |
|------|------|
| `xwechat_files\Backup\` | RMFH 加密，无法直接读聊天 |

详见 [微信备份分析.md](../微信备份分析.md)。

---

## 本仓库脚本链

```
导出 JSON → normalize_export.py → raw/exports/YYYY-MM-DD/
         → stats.py（统计）
         → ingest.py（Wiki 骨架 + index）
         → Agent（摘要、主题综合、lint）
```
