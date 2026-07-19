#!/usr/bin/env bash
# Verify Hermes Gateway is wired for real Feishu → dder Memory path.
set -euo pipefail

DDER_ROOT="${DDER_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
SKILL_LINK="${HERMES_HOME:-$HOME/.hermes}/skills/dder-wiki"
CONFIG="${HERMES_HOME:-$HOME/.hermes}/config.yaml"
fail=0

ok() { echo "PASS: $*"; }
bad() { echo "FAIL: $*"; fail=1; }

echo "DDER_ROOT=$DDER_ROOT"

if [[ -d "$DDER_ROOT/memory" && -f "$DDER_ROOT/scripts/mistake_pipeline.py" ]]; then
  ok "dder checkout looks valid"
else
  bad "dder checkout incomplete at $DDER_ROOT"
fi

if systemctl --user is-active hermes-gateway.service >/dev/null 2>&1; then
  ok "hermes-gateway.service active"
else
  bad "hermes-gateway.service not active"
fi

ENV_LINE="$(systemctl --user show hermes-gateway.service -p Environment --value 2>/dev/null || true)"
if [[ "$ENV_LINE" == *"DDER_ROOT=$DDER_ROOT"* ]] || [[ "$ENV_LINE" == *"DDER_ROOT="* ]]; then
  ok "systemd Environment includes DDER_ROOT"
  echo "  $(echo "$ENV_LINE" | tr ' ' '\n' | grep '^DDER_ROOT=' || true)"
else
  bad "systemd missing DDER_ROOT (add hermes-gateway.service.d/dder.conf)"
fi

if [[ -L "$SKILL_LINK" || -d "$SKILL_LINK" ]]; then
  ok "skill present: $SKILL_LINK"
  if [[ -L "$SKILL_LINK" ]]; then
    echo "  -> $(readlink -f "$SKILL_LINK" 2>/dev/null || readlink "$SKILL_LINK")"
  fi
else
  bad "skill missing: $SKILL_LINK (run scripts/install-hermes-dder-skill.sh)"
fi

if [[ -f "$CONFIG" ]] && grep -qE 'cwd:\s*.*dder' "$CONFIG"; then
  ok "config.yaml terminal.cwd points at dder"
  grep -n 'cwd:' "$CONFIG" | head -3
else
  bad "config.yaml terminal.cwd does not mention dder ($CONFIG)"
fi

if [[ -f "$SKILL_LINK/SKILL.md" ]] && grep -q 'mistake_pipeline' "$SKILL_LINK/SKILL.md"; then
  ok "skill is Memory-first (mistake_pipeline)"
else
  bad "skill SKILL.md missing mistake_pipeline"
fi

echo
if [[ "$fail" -eq 0 ]]; then
  echo "Hermes dder path ready. Real Feishu: 婵咪 数学 错题：…"
  exit 0
fi
echo "Hermes dder path NOT ready ($fail check(s) failed)"
exit 1
