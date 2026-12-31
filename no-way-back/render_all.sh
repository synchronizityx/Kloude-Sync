#!/usr/bin/env bash
# ./render_all.sh          full 2560x1440 set      ./render_all.sh 0.3 24   quick previews
set -e
cd "$(dirname "$0")"
for f in scenes/[0-9]*.py scenes/s2_*.py scenes/g*.py; do echo "== $f"; python3 "$f" --scale "${1:-1}" ${2:+--spp $2}; done
