# Troubleshooting

From 0.13.0 Hyper Task is one installed Claude app (D32). Its log is `app/hypertask.log`; every line is
tagged with the app version (`artifact 0.3.1: …`). Its setup screen (with the app running: the Hyper Task icon in the menu bar at the top right of the Mac screen, or the tray by the Windows clock → Settings…)
shows each permission, the folder and whether the earlier app is still running.

## The app

| Symptom | Likely cause | Fix |
|---|---|---|
| "This only works as an installed app" | The artifact was opened in a browser or the Claude window, not from its installed icon | In the Claude desktop app, the menu next to the artifact's title → Install as app, then open it from its own icon. |
| No "Install as app" in the menu | Claude's sign-in needs refreshing | Sign out of Claude and in again (or follow a "needs a new sign-in" banner), then look again. |
| Full access shows "unavailable", with no Allow button | Most often a different organisation is selected in Claude from the one the app was installed under. Otherwise: on a Team or Enterprise plan an admin hasn't allowed full access for the organisation's own installed apps; or Claude hasn't been fully restarted since; or the app was set up from another account | The setup screen lists these in order. Switch organisation in Claude and press **Check again**; or ask the admin to turn it on, then quit Claude completely (not just close the window) and open it again; or set the app up again from the person's own account. |
| "Not found" or "No hyper-task/tasks.json in …" while full access is unavailable | Without full access the app can't look in any folder, so every folder looks empty | Fix full access first (above). |
| "No hyper-task/tasks.json in …" with full access granted | The wrong folder was chosen or typed | Press **Choose folder…** and pick `AI-Amplified-Programme` (or the folder it sits in), or use **Find it for me**. |
| "The earlier Hyper Task app is still running" | The native app (0.12.x) is still running | Press **Stop the earlier app**. If it stays "running", ask them to double-click **Stop Hyper Task** in the hyper-task folder (if it is still there), then **Check again**. |
| Nothing on the screen edge | The window is hidden, or the app isn't running | Menu bar / tray icon → Show the rail. No icon: open Hyper Task from its own icon. |
| Hyper Task doesn't start after a restart | Not set to start with the computer | Mac: right-click its Dock icon → Options → Open at Login. Windows: Settings… → Start with Windows. |
| Change files pile up in `bridge/inbox/` | The app isn't running (or the computer was asleep) | Open it; it merges them in order within a few seconds. |
| A change file is in `bridge/inbox/failed/` | It was refused (bad format, or it tried to replace a file it may not) | `app/hypertask.log` has an "inbox: refused" line with the reason. Nothing was changed. |
| Log says "inbox: … waiting: tasks.json is unreadable" | `tasks.json` is broken | Fix it (`python3 app/schema/validate.py tasks.json`); the waiting change files merge on the next tick. |
| Ticks on the dashboard don't stick | Full access lost (e.g. after a new version), or `tasks.json` invalid | Settings… shows the permissions; run `python3 app/schema/validate.py tasks.json` and fix what it reports. |
| It asks for permissions again | A new version was published (each version asks once) | Expected after an update. Allow them again. |
| The rail column goes solid instead of see-through | Fixed in artifact 0.2.0 | Update. |
| The Command Centre panel is too big or small | It keeps the size they last dragged | Drag its left edge, bottom edge or corner; double-click a handle to reset. |
| The alert won't go away | An open or in_progress task is still `urgent` | Mark it done on the dashboard, or use the menu "I've seen it, go back to sleep". |
| No briefing notification | Notifications not allowed for Hyper Task or for Claude | Allow them in Settings… (permissions) and in the computer's notification settings. |
| Two briefing notifications each morning | The old `Hyper Task: morning briefing` task (0.12.8 or older) is still there | Delete it: Claude desktop app → Scheduled (press **Show** on the hidden-tasks line if it isn't listed) → Hyper Task: morning briefing → ⋯ → Delete (or ask Claude to "update Hyper Task", which removes it). |
| No briefing today | No sweep has run today yet, or every sweep today failed to save | Check the sweep's runs in Scheduled, and `bridge/inbox/failed/`. The next sweep that saves writes it. |
| Runs work in the morning but not at night | The computer was asleep | Mac: System Settings → Energy → "Prevent automatic sleeping when the display is off". Windows: Settings → System → Power → Sleep: Never when plugged in. |
| Phone shows "N tick(s) waiting for your computer" | The desktop app isn't running | They're applied the next time it runs. |
| Phone view is empty or says it's off | The phone switch is off in the desktop app's Settings, or the desktop app hasn't run since | Turn it on in Settings… on the computer, then wait a few seconds. |

## Scheduled runs

| Symptom | Likely cause | Fix |
|---|---|---|
| A sweep run opens a new project thread and asks to connect the computer, or the task has no **Local folder** setting | It was created inside a Claude project (0.14.7 and earlier); project tasks can't reach the computer unattended | Pause or delete it. In a new Cowork task outside any project, with the workspace folder chosen, say "set up my AI Amplified schedules" (`references/scheduled-tasks.md`). |
| "I can't see the sweep in Scheduled" | Tasks Claude creates in a project, Slack or Claude Code can be grouped under a line like "7 hidden tasks that Claude set up in Slack, a project or Claude Code"; or it was never created (setup stopped before Hyper Task) | Press **Show** on that line and look for **Hyper Task: sweep** (06:15, 12:15, 17:15 by default); if it's paused, turn it on. Not there either: say "check Hyper Task" and Claude recreates it (`list_triggers` first, so there's never a second sweep). |
| A scheduled run says "succeeded" but no file changed | The run had no folder attached | Have the person choose the folder in the task's **Local folder** setting (Scheduled, pressing **Show** on the hidden-tasks line if it isn't listed → the task). No such setting: the task was made in a project; see the first row. Fire it again and check file modification times. Never trust "succeeded" alone. |
| Run output says "No folders are connected to this device" | Same as above | Same as above. Re-creating the task with a `folders` field does not help. |
| The sweep says email or calendar couldn't be read | The connector isn't connected in that session, or (from 0.12.x) the source was Apple Mail, Apple Calendar or classic Outlook | Reconnect the connector. For the old local sources, run Update: it offers to switch to a connector. |

## The earlier native app (0.12.x and older)
The native Mac and Windows apps (`hypertask.js`, `hypertask.ps1`, the Start/Stop/Debug/Diagnose files and
`lock.py`) are no longer part of the plugin. If someone still runs one, the fix for any problem with it is
**Update**, which moves them to the Hyper Task app and puts the old files in `_backup-<date>/native-app/`.
To stop the old app by hand: double-click **Stop Hyper Task** in the hyper-task folder.
