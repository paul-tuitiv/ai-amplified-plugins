---
name: setup
description: >
  Initialise the AI Amplified Programme workspace — create the folder structure,
  write or append the CLAUDE.md instructions, stamp and place the licence Terms, and
  confirm everything is ready. Run this once when first installing the plugin into a
  new project, and again on a new computer or after moving from another AI tool: it finds
  the existing programme folder and picks up where the user left off. Use this skill whenever the user says "set up my workspace",
  "initialise the programme", "set up AI Amplified", "create the folder structure",
  "I'm on a new computer", "I've moved from ChatGPT", or any
  request to scaffold or bootstrap the AI Amplified Programme environment. Safe
  to re-run — it will not overwrite existing context files, an existing CLAUDE.md, or
  an already-stamped Terms file.
---

# Setup — AI Amplified Programme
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

## Purpose

This skill creates the workspace scaffolding that every other skill in the plugin depends on. It is designed to run once, but is safe to run again — it never overwrites existing files.

It runs in two visual phases: a **welcome screen** before setup, and a **completion summary** after. All setup-time artefacts (the welcome page, the completion page, and the stamped Terms file) live in a top-level `Programme Setup/` folder so they don't clutter the workspace root.

## Procedure

Follow these steps exactly, in order.

---

### Step 1 — Welcome screen

**This is the very first action of the skill.** Do not create folders, read files, write `CLAUDE.md`, or call any other tool first. The welcome page must be on screen before anything else happens — otherwise the user sees the work begin and the welcome page either appears mid-flow (confusing) or is missed entirely.

> **Two gotchas that make this surface step fail silently. Read these before you do anything else.**
>
> **Gotcha 1 — `present_files` is a deferred tool.** Its schema is not loaded by default. Load it via `ToolSearch` with `select:mcp__cowork__present_files` BEFORE calling it. If you skip this, the call errors and you fall back to a markdown link, which is not equivalent.
>
> **Gotcha 2 — `present_files` requires the sandbox mount path, NOT the host path.** This is the silent killer. `present_files` rejects host-style absolute paths like `/Users/<name>/Tuitiv.ai/...` with "not accessible on the user's computer", even when the file exists. It only accepts the bash-sandbox mount form, e.g. `/sessions/<session-id>/mnt/Tuitiv.ai/...`. The same path that works for `Read`/`Edit` (host-style) does NOT work for `present_files`. To get the right path: write the file via `bash` and pass the **bash-side absolute path** (the one starting with `/sessions/`) to `present_files` unchanged. Do not translate it to `/Users/...`.

0. **Load the present_files tool schema.** Call `ToolSearch` with `query: "select:mcp__cowork__present_files"`. Do this even if you think it might already be loaded.

1. **Resolve the workspace's sandbox mount path.** Run a one-line bash command to get it:

   ```bash
   readlink -f "$(pwd)/../Tuitiv.ai" 2>/dev/null || ls -d /sessions/*/mnt/*/ | head -n1
   ```

   Or simpler: just run the welcome script via bash with an absolute sandbox path you already know is valid (e.g. by listing `/sessions/*/mnt/`). Capture the resulting file path — you'll pass it to `present_files` verbatim.

2. **Create the `Programme Setup/` folder** at the workspace root if it does not exist:

   ```bash
   mkdir -p "<sandbox-workspace>/Programme Setup"
   ```

3. **Generate the welcome page.** Save it inside `Programme Setup/`, using the bash-sandbox path:

   ```bash
   python scripts/welcome.py "<sandbox-workspace>/Programme Setup/ai-amplified-welcome.html" --phase welcome --name "<user's first name>"
   ```

   `<sandbox-workspace>` must be the `/sessions/.../mnt/<workspace>` form, NOT `/Users/...`. Use the user's first name if you know it (check the user profile). Fall back to "there" if unknown — do not block to ask.

4. **Surface the page to the user — this is mandatory.** Call `mcp__cowork__present_files` with the **same sandbox path** you just wrote to (e.g. `/sessions/<id>/mnt/Tuitiv.ai/Programme Setup/ai-amplified-welcome.html`). Do not translate it to `/Users/...`. Do not pass a markdown `computer://` link. If the call errors, retry once with the schema reloaded; if it errors again, stop and tell the user the surfacing failed rather than silently moving on.

5. In the chat message, keep it to one or two short lines. Example:

   > Welcome to the AI Amplified Programme. Here's what we're about to set up — let me know when you're ready to proceed.

6. **Wait for the user to confirm before continuing.** Do not begin Step 2 until they reply.

---

### Step 1b — Look for an existing programme

Users move between computers and between AI tools. Their programme lives in one folder,
usually inside cloud storage (Dropbox, Google Drive, iCloud Drive or OneDrive), so it can
follow them. Before creating anything, find out whether this user already has a programme.
**The worst outcome is a returning user getting a second, empty programme on a new computer
while their real one sits unused in their cloud storage.**

This plugin writes **programme format 1** (see "Write the format version" in Step 2).

#### 1. Check the connected folder

You can only see folders the user has connected. Look in this order:

- `AI-Amplified-Programme/` at the workspace root. (An `AI-Amplified-Exec-Programme/`
  folder counts too; Step 2 renames it.)
- If not there, one to three levels down, in case the user connected their whole Dropbox
  or Google Drive: `find . -maxdepth 3 -type d -name "AI-Amplified-Programme" -not -path "*/archive/*"`.
  If you find one, tell the user where it is and ask them to connect **the folder that
  contains it** for this and future sessions, then continue in that folder.
- If the workspace root itself contains `context/`, `hyper-task/` or `command centre/` and is
  named `AI-Amplified-Programme`, the user has connected the programme folder itself. Ask them
  to connect **the folder above it** instead, and wait. (Scheduled sweeps attach the inner
  folder; setup and everyday sessions use the one above.)

#### 2. If you found a programme: check its format version

Read `AI-Amplified-Programme/programme-version.json`:

- **No file, but the folder has `context/`:** a programme from before format versioning.
  Treat it as format 1. Step 2 writes the file.
- **Format 1 (same as this plugin):** carry on.
- **Lower than 1:** cannot happen yet. When the format moves on, this is where the upgrade
  steps go.
- **Higher than 1:** the folder was last written by a newer version of the programme, in
  Claude or in another AI tool. **Do not write anything.** Tell the user:
  > "Your programme was last used with a newer version of AI Amplified than the one
  > installed here. Please install the latest plugin before we continue, so nothing gets
  > written in an older format."
  Then stop the skill.

Then tell the user in one or two lines what you found, for example:

> "Found your programme in Dropbox. Your context, objectives and tasks are all here, last
> updated on 14 November. I'll pick up where you left off: nothing will be overwritten."

Read the dates from the files themselves (`context/refresh-state.json`, file modification
times). Track `returning = true` for Steps 5b and 6. Continue with Step 2, which only fills
gaps.

#### 3. If you found nothing: ask before creating

Use `AskUserQuestion`:

- **Question:** "Have you used AI Amplified before, on another computer or in another AI tool?"
- **"Yes, I have a programme"**: "Connect the folder it's in and I'll pick it up."
- **"No, I'm new"**: "I'll create a new programme here."

**If yes:** help them find it. You can see the names of folders on the computer but not
their contents until the user grants access. Look for cloud storage in the usual places:

- Mac: `~/Library/CloudStorage/` (Dropbox, Google Drive, OneDrive), `~/Dropbox`,
  `~/Library/Mobile Documents/com~apple~CloudDocs` (iCloud Drive)
- Windows: `C:\Users\<name>\Dropbox`, `C:\Users\<name>\OneDrive`, the `G:` drive (Google Drive)

If you spot one, ask "Is your programme in your Dropbox?" (or whichever you found) and
request access to it with this session's folder-access tool. If this session has no such
tool, ask the user to click **Add folder** in the Claude desktop app and choose the folder
that contains `AI-Amplified-Programme`. When it's connected, go back to check 1.

If they can't find it, offer to start fresh and tell them they can merge later: never
create a new programme in a folder that might be their old one.

**If no:** check where the workspace is. If its path shows it is not inside cloud storage
(no `Dropbox`, `CloudStorage`, `Google Drive`, `OneDrive` or `Mobile Documents` in the path),
say in one line:

> "Tip: if you keep this folder inside Dropbox, Google Drive, iCloud or OneDrive, your
> programme will be on every computer you use, and in other AI tools too. Keep it
> 'available offline' so the files are always on the computer."

Don't block on it. Track `returning = false` and continue with Step 2.

---

### Step 2 — Create the folder structure

**Migration from the old programme name (do this first).** The programme was previously called the "AI Amplified Exec Programme" and older workspaces use an `AI-Amplified-Exec-Programme/` folder. This step moves a folder that may contain the user's irreplaceable context files, so it is governed by one hard rule:

> **NEVER delete, overwrite, or `rm` a programme folder or anything inside `context/`, and never run `mv` in a way that could merge a folder *into* an existing one. If a safe rename is not possible, STOP and ask the user — do not improvise.** Context files (`my-voice.md`, `my-role.md`, `business-context.md`, `brand-context.md`, `competitive-context.md`, `my-objectives.md`, `my-stakeholders.md`, `my-life.md`) are user data that cannot be regenerated.

Before creating anything, check for the old folder and follow this exactly:

- **If both `AI-Amplified-Exec-Programme/` and `AI-Amplified-Programme/` exist:** stop and ask the user which is current. Do not touch, move, or merge either one until they answer. (A bare `mv old new` here would nest the old folder *inside* the new one, not rename it — never do this.)
- **If only the new folder (or neither) exists:** no migration is needed — continue.
- **If `AI-Amplified-Exec-Programme/` exists and `AI-Amplified-Programme/` does not,** perform a *verified, non-destructive* rename:
  1. **Count first.** Record how many files the old folder holds, e.g. `find AI-Amplified-Exec-Programme -type f | wc -l`, and separately list `AI-Amplified-Exec-Programme/context/`. Note both.
  2. **Safety copy.** Before moving anything, copy the context folder to a temporary safety net: `cp -R AI-Amplified-Exec-Programme/context /tmp/aap-context-backup-$(date +%Y%m%d-%H%M%S)`. Tell the user where the backup is.
  3. **Rename, do not copy-then-delete.** Run a single atomic rename only after confirming the destination does not exist: `[ ! -e AI-Amplified-Programme ] && mv AI-Amplified-Exec-Programme AI-Amplified-Programme`. If the destination turns out to exist, abort and ask the user — do not force it.
  4. **Verify parity.** Re-count files in `AI-Amplified-Programme/` and confirm the total (and the `context/` file list) matches step 1. If anything is missing, STOP, restore from the safety copy, and report to the user immediately. Do not continue setup on a half-migrated workspace.
  5. Only once parity is confirmed, update every reference to the old folder name and the old programme name in the workspace `CLAUDE.md` (`AI-Amplified-Exec-Programme` → `AI-Amplified-Programme`, `AI Amplified Exec Programme` → `AI Amplified Programme`), rename `Programme Setup/ai-exec-welcome.html` → `ai-amplified-welcome.html` and `Programme Setup/ai-exec-setup-complete.html` → `ai-amplified-setup-complete.html` if present, and tell the user the workspace was migrated (and where the safety copy is, so they can delete it once happy).

**At no point during setup — migration or folder creation — may you remove, empty, relocate, or overwrite an existing programme folder or its `context/` contents.** `mkdir -p` in the next block is safe because it only creates; if any target already exists, leave it and its contents exactly as they are.

Create each of these directories if they do not already exist. Use `mkdir -p` or equivalent — do not fail if the folder is already there.

```
AI-Amplified-Programme/context
AI-Amplified-Programme/outputs
AI-Amplified-Programme/outputs/Finance
AI-Amplified-Programme/outputs/Sales
AI-Amplified-Programme/outputs/Strategy
AI-Amplified-Programme/outputs/Projects
AI-Amplified-Programme/outputs/Meetings
AI-Amplified-Programme/outputs/Marketing
AI-Amplified-Programme/archive
```

Outputs are organised into category subfolders so `outputs/` doesn't become a
junk drawer. The six above are the seed set — keep it tight; new categories are
added later only when the user approves one. (Earlier versions created top-level
`decisions/` and `strategy/` folders; these are retired — strategy work now files
under `outputs/Strategy`. Never delete a `decisions/` or `strategy/` folder that
already exists in a workspace; just stop creating new ones.)

**Track the result for each folder** — whether it was newly created or already existed. You will need this for the completion screen.

`Programme Setup/` was already created in Step 1; do not include it in the tracked folder list shown on the completion screen.

#### Write the format version

Create `AI-Amplified-Programme/programme-version.json` if it does not exist. If it exists
with format 1, update only `last_written_by` and `updated`. Never lower the format number.

```json
{
  "format": 1,
  "last_written_by": "AI Amplified Programme plugin for Claude, v<plugin version>",
  "updated": "<YYYY-MM-DD>"
}
```

This file tells any version of the programme, in Claude or another AI tool, which file
layout the folder uses. Bump `format` only when a release changes the layout in a way an
older version would get wrong (new required files, renamed folders, changed data fields),
and add the upgrade steps to Step 1b at the same time.

#### Seed the output categories

Create `AI-Amplified-Programme/outputs/_categories.json` if it does not exist —
this is the live source of truth for the filing system (output skills read it to
decide where a document belongs, and it grows only with user approval). Skip if
it already exists:

```json
{
  "categories": [
    { "name": "Finance",   "description": "Budgets, forecasts, P&L, cashflow, CFO/finance decks, cost and pricing analysis." },
    { "name": "Sales",     "description": "Proposals, quotes, sales sheets, client pitch decks and one-pagers, pipeline, account plans." },
    { "name": "Strategy",  "description": "Strategic reviews, consulting reports, market and competitive analysis, GTM, business cases, board strategy papers." },
    { "name": "Projects",  "description": "Project and delivery plans, status reports, SOPs, implementation, technical setup and rollout material." },
    { "name": "Meetings",  "description": "Board packs, agendas and minutes, exec updates, briefings, conversation prep." },
    { "name": "Marketing", "description": "Campaigns, blog posts, newsletters, LinkedIn and social copy, website, brand assets." }
  ]
}
```

---

### Step 3 — Stamp and place the licence Terms

The plugin ships a Terms template at `skills/setup/references/Tuitiv-AI-Amplified-Plugin-Terms.md` with `{{LICENSEE_NAME}}` and `{{INSTALL_DATE}}` placeholders. On first install, stamp these values and write the file into `Programme Setup/`.

1. **Check whether `Programme Setup/Tuitiv-AI-Amplified-Plugin-Terms.md` already exists.** If it does, skip this step entirely — never re-stamp or overwrite an installed Terms file. Track status as `exists`.

2. If it does not exist:

   a. Read the template at `<plugin-root>/skills/setup/references/Tuitiv-AI-Amplified-Plugin-Terms.md`.

   b. Substitute the placeholders:
      - `{{LICENSEE_NAME}}` → the user's full name from the chat profile (e.g. "Paul Rijkenberg"). If unknown, fall back to the literal string `Licensee`.
      - `{{INSTALL_DATE}}` → today's date in ISO format (`YYYY-MM-DD`). Get it from `date +%Y-%m-%d`.

   c. Write the stamped file to `<workspace>/Programme Setup/Tuitiv-AI-Amplified-Plugin-Terms.md`. Track status as `created`.

   Example one-liner once you have the values:

   ```bash
   NAME="Paul Rijkenberg"
   DATE="$(date +%Y-%m-%d)"
   sed -e "s/{{LICENSEE_NAME}}/$NAME/g" -e "s/{{INSTALL_DATE}}/$DATE/g" \
     "<plugin-root>/skills/setup/references/Tuitiv-AI-Amplified-Plugin-Terms.md" \
     > "<workspace>/Programme Setup/Tuitiv-AI-Amplified-Plugin-Terms.md"
   ```

3. **Never re-stamp.** If the user reinstalls or upgrades, the previously stamped Terms file stays in place — it is the legal record of the install date and named Licensee.

---

### Step 4 — Handle CLAUDE.md

The workspace `CLAUDE.md` is a **thin, stable pointer** — identity plus a
sentence sending the model to the plugin's `command-centre` skill at session
start. The programme's actual standing instructions (file locations, voice and
drafting rules, refresh schedule, command-centre rebuild) live in the plugin's
skills so they update when the plugin updates. Never paste those instructions
into `CLAUDE.md`.

**Check whether a `CLAUDE.md` file already exists** in the workspace root, then:

#### If CLAUDE.md does NOT exist

Write the full pointer stub below (starting with `# Claude Instructions`),
substituting the user's name/email. Track status as `created`.

#### If CLAUDE.md DOES exist

1. **Run the migration script first** — it safely handles a legacy fat block and
   is a no-op otherwise:

   ```bash
   python "<plugin-root>/hooks/migrate.py" "<workspace-root>"
   ```

   Parse its JSON. If `status` is `migrated`, the old block was trimmed to the
   stub and refresh dates were preserved — track status as `migrated` and relay
   its `message` (names the backup). If `data-only`, it preserved a **customised**
   block and only moved the dates — relay the message asking whether to trim.

2. If migrate returned `noop` **and** the file contains neither
   `<!-- aiap-schema: 2 -->` nor `## AI Amplified Programme Workspace` (a fresh
   programme in a pre-existing CLAUDE.md), append the pointer stub's
   `## AI Amplified Programme Workspace` section (with the schema marker),
   preceded by two blank lines. Track status as `appended`.

3. If the file already has `<!-- aiap-schema: 2 -->`, do nothing. Track status as
   `exists`.

**Never delete, overwrite, or reorder existing content in CLAUDE.md.**

#### CLAUDE.md pointer stub

Use exactly this content (substitute name/email):

```markdown
# Claude Instructions

## AI Amplified Programme Workspace

<!-- aiap-schema: 2 -->

- **Name**: {{USER_NAME}}
- **Email**: {{USER_EMAIL}}

This is an AI Amplified Programme workspace. The programme's standing
instructions — file locations, voice and drafting rules, the refresh
schedule, and the command centre — are provided by the AI Amplified
Programme plugin and update when the plugin updates, so they are
deliberately not pasted here.

- At the start of every session, and before drafting any content, follow
  the AI Amplified Programme plugin's instructions. Get oriented by invoking
  the `command-centre` skill (say "hello" / "where am I" / "open my command
  centre"), which rebuilds the command centre and surfaces what's current.
- Programme state (objectives, tasks, risks, refresh dates) lives in data
  files under `AI-Amplified-Programme/`, not in this file.
```

#### Seed the refresh state

Create `AI-Amplified-Programme/context/refresh-state.json` if it does not exist,
with all dates null (the capture skills fill `last_run` as they run). Skip if the
file already exists (migration may have just populated it):

```json
{
  "my-voice":            { "frequency_days": 180, "last_run": null },
  "my-role":             { "frequency_days": 180, "last_run": null },
  "business-context":    { "frequency_days": 180, "last_run": null },
  "brand-context":       { "frequency_days": 180, "last_run": null },
  "competitive-context": { "frequency_days": 90,  "last_run": null },
  "my-objectives":       { "frequency_days": 30,  "last_run": null },
  "my-stakeholders":     { "frequency_days": 180, "last_run": null },
  "my-life":             { "frequency_days": null, "last_run": null }
}
```

---

### Step 5 — Completion screen

Generate the completion summary page using the bundled script.

1. Build a JSON array of the folder results from Step 2. Each entry should have `name` (the folder path) and `status` (either `"created"` or `"existed"`). For example:

   ```json
   [
     {"name": "AI-Amplified-Programme/context", "status": "created"},
     {"name": "AI-Amplified-Programme/outputs", "status": "created"},
     {"name": "AI-Amplified-Programme/outputs/Finance", "status": "created"},
     {"name": "AI-Amplified-Programme/outputs/Sales", "status": "created"},
     {"name": "AI-Amplified-Programme/outputs/Strategy", "status": "created"},
     {"name": "AI-Amplified-Programme/outputs/Projects", "status": "created"},
     {"name": "AI-Amplified-Programme/outputs/Meetings", "status": "created"},
     {"name": "AI-Amplified-Programme/outputs/Marketing", "status": "created"},
     {"name": "AI-Amplified-Programme/archive", "status": "created"}
   ]
   ```

2. Run the script. **Save to a different filename than the welcome page** — call it `ai-amplified-setup-complete.html` inside `Programme Setup/`. Do not overwrite `ai-amplified-welcome.html`. Re-using the same filename is the single biggest reason the completion screen fails to surface (the sidebar treats it as a stale tab and doesn't refresh).

   ```bash
   python scripts/welcome.py "<workspace>/Programme Setup/ai-amplified-setup-complete.html" --phase complete \
     --name "<user's first name>" \
     --folders-json '<JSON>' \
     --claude-md-status <created|appended|exists>
   ```

3. **Surface the page to the user — this is mandatory.** Call `mcp__cowork__present_files` with the **sandbox mount path** to `Programme Setup/ai-amplified-setup-complete.html` (e.g. `/sessions/<id>/mnt/Tuitiv.ai/Programme Setup/ai-amplified-setup-complete.html`) — same path you wrote to via bash. **Do not translate it to `/Users/...`** — that path format is rejected by `present_files` even though the file exists. If you have not already loaded the tool's schema in this session, call `ToolSearch` with `query: "select:mcp__cowork__present_files"` first. A markdown `computer://` link is **not** a substitute. If the call errors, retry once with the schema reloaded; if it errors again, stop and tell the user the surfacing failed rather than silently moving on.

4. In the chat message, keep it short. Point the user at the completion dashboard and suggest which capture skill to run first. Voice capture is usually the best starting point — it shapes everything else.

---

### Step 5b — What to set up again (returning users only)

Skip this step if `returning` is false.

Some things live in the AI tool or on the computer, not in the programme folder, so they
don't move with it. Approved email senders, context, objectives, tasks, habits and people
**are** in the folder and need nothing. Show a short checklist, including only the lines
that apply:

> Your programme has come across. A few things need setting up on this computer:
> - Connect your email and calendar in Claude
> - Install the Hyper Task app on this computer (Pro, if `AI-Amplified-Programme/hyper-task/` exists)
> - Recreate your scheduled sweeps and attach the `AI-Amplified-Programme` folder to them (Pro, if Hyper Task is used)

Then offer to do them with the user, one at a time. For the Hyper Task lines, run the
`hyper-task-setup` skill (its "Another computer" mode installs the same Hyper Task app from its
link in their Claude account, and recreates the scheduled task on this computer). Don't re-run any capture interviews: the context is already there.

Remind the user, in one line, that the old computer may still have scheduled sweeps running.
If they've stopped using it, they should switch those off so two computers don't sweep the
same inbox.

---

### Step 6 — Generate the command centre

The command centre (`AI-Amplified-Programme/command centre/command-center.html`) is the leader's single live dashboard — tasks, objectives, risks, and a Programme Map tab showing every skill and context doc with status pulled from the actual filesystem. It replaces the deprecated standalone programme map. Generate it now so it's there from day one and re-openable later via the `command-centre` skill (triggered by "hello", "where am I", "show me my programme", "open my command centre", etc.).

Run the bundled script from the `command-centre` skill — it lives in the same plugin:

```bash
python "<plugin-root>/skills/command-centre/scripts/build_command_centre.py" "<workspace-root>"
```

On first run the script creates `command-centre-data.json` (empty) and writes `<workspace-root>/AI-Amplified-Programme/command centre/command-center.html`. **Do not surface this file in the welcome flow** — the welcome and completion screens already speak for setup. The command centre will be surfaced at the start of the next session, or the first time the user invokes `command-centre`.

Do **not** generate `ai-amplified-map.html` — the standalone programme map is deprecated.

**Pro edition, returning user** (`returning` is true and `AI-Amplified-Programme/hyper-task/` exists):
skip the question below. Step 5b already offered to install Hyper Task on this computer.

**Pro edition, everyone else** (the `hyper-task` skill is installed): after the completion screen, ask one question:
set up **Hyper Task** now (the desktop rail, their task list and the live Command Centre on their Mac or
Windows PC, about 10 minutes) or later. If now, run the hyper-task-setup skill straight away; its folder
goes inside this programme folder. If later, tell them to say "set up Hyper Task" when ready. Either way,
mention in one line that **People Context** (the people they stay close to: "set up people context") is
ready when they are, best done after Hyper Task. Don't start People Context unasked.

---

## Re-running safety

This skill is idempotent:

- `mkdir -p` won't fail on existing folders (including `Programme Setup/`).
- CLAUDE.md handling is idempotent: `migrate.py` self-skips once the file carries `<!-- aiap-schema: 2 -->`, and the append path only fires when no programme section exists.
- `refresh-state.json` is only seeded when absent — an existing file (or one just populated by migration) is left untouched.
- The Terms file is only stamped once — an existing stamped copy is never overwritten.
- No context files are ever touched by this skill.
- The welcome screen is skipped if the user indicates they've already seen it.
- Step 1b finds an existing programme before anything is created, and refuses to write to a folder whose `programme-version.json` is newer than this plugin understands.
- `programme-version.json` is only created when absent; an existing one only has its `last_written_by` and `updated` fields refreshed, and its format number is never lowered.

## Script reference

- `scripts/welcome.py` — generates both the welcome and completion HTML pages. Tuitiv-branded (Ink background, orange→coral gradient, DM Sans). See the file header for full usage and argument docs.
- `assets/tuitiv-logo.png` and `assets/tuitiv-favicon.png` — canonical brand assets, embedded as base64 by the script so the rendered HTML is fully self-contained.
- `references/Tuitiv-AI-Amplified-Plugin-Terms.md` — Terms template with `{{LICENSEE_NAME}}` and `{{INSTALL_DATE}}` placeholders. Stamped and written to `Programme Setup/` in Step 3.
