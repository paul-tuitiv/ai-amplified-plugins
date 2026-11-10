# Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| A scheduled run says "succeeded" but no file changed | The run had no folder attached | Have the person attach the folder to the task in the desktop app (sidebar → Scheduled → task → folders) and approve. Fire it again and check file modification times. Never trust "succeeded" alone. |
| Run output says "No folders are connected to this device" | Same as above | Same as above. Re-creating the task with a `folders` field does not help. |
| Run says "device_bash isn't available" (0.12.7 or older) | The computer gives Claude file tools but no shell (seen on Windows) | Update to 0.12.8 or later: runs then save through a change file with the file tools. |
| Change files pile up in `bridge/inbox/` | The Hyper Task app isn't running | Start it; it merges them in order within a few seconds. |
| A change file is in `bridge/inbox/failed/` | It was refused (bad format, or it tried to replace a file it may not) | `app/hypertask.log` has an "inbox: refused" line with the reason. Nothing was changed. |
| Log says "inbox: … waiting: tasks.json is unreadable" | `tasks.json` is broken | Fix it (`python3 app/schema/validate.py tasks.json`); the waiting change files merge on the next tick. |
| Nothing appears on the screen edge | The app isn't running | Double-click `Start Hyper Task.command`. Check `app/hypertask.log` for a fresh "started" line. |
| No rail, the background job shows as running at full CPU, and `app/hypertask.log` is empty (0.12.9 or older, seen on an Intel Mac with macOS 15) | The app hung before its first line: macOS's JavaScript bridge couldn't create executable memory for the app's Objective-C callback class (`ObjC.registerSubclass` → libffi `ffi_closure_alloc` looping in `dlmmap`) | Update to 0.12.10 or later, then double-click `Start Hyper Task.command`. From 0.12.10 the app uses no Objective-C callbacks at all. |
| No rail; the log ends `rail page loaded`, then `NSInternalInconsistencyException … null is not an object` (0.12.10) or `… undefined is not an object` (0.12.11) `(evaluating 'app.nextEventMatchingMask…')`, and the background job's last terminating signal is `Abort trap: 6` (0.12.10 to 0.12.12, seen on Apple Silicon with macOS 26.6.2; on 0.12.12 the first log line wrongly says `Intel`) | The app crashed sending the rail its first data: it handed macOS JavaScript `null` (0.12.10) or `$()` (0.12.11) as "no reply wanted", the JavaScript bridge wrapped it in a callback, and WebKit then called it | Update to 0.12.13 or later, then double-click `Start Hyper Task.command`. The first log line should end `Apple Silicon (arm64)`. |
| Mac (0.12.10–0.12.13): the rail's buttons work, but clicks on its open panel go to the window behind; ticks, "seen" marks and Open dashboard do nothing | Messages from the rail stopped reaching the app a few seconds after start (the page-to-app channel through the page title) | Update to 0.12.14. If it still happens, look for a `bridge:` line in `app/hypertask.log` and run Diagnose. |
| Mac (0.12.15 or older): no rail after logging in or a restart; Diagnose shows the background job with `last exit code = 78` (EX_CONFIG) and nothing new in `app/hypertask.log`; change files wait in `bridge/inbox/` | macOS would not let the background starter (launchd) open its log file inside Documents, so the app never ran. Login Items being on does not prevent this. Once the app runs it can write in Documents normally | Update to 0.12.16 or later, then double-click `Start Hyper Task.command`. The starter now logs to `~/Library/Logs/HyperTask/launchd.log`, and Start says whether the app is really running. |
| Log stops at `startup: building the rail window …` or says `the rail page has not loaded` | macOS's web view (WebKit) did not start | Restart the Mac and start Hyper Task again. If it persists, run **Diagnose Hyper Task** and send `app/diagnose.txt` to Tuitiv. |
| macOS says the start script can't be opened | Gatekeeper on a downloaded file | Right-click the file → Open → Open. Only needed once. |
| Dashboard shows the old layout after an update | The app still has the old page loaded | Double-click `Start Hyper Task.command` again to restart it. |
| Ticks on the dashboard don't stick | App stopped, or `tasks.json` invalid | Restart the app; run `python3 app/schema/validate.py tasks.json` and fix what it reports. |
| The alert won't go away | An open or in_progress task is still `urgent` | Mark it done on the dashboard, or use the rail menu "I've seen it, go back to sleep". |
| Runs work in the morning but not at night | The Mac was asleep | System Settings → Energy → turn on "Prevent automatic sleeping when the display is off". |
| No briefing notification | macOS notifications are off for Script Editor / osascript | System Settings → Notifications → allow them. |
| Two briefing notifications each morning | The old `Hyper Task: morning briefing` task (0.12.8 or older) is still there; from 0.12.9 the first sweep writes the briefing | Delete it: Claude desktop app → Scheduled → Hyper Task: morning briefing → ⋯ → Delete (or ask Claude to "update Hyper Task", which removes it). |
| No briefing today | No sweep has run today yet, or every sweep today failed to save | Check the sweep's runs in Scheduled, and `bridge/inbox/failed/`. The next sweep that saves writes it. |

To stop Hyper Task completely: double-click `Stop Hyper Task.command`. Files are never deleted.

## Windows

| Symptom | Likely cause | Fix |
|---|---|---|
| "Windows protected your PC" on the .cmd | SmartScreen on a downloaded file | More info → Run anyway. Start Hyper Task.cmd then clears the download mark from the other files. |
| No tray icon | Hidden in the overflow area, or the app isn't running | Click the ^ arrow by the clock; drag the icon onto the taskbar. Check `app\hypertask.log`. |
| Dashboard opens in a normal browser tab | Edge not found | Edge is built into Windows 10/11; repair it, or use the tab (it works the same). |
| The rail is missing | Hidden from the tray menu, or `rail: false` in `app\config.json` | Tray icon → "Show or hide the rail". Drag it up or down to move it; the position is remembered. |
| Notifications don't appear | Focus assist / Do not disturb, or notifications off for Windows PowerShell | Settings → System → Notifications. |
| Antivirus flags hypertask.ps1 | Unsigned script | It only listens on 127.0.0.1 and reads/writes the Hyper Task folder; allow it, or ask IT. |

## Email and calendar bridge (Apple Mail / Calendar, classic Outlook)

| Symptom | Likely cause | Fix |
|---|---|---|
| `bridge/` stays empty | The app isn't running, or the source isn't set | Check `app/config.json` → `bridge`, restart the app, look for `bridge:` lines in the log. |
| Log says "Not authorised to send Apple events" | Permission declined | System Settings → Privacy & Security → Automation → allow osascript for Mail and Calendar. |
| Log says "Outlook is not available" | Classic Outlook not installed, or the new Outlook is in use | Use classic Outlook, or switch the source to the Microsoft 365 / Outlook connector. |
| Sweep summary says the export is old | The computer was asleep or the app was closed | Keep it awake at sweep times (see SKILL.md step 6). |
| Calendar is slow or unresponsive and the fan runs; the first calendar export takes many minutes (Apple Calendar) | Calendar answers each export by searching every event in every calendar, every 15 minutes by default | Set `"calendar_every": "off"` (or e.g. `60`) in `app/config.json` → `bridge`, and leave out calendars you don't need with `"skip_calendars"` or `"calendars"`; `bridge/calendars.json` shows the seconds each took. 0.12.17 or later; re-run `lock.py` after the change. |
| A sweep's refresh request isn't picked up for a while (Mac) | An export is still running (the first Apple Calendar export can take a long time) | The log says `bridge: a sweep asked for fresh data; it runs when the … export now running finishes`. It runs straight after. |
| `events: TypeError: null is not an object (evaluating 'app.nextEventMatching…')` in the log (Intel Mac) | WebKit calling the app's empty reply handler after each rail update. Harmless | Nothing to do. From 0.12.17 it is logged once, then as an hourly count. (0.12.10 logged it as `loop:` many times.) |
| A regular meeting is missing (Apple Calendar) | Repeating events that began before today | Known limit; use the Google or Microsoft connector for that calendar if it matters. |


## Windows: app starts but no rail and no tray icon
Usually a `.ps1` file has lost its UTF-8 marker (first three bytes `EF BB BF`), so Windows PowerShell 5.1
misreads £/€ and the script fails to parse. Check with `head -c3 app/rail-ui.ps1 | xxd -p` (should be `efbbbf`);
re-copy the files from `assets/app-windows/` byte for byte. Run **Debug Hyper Task** to see the error on screen.

## Security check stopped the app
The log (`app/hypertask.log`) or a notification says "Hyper Task stopped: … changed outside setup" or
"No security record". Run `python3 assets/lock.py "<folder>" --verify` to see which files. Fix it with
the **Update** steps (fresh copies from the plugin, then re-lock). Never hand-edit a script to get past
the check, and never re-record fingerprints over a changed script.
A warning about `ASSISTANT_RULES.md`, `prompts/` or a config file means the file steering Claude changed;
show the person the difference and only re-record if they confirm the change was theirs.

## Windows: debugging
Use the shipped **Debug Hyper Task** (runs the app in a visible window so errors show) and **Diagnose
Hyper Task** (writes `app\diagnose.txt`). Don't write new helper scripts on the person's computer.

## Mac: debugging
Use the shipped **Diagnose Hyper Task.command** (from 0.12.9; writes `app/diagnose.txt`, then ask Claude to
"check Hyper Task"). It runs `osascript … hypertask.js "<folder>" --check`, which prints each startup step
and quits. Don't write new helper scripts on the person's computer.

## Rail and dashboard disagree on light / dark
From 0.12.9 the app is the source of truth: the dashboard's sun/moon choice is saved in `app/.theme`, and
"follow the computer" means the computer's own setting (Windows: Settings → Personalisation → Colours →
app mode), sent to both the rail and the dashboard. Before 0.12.9 the Windows dashboard followed Edge's own
appearance setting, which can differ from Windows, so the rail and the dashboard could disagree.
