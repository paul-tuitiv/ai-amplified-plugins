#!/bin/bash
# Double-click to write a snapshot of Hyper Task to app/diagnose.txt, for Claude to read ("check Hyper Task").
# Changes nothing: it reads the log and the background job, and runs the app's own startup steps once
# (the rail may appear for a moment). Takes up to a minute.
DIR="$(cd "$(dirname "$0")" && pwd)"
OUT="$DIR/app/diagnose.txt"
LABEL="ai.tuitiv.hypertask"
JOB="gui/$(id -u)/$LABEL"
echo "  Checking Hyper Task. This takes up to a minute ..."
{
  echo "Hyper Task diagnose $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "Version: $(cat "$DIR/app/VERSION" 2>/dev/null || echo unknown)"
  echo "macOS $(sw_vers -productVersion) ($(sw_vers -buildVersion)), $(uname -m)"
  echo "Folder: $DIR"

  echo; echo "== Background job"
  if launchctl print "$JOB" >/dev/null 2>&1; then
    launchctl print "$JOB" | grep -E '^[[:space:]]*(state|pid|runs|last exit code|last terminating signal) ='
  else
    echo "not loaded (Start Hyper Task.command has not run since the last log-in, or Stop was used)"
  fi
  PID="$(launchctl print "$JOB" 2>/dev/null | awk '$1 == "pid" { print $3; exit }')"
  CODE="$(launchctl print "$JOB" 2>/dev/null | awk -F' = ' '$1 ~ /^[[:space:]]*last exit code$/ { print $2; exit }')"
  if [ "${CODE%%[^0-9]*}" = "78" ]; then
    echo "Exit code 78 (EX_CONFIG): launchd could not set the job up, so the app never ran. Most often macOS"
    echo "would not let the background starter open its log file inside Documents (Hyper Task 0.12.15 or older"
    echo "logs there). Update to 0.12.16 or later and double-click Start Hyper Task.command."
  fi
  PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
  if [ -f "$PLIST" ]; then
    SLOG="$(/usr/libexec/PlistBuddy -c 'Print :StandardOutPath' "$PLIST" 2>/dev/null)"
    echo "Starter log: ${SLOG:-not set}"
    case "$SLOG" in
      "$HOME/Documents"/*|*/Documents/*) echo "WARNING: the starter log is inside Documents. This is an older Start script (0.12.15 or older): update Hyper Task, then double-click Start Hyper Task.command." ;;
    esac
    if /usr/libexec/PlistBuddy -c 'Print :KeepAlive' "$PLIST" >/dev/null 2>&1; then echo "Restart after a crash: on"; else echo "Restart after a crash: off (older Start script)"; fi
  else
    echo "No start-at-login file ($PLIST)"
  fi

  echo; echo "== Hyper Task processes"
  ps -axo pid,ppid,etime,stat,command | grep -E '[o]sascript|[s]hasum' | grep -F "$DIR" || echo "none"

  echo; echo "== Displays"
  system_profiler SPDisplaysDataType 2>/dev/null | grep -E 'Resolution|UI Looks like|Main Display|Mirror|Online|Display Type|^ {8}[^ ].*:$' | sed 's/^ *//'

  echo; echo "== Last 60 lines of app/hypertask.log"
  if [ -s "$DIR/app/hypertask.log" ]; then tail -n 60 "$DIR/app/hypertask.log"; else echo "(empty or missing)"; fi

  echo; echo "== Last 30 lines of the background starter's log (~/Library/Logs/HyperTask/launchd.log)"
  if [ -s "$HOME/Library/Logs/HyperTask/launchd.log" ]; then tail -n 30 "$HOME/Library/Logs/HyperTask/launchd.log"; else echo "(empty or missing: normal, the app logs to app/hypertask.log)"; fi

  echo; echo "== What macOS logged about the background job in the last hour"
  /usr/bin/log show --last 1h --style compact --predicate "subsystem == \"com.apple.xpc.launchd\" AND eventMessage CONTAINS \"$LABEL\"" 2>/dev/null | tail -n 25 || echo "(could not read the system log)"

  echo; echo "== Startup check (the app's own steps, run once)"
  /usr/bin/osascript -l JavaScript "$DIR/app/hypertask.js" "$DIR" --check 2>&1 &
  CP=$!
  ( sleep 60; kill "$CP" 2>/dev/null && echo "check: DID NOT FINISH in 60 seconds (the last check line above is where it stopped)" ) &
  WP=$!
  wait "$CP" 2>/dev/null; RC=$?
  kill "$WP" 2>/dev/null; wait "$WP" 2>/dev/null
  # 143 = stopped by the 60-second limit above. Anything else non-zero means the app itself crashed.
  if [ "$RC" -ne 0 ] && [ "$RC" -ne 143 ]; then
    echo "check: CRASHED (exit code $RC). The lines just above say why."
  fi

  # A running app whose log has no "started" line after its last "starting" line is stuck: sample it to see where.
  if [ -n "$PID" ] && [ -f "$DIR/app/hypertask.log" ] && \
     ! awk '/startup: .* starting/ { s = 0 } /Hyper Task started/ { s = 1 } END { exit !s }' "$DIR/app/hypertask.log"; then
    echo; echo "== The running app (pid $PID) has not finished starting: where it is waiting"
    SMP="$(mktemp -t hypertask-sample)"
    if /usr/bin/sample "$PID" 3 -file "$SMP" >/dev/null 2>&1; then
      sed -n '/^Call graph:/,/^Total number in stack/p' "$SMP" | head -n 120
    else
      echo "macOS would not sample it. Open Activity Monitor, select osascript, choose Sample Process from the ... menu, and save the result."
    fi
    rm -f "$SMP"
  fi
} > "$OUT" 2>&1
cat "$OUT"
echo ""
echo "  Saved to app/diagnose.txt. Ask Claude to \"check Hyper Task\" and it will read it."
echo "  You can close this window."
