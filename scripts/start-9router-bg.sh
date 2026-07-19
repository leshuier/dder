#!/usr/bin/env bash
# 后台常驻 9Router（WSL，Hermes 模型网关）
set -euo pipefail
export PATH="$HOME/.local/bin:$PATH"
LOG="$HOME/.hermes/logs/9router.log"
mkdir -p "$HOME/.hermes/logs"

if ss -tlnp 2>/dev/null | grep -q ':20128 '; then
  echo "9Router 已在监听 20128"
  curl -sS -m 3 http://127.0.0.1:20128/v1/models | head -c 120
  echo ""
  exit 0
fi

if pgrep -f "node.*9router" >/dev/null 2>&1; then
  echo "9Router 进程存在但未监听，请检查 $LOG"
  tail -20 "$LOG" 2>/dev/null || true
  exit 1
fi

setsid nohup 9router --host 127.0.0.1 --no-browser --tray -l </dev/null >>"$LOG" 2>&1 &
sleep 8
if curl -sS -m 5 http://127.0.0.1:20128/v1/models | head -c 80 | grep -q personal-agent; then
  echo "9Router 已启动：http://127.0.0.1:20128"
  echo "日志：tail -f $LOG"
else
  echo "9Router 启动失败，见 $LOG"
  tail -30 "$LOG" 2>/dev/null || true
  exit 1
fi
