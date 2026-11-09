#!/bin/bash
# Double-click to stop Hyper Task and stop it starting at login. Your files are not touched.
LABEL="ai.tuitiv.hypertask"
launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null
rm -f "$HOME/Library/LaunchAgents/$LABEL.plist"
echo ""
echo "  Hyper Task has stopped and will no longer start at login."
echo "  Double-click Start Hyper Task.command to bring it back."
echo ""
