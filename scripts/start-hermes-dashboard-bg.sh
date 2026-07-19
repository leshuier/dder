#!/usr/bin/env bash
# 后台常驻 Hermes Agent Dashboard（Web 控制台）
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=hermes-wsl-env.sh
source "$SCRIPT_DIR/hermes-wsl-env.sh"

PORT="${HERMES_DASHBOARD_PORT:-9119}"
HOST="${HERMES_DASHBOARD_HOST:-127.0.0.1}"
LOG="$HOME/.hermes/logs/dashboard.log"
mkdir -p "$HOME/.hermes/logs"

if ss -tlnp 2>/dev/null | grep -q ":${PORT} "; then
  echo "Dashboard 已在监听 ${HOST}:${PORT}"
  curl -sS -m 3 -o /dev/null -w "HTTP %{http_code}\n" "http://${HOST}:${PORT}/" || true
  exit 0
fi

if pgrep -f "hermes dashboard" >/dev/null 2>&1; then
  echo "Dashboard 进程存在，等待端口 ${PORT}..."
  for _ in 1 2 3 4 5 6; do
    sleep 2
    if ss -tlnp 2>/dev/null | grep -q ":${PORT} "; then
      echo "Dashboard 已就绪：http://${HOST}:${PORT}/"
      exit 0
    fi
  done
  echo "Dashboard 进程存在但未监听，见 $LOG"
  tail -20 "$LOG" 2>/dev/null || true
  exit 1
fi

setsid nohup hermes dashboard --skip-build --no-open --host "$HOST" --port "$PORT" \
  </dev/null >>"$LOG" 2>&1 &
sleep 6

if curl -sS -m 5 -o /dev/null -w "%{http_code}" "http://${HOST}:${PORT}/" | grep -qE '^[23]'; then
  echo "Dashboard 已启动：http://${HOST}:${PORT}/"
  echo "日志：tail -f $LOG"
else
  echo "Dashboard 启动失败，见 $LOG"
  tail -30 "$LOG" 2>/dev/null || true
  exit 1
fi
