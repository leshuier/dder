#!/usr/bin/env bash
# 在 tmux 会话中常驻 Hermes Gateway（WSL）
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=hermes-wsl-env.sh
source "$SCRIPT_DIR/hermes-wsl-env.sh"

SESSION=hermes-gateway

if tmux has-session -t "$SESSION" 2>/dev/null; then
  echo "会话 $SESSION 已存在。附加：tmux attach -t $SESSION"
  exit 0
fi

tmux new-session -d -s "$SESSION" "bash $SCRIPT_DIR/start-hermes-gateway.sh"
echo "已启动 tmux 会话：$SESSION"
echo "查看：tmux attach -t $SESSION"
echo "脱离：Ctrl+B 然后 D"
