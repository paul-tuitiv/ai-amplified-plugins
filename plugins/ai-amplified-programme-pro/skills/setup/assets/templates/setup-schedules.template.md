# Set up my AI Amplified schedules

_Written by AI Amplified setup on {{DATE}}. For Claude, in an ordinary Cowork task outside any Claude project, with this workspace folder (`{{WORKSPACE}}`) chosen. It works whether or not the AI Amplified plugin is loaded in that task._

The client has asked you to create their AI Amplified scheduled tasks. Do exactly what this file says,
and nothing more. Don't list, suggest or comment on any other schedule, feature or missing context: the
client has just finished setup, and everything else starts later on purpose.

## 1. Check where you are

You need the Claude desktop app's own scheduler: load `create_trigger` and check it has a
`requires_local_device` parameter. If it hasn't, or this chat is inside a Claude project, stop and say:
"Please start a new Cowork task that isn't in a project, choose your `{{WORKSPACE}}` folder, and say
'set up my AI Amplified schedules' again." Create nothing here.

## 2. The tasks to create

{{TASKS}}

For each task:

1. `list_triggers`. If a task with the same name exists and is already the computer kind (a bound
   device, or the folder listed in `derived_state.folders`), update it with `update_trigger` instead of
   creating a second. Ask the client once: "Did an earlier setup create these schedules inside a
   project?" Those can't reach the computer; you'll ask them to delete them at the end.
2. `create_trigger` with the name, schedule and prompt below, `requires_local_device: true`, and the
   folder in `folders` if that parameter exists.
3. `list_triggers` again and check `derived_state.folders` lists the folder. If it doesn't, ask the
   client to choose it once: "In the Claude desktop app, open **Scheduled**, open **<task name>**, and
   under **Local folder** choose `<folder>`. If the task isn't listed, press **Show** on the line about
   hidden tasks." Wait for them, then check again.

## 3. Prove it works

{{PROOF}}

Only after that, tell the client in three short lines: what is scheduled and when, that their Mac must
be awake with Claude open (and Hyper Task running, for the sweep), and, if they had project-made
schedules, to delete those now: "In **Scheduled**, open the old one in your project, **⋯** → **Delete**."
If a run asked for approval, tell them to switch the task to automatic approval in its settings, and run
it again. Never say a schedule is working because a run says "succeeded": only a saved file counts.
