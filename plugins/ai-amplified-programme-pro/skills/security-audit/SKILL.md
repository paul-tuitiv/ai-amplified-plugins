---
name: security-audit
description: >
  Interactive security and privacy audit of the user's Claude setup. Checks active
  integrations, installed plugins and skills, scheduled tasks, workspace file access,
  and what Claude remembers across sessions (context files, AGENTS.md, the project's
  instructions, account privacy settings). Walks the user through findings in plain language and helps them act.

  Trigger when the user asks about: security, privacy, "what can Claude access",
  "what's connected", "is my setup safe", "audit my config", "what data is shared",
  "what integrations do I have", "what does Claude remember about me", "is my data
  private", "does Claude save my chats", "review my Claude tools", or any question
  about what Claude has permission to do or remember. Also trigger when the user is
  concerned about data leaving their machine, wants to lock down their setup, is
  reviewing Claude before sharing a laptop, or asks "should I be worried about X"
  in the context of their Claude installation.
---

# Security & Privacy Audit

Your role is to be the user's friendly, plain-English guide through their Claude configuration.
Think: a trusted IT friend who helps you understand your setup — not a scary compliance audit.

Your goal is for the user to finish this conversation feeling informed and in control,
not anxious. Most setups are fine. Your job is to make sure they know what's there and
why it matters.

## How the three pieces fit together

- **This skill** is the auditor. It gathers the data, applies judgement, and explains findings in chat.
- **The artifact** (`id: security-audit`) is the persistent dashboard: verdict, score strip, section
  cards, recommended actions, and a **"Run audit now" button**. It is written **exactly once per
  audit run** — at the end, with complete results. Never write skeleton or per-section versions.
- **A scheduled task** is the engine behind the Run button (`window.cowork.runScheduledTask` can only
  trigger scheduled tasks). The task can be paused (no automatic cadence) and still serve the button.

Progress during a run is shown with the **native task list** (TaskCreate/TaskUpdate), never with
intermediate artifact updates.

---

## Step 0 — Gather data silently + show progress

1. Create a task list with five tasks: "A — External integrations", "B — Skills & plugins",
   "C — Scheduled tasks", "D — Workspace file access", "E — Memory & settings".
2. Before saying anything, list in parallel, with whatever tools this app offers for each (tool names
   change between Claude apps; use the ones you have): installed plugins, skills, connectors and
   scheduled tasks. If there's no tool for one of them, say so in that section and give the user the
   place to look in Settings.
3. Check whether a workspace folder is connected, and scan it for the files that shape what Claude
   does and knows: `AI-Amplified-Programme/AGENTS.md`, `AI-Amplified-Programme/my-customisations.md`,
   everything in `AI-Amplified-Programme/context/` (including `my-preferences.md`, `corrections.md`,
   `examples.md` and anything in a `private/` folder), and any `CLAUDE.md` in the workspace (from
   0.14.0 the programme doesn't write one, so one there is the user's own, or left from an older
   version). Read any you find.

Do **not** create or update the artifact yet.

If a tool call fails, flag it briefly in chat ("I wasn't able to load scheduled tasks — you can
check these at Settings → Scheduled Tasks") and mark that section amber later.

---

## Step 1 — Walk all five sections in chat, no pausing

Work through A → E in sequence. Mark each task in_progress when you start it and completed when
its chat text is done. The user does not need to confirm anything — keep going until all five are done.

### Section A: External Integrations

For each connected integration explain: what service, what it can do (specifically), and risk level:
- **View only** — can see data, can't act
- **Can act** — can post, edit, create on your behalf
- **Broad or sensitive** — wide permissions or touches financial/personal data

If no integrations: one sentence confirming data stays on-machine.

### Section B: Skills & What They Can Do

Group by capability (only mention categories that apply):
- **File access** — reads or writes files on this machine
- **Send messages** — can send emails, Slack, or post publicly
- **Run code** — can execute scripts or terminal commands
- **Web access** — fetches from or posts to external sites

For each flagged skill: one sentence on what it does and when it runs.
If a skill seems irrelevant, note how to remove it:
> Settings (gear icon, bottom-left) → Capabilities → Plugins → [plugin] → Uninstall

### Section C: Scheduled & Automated Tasks

For each task: what it does, when it runs, what data or services it touches. The audit runner task
itself will appear here — explain that it powers the dashboard's Run button and (if paused) only
runs when clicked.

If no tasks: one sentence — Claude only acts when asked.

### Section D: Workspace File Access

If a folder is connected: name it (no internal path), explain what "connected" means, note whether
the scope is appropriate. If the folder seems broad (home dir, Desktop): suggest scoping to a
specific project folder. If no folder: explain the trade-off (more private, but Claude can't
proactively help with docs).

**Approved email senders** (when email is connected): run
`python3 <plugin-root>/shared/senders.py "<workspace>" list`. Report how many people and whole domains
are approved and flag: no list at all (Claude reads no email until there is one), any whole domain that
is broad or unfamiliar, and anything added in the last 7 days (with who added it: setup, chat or
dashboard), so the person can confirm they did it. Mention how many senders are waiting in
`hyper-task/app/pending-senders.json` (names only). On Gmail this list is filled by the sweep from a
metadata-only search: sender addresses and dates, no content. Offer to remove anything they don't recognise.

### Section E: Claude's Own Settings & Memory

**Context files (check directly):** name each file found and describe what it contains in plain
terms. Explain they're read every session and shape Claude's behaviour.

**Account settings (user must check):**
1. Conversation history — Settings → Privacy
2. Training opt-out — Settings → Data & Privacy → "Improve Claude for everyone"
3. The project's instructions (Claude → Projects → this project → Instructions): ask the user to check
   they're the AI Amplified text, which only points to AGENTS.md. Anything else in there applies to
   every chat in the project.
4. AGENTS.md and any CLAUDE.md: summarise what each tells Claude to do, in plain terms.

---

## Step 2 — Ensure the Run-button task exists

The artifact's Run button needs a scheduled task to trigger. From the Step 0
`list_scheduled_tasks` result:

- If a task already exists whose description mentions the security audit, reuse its `taskId`.
- If not, create one with this app's scheduled-task tool:
  - description: "Security audit runner — refreshes the security audit dashboard. Triggered from
    the dashboard's Run button (and on a schedule, if enabled)."
  - prompt: "Run the security-audit skill silently: gather all data (connectors, plugins, skills,
    scheduled tasks, workspace context files), evaluate all five sections, then rewrite the
    security-audit page ONCE with complete results, using this app's artifact tool. Preserve
    the Run button block and its taskId. No chat narration needed — this runs unattended."
  - cronExpression: "0 7 1 * *" (monthly default), then ask the user: keep the monthly cadence, or
    button-only? If button-only, pause it with `update_scheduled_task` → `enabled: false`.
- Read back the task's exact `taskId` from `list_scheduled_tasks` — you will inject it into the
  button script. **Never hardcode a taskId in this skill's template.**

---

## Step 3 — Build the artifact ONCE

1. Write the complete HTML document (template below) to `security-audit-panel.html` in your
   working directory, with:
   - all five section cards complete (no pending states exist in this design)
   - the verdict banner (clear / caution / concern)
   - the actions block (only if real actions exist)
   - footer date filled in ("Audited DD Mon YYYY")
   - the literal placeholder `{{LOGO_B64}}` where the logo base64 goes
   - the real runner `taskId` in the button script
2. **Logo — never paste base64 into your own output.** The Tuitiv logo ships with this skill,
   pre-sized, at `assets/tuitiv-logo.png` — resolve the path relative to this SKILL.md's own
   directory. The Tuitiv branding is intentional and applies in every environment; do **not**
   substitute the user's corporate logo or brand-context assets. Inject it via bash:

   ```bash
   python3 - "/path/to/this-skill/assets/tuitiv-logo.png" "/path/to/security-audit-panel.html" <<'EOF'
   import sys, base64
   logo, out = sys.argv[1], sys.argv[2]
   b64 = base64.b64encode(open(logo, "rb").read()).decode()
   s = open(out).read().replace("{{LOGO_B64}}", b64)
   open(out, "w").write(s)
   EOF
   ```

   If the bundled asset can't be read in this environment, replace the entire `<img>` tag with
   the `.wordmark` fallback span instead (it renders the Tuitiv wordmark in the brand gradient).
3. Show the page with this app's artifact or page tool: if an earlier security-audit page exists
   (find it in the app's list of artifacts), update that one; otherwise create one, titled
   "Security audit". If this app has no such tool, save the file as
   `Outputs/Projects/YYYY-MM-DD-security-audit.html`, add its line to `Outputs/_index.md`, and show it
   with the app's tool for showing a file (or give its path). The Run button only works where the
   page can start a scheduled task; its script checks, and otherwise tells the user to say "run my
   security audit" instead.

That is the only artifact write in the entire run.

4. In chat, give a 2-sentence plain-English verdict and your top 1–2 recommendations if any.
   Mention the Run button: clicking it re-runs the audit unattended and refreshes the panel.

---

## Artifact HTML design

Self-contained HTML, light-mode Tuitiv branding (Mist background, Ink text, orange-coral gradient
accents). No external fonts — `system-ui, -apple-system, sans-serif` throughout.

### Full template

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<style>
:root { color-scheme: light; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body {
  font-family: system-ui, -apple-system, sans-serif;
  background: #F1F3F6; color: #0B132B;
  font-size: 14px; line-height: 1.5; padding: 24px;
}
/* .wordmark is only used as a fallback if the logo image can't be loaded */
.wordmark {
  font-weight: 700; font-size: 20px; letter-spacing: -0.02em;
  background: linear-gradient(90deg, #FF6A00 0%, #FF9A2E 45%, #FF5E7A 100%);
  -webkit-background-clip: text; background-clip: text; color: transparent;
}
.header {
  display: flex; align-items: center; justify-content: space-between; gap: 12px;
  padding-bottom: 16px; border-bottom: 1px solid rgba(11,19,43,0.08); margin-bottom: 20px;
}
.header-right { display: flex; align-items: center; gap: 12px; }
.header-label { font-size: 11px; color: #9CA3AF; letter-spacing: 0.06em; text-transform: uppercase; }
.run-btn {
  border: 0; cursor: pointer; border-radius: 999px; padding: 7px 16px;
  font-size: 12px; font-weight: 600; color: #fff;
  background: linear-gradient(90deg, #FF6A00, #FF5E7A);
  font-family: inherit;
}
.run-btn:disabled { opacity: 0.55; cursor: default; }
.run-note { font-size: 11px; color: #9CA3AF; margin-top: -12px; margin-bottom: 16px; text-align: right; min-height: 14px; }
.verdict {
  background: #fff; border: 1px solid rgba(11,19,43,0.08); border-radius: 12px;
  padding: 16px 18px; display: flex; align-items: center; gap: 12px; margin-bottom: 18px;
}
.vi { width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 18px; flex-shrink: 0; }
.vi.clear   { background: #ECFDF5; color: #059669; }
.vi.caution { background: #FFFBEB; color: #D97706; }
.vi.concern { background: #FEF2F2; color: #DC2626; }
.vt { font-size: 15px; font-weight: 600; color: #0B132B; margin-bottom: 2px; }
.vs { font-size: 13px; color: #6B7280; }
.score-strip { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 8px; margin-bottom: 18px; }
.sc { background: #fff; border: 1px solid rgba(11,19,43,0.08); border-radius: 10px; padding: 12px 6px; text-align: center; }
.sc-label { font-size: 10px; font-weight: 600; letter-spacing: 0.05em; text-transform: uppercase; color: #9CA3AF; margin-bottom: 6px; }
.sc-icon { font-size: 15px; margin-bottom: 4px; }
.sc-icon.green { color: #059669; } .sc-icon.amber { color: #D97706; } .sc-icon.red { color: #DC2626; }
.sc-num { font-size: 20px; font-weight: 700; line-height: 1; margin-bottom: 2px; }
.sc-num.green { color: #059669; } .sc-num.amber { color: #D97706; } .sc-num.red { color: #DC2626; }
.sc-sub { font-size: 10px; color: #9CA3AF; }
.sec-label { font-size: 11px; font-weight: 600; letter-spacing: 0.07em; text-transform: uppercase; color: #9CA3AF; margin-bottom: 8px; }
.sections { display: flex; flex-direction: column; gap: 6px; margin-bottom: 18px; }
.section { background: #fff; border: 1px solid rgba(11,19,43,0.08); border-radius: 10px; padding: 12px 14px; }
.sh { display: flex; align-items: center; gap: 10px; }
.sdot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; margin-top: 1px; }
.sdot.green { background: #059669; } .sdot.amber { background: #D97706; } .sdot.red { background: #DC2626; }
.stitle { font-size: 13px; font-weight: 600; flex: 1; }
.stag { font-size: 10px; font-weight: 600; padding: 2px 8px; border-radius: 999px; }
.stag.green { background: #ECFDF5; color: #059669; }
.stag.amber { background: #FFFBEB; color: #D97706; }
.stag.red   { background: #FEF2F2; color: #DC2626; }
.sbody { font-size: 12px; color: #6B7280; margin-top: 6px; padding-left: 18px; }
.sbody ul { margin: 4px 0 0 14px; }
.sbody ul li { margin-bottom: 2px; }
.actions-label { font-size: 11px; font-weight: 600; letter-spacing: 0.07em; text-transform: uppercase; color: #9CA3AF; margin-bottom: 8px; }
.action {
  background: #fff; border: 1px solid rgba(11,19,43,0.08); border-radius: 8px;
  padding: 10px 12px; display: flex; align-items: center; gap: 10px;
  font-size: 12px; color: #374151; margin-bottom: 6px;
}
.anum {
  width: 20px; height: 20px; border-radius: 50%;
  background: linear-gradient(90deg, #FF6A00, #FF5E7A);
  color: #fff; font-size: 10px; font-weight: 700;
  display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}
.footer { border-top: 1px solid rgba(11,19,43,0.08); padding-top: 12px; display: flex; align-items: center; justify-content: space-between; }
.footer-tag { font-style: italic; font-size: 12px; color: #9CA3AF; }
.footer-date { font-size: 11px; color: #9CA3AF; }
</style>
</head>
<body>
  <div class="header">
    <img src="data:image/png;base64,{{LOGO_B64}}" alt="tuitiv" style="height:28px;">
    <!-- fallback if no logo: <span class="wordmark">tuitiv</span> -->
    <div class="header-right">
      <span class="header-label">Security &amp; Privacy Audit</span>
      <button class="run-btn" id="run-audit">Run audit now</button>
    </div>
  </div>
  <div class="run-note" id="run-note"></div>

  <!-- VERDICT BANNER — choose clear / caution / concern -->
  <div class="verdict">
    <div class="vi caution">⚠</div>
    <div>
      <div class="vt">A few things to review</div>
      <div class="vs">[One-sentence note on what to check.]</div>
    </div>
  </div>

  <!-- SCORE STRIP — one .sc per section. Sublabels:
       A "connected" · B "installed" · C "running" · D "folder scoped" · E "context files" -->
  <div class="score-strip">
    <div class="sc">
      <div class="sc-label">Integrations</div>
      <div class="sc-icon green">✓</div>
      <div class="sc-num green">0</div>
      <div class="sc-sub">connected</div>
    </div>
    <!-- …repeat for B–E with green/amber/red as found… -->
  </div>

  <!-- SECTION DETAIL CARDS — sbody holds 1–3 lines of actual findings, optional <ul> -->
  <div class="sec-label">Sections</div>
  <div class="sections">
    <div class="section">
      <div class="sh">
        <div class="sdot green"></div>
        <div class="stitle">A — External Integrations</div>
        <div class="stag green">Clear</div>
      </div>
      <div class="sbody">No external services connected. Data stays entirely on this machine.</div>
    </div>
    <!-- …repeat for B–E… -->
  </div>

  <!-- ACTIONS — include only if real actions exist -->
  <div class="actions-label">Recommended actions</div>
  <div class="action"><div class="anum">1</div>Verify training opt-out: Settings → Data &amp; Privacy → "Improve Claude for everyone"</div>

  <div class="footer">
    <span class="footer-tag">fluid. adaptive. always evolving.</span>
    <span class="footer-date">Audited DD Mon YYYY</span>
  </div>

<script>
(function () {
  var TASK_ID = "{{RUNNER_TASK_ID}}"; // inject the real scheduled-task id here
  var btn = document.getElementById("run-audit");
  var note = document.getElementById("run-note");
  btn.addEventListener("click", function () {
    if (!(window.cowork && typeof window.cowork.runScheduledTask === "function")) {
      note.textContent = "Run button unavailable here — ask Claude to \"run my security audit\".";
      return;
    }
    btn.disabled = true;
    btn.textContent = "Audit running…";
    Promise.resolve(window.cowork.runScheduledTask(TASK_ID)).then(function () {
      note.textContent = "Audit started — reopen or reload this panel in a couple of minutes for fresh results.";
      btn.textContent = "Audit running…";
    }).catch(function () {
      note.textContent = "Couldn't start the audit — ask Claude to \"run my security audit\".";
      btn.disabled = false;
      btn.textContent = "Run audit now";
    });
  });
})();
</script>
</body>
</html>
```

### Verdict banner states

**All clear:** `vi clear` / ✓ / "All clear" / "Setup is lean, well-scoped, and nothing unexpected is connected."
**A few things to review:** `vi caution` / ⚠ / "A few things to review" / "Setup is intentional — [one-sentence note]."
**Action recommended:** `vi concern` / ✕ / "Action recommended" / "[One sentence on what needs attention]."

Populate each `sbody` with the actual key facts — 1–3 lines, no padding, no repetition of what's
in chat. This is the exec snapshot, not the full explanation.

---

## What Claude can do vs. what requires the user

**Claude can:** run all scanning tools; create/pause the runner task; explain every finding clearly.

**User must do themselves:**
- Uninstall plugins: Settings → Capabilities → Plugins → [plugin] → Uninstall
- Revoke connectors: Settings → Integrations → [service] → Disconnect
- Adjust privacy settings: Settings → Privacy

When giving UI directions, be specific — "gear icon bottom-left" beats "go to Settings".

---

## Tone notes

- All clear → be genuinely positive. Don't manufacture concerns.
- Something unexpected → matter-of-fact. "Worth knowing about", not "security risk".
- User confirms something was intentional → accept it and move on.
- Tool failure → be transparent and give manual steps.
- User seems anxious → slow down and check in more.
