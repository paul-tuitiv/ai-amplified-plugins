# Programme data stores

The AI Amplified Programme keeps its live data in three JSON files. One schema per file, shared by
every skill, the Hyper Task desktop app (Mac and Windows) and the Command Centre. Machine-readable
versions sit next to this file; check any file with `validate.py <file>`.

| File | Where | Written by |
|---|---|---|
| `tasks.json` | `AI-Amplified-Programme/hyper-task/` | Hyper Task app (ticks, pins, moves, and the sweep's change files), the hyper-task and people-context skills |
| `habits.json` | `AI-Amplified-Programme/hyper-task/` | Hyper Task app (Life tab ticks), the hyper-task skill |
| `people.json` | `AI-Amplified-Programme/people/` | people-context skill, the Hyper Task app (the sweep's radar changes), stakeholder-map-capture |

Work and personal live in the same files (decision D11). Every person carries `side`; a task's side is
its own `side` field, else the side of its area (`app/config.json` → `areas[].side`), else `work`.

## Task store, version 1 (with the 1.1 additions)

```json
{"schema_version": 1, "updated": "<ISO time>", "last_sweep": "<ISO time or null>",
 "tasks": [ ... ], "drafts": [ ... ]}
```

| Field | Type | Meaning |
|---|---|---|
| `id` | `t001`… | Assigned once, never reused. |
| `title` | text | Short, imperative. |
| `notes` | text | Detail, who it came from. |
| `status` | `open` · `in_progress` · `waiting` · `done` · `dismissed` | See rules below. |
| `waiting_on` | text or null | Who it is waiting on, when `status` is `waiting`. |
| `priority` | `urgent` · `high` · `medium` · `low` | A judgement, not a date rule. |
| `priority_set_by` | `user` · `assistant` | The assistant never lowers a `user` priority. |
| `area` | key from config | e.g. `work`, `finance`, `family`. |
| `area_guessed` | bool | True when the assistant was unsure. |
| `seen_at` | datetime | Set by the rail when the person opens the panel showing this urgent task. |
| `injection_suspected` | bool | An email asked for an action; nothing happens until the person approves it. |
| `category` | text or null | Optional finer label. |
| `work_on` | date or null | The day the person plans to do it. Drives Today and the board. |
| `due` | date or null | Hard deadline or the date of the commitment. |
| `due_note` | text or null | e.g. "approx., email said end of month". |
| `top3` | 1, 2, 3 or null | Today's pinned Three. |
| `minutes` | integer or null | Estimate. |
| `source` | `email` · `calendar` · `manual` · `checkin` · `import` | Where it came from. |
| `link` | URL or null | Email thread or event. **The de-duplication key.** |
| `created_at`, `updated_at` | ISO time | |
| `status_changed_at`, `status_changed_by` | ISO time; `dashboard` · `user` · `assistant` | Who last changed the status, and when. |
| **1.1** `side` | `work` · `personal` | Optional. Overrides the area's side. |
| **1.1** `people` | `["p001", …]` | Optional. People this task is about (a follow-up). |
| **1.1** `owner` | `me` · `them` | Optional, for follow-ups: who owes it. `them` → usually `waiting`. |
| **1.1** `objective_id` | text or null | Optional. The stable id of the objective it moves. |
| **1.1** `who` | text or null | Optional. A short name it is for (a child, say). Shows as a chip in Life. |

Drafts (email replies awaiting approval):
`{id: "d001", to, subject, body, area, task_id, link, status: waiting|sent|dismissed, created_at,
status_changed_at, status_changed_by}`

## People store, version 1

```json
{"schema_version": 1, "updated": "<ISO time>", "last_radar": "<ISO time or null>",
 "categories": [{"key": "team", "label": "Team", "side": "work", "cadence_days": 7, "capture": "goals, workload, wins"}],
 "people": [ ... ]}
```

| Field | Meaning |
|---|---|
| `id` | `p001`… Assigned once, never reused. |
| `name` | Display name. Clients and anyone confidential by code only (`code_name: true`). |
| `org`, `role` | Organisation and role or relationship. |
| `category` | Key from `categories`. Category is a field, never a folder. |
| `side` | `work` or `personal`. |
| `starred` | `true` = a card, a notes file, prep and nudges. `false` = radar only. |
| `status` | `active` or `archived` (unstarred and stepped back). Nothing is deleted. |
| `cadence_days` | How long between conversations before a nudge. |
| `birthday` | `MM-DD` or `YYYY-MM-DD`. |
| `key_dates` | `[{label, date}]`. |
| `last_contact` | `{date, source: email · calendar · debrief · transcript · manual}`. |
| `first_contact` | Date. Recorded once by the radar, never overwritten. |
| `radar` | `{threads_90d, threads_12m, who_starts: me · them · both, last_email}`. Contact patterns only, never content. |
| `next`, `style`, `hot` | One line each: the next thing to raise; how to work with them; what they care about. |
| `gift_ideas`, `people_of_theirs` | Short text. |
| `objective_ids` | Objectives their work links to. |
| `notes_file` | `notes/p001.md`: the profile prose and the dated notes, newest first. |

Follow-ups are **tasks** in `tasks.json` with `people: ["p001"]` (owner `me` for what you owe,
`them` + `waiting` for what they owe). There is no separate follow-up list.

## Rules every writer follows

1. **Nothing is deleted.** Finished → `done`; no longer matters → `dismissed`; a person you step back
   from → `starred: false` or `status: archived`.
2. **The person's choices win.** If `status_changed_by` is `dashboard` or `user`, an assistant run never
   changes that task's status back. A `done`, `dismissed` or `sent` item is never reopened.
3. **Merge on save.** Re-read the file just before saving, apply your own edits one item at a time, skip
   any item whose `status_changed_at` (or `updated_at` for people) is later than when you started, and
   save atomically (temp file, validate, rename). `store.py` does all of this.
4. **One task per link.** Before creating a task from an email or event, match on `link`.
5. **Dates** are `YYYY-MM-DD`; times are ISO 8601 with offset, in the person's time zone.
6. **Unknown fields are kept**, so newer versions don't break older readers.

## Change files (scheduled runs, from 0.12.8)

Sweeps and briefings never write the stores above. Each run writes one change file,
`hyper-task/bridge/inbox/<run>-<UTC YYYYMMDDTHHMMSSZ>.json`, and the Hyper Task app merges it under the
rules above (enforced in the app, Mac and Windows alike) and moves it to `bridge/inbox/done/` or
`bridge/inbox/failed/`. This works whether or not Claude has a shell on the computer, and makes the app
the only writer during a run. The format (`"type": "hyper-task-changes", "version": 1`) is in the
installed `ASSISTANT_RULES.md` → "Change file".

## Converting older files

- A Hyper Task folder from before the programme merge: `migrate_programme.py` (in `shared/`) moves it
  under `AI-Amplified-Programme/hyper-task/` and carries Command Centre tasks into `tasks.json`.
- A Hyper Task `tasks.json` from before schema v1: `migrate_hypertask_v0.py <old> <new>`.
- People Context folders (one folder per person): `migrate_programme.py --people`.
