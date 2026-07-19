# 9Router × Cursor 订阅排障

## 现象

- Dashboard 显示 Connected，但 Test / 调用 `cu/...` 失败
- 错误码常见：
  - `ERROR_NOT_LOGGED_IN` — Token 失效或重复账号
  - `ERROR_UNSUPPORTED_REGION` — **出口 IP 区域不被 Cursor API 支持**
  - `ERROR_GPT_4_VISION_PREVIEW_RATE_LIMIT` + `Update Required` — 默认模型受限

## 本机实测（2026-07-11）

```
cu/default              → 429 Update Required / rate limit
cu/claude-4.5-sonnet    → 429 ERROR_UNSUPPORTED_REGION
cu/claude-4.6-opus-max  → 429 ERROR_UNSUPPORTED_REGION
```

说明：**Token 导入成功，但 Cursor 上游按地区拒绝请求**（与 Machine ID 配置无关）。

## 处理步骤

### 1. 清理重复 Cursor 连接

Dashboard → Providers → Cursor → 删除 **Account 1**（`NOT_LOGGED_IN` 那条），只保留有效账号。

### 2. 重新导入 Token（Cursor 需处于登录状态）

```powershell
# 先打开 Cursor IDE 并确认已登录 Pro
C:\src\depot_tools\python3.bat E:\code\dder\scripts\import_cursor_to_9router.py
```

### 3. 配置出站代理（关键）

9Router → Cursor 连接详情 → 开启 **Connection Proxy**，填入可用 HTTP/SOCKS 代理（美国/新加坡等）。

或启动 9router 前设置环境变量：

```bash
export HTTPS_PROXY=http://127.0.0.1:7890
export HTTP_PROXY=http://127.0.0.1:7890
9router
```

（端口换成你本机 Clash/V2Ray 等本地代理端口。）

### 4. 换模型测试

优先试：

- `cu/claude-4.5-haiku`
- `cu/claude-4.5-sonnet`

避免先用 `cu/default`。

### 5. 仍不通时的替代

Hermes 不必绑 Cursor Pro，可先用 9Router 其他 Provider：

- **Kiro 免费** → `kr/claude-sonnet-4.5`
- **NVIDIA NIM 免费** → `nvidia/...`

```
Dashboard → CLI Tools → Hermes Agent → 选 kr/ 或 nvidia/ 模型 → Apply
```

## 诊断脚本

```powershell
C:\src\depot_tools\python3.bat E:\code\dder\scripts\diagnose_9router_cursor.py
C:\src\depot_tools\python3.bat E:\code\dder\scripts\test_9router_cu_models.py
C:\src\depot_tools\python3.bat E:\code\dder\scripts\show_cursor_connection.py
```
