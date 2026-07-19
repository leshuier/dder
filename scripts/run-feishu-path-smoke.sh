#!/usr/bin/env bash
# Simulate Feishu Path A without Gateway: mistake_pipeline → Memory → lint → optional UCA joint.
set -euo pipefail

DDER_ROOT="${DDER_ROOT:-$(cd "$(dirname "$0")/.." && pwd)}"
UCA_ROOT="${UCA_ROOT:-$DDER_ROOT/../uca}"
PERSON="${PERSON:-婵咪}"
SUBJECT="${SUBJECT:-数学}"
TEXT="${TEXT:-飞书路径冒烟：$(date -Iseconds) 移项漏变号}"
cd "$DDER_ROOT"

echo "== 1/4 install dder-wiki skill =="
bash scripts/install-hermes-dder-skill.sh

echo "== 2/4 mistake_pipeline (Memory-first, no Forgejo) =="
OUT="$(python3 scripts/mistake_pipeline.py \
  --actor hermes \
  --person "$PERSON" \
  --subject "$SUBJECT" \
  --text "$TEXT")"
echo "$OUT" | python3 -m json.tool
MEMORY_ID="$(echo "$OUT" | python3 -c 'import json,sys; print(json.load(sys.stdin)["memory_id"])')"
test -n "$MEMORY_ID"

echo "== 3/4 lint + Memory contains id =="
python3 scripts/lint_wiki.py
grep -F "$MEMORY_ID" memory/events.jsonl >/dev/null
grep -F "$MEMORY_ID" "wiki/people/$PERSON/mistakes/math.md" >/dev/null || \
  grep -F "$MEMORY_ID" wiki/people/*/mistakes/math.md >/dev/null

echo "== 4/4 UCA joint context sees non-noise events =="
if [[ -d "$UCA_ROOT/examples/cross-provider-context" ]]; then
  DDER_ROOT="$DDER_ROOT" npx --yes tsx "$UCA_ROOT/examples/cross-provider-context/run.ts" \
    --dder "$DDER_ROOT" | tee /tmp/dder-feishu-path-joint.json
  python3 - <<PY
import json
from pathlib import Path
s=json.loads(Path("/tmp/dder-feishu-path-joint.json").read_text())
assert s.get("mode")=="dder-memory", s
assert s.get("errorCount",1)==0, s
assert len(s.get("recentLifeEventIds") or [])>=1, s
# new event should appear unless filtered as simulation (it is not)
mid="$MEMORY_ID"
assert mid in (s.get("recentLifeEventIds") or []), (mid, s.get("recentLifeEventIds"))
print("PASS joint sees", mid)
PY
else
  echo "skip UCA joint (UCA_ROOT missing): $UCA_ROOT"
fi

echo "== cleanup/4 eng-smoke → simulation + archive =="
# Keep Memory SoT clean; wiki anchors from smoke remain as Knowledge traces.
python3 scripts/mark_smoke_events.py --and-archive
python3 scripts/lint_wiki.py

echo
echo "Feishu-path local smoke OK (memory_id=$MEMORY_ID, archived as eng-smoke)"
echo "Real Feishu: Hermes Gateway cwd=\$DDER_ROOT + skill dder-wiki; same CLI as step 2."
