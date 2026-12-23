# AI Amplified Programme

Context capture, strategic tools and a live Command Centre for business leaders, by Tuitiv.

- **Core:** the context capture skills, the Command Centre (read-only, rebuilt by Claude), setup,
  the monthly context review, organise files, brainstorm, frontend slides and difficult-conversation prep.
- **Pro:** everything in Core, plus the strategic toolkit (Chief of Staff, Advisory Council, consulting
  report, board pack, security audit, stakeholder map, competitive capture), **Hyper Task** (one installed
  Claude app on Mac and Windows: the desktop rail and the live Command Centre, with email and calendar
  sweeps and an optional phone view) and **People
  Context** (the people you stay close to) and the **Idea Brain** (raw ideas and notes, in markdown).

Build both editions with `build_plugins.py` (Pro-only skills are marked `"edition": "pro"` in
`skills/command-centre/assets/catalogue.json`).

## Layout of a workspace

```
<workspace folder>/                 the folder the client adds to their Claude project
  AI-Amplified-Programme/
    AGENTS.md                       the start file any AI reads first (no CLAUDE.md from 0.14.0)
    my-customisations.md            the client's own rules; win over the plugin's defaults
    programme-version.json          format 2 (0.14.0), and where outputs live
    config.json  _categories.json
    context/                        my-voice.md, my-objectives.md ... plus my-preferences.md,
                                    corrections.md, examples.md, recent-work.md, voice-samples/,
                                    idea-brain/ (Pro: ideas.md and sessions/)
    command centre/                 command-centre-data.json, cc-view.json, command-center.html (snapshot)
    hyper-task/                     Pro: tasks.json, habits.json, schedule.json ... and app/
    people/                         Pro: people.json and notes/
    archive/                        nothing is ever deleted; it comes here
  Outputs/                          Finance/ Sales/ Strategy/ Projects/ Meetings/ Marketing/, _index.md
```

Shared tools for every skill are in `shared/`: the schemas and validator (`shared/schema/`), the safe
writer (`shared/store.py`), the one-off migration (`shared/migrate_programme.py`), US spelling
(`shared/spelling.py`) and the Command Centre only merge of sweep change files (`shared/inbox.py`, a port
of the app's merge that `tests/inbox-parity/` keeps identical).

## Versions
- **0.14.2** — **Setup in a Claude project, from the third test.** With no folder yet, setup first looks for an existing programme by folder name, then offers a new folder in one card that shows the full location (`Documents/<project name>` by default), with one Allow prompt. A project has no folder window to open, so that's the shortest way. Because a page never opens by itself in a project, setup draws a short version of the welcome and completion pages in the conversation (licence note included), with the full page as a card beneath. When setup runs in its own thread, it tells the client to follow it there.
- **0.14.1** — **Setup fixes from the first two install tests (0.14.0 was never released).** The welcome page goes on screen straight after the language card, and in a Claude project both setup pages open in the conversation as private pages. Both pages now describe what 0.14 sets up, with the licence note and the project text to paste. Setup never answers a question for the client, stays in the chosen workspace, gives the project text when the client is already in a project, and goes straight into voice capture before Hyper Task. Hyper Task setup starts from opening or installing the app before pointing at its menu bar icon, and the app's setup screen labels a remembered folder as the one in use (artifact 0.3.3).
- **0.14.0** — **One way in, context that stays sharp, and Core catches up.** Core and Pro both move to 0.14.0. Setup is now install and update in one: it looks for an existing programme first and offers an update (backing up context, retiring CLAUDE.md, moving outputs) instead of a fresh install. Its first question is UK or US English (US clients see "Program" and "Command Center"; the folder name never changes); there's no "say continue" pause any more. **No CLAUDE.md:** setup writes `AGENTS.md`, `my-customisations.md` and the project instructions to paste, and an old CLAUDE.md is archived (the client's own sections are copied into `my-customisations.md` first, after asking). `programme-version.json` goes to **format 2**. **Outputs** move to the workspace root with an index (`Outputs/_index.md`); every skill files there and checks past work first. New context files: `my-preferences.md`, `corrections.md`, `examples.md`, `recent-work.md`, all changed only on purpose and kept to about two pages (corrections about 30 lessons). New skills: **context-review** (monthly, scheduled by setup), **organise-files**, and on Pro the **Idea Brain** (markdown, append only; an old `idea-brain.json` is converted once). **Voice capture** now starts from real samples, keeps a profile per register (email, social, spoken) and blind-tests three drafts before saving. **Pro:** setup asks whether to install the Hyper Task rail app (recommended) or run with the Command Centre only; Command Centre only keeps the email and calendar sweeps, merged by `shared/inbox.py`. "Add the rail" and "remove the rail" work later. Hyper Task app **artifact 0.3.2** (US spelling). Show-a-file steps no longer name Cowork's tool.
- **0.13.1** — **A clearer Hyper Task setup screen.** Choose folder… opens the normal Mac or Windows folder window, so there is no path to type (typing still works, including Windows-style paths such as `~\AI Projects\Client\`, and choosing the folder that holds `AI-Amplified-Programme` works too). The box no longer suggests a Tuitiv folder. When full access shows as unavailable, the screen lists the likely causes in order and what to do about each: the wrong organisation selected in Claude, an admin setting on Team and Enterprise plans, Claude not fully restarted, or the app set up from another account. Permissions have their own Allow access, Check again and Open permissions buttons, and the screen checks again by itself for two minutes. Find it for me looks three folders deep. Hyper Task app 0.3.1; "Update Hyper Task" republishes it.
- **0.13.0** — **Hyper Task is now one installed Claude app** and replaces the native Mac and Windows apps. Setup builds it from the plugin and publishes it in your own Claude account; you install it from the Claude desktop app (Install as app) and it runs from there: the rail on the right edge, the Command Centre sliding out of the rail (resize it from its edges), a menu bar or tray icon, notifications, starting with your computer, and an optional phone view of your open tasks and today's calendar. Your tasks, people and settings stay where they are. "Update Hyper Task" moves you over: it publishes the app, its setup screen stops the old one, and the old app's files go into a backup folder. On a Team or Enterprise plan an admin must allow full access for the organisation's own installed apps. **Removed:** the native apps (`hypertask.js`, `hypertask.ps1`, the Start/Stop/Debug/Diagnose files, `lock.py`) and with them Apple Mail, Apple Calendar and classic Outlook as sources: use the Gmail / Google Calendar or Microsoft 365 / Outlook connector (Update offers the switch, or leaves the old app running if you'd rather wait). Also in this release (built as 0.12.18, not released on its own): setup finds an existing programme folder when you move computers or tools, checks `programme-version.json`, and lists what to set up again on the new computer.
- **0.12.17** — Mac: Apple Calendar no longer has to be exported every 15 minutes. In `app/config.json` → `bridge`, `"mail_every"` and `"calendar_every"` set the minutes between exports (default 15) or `"off"` (only when a sweep asks); `"calendars"` or `"skip_calendars"` choose which calendars are read. The calendar export asks Calendar once per calendar instead of six times, writes `bridge/calendars.json` (each calendar's event count and seconds) and logs the slowest. The log now says when an export finishes and when a sweep's request is waiting for one. Intel Macs: the app hands WebKit `null` again as "no reply wanted" (field-tested on Intel with 0.12.10), and the resulting harmless `null is not an object` error is logged once, then hourly, and no longer skips the rail update or tick that follows.
- **0.12.16** — Mac: Hyper Task no longer fails to start at login with exit code 78. The background starter (launchd) wrote its output into `app/hypertask.log` inside Documents, and on some Macs macOS stops launchd opening a file there before the app runs, so the job never started and waiting sweeps were not merged. The starter's output now goes to `~/Library/Logs/HyperTask/launchd.log`; the app still writes its own log to `app/hypertask.log`. The app now restarts itself after a crash (at most every 30 seconds; Stop and a normal quit still stop it). **Start Hyper Task** checks the app is really running and, if not, shows the exit code and points to Diagnose. **Diagnose Hyper Task** explains exit code 78, flags a starter log still inside Documents, and shows the starter log and what macOS logged about the job.
- **0.12.15** — Mac: drag the rail up and down the right edge, as on Windows. A press that moves more than 4 px is a drag, not a click. The rail stays flush right and on the screen, the open panel is kept on the screen, and the spot is remembered in `app/.railpos` (same format as Windows). The rail window now runs the full height of the screen; clicks still pass through everywhere except the rail, its panel and the bubble.
- **0.12.14** — Mac: clicks on the rail's panel went through to the window behind, and ticks, "seen" marks and Open dashboard did nothing, because messages from the rail and the dashboard stopped reaching the app a few seconds after it started. The page-to-app channel now sends only the newest messages, in a compact form (base64), keeps just the latest clickable-area message, and still works if the app's acknowledgements never land. The log says `bridge: …` if a message can't be read or acknowledgements aren't landing.
- **0.12.13** — Mac: 0.12.12's fix never switched on. Its chip check said "Intel" on Apple Silicon Macs, so they still crashed the same way as 0.12.11. The app now asks macOS for the chip with `uname -m`, and the first log line shows the answer (for example `, Apple Silicon (arm64)`).
- **0.12.12** — Mac: the real fix for Hyper Task quitting a moment after it starts on Apple Silicon (log ends `rail page loaded`, then `NSInternalInconsistencyException … null is not an object` in 0.12.10 or `… undefined is not an object` in 0.12.11, and `Abort trap: 6`). macOS's JavaScript bridge wraps any "no reply wanted" value in a callback, which WebKit then calls, so 0.12.11's `$()` crashed the same way as 0.12.10's `null`. On Apple Silicon the app now gives WebKit a real (empty) reply function, as 0.12.9 did without trouble; Intel Macs keep 0.12.11's behaviour, pending a test there. The log's first startup line now says Apple Silicon or Intel.
- **0.12.11** — Mac: fixes Hyper Task 0.12.10 quitting a moment after it starts (no rail; the log ends `rail page loaded`, then `NSInternalInconsistencyException … null is not an object` and `Abort trap: 6`). The app now hands macOS a true "no reply wanted" when it sends the rail or the Command Centre their data. **Diagnose Hyper Task** now runs the app's main loop for 10 seconds as part of its check, so a crash like this shows up there (`check: CRASHED (exit code …)`) instead of passing.
- **0.12.10** — Mac: Hyper Task now starts on Intel Macs with macOS 15. The real cause of the start-up hang (empty log, full CPU) was that macOS's JavaScript bridge could not create the app's Objective-C callback class on those Macs and looped for ever. The app no longer needs any callbacks: the rail and the Command Centre talk to it through their page titles, and it runs its own event loop. The rail's right-click menu is now a small macOS list. Nothing changes on Windows.
- **0.12.9** — Mac: fixes the most likely cause of Hyper Task hanging at start-up on some Macs (no rail, empty log): the security check now works out the fingerprints inside the app instead of waiting on `shasum`, and every start-up step is written to `app/hypertask.log`, so a problem shows where it happened. New **Diagnose Hyper Task.command** on the Mac (writes `app/diagnose.txt`; ask Claude to "check Hyper Task"). **One scheduled task instead of two:** the first sweep of the day now writes the morning briefing (even if email couldn't be read), so there is one folder to attach and one prompt to keep current. "Update Hyper Task" removes the old `Hyper Task: morning briefing` task, or says how to delete it if it can't. Light and dark: the rail and the Command Centre now always agree on Windows too; the app sends the saved sun/moon choice and the computer's own setting to the dashboard.
- **0.12.8** — Sweeps and the morning briefing now work on computers that give Claude no shell (seen on Windows: file tools only, no `device_bash`). A run no longer edits the data files: it writes one **change file** into `hyper-task/bridge/inbox/` and the Hyper Task app (Mac and Windows) merges it under the same rules as before, enforced in the app now: a dashboard tick made during a run always wins, one task per link, user priorities never lowered, no `top3`. Without a shell a run reads with the copy-in file tool and writes with the copy-back tool. Processed files go to `bridge/inbox/done/` (or `failed/`, with the reason in the log). Update re-renders the rules and prompts and updates both scheduled tasks with `update_trigger`; the app must be running for a run's changes to appear.
- **0.12.7** — Gmail: the sweep now lists new senders for approval (addresses only, no content), and picks up a newly approved sender's last 7 days. It uses the Gmail connector's metadata-only search (sender and date, no subject or preview), skips Promotions, Social and automated senders, and may only add waiting senders to `app/pending-senders.json`, never approve anyone. Microsoft 365 is unchanged until its connector is confirmed to list senders without subjects. Update re-renders the rules and sweep prompt and updates the scheduled sweep with `update_trigger`.
- **0.12.6** — Rail tasks get the dashboard's dismiss ×: no longer matters, kept in the file, never counted as done, with Undo. On the Mac it shows when you hover a task; on Windows it sits at the right of each task.
- **0.12.5** — Approved senders: Claude never reads an email unless the sender is approved.
  - The list is `AI-Amplified-Programme/context/approved-senders.json` (people, or a whole organisation's domain; never a public mail domain like gmail.com). Setup and Update propose a starting list from your own addresses, people you email and your company domain; you confirm it. With no list, no email is read.
  - Apple Mail and desktop Outlook: the Hyper Task app exports approved senders' mail only. Anyone else is listed by name and address on the dashboard's **New senders** card, with Approve, Approve all @domain and Ignore.
  - Gmail and Microsoft 365: sweeps put the sender filter in the search itself and check each result before opening it. Every skill follows the same rule (command-centre standing rules); calendar invites from unapproved organisers give title, time and place only.
  - Only the leader approves (chat, or the dashboard button); a sweep never writes the list, and drafts go only to approved senders. `shared/senders.py` manages it; the security audit reports it.
- **0.12.4** — Fixes from Windows testing.
  - Windows rail: the icons are drawn as the same line icons the Mac rail uses (no icon font), so the buttons show on every PC; badge numbers use Windows text drawing.
  - The Tuitiv tile has the Mac's rounding (15 px) on Windows too.
  - The rail sits flush against the right edge of the screen on Mac and Windows, still rounded at every corner.
  - Command Centre: the tab bar stays at the top down to 960 px wide (it dropped to the bottom below 1,180 px, which caught laptops at 150% scaling).
- **0.12.3** — Windows: the rail stays pinned to the screen edge when monitors are plugged in or removed, a laptop is docked, or a resolution changes (it re-checks every 3 seconds). New tray menu items: **Move rail to next screen** (remembered in `hyper-task/app/.railscreen`) and **Keep rail on the main display**. The rail's height is saved as a share of the screen, so it lands in the same place on a different resolution.
- **0.12.2** — The rail follows the Command Centre's sun/moon toggle (Mac and Windows). The choice is saved in `hyper-task/app/.theme` and kept after a restart; toggling back to the computer's setting makes both follow the computer again.
- **0.12.1** — Fixes from first testing.
  - The rail, its blur and the live Command Centre follow the computer's light/dark setting within about 3 seconds (Mac and Windows).
  - Pro setup ends by offering to set up Hyper Task now or later; an upgraded workspace without Hyper Task is offered it when the Command Centre opens, and any leftover Command Centre tasks move into Hyper Task.
  - Windows: the rail's dashboard button finds the Command Centre window, not Explorer or a browser tab.
  - People Context upgrade keeps email patterns for starred people and reads "weekly"/"monthly" rhythms.
  - Shorter Advisory Council and Chief of Staff descriptions (the installer limit is 1,024 characters); the build now checks every skill.
- **0.12.0** — Hyper Task joins the programme (Pro).
  - One task list: Hyper Task's `tasks.json` (schema v1 with optional `side`, `people`, `owner`,
    `objective_id`, `who`). Command Centre tasks move across on first build (backed up first).
  - New Command Centre: frosted glass, light and dark, phone width. Tabs: Today, Hyper Task, People,
    Strategy (Objectives, Metrics, Risks, Competitors), Life; Setup, Programme map, Connected sources and
    Workflows in the avatar menu; ⌘K search everywhere.
  - Inside the Hyper Task app the Command Centre is live: ticks, pins, moves, drafts and habit ticks save
    straight to the files. Clicking a rail alert or the rail's dashboard icon opens it on Hyper Task.
  - The rail in glass, light and dark, on Mac (native blur) and Windows (system light/dark colours,
    rounded panel on Windows 11). Its People slot is live.
  - People Context rebuilt on one `people.json` (work and personal together, `side` on each person);
    follow-ups are Hyper Task tasks; the sweep keeps the radar current; the People tab replaces its own
    dashboard.
  - Objectives carry stable ids; metrics have a home in the data file; the old dashboard's name is gone everywhere.
  - Advisory Council (Pro) ships.
- **0.11.0** — Competitive capture and the Competitors tab; Chief of Staff; Core and Pro editions.

### Hyper Task app history (before it joined the programme)
- 0.4.6 — The Three: smaller numbers and headings, two-line note previews.
- 0.4.4 — Keystone Habits: a 12-week trend line per habit; ticks kept for 400 days.
- 0.4.0 — Rail attention states: new urgent flashes red until seen, orange until placed on the board.
- 0.3.0 — Branded rail with the Tuitiv mark; security layer (`lock.py` fingerprints, drafts only).
- 0.2.0 — Windows app; Gmail, Google Calendar, Outlook / Microsoft 365, Apple Mail and Calendar, classic Outlook.
- 0.1.0 — First release: Mac app, rail, dashboard, sweep and briefing on task store schema v1.
