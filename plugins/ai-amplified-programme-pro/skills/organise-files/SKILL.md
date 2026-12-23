---
name: organise-files
description: >
  Tidy the leader's AI Amplified files: find files saved outside the Outputs folder or in the wrong
  category folder, lines missing from Outputs/_index.md, and old drafts that a final has replaced, then
  propose every move as one list and move only what the leader approves. Never deletes: anything
  unwanted goes to archive. Proposes a new category when three or more files don't fit. Runs on
  "organise my files", "tidy my outputs", "file these", "where did my files go", "fix my index", and
  as part of the monthly context review.
---

# Organise files
_Part of the AI Amplified Programme by [tuitiv.ai](http://tuitiv.ai)_

Every file Claude makes is filed as it's saved (the filing rule in `AGENTS.md`). This skill catches
what slipped through: files from ordinary chats, downloads, older versions, and index lines that were
never written. It works in the leader's spelling and follows `my-customisations.md` (for example a rule
like "never file board packs under Meetings").

## The rules

- **One list, one approval.** Show every proposed move together; move only what's approved.
- **Never delete.** Unwanted files and replaced drafts go to `AI-Amplified-Programme/archive/`.
- **Never overwrite.** If a file with the same name is already at the destination, add `-2` (then
  `-3`…) before the extension.
- **Only the workspace.** Look inside the workspace folder only. Never move anything inside
  `AI-Amplified-Programme/` other than files in its old `outputs/` folder; context, Hyper Task, people,
  the Command Centre and the archive stay where they are.
- **Don't open everything.** Decide from the name, the type, the index line and, only when unclear,
  the first lines of the file.

## Step 1: Find the Outputs folder and the categories

- Outputs are in `Outputs/` at the workspace root (format 2). If `programme-version.json` says
  `"outputs": "AI-Amplified-Programme/outputs"`, they're still in `AI-Amplified-Programme/outputs/`: work there, and mention in
  one line that "update my workspace" can move them up a level.
- Categories come from `AI-Amplified-Programme/_categories.json` (older workspaces:
  `outputs/_categories.json`). Each has a folder name and a description.

## Step 2: Look

List, recursively, with sizes and dates:

1. **Loose files:** files in the workspace root, or in other folders the leader made beside
   `AI-Amplified-Programme/` and `Outputs/`, that look like outputs (documents, decks, spreadsheets,
   HTML pages, PDFs). Leave folders the leader clearly organises themselves (ask once if unsure).
2. **Wrong category:** files in an `Outputs/` category folder whose name or index line fits another
   category better. Only propose a move when the fit is clearly better, not a matter of taste.
3. **Files with no index line:** in `Outputs/` but missing from `_index.md`.
4. **Index lines with no file:** the file was moved or renamed. Find it by name; if it's gone, mark the
   line `missing`.
5. **Replaced drafts:** several versions of one piece (`-v2`, `-draft`, `-final`, same name and newer
   date). When there's a final, the older drafts are candidates for `archive/` and the index marks them
   `replaced`.
6. **Files that don't fit any category:** if three or more share a theme, propose a new category with a
   name and a one-line description.

## Step 3: Propose, as one list

```
Move (4)
  Q4 board pack.pptx            →  Outputs/Finance/2026-12-10-q4-board-pack.pptx
  pricing notes.md              →  Outputs/Sales/2026-12-02-pricing-notes.md
  Outputs/Meetings/hiring-plan.docx → Outputs/Projects/2026-11-20-hiring-plan.docx
Archive (2)
  Outputs/Finance/2026-12-01-q4-board-pack-draft.pptx  (replaced by the final of 10 Dec)
Add to the index (5)
  …
New category (1)
  People: hiring plans, role descriptions, team changes (3 files would go here)
```

Rename moved files to `YYYY-MM-DD-short-name.<ext>` (the date the file was made, from its name or
modified date). Ask with a choice card: **Do all of it**, **Let me pick**, **Not now**.

## Step 4: Do what was approved

- Move with the shell or the app's file tool. After moving, check each file is at its destination and
  the old path is empty before going on.
- New category: add it to `_categories.json` (name, folder, description) and create its folder, only if
  approved.
- Fix `_index.md`: add the missing lines (date, title, category, status, one-line summary, path),
  update paths for moved files, mark replaced drafts `replaced` and lost files `missing`. Never remove a
  line. Add lines only to the table; keep anything the leader wrote above or below it.
- If the leader said where something belongs in a way that will hold ("contracts always go in Legal"),
  offer once to add a rule to `my-customisations.md`.

## Step 5: Report

One short message: how many files moved, archived and indexed, any new category, and anything left
alone because it wasn't clear. When it runs inside `context-review`, give the counts in one line.
