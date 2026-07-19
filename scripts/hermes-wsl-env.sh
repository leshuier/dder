#!/usr/bin/env bash
# 在 WSL 会话中 source 本文件，统一 PATH 与 Forgejo 环境变量
export PATH="$HOME/.local/bin:$HOME/.hermes/bin:$PATH"
export DDER=/mnt/e/code/dder

if [[ -f "$HOME/.hermes/.env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source "$HOME/.hermes/.env"
  set +a
fi

if [[ -f "$DDER/deploy/forgejo/.credentials.env" ]]; then
  while IFS= read -r line || [[ -n "$line" ]]; do
    line="${line%$'\r'}"
    [[ -z "$line" || "$line" =~ ^# ]] && continue
    case "$line" in
      FORGEJO_URL=*|FORGEJO_REPO=*|FORGEJO_TOKEN=*|DDER_ROOT=*)
        export "$line"
        ;;
    esac
  done < "$DDER/deploy/forgejo/.credentials.env"
fi
