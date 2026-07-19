#!/usr/bin/env bash
# Install dder-wiki skill into local Hermes Agent skills dir.
set -euo pipefail
DDER_ROOT="${DDER_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
HERMES_SKILLS="${HERMES_SKILLS:-$HOME/.hermes/skills}"
SRC="$DDER_ROOT/skills/dder-wiki"
DST="$HERMES_SKILLS/dder-wiki"

if [[ ! -f "$SRC/SKILL.md" ]]; then
  echo "Missing $SRC/SKILL.md" >&2
  exit 1
fi

mkdir -p "$HERMES_SKILLS"
ln -sfn "$SRC" "$DST"
echo "Linked $DST -> $SRC"
ls -la "$DST/SKILL.md"
grep -q 'Memory-first\|memory/events' "$DST/SKILL.md" && echo "OK: skill is memory-first"
