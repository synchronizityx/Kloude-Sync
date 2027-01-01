#!/bin/bash
# Double-click to start Kloudray Studio on a Mac with an Apple chip (M1 or newer).
# Everything it needs stays in this folder. It installs nothing on your Mac and never asks for your password.
cd "$(dirname "$0")" || exit 1
unset PYTHONDONTWRITEBYTECODE PYTHONPATH PYTHONHOME
PY="python.nosync/bin/python3"

stop() {
  printf '\n  %s\n\n' "$1"
  [ ! -t 0 ] || read -n 1 -s -r -p "  Press any key to close."
  exit 1
}

[ "$(uname -s)" = Darwin ] || stop "This start file is for Macs. On Linux use ./studio.sh, on Windows start-studio.bat."
[ "$(sysctl -n hw.optional.arm64 2>/dev/null)" = 1 ] || stop "This version needs a Mac with an Apple chip, M1 or newer."
[ "$(sw_vers -productVersion | cut -d. -f1)" -ge 13 ] || stop "This version needs macOS 13 or newer. You can update in System Settings, General, Software Update."

# The renderer that came in this folder: make sure it is the original one, then let it run like the file you just opened.
( cd bin/mac && shasum -a 256 -c render2.sha256 ) >/dev/null 2>&1 || stop "The renderer in this folder is missing or damaged. Unzip Kloudray Studio again."
xattr -d com.apple.quarantine bin/mac/render2 2>/dev/null
[ -x bin/mac/render2 ] || chmod +x bin/mac/render2

if [ ! -f python.nosync/ready.txt ]; then
  printf '\n  First start: setting Kloudray Studio up in this folder. This downloads about 150 MB\n  once and takes a minute or two. Nothing else on this Mac changes.\n\n'
  rm -rf python.nosync python.part && mkdir python.part || stop "This folder cannot be written to. Move it somewhere else, like your home folder, and try again."
  # shellcheck disable=SC1091
  . tools/mac-python.txt
  curl -fL --retry 3 --progress-bar -o python.part/python.tar.gz "$URL" || stop "Python could not be downloaded. Check the internet connection and start again."
  echo "$SHA256  python.part/python.tar.gz" | shasum -a 256 -c - >/dev/null 2>&1 || stop "The Python download was damaged. Start again to download it again."
  tar -xzf python.part/python.tar.gz -C python.part && mv python.part/python python.nosync && rm -rf python.part || stop "There may not be enough free space. About 700 MB is needed."
  "$PY" -m pip install --disable-pip-version-check --no-warn-script-location --only-binary :all: -r requirements-mac.txt || stop "The drawing tools could not be downloaded. Check the internet connection and start again."
  echo ok > python.nosync/ready.txt
fi

"$PY" app/server.py "$@" || stop "Kloudray Studio stopped. The lines above say why."
