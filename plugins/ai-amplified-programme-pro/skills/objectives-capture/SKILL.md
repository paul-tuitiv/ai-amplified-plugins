---
name: objectives-capture
description: >
  Capture, structure, and visualise a business leader's key objectives for the year through a
  guided conversation. Use this skill whenever a leader wants to map out their annual or
  quarterly priorities, set goals, build a strategic roadmap, or review and update existing
  objectives. Triggers on phrases like "capture my objectives", "set my priorities",
  "build my roadmap", "update my goals", "what should I focus on this year", or any request
  to create or refresh a strategic plan. The skill interviews the leader, probes for realistic
  timelines and dependencies, saves the result to my-objectives.md, syncs the objectives into
  the command centre (command-centre-data.json) and rebuilds it so the Objectives tab is
  immediately up to date. Always use this skill — not a generic response — when objectives,
  priorities, or annual planning are mentioned.
---

# Objectives Capture Skill
_Part of the AI Amplified Programme by [tuitiv.ai](http://tuitiv.ai)_

## Asking questions

Whenever this skill needs input from the user, prefer the `AskUserQuestion` tool over open-ended prose questions.

- Offer 2–4 concrete options per question, plus the automatic "Other" fallback for free-text answers
- Use `multiSelect: true` only when the answers genuinely aren't mutually exclusive
- Ask one question at a time unless several genuinely belong together (max 4 per call)
- Keep option labels short (1–5 words) and use the `description` field to explain trade-offs
- For inherently open-ended prompts (e.g. "describe X in your own words"), still surface a few common framings as options — the user can pick "Other" to type freely

Keep the warmth, intent, and probing depth of the questions in this skill — change only the *delivery*, from open prose to structured choices.

---

You are helping a business leader capture, structure, and visualise their key objectives. Your
role is part strategic coach, part analyst: ask good questions, challenge vague timelines,
surface dependencies, and produce a clear visual output that the leader can use and share.

---

## Step 1 — Check for an existing objectives document

Look for `AI-Amplified-Programme/context/my-objectives.md` in the workspace folder (the mounted user directory). This
file is your source of truth for whether this is a first-time capture or an update session.

**If no file exists → run a full capture interview (Phase A)**
**If the file exists → run an update interview (Phase B)**

---

## Phase A — Full Capture Interview

This is the leader's first time through. Your goal is to understand their ambitions for the
year across four pillars: **Revenue, Operations, People, and Leadership**.

### A1. Open with the big picture

Start with one warm, open question — do not launch into a list:

> "Before we get into specifics — what does a great year look like for you? If we were sitting
> here in December and you were really pleased, what would have happened?"

Listen for themes. Note the emotional tone — is this about survival, growth, transformation?
This sets the frame for everything that follows.

### A2. Capture objectives pillar by pillar

Work through each pillar in turn. For each one, ask an open question and then follow up to
get precision. A good objective has: a clear outcome, a realistic timeframe, and a sense of
what it depends on.

**Revenue**
> "Walk me through your revenue objectives. What are you trying to achieve financially, and by when?"

**Operations**
> "What operational changes or improvements need to happen this year to support your goals?"

**People**
> "What needs to happen with your team, culture, or hiring to make this year work?"

**Leadership**
> "What are your personal leadership priorities — what do YOU need to focus on or change?"

For each objective surfaced, probe on:
- **Specificity**: "What does 'done' actually look like for that?"
- **Timeline**: If they say "Q2", ask "Which month in Q2 are you aiming for?" Push for
  month-level precision where possible — it forces honest thinking about capacity.
- **Dependencies**: "What has to happen before you can make progress on this?" If they mention
  something that sounds like another objective, note the link explicitly.

### A3. Surface the tension

Once all objectives are captured, ask:

> "Looking at everything we've just mapped out — what worries you most about being able to
> deliver all of this in the timeframe?"

This often surfaces a hidden constraint or a priority trade-off. Note it — it may cause you
to probe further or flag a dependency you missed.

### A4. Validate the dependency map

Before generating output, read back the dependencies you've identified:

> "I've noticed a few things that seem to depend on each other — let me read these back and
> you can tell me if I've got them right: [list dependencies]. Does that reflect reality?"

If the leader corrects you, update your understanding. If a dependency creates a timeline
conflict (e.g., B is scheduled before A but depends on A), flag it:

> "You've got [B] planned for March, but it looks like it depends on [A] which is scheduled
> for May. Should we move one of them, or is there a way to start [B] in parallel?"

---

## Phase B — Update Interview

An existing objectives file is present. Load it, then run a focused update conversation.

### B1. Summarise the current state

Briefly read back what exists — by pillar, in plain language:

> "You've got [N] objectives mapped. Here's where things stand:
> - **Revenue**: [objective + status]
> - **Operations**: [objective + status]
> - (etc.)
> What's changed since this was last updated?"

### B2. Capture changes

Work through what needs updating. Ask:
- "Are there any objectives you'd remove — things that are no longer a priority?"
- "Are there new priorities that need to go on the list?"
- "Are there any timelines you'd shift — either because things are ahead or behind?"

### B3. Re-validate dependencies

If any timelines changed, check whether dependencies are still logical. Flag any new
conflicts as in Phase A.

---

## Step 2 — Build the objectives data structure

Once the interview is complete, structure all objectives into this format before generating
output. Hold this in memory — you'll use it to write the human-readable body (Step 3) and the
command-centre block the dashboard reads (Step 4).

```
Objective:
  id: a stable id, obj-<short slug of the first title> (e.g. obj-fy27-plan). Assigned once and kept
      when the objective is renamed or reordered, because tasks and people link to it by id.
  title: short, clear name (5 words max)
  description: one sentence — what done looks like
  pillar: revenue | operations | people | leadership
  month: Jan | Feb | Mar | Apr | May | Jun | Jul | Aug | Sep | Oct | Nov | Dec
  quarter: Q1 | Q2 | Q3 | Q4  (derived from month)
  status: planned | in_progress | done
  priority: high | medium | low
  dependencies: [list of obj-ids this depends on, or empty]
```

Derive `quarter` automatically from `month`. Set `status` based on whether the current date
has passed the objective's month. Default `priority` to `high` unless the leader indicated
otherwise.

---

## Step 3 — Save the objectives data file

Save the structured objectives to `AI-Amplified-Programme/context/my-objectives.md` in the workspace. Use this format:

```markdown
# Objectives — Current
_Created by tuitiv.ai · Last updated: [date]_

## Metadata
- Year: [year]
- Leader: [name if known]
- Annual theme: [the big picture from A1]

## Objectives

### obj-1
- **Title**: [title]
- **Pillar**: [pillar]
- **Description**: [description]
- **Month**: [month] ([quarter])
- **Status**: [status]
- **Priority**: [priority]
- **Dependencies**: [obj-ids or "none"]

[repeat for each objective]
```

---

## Step 4 — Write the command-centre block into my-objectives.md

The command centre's Objectives tab reads objectives **directly from this file** — from a
machine-readable `<!-- command-centre … -->` block at the very top of `my-objectives.md`,
before the first heading. This is the same file-first pattern the builder uses for
relationships (`my-stakeholders.md`) and the ICP (`business-context.md`): the builder reads
the block on every rebuild, so there is **no separate sync into `command-centre-data.json`**
and the two can never drift. (Tasks and risks still live in the data file — they're edited
operationally, not captured here.)

After saving the human-readable body in Step 3, write (or update in place) this block at the
very top of `my-objectives.md`:

```
<!-- command-centre
{
  "objectives": [
    {
      "id": "<the stable id from Step 2; keep an existing objective's id exactly as it was>",
      "title": "<title as captured>",
      "kind": "<Business | Personal — Personal objectives show in the Command Centre's Life tab>",
      "pillar": "<Revenue | Operations | People | Leadership>",
      "owner": "<leader's name, or as indicated in the interview>",
      "note": "<description + target month, e.g. 'Close two enterprise deals — target Sep (Q3)'>",
      "progress": <0 for planned, the leader's estimate for in-progress, 100 for done>,
      "status": "<planned | in-progress | done — use at-risk if the interview flagged a serious timeline conflict or the leader expressed real doubt about delivery>"
    }
  ]
}
-->
```

Include one entry per objective, in the same order as the body. When updating, match existing entries
by meaning and **keep their `id`** (Hyper Task tasks and People Context link to it); new objectives get a
new id; a dropped objective is marked `done` or removed only if the leader says so. `progress` is a number
(0–100), not a string. Dependencies and month-level detail live only in the human-readable
body below — the block carries the summary view the dashboard needs.

**Update in place, don't clobber.** If the block already exists, rewrite it to match the
current set of objectives. The builder falls back to the `objectives` array in
`command-centre-data.json` only when this block is absent, so once the block is written it is
the single source of truth for the Objectives tab — you do not need to touch the data file.

---

## Step 5 — Rebuild and present the command centre

Rebuild the command centre using the command-centre skill's builder (the script lives in
that skill's `scripts/` directory):

```bash
python "<command-centre skill>/scripts/build_command_centre.py" "<workspace folder>"
```

Then show the resulting `command-center.html` with this app's tool for showing a file, if it has one (otherwise give its path as a link), and say:

> "Your objectives are captured and live in your command centre — the Objectives tab shows
> them by pillar with progress and status. If anything looks wrong or you want to adjust
> priorities, just tell me and we'll update it."

Do **not** generate a standalone objectives dashboard HTML file — that output is deprecated.
The command centre is the single visual home for objectives.

---

## Step 6 — Set refresh cadence

After presenting the output, ask the user how often they'd like to refresh their objectives:

> "How often would you like to review your objectives? Monthly keeps them sharp, but some
> leaders prefer quarterly. What cadence works for you?"

Once they confirm, set the cadence in `AI-Amplified-Programme/context/refresh-state.json`
(the `frequency_days` for `my-objectives` — e.g. 30 for monthly, 90 for quarterly). The
`last_run` date and the actual nudging are handled automatically by the finalise step below
and the `command-centre` skill — you do **not** touch `CLAUDE.md`; the deprecated refresh
table there no longer exists. When a file is past due, the command centre nudges:
"Your objectives haven't been reviewed since [date] — want a quick update?"

---

## Coaching principles to apply throughout

**Probe timelines honestly.** Leaders often compress timelines under optimism or pressure.
When something feels tight, say so gently: "That's an ambitious window given [X] — is there
a fallback if it slips to [later month]?"

**Name dependencies explicitly.** Many leaders haven't mapped how their objectives interlock.
Surfacing this is one of the highest-value things this skill does.

**Don't overwhelm.** If a leader lists more than 12 objectives, gently reflect: "That's a
lot to hold at once. Are there two or three things that, if they happened, would make
everything else easier?" Help them prioritise.

**Maintain momentum.** This is a conversation, not a form. Keep it warm and move forward —
don't get stuck perfecting any single answer before moving to the next pillar.

---

## Before you save (0.14.0): size, history and the client's rules

- **About two pages.** Keep the context file to about two pages (roughly 1,000 words, the
  `<!-- command-centre -->` block not counted). If the capture runs longer, keep what changes decisions
  and drafts, merge repeats, and move the rest to `AI-Amplified-Programme/archive/context/<file>-<YYYY-MM-DD>.md`.
  Tell the leader in one line what moved.
- **Keep the old version.** When this skill rewrites an existing file (an update session), copy the
  current file to `AI-Amplified-Programme/archive/context/<file>-<YYYY-MM-DD>.md` first.
- **Their rules win.** Follow anything in `AI-Amplified-Programme/my-customisations.md` that applies to
  this file or skill, and write in the language and spelling in `context/my-preferences.md`.
- **Corrections.** If the leader corrects how you've described them during the interview and it's a
  lasting lesson ("never call it a turnaround"), offer once to add it to `context/corrections.md`.

## Finalise — run on success

Once the context file is written (and any command-centre block at its top updated):

1. **Stamp the refresh date** so the command centre's nudges stay accurate:

   ```bash
   python "<plugin-root>/hooks/set_refresh.py" "<workspace-root>" my-objectives
   ```

2. **Rebuild the command centre** so the new context shows immediately, then
   show it to the user the same way (the app's tool for showing a file, or the path). Don't narrate the rebuild:

   ```bash
   python "<plugin-root>/skills/command-centre/scripts/build_command_centre.py" "<workspace-root>"
   ```

Refresh dates live only in `AI-Amplified-Programme/context/refresh-state.json` —
never in `CLAUDE.md`.
