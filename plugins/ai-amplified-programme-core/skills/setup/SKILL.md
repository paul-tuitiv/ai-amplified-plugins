---
name: setup
description: >
  Set up, update or move the AI Amplified Programme workspace: the programme folder, the
  Outputs folder, the AGENTS.md start file, the context files, the stamped licence Terms
  and the text for the Claude project. One door for everything: it first looks for an
  existing programme and, when it finds an older one, offers to update it instead of
  installing again. Use whenever the user says "set up AI Amplified", "set up my
  workspace", "install AI Amplified", "update my workspace", "update AI Amplified",
  "I've installed the new plugin", "initialise the programme", "I'm on a new computer",
  "I've moved from ChatGPT", or asks to scaffold, upgrade or bootstrap the programme. Also "set up my AI Amplified schedules", said in an ordinary chat outside a project.
  Safe to re-run: it never overwrites a context file, the client's own rules or an
  already-stamped Terms file.
---

# Setup and update: AI Amplified Programme
_Part of the AI Amplified Programme by [tuitiv.ai](http://tuitiv.ai)_

## Asking questions

Use a choice card (the `AskUserQuestion` tool, a decision card, or whatever choice tool this app
offers) for every question in this skill. Keep labels short (1 to 5 words), use the description for the
trade-off, and ask one question at a time. If there's no choice tool, ask in plain words and wait.

**One form, where the app can draw it (0.14.3).** On a new install, when this app can draw an inline
HTML widget in the conversation (a "show widget" tool or similar), ask setup's questions together on one
panel instead of one card at a time. See **"The setup form"** below. The cards in this skill are the
fallback for any app that can't draw it, and for every question the form doesn't hold.

**Never answer a setup question for the client.** Not the language, not the rail, not their name. If
another Claude is running setup on the client's behalf (for example in a project where a coordinator
passes questions on), it must pass each question to the client and wait; a guess, or "I've gone with UK
English, which you can change later", is a bug.

**Running in a thread of a project?** If setup runs in its own thread or task while the client talks
to another Claude in the main chat, the cards, pages and folder prompts appear in that thread. Say so
first, in one line the client will see: "Open the 'Set up AI Amplified' thread and follow setup there:
the pages and the folder prompt appear in it."

**The page comes before the questions.** After the language card, the client sees the welcome page
before anything else is asked (Step 1b). With the setup form, the form comes first (it holds the
licence note), and the welcome page follows straight after its answers. Questions that need the computer or a folder (which computer,
which folder, folder access) may come first only because nothing can be written without them; keep
them to one line each.

**Stay in this workspace.** Work only in the workspace folder the client chose. Never ask for access to
another folder, and never read, copy or compare another programme or Hyper Task folder on the computer
(their own, a test copy, a colleague's), unless the client asks you to in so many words. If you notice
one, you may say so in one line; don't act on it.

**Setup stops only for these.** Everything else runs straight through without asking "shall I
continue?":

0. The setup form, where the app can draw it: one stop in place of 1, 2, 3, 4 and 6 for a new
   install (then only the Allow prompt is left).
1. The language card (Step 1), then the welcome page goes on screen (Step 1b).
2. The update card, when an older programme is found (Step 2), or "used AI Amplified before?" when
   nothing is found (Step 2).
3. The rail card (Step 3, Pro), and on Pro with the app, the short Hyper Task setup (Step 11).
4. The folder picker or a folder-access request, when the folder isn't connected yet.
5. Permission prompts the app shows (folder access, the scheduled-task card in Step 10).
6. The client's full name for the licence Terms, only if their profile doesn't give it (Step 5).

Choices made during an update (moving outputs, the client's own CLAUDE.md sections) are asked as
part of the update card's steps; they are the client's data, so they always get a card.

> **Why there's no "say continue" pause any more (0.14.0).** Earlier versions showed the welcome page
> and then waited for the client to reply before doing anything. That pause did two jobs: it made sure
> the page was on screen before work began (the old Cowork sidebar could open it mid-flow, or not at
> all), and it gave the client a moment to see what would be written before anything was. The language
> card now comes first and gives that same moment, and the page is shown with whatever tool the app has,
> so the pause only added a step. Don't put it back.

## The setup form

Used once, on a new install (Step 0 found no programme, and 0c's name-only look found none on this
computer), in place of the separate cards for language (Step 1), "used it before?" (Step 2), the folder
(0c), the rail (Step 3, Pro) and the licence name (Step 5). Print it with:

```bash
python3 "<plugin-root>/skills/setup/scripts/setup_form.py" --json \
  --spelling <ask|uk|us> --name "<full name from the profile, or empty>" \
  --folder <ask|skip> --folder-name "<project name, or AI Amplified>" [--cloud Dropbox] --rail <ask|skip>
```

and draw its `widget_code` with the app's widget tool. Ask only what isn't known: `--spelling ask`
unless `my-preferences.md` has it; `--folder ask` only when no folder is connected; `--cloud` only when
that cloud folder exists (0c); `--rail ask` only on Pro with no `hyper_task.rail`. Pre-fill the name only
with a **full** name from the profile, never a first name on its own; the form refuses a single word. Put
one line with it: "Fill this in, press **Start setup**, then press **Send** in the message box."

The client's reply is one line, for example `Setup answers: English UK; licence name Jo Bloggs; folder
Documents/AI Amplified; Hyper Task app.` Treat each part as the answer to that card: `English UK|US` is
`spelling`; `licence name` is the name for Step 5; `folder <place>/<name>` is 0c's choice (then the one
Allow prompt on the place, as 0c says), `folder I already have a programme` is Step 2's "Yes, I have a
programme"; `Hyper Task app` is `rail = yes`, `Command Centre only` is `rail = no`. A folder answer means
"No, I'm new" for Step 2, so don't ask it again. Then show the welcome page (Step 1b) and run straight on.

Why the Send step: in a Claude project the form's button puts the line in the client's message box but
doesn't send it (tested 23 December 2026), so the form says "press Send" and also shows the line with a
Copy button. Don't claim it was sent until the line arrives. If it doesn't arrive and the client is
stuck, fall back to the cards.

## Editions

The same skill ships in Core and Pro. Steps marked **(Pro)** run only when this plugin has the
`hyper-task` skill. Core installs never mention Hyper Task, the rail or the Idea Brain.

## Language and the programme's name

The client chooses **UK English** or **US English**. That choice sets the spelling of everything
they read: these pages, the Command Centre, Hyper Task and their own documents. US clients see "AI
Amplified **Program**" and "Command **Center**". Folder and file names never change: the folder is
always `AI-Amplified-Programme/`, because every skill, script and the move-computer check rely on that
name. Plugin screens are in English only, but the client can ask for their own outputs in another
language; that goes in `context/my-preferences.md`.

Write every message in this skill in the client's spelling once they've chosen (before that, UK).

## Showing a page

Setup shows two pages: the welcome page (what's being set up) and the completion page. They are the
client's first sight of the programme, so **showing them is not optional**: a file path in a sentence
is not showing a page. Use the first of these that this app offers, and check it worked:

1. **A tool that shows a file to the user** (Cowork's "present files", a "send file" tool, or similar),
   with the path form that tool accepts. Some need the path as the shell sees it, not the computer's
   path; if it refuses one form, try the other.
2. **Make it a private page with this app's artifact tools,** when it has them (in a Claude project,
   including a project thread, this is the way: the page then opens right in the conversation). The
   pages are single self-contained HTML files, so publish the file unchanged, from a copy in your own
   working folder (these tools refuse files under `/tmp`), titled "AI Amplified Welcome" or "AI Amplified
   Setup Complete". It stays private to the client. Show its link too, in case the app shows no card.
3. **Attach the file to your reply,** where your messages can carry files. If it can only attach files
   from its own folder, copy the page there first. An attached HTML file often appears only as a file
   card, not a page, so use this only when 1 and 2 aren't available.
4. Only if none of these exist, or each failed twice: give the file's full path as a link and say in one
   line that this app can't open the page itself.

**In a Claude project, a page never opens by itself:** a published page arrives as a card the client
must click. So when this app can draw a widget in the conversation (a "show widget" or inline HTML/SVG
tool), first draw a **short version** of the page there, readable without opening anything: the heading,
for the welcome page the licence note in full and the steps (happening now, then), for the
completion page what's in place, what's next and the project text. Use the app's theme colours, not the
page's own. Then make the full page (2 above) and add one line: "Click the card below for the full
page." Tested in a project thread on 23 December 2026: the widget shows at once; the page card stays closed.

If you're running setup for someone else (for example as a thread in a project, with another Claude
talking to the client), the page must reach the client, not you: use 2 and put the page's link in what
you send back.

Show the page in the same reply as one short line about it ("Here's what I'm setting up for you"). Don't
stop setup because a page couldn't be shown, but don't skip trying either.

## Where things go (programme format 2)

```
<workspace folder>/                 ← the folder the client connects (ideally in cloud storage)
  AI-Amplified-Programme/           ← what the programme knows
    AGENTS.md                       ← the start file any AI reads first
    my-customisations.md            ← the client's own rules; they win over the plugin's defaults
    programme-version.json          ← format 2
    config.json                     ← (Pro) the rail choice
    _categories.json                ← the filing categories
    context/  (my-preferences.md, corrections.md, examples.md, recent-work.md, refresh-state.json,
               the capture files, idea-brain/ (Pro))
    command centre/  hyper-task/ (Pro)  people/ (Pro)  archive/
  Outputs/                          ← everything Claude makes, by category, with _index.md
  Programme Setup/                  ← welcome and completion pages, the stamped Terms
```

There is no `CLAUDE.md` from 0.14.0. The plugin's start note points Claude to AGENTS.md in every chat,
with the project's instructions as a backup (Step 9).

## Procedure

Follow these steps in order. `<plugin-root>` is this plugin's folder; `<workspace>` is the folder that
holds (or will hold) `AI-Amplified-Programme/`.

---

### Step 0: Find the workspace and any existing programme (silent)

Do this before saying anything beyond one line ("Setting up AI Amplified…"). Don't create anything.

**0a. Which folder.** You can only see folders the client has connected. Look in this order:

- `AI-Amplified-Programme/` at the connected folder's root. (An old `AI-Amplified-Exec-Programme/`
  counts too; Step 4 renames it.)
- One to three levels down, in case they connected their whole Dropbox or Google Drive:
  `find . -maxdepth 3 -type d -name "AI-Amplified-Programme" -not -path "*/archive/*"`. If found, the
  workspace is the folder that contains it. Tell them, and ask them to connect that folder for future
  sessions (the folder picker counts as one of setup's stops).
- If the connected folder **is** the programme folder (it's named `AI-Amplified-Programme` and holds
  `context/`, `hyper-task/` or `command centre/`), ask them to connect the folder above it instead,
  and wait.
- No folder connected at all: see **0c**. Don't ask them to type a path.

**0c. No folder yet: one card, one Allow.** First make sure there's no programme already on this
computer, so the new folder never becomes a second programme beside an old one: look at folder **names
only** (no access needed where this app can list names, for example a directory listing that returns
names without contents) in `~/Documents`, `~/Dropbox`, `~/Library/CloudStorage/*`, iCloud Drive
(`~/Library/Mobile Documents/com~apple~CloudDocs`) and their subfolders up to three levels, for a folder
named `AI-Amplified-Programme`. If you find one, ask "Is this your programme?" with its full path; on yes,
request access to the folder that contains it and go on to 0b (an update, Step 2). Look nowhere else, and
don't open what you find.

If there's none, offer a new folder in one card that shows the **full location**, so they accept it in
one press:

- **Question:** "Where shall I put your AI Amplified folder?"
- **"Documents/<name>"** (recommended): "A new folder at `~/Documents/<name>` (Windows:
  `C:\Users\<you>\Documents\<name>`)." `<name>` is the Claude project's name if you know it, otherwise
  "AI Amplified". Make it safe as a folder name (no `/ \ : * ? " < > |`).
- **"Dropbox/<name>"** (only if `~/Dropbox` or a Dropbox folder in `CloudStorage` exists; same for
  iCloud Drive, Google Drive or OneDrive, at most one cloud option): "Same, inside Dropbox, so it's on
  your other computers too."
- **"Somewhere else"**: then ask once, in words, for the folder that should hold it.

The default place is `~/Documents`. If `AI-Amplified-Programme/my-customisations.md` on another computer
or the client's own words name another place (for example "under AI Projects"), use that as the
recommended option instead.

Then create it with one permission prompt. Folder access can only be given to a folder that exists, so
request access to the **place** (for example `~/Documents`), with the reason "to create your AI Amplified
folder, <name>, and work only in it". If `<name>` already exists there and isn't empty, don't use it:
offer `<name> 2`. Create the folder, then work only inside it from here on, and say so in one line
("I'll only work in Documents/<name>"). Where this app has an **Add folder** button with the computer's
own folder window (the Claude desktop app), you may offer that instead of the card, but never ask them to
type a path when a card will do.

There's no tool for setup to open the Mac or Windows folder window itself (checked in a Claude project,
23 December 2026), so the card plus one Allow prompt is the shortest way.

Run the safety check on the workspace: `python3 "<plugin-root>/hooks/workspace_guard.py" "<workspace>"`.
If it says `"safe": false`, explain the reason in one line and ask for another folder.

**0b. What's there.** Read `AI-Amplified-Programme/programme-version.json` and note:

| What you find | State |
| --- | --- |
| No programme folder | `new` |
| Format 2, `last_written_by` this plugin's version or newer | `current` |
| Format 2 from an older plugin version | `older-plugin` |
| Format 1, or no file but the folder has `context/` | `format-1` |
| Format higher than 2 | `newer`: **write nothing.** Tell them: "Your programme was last used with a newer version of AI Amplified than the one installed here. Please install the latest plugin before we continue, so nothing gets written in an older format." Stop. |

Also note: does `context/my-preferences.md` say `Spelling:`? Does `hyper-task/` exist? Is there a
`CLAUDE.md` in the workspace? Read the dates from the files themselves (`context/refresh-state.json`,
modification times) for Step 2's message.

---

### Step 1: Language (first question)

Skip if `context/my-preferences.md` already has a `Spelling:` line; use that.

Otherwise ask, as the very first question of setup:

- **Question:** "Which English should I use for your programme?"
- **"UK English"**: "Programme, colour, organise. Dates as 21 December."
- **"US English"**: "Program, color, organize. Dates as December 21."

Under the card, one line: "Plugin screens are in English. If you'd like your own documents, emails or
posts in another language, just tell me at any time and I'll remember it."

Hold the answer as `spelling` (`uk` or `us`). Step 4 writes it to `context/my-preferences.md`. If the
client also names another language for their outputs, write that on the "Other languages" line of
`my-preferences.md` once the file exists (Step 4).

---

### Step 1b: Put the welcome page on screen (new installs)

On a new install (`new` in Step 0, or no programme folder yet), show the welcome page **now**, before
any other question, so the client can see what's being set up while you work. Skip it on an update or
repair.

Create `<workspace>/Programme Setup/` if missing and write the page:

```bash
python3 "<plugin-root>/skills/setup/scripts/welcome.py" "<workspace>/Programme Setup/ai-amplified-welcome.html" \
  --phase welcome --name "<first name>" --spelling <uk|us>
```

Use the first name from the client's profile, or "there". Show it (see "Showing a page") with one line,
for example "Here's what I'm setting up for you." Then carry straight on.

If Step 2 then finds their programme in another folder, tell them in one line that the
`Programme Setup` folder just made here can be deleted; nothing else was written.

---

### Step 2: New, current or update (Change 12)

**`new` (nothing found):** ask once:

- **Question:** "Have you used AI Amplified before, on another computer or in another AI tool?"
- **"No, I'm new"**: "I'll create a new programme here."
- **"Yes, I have a programme"**: "Connect the folder it's in and I'll pick it up."

If yes, help them find it. You can see folder names on the computer but not their contents until
access is granted. Look for cloud storage in the usual places: Mac `~/Library/CloudStorage/`
(Dropbox, Google Drive, OneDrive), `~/Dropbox`, `~/Library/Mobile Documents/com~apple~CloudDocs`
(iCloud Drive); Windows `C:\Users\<name>\Dropbox`, `C:\Users\<name>\OneDrive`, the `G:` drive (Google
Drive). If you spot one, ask "Is your programme in your Dropbox?" (or whichever) and request access
with this session's folder-access tool; without one, ask them to click **Add folder** and choose the
folder that contains `AI-Amplified-Programme`. When it's connected, go back to Step 0. If they can't
find it, offer to start fresh and say they can merge later: never create a new programme in a folder
that might be their old one.

If no, and the workspace path isn't inside cloud storage (no `Dropbox`, `CloudStorage`,
`Google Drive`, `OneDrive` or `Mobile Documents`), add one line: "Tip: keep this whole folder in
Dropbox, Google Drive, iCloud or OneDrive and your programme, and everything Claude makes for you,
will be on every computer you use and in other AI tools too. Keep it 'available offline'."
Set `mode = install`.

**`format-1` or `older-plugin` (an existing, older programme):** don't install again. Tell them in one
or two lines what you found, then ask:

- **Question:** "I found your programme (last updated on 14 November). Update it to this version?"
- **"Update my workspace"** (recommended): "Your context, tasks and files stay as they are. I add the
  new start file and the new context files, and back up anything I change."
- **"Not now"**: "Nothing changes. Some new features won't work until you update."

Set `mode = update`. If "Not now", stop here and say they can say "update my workspace" any time.

**`current`:** say in one line that the programme is up to date and you'll only fill any gaps.
Set `mode = repair`. If this is a different computer from the last one used (they said so, or
Hyper Task isn't installed here), also set `returning = true`.

---

### Step 3: Rail or Command Centre only (Pro, Change 10)

Ask when this is Pro **and** `AI-Amplified-Programme/config.json` has no `hyper_task.rail` yet. On an
update where `hyper-task/app/artifact.json` exists, they already have the rail: record `--rail yes`
in Step 4 without asking.

- **Question:** "How would you like your tasks and Command Centre?"
- **"Hyper Task rail"** (recommended): "A slim rail on the edge of your screen with alerts, and the
  live Command Centre that slides out of it. Installed as an app in Claude, about 10 minutes."
- **"Command Centre only"**: "No app to install. Say 'hello' in Claude and the Command Centre opens in
  the chat. Email and calendar sweeps still run. You can add the rail later."

Hold the answer as `rail` (`yes` or `no`). They can change it later: "add the rail" or "remove the
rail" (hyper-task-setup).

---

### Step 4: The folders and files

**4a. Welcome page.** Already shown in Step 1b on a new install.

**4b. The old programme name (only if `AI-Amplified-Exec-Programme/` exists).** This moves a folder
that may contain irreplaceable context, so one hard rule governs it:

> **Never delete, overwrite or `rm` a programme folder or anything in `context/`, and never `mv` in a
> way that could merge a folder into an existing one. If a safe rename isn't possible, stop and ask.**

- Both `AI-Amplified-Exec-Programme/` and `AI-Amplified-Programme/` exist: ask which is current, and
  touch neither until they answer.
- Only the old one exists: (1) count its files and list its `context/`; (2) copy `context/` to
  `AI-Amplified-Exec-Programme/archive/context-backup-<YYYYMMDD-HHMMSS>/`; (3)
  `[ ! -e AI-Amplified-Programme ] && mv AI-Amplified-Exec-Programme AI-Amplified-Programme`; (4) count
  again and compare. If anything is missing, stop, restore from the backup and tell them. Rename
  `Programme Setup/ai-exec-welcome.html` and `ai-exec-setup-complete.html` to the
  `ai-amplified-…` names if present.

**4c. Update only (`mode = update`, format 1 to 2): the one upgrade step.** In this order:

1. **Back up.** Copy `AI-Amplified-Programme/context/` to
   `AI-Amplified-Programme/archive/backup-<YYYYMMDD-HHMMSS>/context/` (copy, never move). Say where.
2. **Retire CLAUDE.md.** If `<workspace>/CLAUDE.md` exists, run
   `python3 "<plugin-root>/hooks/migrate.py" "<workspace>"` and read its JSON:
   - `archived`: relay its `message` in one line. Keep its `identity` (name, email) for 4d.
   - `needs-choice`: the file has the client's own sections. Show their headings and ask:
     **"Keep my rules"** (recommended): "I'll copy them into my-customisations.md, then move CLAUDE.md
     to the archive." / **"Leave CLAUDE.md as it is"**: "It stays, but the programme won't read it."
     On the first, add each section to `AI-Amplified-Programme/my-customisations.md` under **Rules**
     as `- [all] <their rule> (from CLAUDE.md, <date>)` after Step 4d has created that file, then run
     `migrate.py "<workspace>" --archive-anyway`.
   - `noop` (not an AI Amplified file): leave it alone.
3. **Move outputs to the top level (only if `AI-Amplified-Programme/outputs/` exists).** Ask:
   **"Move them"** (recommended): "Everything Claude made for you moves to an Outputs folder next to
   your programme folder, easier to find." / **"Not yet"**: "They stay where they are. Both places
   work until you're ready; say 'move my outputs' any time."
   To move, use the same safe steps as 4b: count the files, check `<workspace>/Outputs` does **not**
   exist (if it does, stop and ask: never merge), then
   `[ ! -e Outputs ] && mv AI-Amplified-Programme/outputs Outputs`, count again and compare. Then move
   `Outputs/_categories.json` (if there) to `AI-Amplified-Programme/_categories.json`. If they say
   "Not yet", pass `--outputs legacy` in 4d: the index stays in the old folder until they move.
4. **Idea Brain (Pro, only if `context/idea-brain.json` exists).** Convert it once into
   `context/idea-brain/ideas.md` as the `idea-brain` skill describes (one block per entry, in id
   order, keeping `raw` in full as the client's words and the tags, use, source, status and notes).
   Use a short inline Python read and write, never a saved script; then check the number of blocks
   matches the number of entries. Move the JSON to `archive/idea-brain-<YYYY-MM-DD>.json`.
5. Hyper Task (Pro) is updated in Step 11, after the files.

**4d. Create what's missing** (all modes). One script does it, and it only creates what is missing:

```bash
python3 "<plugin-root>/skills/setup/scripts/workspace_files.py" "<workspace>" \
  --name "<full name>" --spelling <uk|us> [--rail yes|no] [--outputs legacy]
```

It creates the folders (`AI-Amplified-Programme/`, `context/`, `archive/`, `archive/context/`,
`Outputs/` and its category folders, and `context/idea-brain/sessions/` on Pro), and these files when
absent: `AGENTS.md`, `my-customisations.md`, `_categories.json`, `context/my-preferences.md`,
`corrections.md`, `examples.md`, `recent-work.md`, `refresh-state.json`, `Outputs/_index.md` and, on
Pro, `context/idea-brain/ideas.md`. It writes `config.json` (Pro, `--rail`) and, last,
`programme-version.json` at format 2. On an update it refreshes the plugin's part of `AGENTS.md`
(between `aiap:begin` and `aiap:end`) after backing it up to `archive/`; the client's notes below it
are kept.

Read its JSON. `"status": "newer"`: stop, as in Step 0b. `"error"`: say what failed in one line and
stop. Otherwise keep the `folders` and `files` lists for the completion page.

If the client named another language for their outputs in Step 1, add it to the "Other languages"
line of `context/my-preferences.md` now.

**Never delete or overwrite a context file.** The script never does; nor should you.

---

### Step 5: Stamp and place the licence Terms

The template is `<plugin-root>/skills/setup/references/Tuitiv-AI-Amplified-Plugin-Terms.md`, with
`{{LICENSEE_NAME}}` and `{{INSTALL_DATE}}`.

1. If `Programme Setup/Tuitiv-AI-Amplified-Plugin-Terms.md` exists, skip this step: never re-stamp.
2. The name: use the client's full name from their profile. Ask for it only when you don't have it,
   with one line on why ("It's stamped once on your licence terms"), after the welcome page is showing.
3. Otherwise substitute the client's full name (or the literal `Licensee`) and today's date
   (`YYYY-MM-DD`), and write the stamped file to `Programme Setup/`. For example:

   ```bash
   NAME="Jo Bloggs"; DATE="$(date +%Y-%m-%d)"
   sed -e "s/{{LICENSEE_NAME}}/$NAME/g" -e "s/{{INSTALL_DATE}}/$DATE/g" \
     "<plugin-root>/skills/setup/references/Tuitiv-AI-Amplified-Plugin-Terms.md" \
     > "<workspace>/Programme Setup/Tuitiv-AI-Amplified-Plugin-Terms.md"
   ```

The stamped Terms are the record of the install date and the named Licensee; an update never touches
them.

---

### Step 6: Build the Command Centre

```bash
python3 "<plugin-root>/skills/command-centre/scripts/build_command_centre.py" "<workspace>"
```

It writes `AI-Amplified-Programme/command centre/command-center.html`. Don't show it now; it opens
the first time they say "hello".

---

### Order from here (0.14.4)

Setup ends at the completion page, so everything still to do comes first. After Step 6:

1. **Hyper Task (Pro, only when the client chose it and there's no `hyper-task/` yet):** Step 11.
2. **Returning on a new computer:** Step 8.
3. **The monthly context review:** Step 10 (one card).
4. **The project:** Step 9 (one yes or no at most).
5. **The completion page:** Step 7. Then stop.

Core and Command Centre only go straight from Step 6 to Step 10 and then the completion page. Setup never
starts voice capture or asks for writing samples or emails: the completion page invites the client to
say "capture my voice" when they have about 20 minutes.

### Step 7: Completion page

Build the folder list from 4d's report (`name` and `status` of each folder) and write:

```bash
python3 "<plugin-root>/skills/setup/scripts/welcome.py" "<workspace>/Programme Setup/ai-amplified-setup-complete.html" \
  --phase complete --name "<first name>" --spelling <uk|us> \
  --folders-json '<JSON>' --guidance-status <created|updated|exists> --terms-status <stamped|exists> \
  [--hyper-task <running|not-started|elsewhere|cc>]   # Pro only, as Step 11 checked it
  --project <auto|set|paste> [--folder-attached]       # Step 9; work it out before this page
  [--sweep]                                            # Pro: the sweep exists and a run saved
  [--schedules pending]                                # in a project: the one line for an ordinary chat
```

`--guidance-status` is AGENTS.md's status from the report. Use this filename, never the welcome
page's: a reused name can show the old page. Show it (see "Showing a page"); its short in-chat version
lists what's in place, on Pro gives Hyper Task's **true** state with the same words as the page
(running; not started yet, with how to start it; kept on your other workspace; or Command Centre only),
never "running" unless Step 11 saw it start, and, when the sweep was created (`--sweep`), where to
find it: "**Scheduled** in the Claude desktop app; if it isn't listed, press **Show** on the line about
hidden tasks that Claude set up in a project"; with `--schedules pending`, the one step for an ordinary
chat ("set up my AI Amplified schedules") in place of that; and ends with "When you have about 20 minutes, say **capture my voice**: have 10 to
15 things you've written to hand, or let me read your recent sent emails." This page is the end of
setup: after it, stop (with `--project paste`, give Step 9's steps first). Don't offer or start anything else.

---

### Step 8: Returning users on a new computer (only if `returning`)

Some things live in Claude or on the computer, not in the folder, so they don't move with it. Show a
short checklist with only the lines that apply:

> Your programme has come across. A few things to set up on this computer:
> - Connect your email and calendar in Claude
> - (Pro, rail) Install the Hyper Task app on this computer
> - (Pro) Recreate your scheduled sweeps and attach the `AI-Amplified-Programme` folder
> - Recreate the monthly context review (Step 10)

Offer to do them one at a time. For Hyper Task, run `hyper-task-setup` ("Another computer" mode).
Don't re-run capture interviews. Remind them in one line to switch off scheduled tasks on the old
computer if they've stopped using it, so two computers don't sweep the same inbox.

---

### Step 9: The Claude project (the one way in)

**The plugin does this itself (0.14.6).** The plugin has a start note (a SessionStart hook in
`.claude-plugin/plugin.json`, fixed text, no script) that tells Claude at the start of every chat to read
`AI-Amplified-Programme/AGENTS.md` when a connected folder holds it, silently. So the client doesn't have
to paste anything for Claude to find their programme. Work out `--project` for Step 7 in this order:

1. **A tool that sets the project's instructions** (in this app, or in a project thread through the main
   chat's Claude, who may have it when the thread doesn't: ask it with the text below). Ask one yes or
   no: "Shall I add your programme to this project's instructions, so every chat here starts from it?"
   On yes, **add** the text below to what's there (never replace their own instructions) and confirm
   it's saved: `--project set`.
2. **Otherwise, if you can see the AI Amplified start note in your own context at the start of this
   chat** (it begins "AI Amplified start note"), the hook works here: `--project auto`. Say nothing
   about pasting.
3. **Neither:** `--project paste`, and give the steps below. This is the last resort.

**The folder.** Pass `--folder-attached` when the workspace folder is already the project's own folder
for later chats too (for example `list_devices` shows it, or a folder above it, as approved or default
for the project; in a project these approvals last across chats). Otherwise the page and the steps say
to add the whole workspace folder to the project.

**Not in a project at all**, with `--project paste`: there's no documented way for a plugin to create a
project, so give these three steps on screen, after the completion page (skip on `repair` if they
already have the project):

> **Last step: make this your AI Amplified project**
> 1. In Claude, open **Projects**, create a project called "AI Amplified" (or your business name),
>    and add your **whole workspace folder** (`<workspace folder name>`, the one with
>    `AI-Amplified-Programme` and `Outputs` in it).
> 2. Paste the text below into the project's **Instructions**.
> 3. Start a new chat in the project and say **"hello"**.

The text to paste, exactly (it's the same for UK and US clients; the spelling is in AGENTS.md):

```
This project's folder holds my AI Amplified programme (AI-Amplified-Programme) and everything made for me (Outputs). At the start of every conversation, read AI-Amplified-Programme/AGENTS.md and follow it. My context files in AI-Amplified-Programme/context/ are the source of truth about me and my work. Only change a context file when I ask you to remember something, or when I agree to your offer, and tell me what changed. Save every file you make into the right Outputs/ subfolder and add a line for it to Outputs/_index.md.
```

On an update, their old project instructions point at CLAUDE.md, which is now in `archive/`. With
option 1, replace only that old AI Amplified text (with their yes). Otherwise tell them in one line to
delete it from the project's instructions; with `--project paste`, the new text goes in its place. Also say the project should have the whole workspace
folder, not just the programme folder. If the client kept outputs in the old folder (4c step 3), tell
them the index is in `AI-Amplified-Programme/outputs/_index.md` until they move.

---

### Step 10: Offer the monthly context review

Offer once: "Shall I schedule your monthly context review? First Monday of each month at 9am, it
checks what's changed and keeps your context files sharp." If yes:

- **In a Claude project, create nothing,** even if project schedules already exist (they're the
  broken kind; never answer "already set up"). A task made in a project can't reach the computer when it
  runs. You're in one if the app shows a project, or `create_trigger` has no `requires_local_device`
  parameter. Write the handover file, then give the client **one button** (it covers the Hyper Task
  sweep too, on Pro), and pass `--schedules pending --workspace-path "<full path>"` in Step 7.

  **The button (0.14.10).** `python3 "<plugin-root>/skills/setup/scripts/welcome.py" --phase link
  --workspace-path "<the workspace folder's full path on their computer>"` prints a
  `claude://cowork/new?q=…&folder=…` link (Claude's documented "open Claude desktop with a link",
  macOS and Windows): it opens a new Cowork chat, outside any project, with the message filled in and
  the workspace folder attached. The app asks them to confirm the folder; they then press **Send**.
  **Only on the full completion page** (opened in their browser from the folder): a `claude://` link
  does nothing in the Claude app's own chat, as a Markdown link or in an in-chat widget (tested in the
  Mac app, 29 December 2026), so never put it there. In the chat and the short completion page give the
  typed line instead, and say the full page has a button for it.

  Setup's last message in the project, in these words: "**One more step, about two minutes: your
  schedules.** In Finder (Windows: File Explorer), open your `<workspace>` folder, then `Programme Setup`,
  and double-click **ai-amplified-setup-complete.html**. It opens in your web browser (not in Claude).
  Press **Set up my schedules**. Claude opens a new chat: press **Continue** to let it use your folder,
  then **Send**. Claude shows a red 'Use caution' note for any chat opened from a link; the message is
  the one above, so it's safe to send." Then the fallback line. (Tested on a Mac, 29 December 2026: the
  page's button opened a new Cowork chat outside the project, with the folder attached after Continue and
  the message typed in, not sent.)
  The typed line, everywhere: "If the button doesn't open Claude: start a new Cowork task that isn't
  in a project, choose your workspace folder, and say: **set up my AI Amplified schedules, following
  AI-Amplified-Programme/setup-schedules.md**."

  **The handover file** (0.14.9) lets that chat do it right even if the plugin isn't loaded there. Copy
  `assets/templates/setup-schedules.template.md` to `AI-Amplified-Programme/setup-schedules.md`
  (replace it if it exists; it's the plugin's file, not the client's) and fill in `{{DATE}}`,
  `{{WORKSPACE}}` (the workspace folder's name), and:
  - `{{TASKS}}`: one block per task, each with **Name**, **Folder**, **Schedule** (a `create_trigger`
    cron with `CRON_TZ=<their time zone>`) and **Prompt**:
    - Pro with Hyper Task: `Hyper Task: sweep`; folder `AI-Amplified-Programme`; the sweep times
      (06:15, 12:15, 17:15 unless they chose others); prompt: "the whole of
      `AI-Amplified-Programme/hyper-task/prompts/sweep.txt`, verbatim".
    - If they said yes to the review: `AI Amplified: monthly context review`; folder: the whole
      workspace folder; first Monday 09:00 (if the scheduler can't do "first Monday", every Monday, with
      the prompt starting "If today isn't the first Monday of the month, stop."); prompt: the one below.
  - `{{PROOF}}`: Pro with the sweep: "Make sure Hyper Task is running, `fire_trigger` the sweep, wait
    about four minutes, then look for a new file in `AI-Amplified-Programme/hyper-task/bridge/inbox/done/`
    and a fresh `inbox: merged` line at the end of `hyper-task/app/hypertask.log`. Not there: say what
    you found and don't call it done." For the review only: "Don't run it. Check its folder is
    attached."
- **Outside a project** (including when the client says "set up my AI Amplified schedules"): if
  `AI-Amplified-Programme/setup-schedules.md` exists, follow it; otherwise: on Pro,
  hand the sweep to hyper-task-setup (`references/scheduled-tasks.md`, "Where the schedules are made").
  For the review, `list_triggers` first: update one only if it's already the computer kind; one from a
  project is replaced, not updated (create the new one, then ask them to delete the old). Then `create_trigger` with
  `requires_local_device: true` and the workspace folder in `folders` if that field exists. Check
  `derived_state.folders`; if the folder isn't there, ask the client to pick it once: "In the Claude
  desktop app, open **Scheduled**, open **AI Amplified: monthly context review**, and in **Local
  folder** choose your whole workspace folder (`<name>`). If it isn't listed, press **Show** on the line
  about hidden tasks." Check again. The task:

- **Name:** AI Amplified: monthly context review
- **Schedule:** first Monday of the month, 09:00, the client's time zone
- **Folder:** the whole workspace folder (it reads `Outputs/` as well as the programme folder)
- **Prompt:** `Run the AI Amplified context review (the context-review skill) for this workspace. Read AI-Amplified-Programme/AGENTS.md first.`

The client confirms the task card; that's a permission prompt, one of setup's stops. Never say a
schedule is done until its folder is attached (and, for the sweep, a run saved). Tell them in one
line that a scheduled task runs only while the computer is awake with Claude open, and how to find it:
"It's in **Scheduled** in the Claude desktop app. If it isn't listed, press **Show** on the line about
hidden tasks that Claude set up in a project." If there's no
scheduled-task tool here, tell them they can say "context review" at the start of each month.

---

### Step 11: Hyper Task, before the completion page (Pro)

Run this before the completion page (see "Order from here"), only when the client chose the Hyper Task
app on the form or the rail card (`rail = yes`) and there's no `hyper-task/` folder yet:

- Go on into the `hyper-task-setup` skill with no extra question, in its **short run from setup** (see
  its `references/interview.md`): only what the first sweep needs. Areas, draft voice, colours and
  times start from what the programme knows or the defaults, and can be fine-tuned on first use.
- `rail = no` (Command Centre only): don't run hyper-task-setup now. Its first use ("set up Hyper Task",
  or the first "hello") sets up the sweeps. Go straight on.
- Update, Hyper Task exists: run the hyper-task-setup **Update** steps; they keep the client's settings
  and `my-customisations.md`.

**Get it running before the completion page (0.14.5).** With the app, hyper-task-setup ends with the
app installed and started. Give the client one clear step, all on one screen, not spread over messages:

> **Start Hyper Task:** open the link in the Claude desktop app → **Install as app** → open **Hyper Task**
> → **Allow access** → choose your `AI-Amplified-Programme` folder → press **Allow and start Hyper Task**.
> Tell me when the rail appears on the edge of your screen.

Then **check, don't assume**: read the end of `AI-Amplified-Programme/hyper-task/app/hypertask.log` for a
fresh `artifact <version>: startup: starting …` line naming this workspace's folder. Set `hyper_task` for
Step 7:

| What you find | `--hyper-task` |
| --- | --- |
| A fresh startup line for this folder | `running` |
| No fresh line yet (not installed, not opened, a permission stuck) | `not-started` |
| The client chose "Keep it where it is" (the app serves another workspace) | `elsewhere` |
| Command Centre only (`rail = no`) | `cc` |

If it isn't running, offer once to work through it with them (hyper-task-setup's troubleshooting), with
"Finish setup now, start it later" as the other option. A missing admin setting (full access off for the
organisation) can't be fixed in setup, so never keep them in setup for it: finish with `not-started`,
and the completion page tells them how to start it.

Hyper Task setup stays in this workspace folder (see "Stay in this workspace"). When it's done, come
back here for the completion page. Never go on into voice capture or any other capture skill.

---

## Re-running safety

- Step 0 finds an existing programme before anything is created, and refuses to write to a folder
  whose `programme-version.json` is newer than this plugin understands.
- An older programme gets the update offer, never a second install.
- `workspace_files.py` only creates what's missing. Its two writes to existing files are backed up
  or limited: the plugin's part of AGENTS.md (backed up to `archive/` first), and
  `programme-version.json` (format never lowered).
- `migrate.py` never touches a CLAUDE.md that isn't ours, and asks before archiving one with the
  client's own sections. Archiving is a rename into `archive/`; nothing is deleted.
- Moving outputs and renaming the old programme folder are count, move, re-count; never a merge.
- The Terms file is stamped once and never overwritten.
- No context file is ever overwritten by this skill.

## Script reference

- `scripts/setup_form.py`: the one-panel setup form for apps that draw inline widgets (prints only).
- `scripts/welcome.py`: the welcome and completion pages (`--spelling us` for US spelling).
- `scripts/workspace_files.py`: the folders and starter files, format 2 (create-only).
- `assets/templates/`: AGENTS.md and the starter files that `workspace_files.py` writes.
- `assets/tuitiv-logo.png`, `assets/tuitiv-favicon.png`: brand assets, embedded by `welcome.py`.
- `references/Tuitiv-AI-Amplified-Plugin-Terms.md`: the Terms template, stamped in Step 5.
- `<plugin-root>/hooks/migrate.py`: retires CLAUDE.md on update (4c).
- `<plugin-root>/hooks/workspace_guard.py`: refuses temporary or replaceable folders (Step 0).
