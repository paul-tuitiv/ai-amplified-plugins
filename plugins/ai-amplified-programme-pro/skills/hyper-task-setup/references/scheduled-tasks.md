# Scheduled task: the sweep (it also writes the morning briefing)

One scheduled task does the thinking: the sweep, three times a day by default. Its first run each day also
writes the morning briefing (step 8b of the prompt). Up to 0.12.8 there was a second task, `Hyper Task:
morning briefing`; Update removes it (SKILL.md → Update, step 4c).
 Create them with the scheduled-task tools (load them with
ToolSearch: `create_trigger`, `fire_trigger`, `list_triggers`, `update_trigger`).

## The folder rule (learned the hard way)

Runs only see the programme's files if the folder is attached **through the Claude desktop app's
own approval step**. Attach the person's **`AI-Amplified-Programme`** folder: not the `hyper-task` folder
inside it (the sweep also reads `context/approved-senders.json` and updates the people radar in
`people/`), and not the folder above it (too much access for an unattended task, and the prompts find
the folder by the name `AI-Amplified-Programme`). Tell the person exactly that: "the folder called
AI-Amplified-Programme, not the one above it or the one inside it". Naming the folder in `create_trigger`'s `folders` field produced tasks whose
runs reported success but saw no folders and wrote nothing.

So:
1. `create_trigger` with `requires_local_device: true` and **no `folders` field**.
2. Ask the person to open the task in the desktop app (sidebar → Scheduled), add their
   `AI-Amplified-Programme` folder, and approve. Tell them how to find it, in these words: "In the Claude desktop app, open **Scheduled** in the sidebar. If the task isn't in the list, look for a line like "7 hidden tasks that Claude set up in Slack, a project or Claude Code" and press **Show**: tasks Claude creates in a project are often listed there."
   The task is called **Hyper Task: sweep** (or the name you gave it). Wait for them to say done.
3. `list_triggers` and confirm `derived_state.folders` now lists the folder.
4. Make sure the Hyper Task app is running (the rail is on the screen edge), `fire_trigger`, wait a few minutes, then **check the run
   saved something**: a new file in `hyper-task/bridge/inbox/done/` (merged) and a fresh "inbox: merged"
   line in `app/hypertask.log`. A file left in `bridge/inbox/` means the app isn't running; one in
   `bridge/inbox/failed/` was refused (the log says why). A run that says "succeeded" proves nothing on
   its own.

**Finding it later.** Whenever you send someone to Scheduled for a task this plugin made (the sweep, the
people sweep, the monthly context review), add the same line about **Show**. It reads correctly whether
or not the task is hidden.

## How runs save (change-file v1, from 0.12.8)
Runs never edit the data files. Each writes one change file into `hyper-task/bridge/inbox/` and the
Hyper Task app merges it (`ASSISTANT_RULES.md` → "Change file"). With a shell on the computer the run
writes it with `device_bash`; without one (some Windows PCs) it reads with `device_stage_files` and
writes with `device_commit_files`. Either way the app is the only writer, so a sweep can't undo a tick
made on the dashboard while it ran. A run therefore needs, on the computer: the folder attached, and
either `device_bash` or the copy-in and copy-back file tools.

## The prompt
`render_setup.py` writes the prompt, already filled in for the person's computer, folder and email
and calendar sources:
- `prompts/sweep.txt` → task name `Hyper Task: sweep`, cron `CRON_TZ=<timezone> <m> <h1>,<h2>,<h3> * * *`
  from the sweep times. The first time of day is when the briefing arrives (a few minutes after it).

Never create a separate briefing task: a sweep writes the briefing whenever `briefing.json` isn't dated
today, so a second task only adds a second notification. Use the prompt verbatim. To change the wording for every customer, edit `assets/templates/*.prompt.txt` or
`assets/providers.py`, never a person's copy.

## Connectors on the task
The scheduled task inherits the connectors connected to the account. Before creating it, make sure the
ones `render_setup.py` listed are connected (Gmail / Google Calendar, or Microsoft 365 / Outlook).

Tell the person in one sentence which approval setting the task got (the create result reports
`permission_mode`). If runs will ask for approval, they can switch the task to automatic approval in
its settings, otherwise unattended runs stop.
