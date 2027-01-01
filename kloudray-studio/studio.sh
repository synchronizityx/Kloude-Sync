#!/usr/bin/env bash
# Starts Kloudray Studio on Linux or Mac. Builds the renderer and sets up Python the first time.
set -e
cd "$(dirname "$0")"
[ -x build/render2 ] || ./build.sh
if python3 -c "import numpy, scipy, skimage, cv2, numba" 2>/dev/null; then exec python3 app/server.py "$@"; fi
[ -f .venv/ready.txt ] || { python3 -m venv .venv; .venv/bin/pip install -r requirements.txt; touch .venv/ready.txt; }
exec .venv/bin/python app/server.py "$@"
