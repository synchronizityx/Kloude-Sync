#!/usr/bin/env bash
# render scenes at full size into build/finals/ (not tracked by git), one after another, skipping ones already done
cd "$(dirname "$0")"; mkdir -p build/finals
for n in "$@"; do [ -f build/$n.done ] && continue; t=$(date +%s); python3 scenes/$n.py --out build/finals/$n.png > build/$n.log 2>&1 && touch build/$n.done; echo "$n $(( $(date +%s)-t ))s"; done
