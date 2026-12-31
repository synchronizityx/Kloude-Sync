#!/usr/bin/env bash
# preview several scenes and make a contact sheet: ./pv.sh scale spp name...
cd "$(dirname "$0")"; mkdir -p build
sc=$1; sp=$2; shift 2; L=""
for n in "$@"; do python3 scenes/$n.py --scale $sc --spp $sp --out build/pv_$n.png 2>&1 | grep -v "tris\|wrote"; L="$L build/pv_$n.png"; done
convert $L -append build/pv.png
