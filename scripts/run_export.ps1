# 一键导出微信并入库知识库

> 本机微信 **4.1.11** 使用新密钥机制，普通内存扫描会失败（0/19 salts）。
> 需按下方步骤操作。

## 前置条件

1. **微信 PC 已登录**（`Weixin.exe` 在运行）
2. **以管理员身份**打开 PowerShell
3. 已安装工具：`E:\code\wechat-decrypt`（本仓库已下载）

## 方案 A：WeChatMsg 图形界面（推荐，成功率最高）

1. 下载 [MemoTrace / WeChatMsg](https://memotrace.lc044.love/)
2. 运行后自动提取密钥并解密
3. 导出 JSON 到 `E:\code\dder\raw\_staging\`
4. 执行同步：

```powershell
Set-Location E:\code\dder
C:\src\depot_tools\python3.bat scripts\sync_wechat_export.py --source "E:\code\dder\raw\_staging"
```

或直接标准化单个文件：

```powershell
C:\src\depot_tools\python3.bat scripts\normalize_export.py --input "路径\某会话.json"
C:\src\depot_tools\python3.bat scripts\ingest.py --all
```

## 方案 B：wechat-decrypt CLI（需密钥提取成功）

```powershell
# 1. 管理员 PowerShell
Set-Location E:\code\wechat-decrypt

# 2. 提取密钥 + 解密 + 导出（微信保持登录，建议先打开几个聊天窗口）
$env:WECHAT_DECRYPT_NONINTERACTIVE = '1'
C:\src\depot_tools\python3.bat main.py all

# 3. 同步到知识库
Set-Location E:\code\dder
C:\src\depot_tools\python3.bat scripts\sync_wechat_export.py
```

若出现 `0/19 salts matched`，说明微信 4.1+ 未缓存 raw key，请改用方案 A。

## 方案 C：wcdb-key-tool 实验性捕获（需 WinDbg cdb）

1. 安装 Windows SDK → Debugging Tools → `cdb.exe`
2. 管理员运行：

```powershell
Set-Location E:\code\wcdb-key-tool
C:\src\depot_tools\python3.bat wcdb_key_tool_windows.py capture-experimental
```

3. **在微信里退出登录并重新登录**（触发 PBKDF2 断点）
4. 成功后：`wcdb_key_tool_windows.py decrypt --db-dir "C:\Users\shich\Documents\xwechat_files\wxid_9si8o3e8yf2p22_ff30\db_storage"`
5. 再用 wechat-decrypt 的 export 脚本导出 JSON

## 同步脚本说明

`scripts/sync_wechat_export.py` 会：

1. 读取 `exported_chats/*.json`（或指定目录）
2. 标准化写入 `raw/exports/YYYY-MM-DD/{talker_id}/messages.json`
3. 自动运行 `ingest.py --all` 更新 Wiki

## 本机路径

| 项 | 路径 |
|----|------|
| 微信数据 | `C:\Users\shich\Documents\xwechat_files\wxid_9si8o3e8yf2p22_ff30` |
| db_storage | `...\db_storage` |
| 知识库 | `E:\code\dder` |
| wechat-decrypt | `E:\code\wechat-decrypt` |

## 当前阻塞（2026-07-10）

- 已启动微信，但 **密钥提取失败**（微信 4.1.11 + PBKDF2 passphrase 机制）
- 日志：`raw/meta/key_extract.log`
- **下一步**：请用方案 A（WeChatMsg）导出 JSON，然后告诉我「已导出到 xxx」，我会继续入库
