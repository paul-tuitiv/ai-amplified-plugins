#!/bin/bash
# Double-click to start Hyper Task. It also starts by itself whenever you log in.
DIR="$(cd "$(dirname "$0")" && pwd)"
LABEL="ai.tuitiv.hypertask"
JOB="gui/$(id -u)/$LABEL"
# Keep the installed scripts read-only (the Update step unlocks them with lock.py).
chmod a-w "$DIR"/app/*.js "$DIR"/app/*.html "$DIR"/app/schema/*.py 2>/dev/null
# The background starter's own output goes outside Documents (0.12.16). macOS can stop launchd opening a
# file in Documents before the app runs (the job then fails with exit code 78 and never starts). The app
# still writes its own log to app/hypertask.log once it is running.
LOGDIR="$HOME/Library/Logs/HyperTask"
mkdir -p "$LOGDIR"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
mkdir -p "$HOME/Library/LaunchAgents"
cat > "$PLIST" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array>
    <string>/usr/bin/osascript</string><string>-l</string><string>JavaScript</string>
    <string>$DIR/app/hypertask.js</string><string>$DIR</string>
  </array>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><dict><key>SuccessfulExit</key><false/></dict>
  <key>ThrottleInterval</key><integer>30</integer>
  <key>ProcessType</key><string>Interactive</string>
  <key>StandardOutPath</key><string>$LOGDIR/launchd.log</string>
  <key>StandardErrorPath</key><string>$LOGDIR/launchd.log</string>
</dict></plist>
PL
launchctl bootout "$JOB" 2>/dev/null
sleep 1
launchctl bootstrap "gui/$(id -u)" "$PLIST"

# Check it is really running rather than assuming so.
echo ""
echo "  Starting Hyper Task ..."
STATE=""; PID=""
for i in 1 2 3 4 5 6; do
  sleep 1
  INFO="$(launchctl print "$JOB" 2>/dev/null)"
  STATE="$(printf '%s\n' "$INFO" | awk -F' = ' '$1 ~ /^[[:space:]]*state$/ { print $2; exit }')"
  PID="$(printf '%s\n' "$INFO" | awk -F' = ' '$1 ~ /^[[:space:]]*pid$/ { print $2; exit }')"
  [ -n "$PID" ] && break
done
if [ -n "$PID" ]; then
  echo ""
  echo "  Hyper Task is running on the right edge of your screen."
  echo "  It will also start by itself whenever you log in, and restarts itself if it ever crashes."
else
  CODE="$(printf '%s\n' "$INFO" | awk -F' = ' '$1 ~ /^[[:space:]]*last exit code$/ { print $2; exit }')"
  echo ""
  echo "  Hyper Task did not start (state: ${STATE:-not loaded}, last exit code: ${CODE:-none})."
  if [ "${CODE%%[^0-9]*}" = "78" ]; then
    echo "  Exit code 78 means macOS would not let the background starter open its files."
  fi
  echo "  Double-click Diagnose Hyper Task.command, then ask Claude to \"check Hyper Task\"."
  echo "  The starter's own log is in ~/Library/Logs/HyperTask/launchd.log"
fi
echo ""
echo "  You can close this window."
