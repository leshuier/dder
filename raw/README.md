# 原始数据层（Raw Sources）

本目录存放**不可变**的微信导出文件。Agent 只读取，**永不修改**。

## 目录结构

```
raw/
├── exports/
│   └── YYYY-MM-DD/           # 按导出日期分批次
│       └── {talker_id}/
│           └── messages.json # 标准格式（见 AGENTS.md）
└── meta/
    ├── contacts.json         # 联系人快照（可选）
    └── sessions.json         # 会话列表快照（可选）
```

## 如何放入数据

### 方式 A：手动放置

1. 用 [wechat-decrypt](https://github.com/ylytdeng/wechat-decrypt) 等工具导出 JSON
2. 复制到 `exports/2026-07-10/{talker_id}/messages.json`
3. 对 Agent 说：「入库 `raw/exports/2026-07-10/.../messages.json`」

### 方式 B：标准化脚本

```powershell
python scripts/normalize_export.py --input 导出的原始.json --output raw/exports/2026-07-10/
```

## 注意事项

- 含敏感信息的导出**不要提交到公开 git 仓库**
- 建议 `.gitignore` 忽略 `raw/exports/` 具体内容
- 备份包路径 `xwechat_files/Backup/` **不能**直接作为 raw 源（加密格式）
