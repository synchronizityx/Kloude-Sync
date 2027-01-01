#!/bin/bash
# Treats the Mac ZIP the way somebody does who just downloaded it: unpack, double-click, close, move, start again.
# bash tools/check_mac_download.sh the.zip folder-for-pictures       Only for a throwaway Mac: it uses the real home folder.
[ -n "$CI" ] || { echo "This test deletes Documents/Kloudray. It only runs on a throwaway Mac."; exit 1; }
ZIP="$1"; OUT="$(mkdir -p "$2" && cd "$2" && pwd)"; BAD=0
say() { if [ "$1" = 0 ]; then echo "ok    $2"; else echo "FAIL  $2"; BAD=$((BAD + 1)); fi; }
lim() { perl -e 'alarm shift; exec @ARGV' "$@"; }   # lim 10 command: stops it after 10 seconds
shot() { lim 15 screencapture -x "$OUT/$1.png" 2>/dev/null; echo "      picture $1"; }
press() { lim 25 osascript -e "tell application \"System Events\" to tell (first process whose name is \"$1\") to click (first button of window 1 whose name is \"$2\")" >/dev/null 2>&1; }
start() { lim 600 open start-studio.command >/dev/null 2>&1 & }   # "open" itself waits while macOS shows a warning
open_url() { python3 -c "import json,os; print(json.load(open(os.path.expanduser('~/.kloudray/open.json')))['url'])" 2>/dev/null; }
wait_open() { for _ in $(seq "$1"); do U="$(open_url)"; [ -n "$U" ] && curl -fs -m 3 "$U" >/dev/null && return 0; sleep 1; done; return 1; }
echo "macOS $(sw_vers -productVersion), $(sysctl -n machdep.cpu.brand_string), checks on downloads: $(spctl --status 2>&1)"

D="$HOME/Downloads/troy"; rm -rf "$D" "$HOME/Documents/Kloudray" "$HOME/.kloudray"; mkdir -p "$D"; cp "$ZIP" "$D/kloudray-studio-mac.zip"
xattr -w com.apple.quarantine "0083;$(printf %x "$(date +%s)");Safari;$(uuidgen)" "$D/kloudray-studio-mac.zip"
lim 60 open -g -a "Archive Utility" "$D/kloudray-studio-mac.zip" &
for _ in $(seq 60); do [ -f "$D/Kloudray Studio/tools/v2.2.sha256" ] && break; sleep 1; done; sleep 3
if [ -d "$D/Kloudray Studio" ]; then echo "ok    the Mac's own Archive Utility unpacks it"; else echo "      (Archive Utility did not run here, unpacking with ditto)"; ditto -x -k "$D/kloudray-studio-mac.zip" "$D"; fi
xattr -p com.apple.quarantine "$D/Kloudray Studio/bin/mac/render2" >/dev/null 2>&1 || xattr -r -w com.apple.quarantine "0083;$(printf %x "$(date +%s)");Safari;$(uuidgen)" "$D/Kloudray Studio"
cd "$D/Kloudray Studio" || exit 1
[ -x start-studio.command ] && [ -x bin/mac/render2 ]; say $? "the start file can be double-clicked"
xattr -p com.apple.quarantine start-studio.command >/dev/null 2>&1 && xattr -p com.apple.quarantine bin/mac/render2 >/dev/null 2>&1; say $? "everything carries the downloaded-from-the-internet mark, as on a real Mac"

start; sleep 14; shot 1-before-open-anyway
if [ -n "$(open_url)" ]; then echo "      (this Mac does not stop unknown files, so it just opened)"; else echo "      macOS stopped it, as it will for everybody the first time"; fi
for A in CoreServicesUIAgent UserNotificationCenter Terminal; do press "$A" Done && { echo "ok    pressed Done, like the instructions say ($A)"; DONE=1; break; }; done
[ -n "$DONE" ] || echo "      (could not press Done from a script: $(lim 20 osascript -e 'tell application "System Events" to get name of every process whose (count of windows) > 0' 2>&1))"
sleep 2
# where somebody goes next: does System Settings offer Open Anyway for this file?
lim 30 open "x-apple.systempreferences:com.apple.settings.PrivacySecurity.extension?Security" & sleep 12; shot 1-settings
killall Terminal CoreServicesUIAgent "System Settings" 2>/dev/null; pkill -f "open start-studio.command"; sleep 3
[ -n "$KEEP" ] || sudo -n xattr -dr com.apple.quarantine "/Applications/Google Chrome.app" 2>/dev/null   # a Chrome that somebody already uses

xattr -d com.apple.quarantine start-studio.command 2>/dev/null   # what pressing Open Anyway does, for this one file
T=$(date +%s); start
wait_open 400; say $? "first start, from a double-click: set up and open in $(($(date +%s) - T)) seconds"
sleep 9; shot 2-first-start
[ -f "$HOME/Documents/Kloudray/milo-s-adventure/project.json" ]; say $? "Milo's game is in Documents/Kloudray"
curl -fs -m 60 "$(echo "$U" | sed "s#/?key#/play?key#")" | grep -q '"name":"Milo"'; say $? "Play it answers"
lim 20 osascript -e 'tell application "System Events" to get name of every process whose background only is false' 2>&1 | head -3 | sed 's/^/      open programs: /'
killall Terminal; sleep 4
! pgrep -f "app/server.py" >/dev/null && ! pgrep -f "app/worker.py" >/dev/null; say $? "closing Terminal leaves nothing running"
killall "Google Chrome" 2>/dev/null

for A in "Google Chrome" "Microsoft Edge"; do [ -d "/Applications/$A.app" ] && sudo -n mv "/Applications/$A.app" "/Applications/$A.away"; done
mkdir -p "$HOME/Desktop/Käse & Games"; mv "$D/Kloudray Studio" "$HOME/Desktop/Käse & Games/"; cd "$HOME/Desktop/Käse & Games/Kloudray Studio" || exit 1
rm -f "$HOME/.kloudray/open.json"; T=$(date +%s); start
wait_open 60; say $? "moved to another folder, it starts again in $(($(date +%s) - T)) seconds, without Chrome"
sleep 9; shot 3-second-start-in-safari
pgrep -x Safari >/dev/null; say $? "without Chrome it opens in Safari"
killall Terminal Safari; sleep 4
for A in "Google Chrome" "Microsoft Edge"; do [ -d "/Applications/$A.away" ] && sudo -n mv "/Applications/$A.away" "/Applications/$A.app"; done
! pgrep -f "app/server.py" >/dev/null; say $? "and closes again"
[ "$BAD" = 0 ] && echo "ALL GOOD" || echo "$BAD PROBLEMS"; echo "$PWD" > "$OUT/where.txt"; [ "$BAD" = 0 ]
