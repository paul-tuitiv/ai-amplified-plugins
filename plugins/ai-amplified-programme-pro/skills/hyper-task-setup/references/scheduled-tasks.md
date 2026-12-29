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

## Where the schedules are made (0.14.8)

**Never inside a Claude project.** A scheduled task created from a project belongs to that project: each
run starts a new project thread with no access to the computer, asks to connect it (a card the person
must approve), and the task has no **Local folder** setting to fix that. Tested 29 December 2026, twice,
plus Paul's own run in a fresh Cowork project. Waking the setup thread instead (so runs borrow its
access) was tried and rejected: it depends on one thread staying open and gives the sweep that thread's
whole folder.

**How to tell where you are:** load `create_trigger` and look at its parameters. If it has
`requires_local_device` (and usually `folders`), you're in the desktop app's own scheduler: carry on
below. If it has neither, or anything says this is a project (the app shows one, or `create_trigger` /
`list_triggers` mention "this project" or "a project thread"), **create nothing**. Instead give the person
one line to send from an ordinary chat:

> **One more step, about two minutes:** in the Claude desktop app, start a **new Cowork task that isn't in
> a project**, choose your workspace folder (`<workspace folder name>`) when it asks, and say:
> **set up my AI Amplified schedules, following AI-Amplified-Programme/setup-schedules.md**

Give it as **one button** where you can (setup Step 10, "The button": a `claude://cowork/new` link
from `welcome.py --phase link` that opens that chat with the folder and message filled in), with the
line above as the fallback. Write the file first, as setup Step 10 says (the template is
`<plugin-root>/skills/setup/assets/templates/setup-schedules.template.md`): it carries everything the
other chat needs, so it works even when the plugin isn't loaded there.

This holds even when the person says "set up my AI Amplified schedules" **inside** a project and
project schedules already exist: those are the broken kind (or a workaround that wakes one thread), so
never answer "already set up". Give the line, and say the project ones can be paused once the new ones
have saved.

Record that the schedules are still to do (setup passes `--schedules pending` to the completion page).

**In the ordinary chat** ("set up my AI Amplified schedules"; also when hyper-task-setup or setup runs
there directly): if `AI-Amplified-Programme/setup-schedules.md` exists, follow it. Otherwise make each
task this plugin needs, then prove it. Say nothing about other schedules or missing context:

| Task | Prompt | Folder | Schedule |
| --- | --- | --- | --- |
| `Hyper Task: sweep` (Pro with Hyper Task) | `hyper-task/prompts/sweep.txt`, verbatim | `AI-Amplified-Programme` | the sweep times (below) |
| `AI Amplified: monthly context review` (if they said yes in setup Step 10, or say yes now) | setup Step 10's prompt | the whole workspace folder (it reads `Outputs/` too) | first Monday, 09:00 |

1. Before creating, `list_triggers`. Update a task with that name (`update_trigger`) only if it's
   already the computer kind (it shows a bound device or `requires_local_device`, or lists the folder
   in `derived_state.folders`). One that belongs to a project, or wakes a chat, is the broken kind:
   **create a new one** beside it, prove it saved (step 4), then ask the person to delete the old one
   ("In **Scheduled**, open the old **<name>** in your project, **⋯** → **Delete**"), so there aren't
   two. A project's tasks may not show in this list at all; ask the person once whether they had
   schedules from an earlier setup in a project.
2. `create_trigger` with `requires_local_device: true`. If it has a `folders` field, pass the folder
   above; otherwise leave it out.
3. `list_triggers` and read `derived_state.folders`. If the folder isn't listed (up to 0.12.x the
   `folders` field produced runs that saw nothing), ask the person to add it **once** (Paul agreed this is fine, 29 December 2026); give the folder each
   task needs, from the table: "In the Claude
   desktop app, open **Scheduled**, open **<task name>**, and in **Local folder** choose
   `<folder>`. If it isn't listed, press **Show** on the line about hidden tasks." Wait, then check again.
4. **Prove it saved.** Make sure Hyper Task is running, `fire_trigger` the sweep, wait a few minutes,
   and look for a new file in `hyper-task/bridge/inbox/done/` and a fresh "inbox: merged" line in
   `app/hypertask.log`. If the run asked for anything (a folder or tool approval), tell the person to
   switch the task to automatic approval in its settings and fire it again: a run that asks can't run
   unattended. For the monthly review, don't fire it (it would run the review); check that
   `derived_state.folders` lists the workspace folder.
5. Only then say scheduling is done. "Succeeded" on its own proves nothing.

The person can close that chat afterwards: the tasks belong to the desktop app, not to the chat.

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
