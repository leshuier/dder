#!/usr/bin/env bash
# 后台常驻 Hermes Gateway（无需 tmux）
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=hermes-wsl-env.sh
source "$SCRIPT_DIR/hermes-wsl-env.sh"

LOG="$HOME/.hermes/logs/gateway.log"
mkdir -p "$HOME/.hermes/logs"

if pgrep -f "hermes gateway run" >/dev/null 2>&1; then
  echo "Gateway 已在运行："
  "$HOME/.hermes/bin/hermes" gateway status
  exit 0
fi

nohup bash "$SCRIPT_DIR/start-hermes-gateway.sh" >>"$LOG" 2>&1 &
sleep 3
"$HOME/.hermes/bin/hermes" gateway status
echo "日志：tail -f $LOG"
