---
name: context-review
description: >
  The AI Amplified monthly context review: keeps the leader's context files current, short and
  consistent. Lists the files that are due, drafts each change from last month's work as a short before
  and after, writes only what the leader approves, removes duplicates (the newer line wins when two
  conflict), keeps each file to about two pages and corrections to about 30 lessons, archives what it
  removes, writes recent-work.md, tidies Outputs, and asks whether objectives or key people have
  changed. Runs as the scheduled monthly task, or on "context review", "monthly review", "review my
  context", "are my files up to date", "tidy my context", "what's out of date".
---

# Context review
_Part of the AI Amplified Programme by [tuitiv.ai](http://tuitiv.ai)_

Context improves mostly as the leader works: they ask Claude to remember something, or agree when
Claude offers. This monthly review is the safety net. It catches what's gone stale, keeps the files
short enough to be useful, and records what happened last month so the next conversation can pick it
up.

Write every message in the leader's spelling (`context/my-preferences.md` → `Spelling:`). Follow
`AI-Amplified-Programme/my-customisations.md` wherever it says anything about context or the review.

## The rules this skill keeps

- **Nothing changes without approval.** Every change is shown as a short before and after first. The
  leader can approve all, pick some, or skip the review.
- **Never delete.** Lines removed from a context file go to
  `AI-Amplified-Programme/archive/context/<file>-<YYYY-MM-DD>.md` (add to that file if it exists).
  Files go to `archive/`.
- **Size limits.** Each context file about two pages (roughly 1,000 words); `corrections.md` about 30
  lessons. A capture file over the limit gets a merge proposal, not a cut.
- **Newer wins.** When two lines in a file conflict, keep the newer (by the file's change log, a date
  on the line, or the leader's answer) and archive the older.
- **Facts are the leader's.** Don't invent a change because a month has passed. If you can't find
  evidence that something changed, the file is current: say so and stamp it.

## When it runs

- **Scheduled:** "AI Amplified: monthly context review", first Monday of the month (setup Step 10).
  A scheduled run may have nobody watching: do steps 1 to 3 and write `recent-work.md` (step 5,
  it's a record, not the leader's context), then stop and leave the proposals as one message for the
  leader to approve. Don't change any other context file without a reply.
- **On request:** run all the steps in the conversation.

## Step 1: What's due

1. Read `AI-Amplified-Programme/context/refresh-state.json`. A file is **due** when `last_run` plus
   `frequency_days` is today or earlier, or it has no `last_run`. (Defaults: objectives every 30 days,
   competitors every 90, the rest every 180.)
2. Every month, whatever is due, also check the **size** of every context file and of `corrections.md`,
   and look for **duplicates and conflicts** in `my-preferences.md`, `corrections.md` and `examples.md`.
3. Show the leader a short list: due files, files over size, and anything with duplicates. "Nothing
   due" is a fine answer; then go to step 5.

## Step 2: What happened last month

Gather evidence, lightly:

- `Outputs/_index.md` (or `AI-Amplified-Programme/outputs/_index.md` if they haven't moved): lines
  dated in the last month. Open a file only when its summary suggests a fact that may belong in context
  (a price, a hire, a launch date, a decision, a new person).
- The project's memory, if this app gives you one. If it can't be read (a scheduled run may not have
  it), say so in one line and use the files and outputs only.
- On Pro: `hyper-task/tasks.json` for finished and stuck work, and `people/people.json` for new people,
  read only.
- `context/my-objectives.md`, so you can check outputs against the objectives.

Don't read email for this. If the leader wants email considered, that's the Hyper Task sweep's job.

## Step 3: Draft the changes

For each due file, and each file over size or with duplicates, draft the change:

```
my-objectives.md
  Before: "Launch the partner programme by end of Q1"
  After:  "Launch the partner programme by end of Q2 (moved 12 Jan, see Outputs/Strategy/2027-01-12-board-update.pptx)"
  Why:    the January board update moved the date
```

- **Facts from outputs:** a decision, number or date that will matter later, with a link to the output.
- **Duplicates:** two lines saying the same thing become one; show both and the merged line.
- **Conflicts:** two lines that disagree; keep the newer, archive the older, and say which you kept.
- **Over size:** propose merges first (several narrow lessons into one general one), then the oldest or
  least-used lines to archive. For capture files, suggest the capture skill's update session if the
  file needs more than trimming.
- **Lessons that have become rules:** a lesson in `corrections.md` that applies every time may belong
  in `my-voice.md` or `my-preferences.md`. Offer the move.

Show all the drafts together, grouped by file, and ask with a choice card: **Approve all**,
**Let me pick**, **Skip this month**. On "Let me pick", go file by file.

## Step 4: Write what was approved

For each approved file:

1. Copy the current file to `archive/context/<file>-<YYYY-MM-DD>.md` first (one copy per file per day).
2. Make the approved changes, and only those. Add a line to the file's `## Change log` section at the
   bottom (create it if missing): `- YYYY-MM-DD · monthly review: what changed`.
3. Stamp it: `python3 "<plugin-root>/hooks/set_refresh.py" "<workspace-root>" <key>` (the key is the
   file name without `.md`). Stamp due files that needed no change too, so they stop showing as due.

Say in one line per file what changed.

## Step 5: Write recent-work.md

Write `context/recent-work.md` for last month (this file is the review's own record):

```markdown
# Recent work

## December 2026
_Written by the monthly context review on 2027-01-04_

### Made
- Board pack, Q4 (final): Outputs/Finance/2026-12-10-q4-board-pack.pptx
- …

### Decided
- Price for the partner tier set at £4,000 (Outputs/Sales/2026-12-02-partner-pricing.md)

### Still open
- Hiring plan for Q1: draft, not final
```

Before writing, move the previous month's section to `archive/context/recent-work-<YYYY-MM>.md`, so the
file holds one month. Keep it under a page: the best ten or so lines per heading, newest first.

## Step 6: Tidy the files (organise-files)

Run the `organise-files` skill's check. It finds files outside `Outputs/` or in the wrong category,
and lines missing from `_index.md`, and proposes one list of moves for approval. If it finds nothing,
say "Outputs are tidy" in one line. On a scheduled run, include its list in the proposals message.

## Step 7: Brain review (Pro)

If this is Pro (the `idea-brain` skill is installed and `context/idea-brain/ideas.md` exists), run the
idea-brain skill's **brain review**: counts, the five oldest unused ideas, clusters worth building, and
near-duplicate tags. Keep it to a few lines. Never change `ideas.md` other than by adding an update
block the leader approves.

## Step 8: The two questions

Ask, one at a time:

1. **"Have your objectives changed?"** If yes, hand over to `objectives-capture` (update session).
2. **"Anyone new you're working closely with?"** If yes, hand over to `stakeholder-map-capture`
   (update session), or on Pro offer to star them with `people-context`.

On a scheduled run, put both questions at the end of the proposals message instead.

## Step 9: Close

Rebuild the Command Centre so the refresh dates show, without narrating it:

```bash
python3 "<plugin-root>/skills/command-centre/scripts/build_command_centre.py" "<workspace-root>"
```

Then one short summary: files updated, files current, lines archived, files moved, and the next due
date. If the leader skipped the review, say when it'll ask again (next month) and stop.
