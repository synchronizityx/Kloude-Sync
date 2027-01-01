#!/bin/bash
# Treats the packed Mac app the way somebody does who just downloaded it. bash tools/check_mac_app.sh the.zip folder-for-pictures
# Only for a throwaway Mac: it uses the real home folder.
[ -n "$CI" ] || { echo "This test deletes Documents/Kloudray. It only runs on a throwaway Mac."; exit 1; }
ZIP="$1"; OUT="$(mkdir -p "$2" && cd "$2" && pwd)"; BAD=0
say() { if [ "$1" = 0 ]; then echo "ok    $2"; else echo "FAIL  $2"; BAD=$((BAD + 1)); fi; }
lim() { perl -e 'alarm shift; exec @ARGV' "$@"; }
shot() { lim 15 screencapture -x "$OUT/$1.png" 2>/dev/null; }
press() { lim 20 osascript -e "tell application \"System Events\" to tell (first process whose name is \"$1\") to click (first button of window 1 whose name is \"$2\")" >/dev/null 2>&1; }
url() { python3 -c "import json,os; print(json.load(open(os.path.expanduser('~/.kloudray/open.json')))['url'])" 2>/dev/null; }
wait_open() { for i in $(seq "$1"); do U="$(url)"; [ -n "$U" ] && curl -fs -m 3 "$U" >/dev/null && return 0; [ $((i % 8)) = 0 ] && for A in UserNotificationCenter CoreServicesUIAgent; do for B in Allow OK; do press $A $B && echo "      pressed $B on a question from macOS"; done; done; sleep 1; done; return 1; }
running() { pgrep -f "MacOS/Kloudray Studio" >/dev/null; }
quit() { lim 30 osascript -e 'tell application "Kloudray Studio" to quit' 2>&1; sleep 4; }
echo "macOS $(sw_vers -productVersion), $(sysctl -n machdep.cpu.brand_string), checks on downloads: $(spctl --status 2>&1)"

D="$HOME/Downloads/troy"; rm -rf "$D" "$HOME/Documents/Kloudray" "$HOME/.kloudray"; mkdir -p "$D"; cp "$ZIP" "$D/k.zip"
Q="0083;$(printf %x "$(date +%s)");Safari;$(uuidgen)"; xattr -w com.apple.quarantine "$Q" "$D/k.zip"
lim 120 open -g -a "Archive Utility" "$D/k.zip" & for _ in $(seq 60); do [ -f "$D/Kloudray Studio/START HERE.txt" ] && break; sleep 1; done; sleep 8
APP="$D/Kloudray Studio/Kloudray Studio.app"
if [ -d "$APP" ]; then echo "ok    the Mac's own Archive Utility unpacks it"; else echo "      (Archive Utility did not run here, unpacking with ditto)"; ditto -x -k "$D/k.zip" "$D"; fi
xattr -p com.apple.quarantine "$APP" >/dev/null 2>&1 || xattr -r -w com.apple.quarantine "$Q" "$APP"
codesign --verify --deep --strict "$APP" 2>&1; say $? "the app is whole after unpacking (seal checked)"
lim 200 open "$APP" >/dev/null 2>&1 & sleep 14; shot 1-blocked
[ -z "$(url)" ]; say $? "macOS stops it the first time, as the instructions say"
for i in $(seq 12); do press CoreServicesUIAgent Done && { echo "ok    pressed Done"; OKD=1; break; }; sleep 6; done; [ -n "$OKD" ]; say $? "the warning has a Done button"; sleep 2
lim 30 open "x-apple.systempreferences:com.apple.settings.PrivacySecurity.extension?Security" & sleep 12; shot 1-settings
killall CoreServicesUIAgent "System Settings" 2>/dev/null; sleep 2
sudo -n xattr -dr com.apple.quarantine "/Applications/Google Chrome.app" 2>/dev/null
xattr -dr com.apple.quarantine "$APP"   # stands in for Open Anyway, which needs the owner's password
T=$(date +%s); open "$APP"; wait_open 180; say $? "first start, from a double-click, in $(($(date +%s) - T)) seconds"
sleep 10; shot 2-first-start
[ -f "$HOME/Documents/Kloudray/milo-s-adventure/project.json" ]; say $? "Milo's game is in Documents/Kloudray"
curl -fs -m 60 "$(echo "$U" | sed "s#/?key#/play?key#")" | grep -q '"name":"Milo"'; say $? "Play it answers"
codesign --verify --deep --strict "$APP" 2>&1; say $? "running it changed nothing inside the app"
killall "Google Chrome"; sleep 3; ! pgrep -x "Google Chrome" >/dev/null; lim 20 open "$APP"; sleep 12; pgrep -x "Google Chrome" >/dev/null; say $? "clicking the app again brings a closed window back"; shot 3-window-back
quit; ! running; say $? "Quit leaves nothing running"
[ ! -f "$HOME/.kloudray/open.json" ]; say $? "and tidies up"
killall "Google Chrome" 2>/dev/null

hdiutil create -quiet -srcfolder "$D/Kloudray Studio" -volname "Käse Games" -format UDZO /tmp/k.dmg && hdiutil attach -quiet -readonly /tmp/k.dmg; for A in "Google Chrome" "Microsoft Edge"; do sudo -n mv "/Applications/$A.app" "/Applications/$A.away" 2>/dev/null; done
T=$(date +%s); open "/Volumes/Käse Games/Kloudray Studio.app"; wait_open 120; say $? "starts from a place it cannot write to, without Chrome, in $(($(date +%s) - T)) seconds"
sleep 9; shot 4-safari; sleep 20; shot 5-safari-later; pgrep -x Safari >/dev/null; say $? "and then opens in Safari"
pkill -9 -o -f "MacOS/Kloudray Studio"; sleep 6; ! running; say $? "Force Quit leaves nothing running either"
killall Safari 2>/dev/null; for A in "Google Chrome" "Microsoft Edge"; do sudo -n mv "/Applications/$A.away" "/Applications/$A.app" 2>/dev/null; done
running && pkill -9 -f "MacOS/Kloudray Studio"; rm -f "$HOME/.kloudray/open.json"
[ "$BAD" = 0 ] && echo "ALL GOOD" || echo "$BAD PROBLEMS"
