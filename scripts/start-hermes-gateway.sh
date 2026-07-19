#!/usr/bin/env bash
# 在 WSL 内从 dder 工作区启动 Hermes Gateway（前台）
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=hermes-wsl-env.sh
source "$SCRIPT_DIR/hermes-wsl-env.sh"
cd "$DDER"
echo "Workspace: $(pwd)"
echo "Model: $(grep -A3 '^model:' ~/.hermes/config.yaml | head -4)"
echo ""
echo "启动 Gateway（Ctrl+C 停止）..."
exec hermes gateway run
