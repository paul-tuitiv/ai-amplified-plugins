#!/usr/bin/env python3
"""
Generate the AI Amplified Programme welcome & setup summary HTML.

Tuitiv-branded: Ink background, orange→coral gradient identity,
DM Sans typography, canonical wordmark/favicon assets embedded as base64.

Usage:
    python welcome.py <output.html> [--phase welcome|complete] [--name NAME]
        [--folders-json FOLDERS_JSON] [--guidance-status STATUS] [--spelling uk|us]

--guidance-status is the state of AI-Amplified-Programme/AGENTS.md (created, updated or exists).
--spelling us shows US spelling ("AI Amplified Program", "License"); folder names never change.

Phases:
    welcome   — the initial welcome screen shown before setup runs
    complete  — the summary screen shown after setup finishes
"""

import argparse
import html
import base64
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "shared"))
from spelling import to_us  # noqa: E402
from datetime import datetime

# ---------- edition ----------

PLUGIN_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
IS_PRO = os.path.isdir(os.path.join(PLUGIN_ROOT, "skills", "hyper-task"))

SCHEDULES_TEXT = "set up my AI Amplified schedules, following AI-Amplified-Programme/setup-schedules.md"


def schedules_link(workspace_path):
    """claude://cowork/new opens a new Cowork chat with the text filled in and the folder attached
    (the app asks the person to confirm the folder). Both values URL-encoded; works for Mac and Windows paths."""
    from urllib.parse import quote
    return "claude://cowork/new?q=" + quote(SCHEDULES_TEXT, safe="") + "&folder=" + quote(workspace_path, safe="")


PROJECT_TEXT = ("This project's folder holds my AI Amplified programme (AI-Amplified-Programme) and everything made "
                "for me (Outputs). At the start of every conversation, read AI-Amplified-Programme/AGENTS.md and "
                "follow it. My context files in AI-Amplified-Programme/context/ are the source of truth about me and "
                "my work. Only change a context file when I ask you to remember something, or when I agree to your "
                "offer, and tell me what changed. Save every file you make into the right Outputs/ subfolder and add "
                "a line for it to Outputs/_index.md.")


def _step(num, title, text, cls="active", dots=True):
    d = '<span class="dots"><span>.</span><span>.</span><span>.</span></span>' if dots else ""
    return f"""
    <div class="step {cls}">
      <div class="step-num">{num}</div>
      <div>
        <h3>{title}{d}</h3>
        <p>{text}</p>
      </div>
    </div>"""

# ---------- brand assets ----------

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")


def _data_uri(filename):
    """Return a data: URI for an asset, or empty string if missing."""
    path = os.path.join(ASSETS_DIR, filename)
    if not os.path.exists(path):
        return ""
    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def _logos():
    return {
        "wordmark": _data_uri("tuitiv-logo.png"),
        "favicon": _data_uri("tuitiv-favicon.png"),
    }


# ---------- shared CSS (brand tokens + base) ----------

BRAND_CSS = """
  :root {
    --tuitiv-orange: #FF6A00;
    --tuitiv-amber:  #FF9A2E;
    --tuitiv-coral:  #FF5E7A;
    --tuitiv-ink:    #0B132B;
    --tuitiv-mist:   #F1F3F6;
    --tuitiv-white:  #FFFFFF;
    --tuitiv-gradient: linear-gradient(90deg, #FF6A00 0%, #FF9A2E 45%, #FF5E7A 100%);
    --tuitiv-gradient-diagonal: linear-gradient(135deg, #FF6A00 0%, #FF5E7A 100%);

    --brand-bg:         var(--tuitiv-ink);
    --brand-surface:    #121A33;
    --brand-text:       var(--tuitiv-white);
    --brand-text-muted: var(--tuitiv-mist);
    --brand-text-dim:   rgba(241,243,246,0.55);
    --brand-border:     rgba(255,255,255,0.10);
  }
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
  html, body { background: var(--brand-bg); color: var(--brand-text); }
  body {
    font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
    font-weight: 400;
    font-size: 16px;
    line-height: 1.6;
    -webkit-font-smoothing: antialiased;
    min-height: 100vh;
  }
  .editorial { font-family: 'Fraunces', Georgia, serif; font-style: italic; font-weight: 400; }
  .wordmark-img { display: block; height: 28px; width: auto; }
  .favicon-img { display: block; width: 56px; height: 56px; border-radius: 22%; }
"""

FONTS_LINK = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    '<link href="https://fonts.googleapis.com/css2?'
    'family=DM+Sans:wght@400;500;700&'
    'family=Fraunces:ital,opsz,wght@1,9..144,400;1,9..144,500&'
    'family=Baloo+2:wght@800&display=swap" rel="stylesheet">'
)


# ---------- WELCOME PHASE ----------

def get_welcome_html(name="there"):
    first_name = name.split()[0] if name else "there"
    now = [
        ("Your workspace", "Your programme folder, <code>AI-Amplified-Programme</code>, for what Claude knows about you, and an <code>Outputs</code> folder beside it for everything Claude makes for you, filed by category with an index."),
        ("Your start file", "<code>AGENTS.md</code>, the file Claude (or any AI you use) reads first: where your files are, your language, and how to work with you. Your own lasting rules go in <code>my-customisations.md</code>, and no update ever overwrites them."),
        ("Your starter context", "Your preferences (including UK or US English), a corrections list for lessons like \"don't phrase it like that\", and a place for approved examples of your work." + (" Plus your Idea Brain, for ideas in your own words." if IS_PRO else "")),
        ("Your licence and Command Centre", "The licence terms, stamped with your name, and your Command Centre: today, your tasks, people and strategy in one view. Say \"hello\" to open it."),
    ]
    nxt = []
    if IS_PRO:
        nxt.append(("Hyper Task", "If you chose the app: your tasks, with email and calendar checks that find what needs doing, on a rail at the edge of your screen. A few quick questions, then it's running."))
    nxt.append(("Your Claude project", "Every new chat with your folder connected starts from your programme. Where I can, I'll also add it to your project's instructions for you."))
    nxt.append(("Your voice, when you have time", "Not today. When you have about 20 minutes, say \"capture my voice\" and have 10 to 15 things you've written to hand."))
    now_steps = "".join(_step(i + 1, t, d) for i, (t, d) in enumerate(now))
    next_steps = "".join(_step(len(now) + i + 1, t, d, "muted", False) for i, (t, d) in enumerate(nxt))
    logos = _logos()
    wordmark_src = logos["wordmark"]
    favicon_src = logos["favicon"]

    wordmark_html = (
        f'<img src="{wordmark_src}" alt="tuitiv" class="wordmark-img">'
        if wordmark_src
        else '<div class="wordmark-fallback">tuitiv</div>'
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI Amplified Welcome · tuitiv</title>
<meta name="claude:search" content="The AI Amplified Programme welcome page, shown while setup runs. It lists what is being set up now and what comes next, with the licence terms note. Dark page with numbered steps.">
{FONTS_LINK}
<style>
{BRAND_CSS}
  body {{ background: var(--brand-bg); }}

  /* ============== Brand header (matches programme map) ============== */
  .brand-header {{
    background: var(--tuitiv-ink);
    color: #fff;
    font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  }}
  .brand-header-inner {{
    max-width: 760px;
    margin: 0 auto;
    padding: 32px 28px 36px;
  }}
  .brand-header-row {{
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 22px;
  }}
  .brand-meta {{
    font-size: 11px; color: rgba(255,255,255,0.55);
    letter-spacing: 0.04em; text-transform: uppercase;
  }}
  .brand-title-row {{
    display: flex; justify-content: space-between; align-items: flex-end;
    gap: 16px; flex-wrap: wrap;
  }}
  .brand-title {{
    font-family: 'DM Sans', sans-serif;
    font-size: 38px; font-weight: 700;
    line-height: 1.05; letter-spacing: -0.02em; color: #fff;
  }}
  .brand-title .editorial {{
    font-family: 'Fraunces', Georgia, serif;
    font-style: italic; font-weight: 400;
    background: var(--tuitiv-gradient);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
  }}
  .brand-stats {{ display: flex; gap: 8px; flex-wrap: wrap; }}
  .hdr-stat {{
    display: inline-block;
    padding: 5px 12px;
    border-radius: 999px;
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.14);
    font-size: 12px; font-weight: 500;
    color: rgba(255,255,255,0.92);
    letter-spacing: 0.01em;
  }}
  .hdr-stat-active {{
    background: rgba(255,106,0,0.15);
    border-color: rgba(255,106,0,0.4);
    color: #FFB07A;
  }}
  .brand-tagline {{
    margin-top: 14px;
    font-size: 14px;
    color: rgba(241,243,246,0.72);
    max-width: 640px;
    line-height: 1.55;
  }}
  .brand-gradient-bar {{
    height: 3px;
    background: var(--tuitiv-gradient);
  }}
  @media (max-width: 600px) {{
    .brand-title {{ font-size: 30px; }}
    .brand-title-row {{ align-items: flex-start; flex-direction: column; }}
  }}

  /* ============== Body content ============== */
  .container {{
    max-width: 760px;
    margin: 0 auto;
    padding: 40px 28px 64px;
  }}

  .steps {{
    display: grid;
    grid-template-columns: 1fr;
    gap: 14px;
    margin-bottom: 36px;
  }}

  .step {{
    display: flex;
    gap: 16px;
    align-items: flex-start;
    padding: 20px 22px;
    background: var(--brand-surface);
    border: 1px solid var(--brand-border);
    border-radius: 12px;
    position: relative;
    overflow: hidden;
  }}
  .step h3 {{
    font-size: 16px;
    font-weight: 600;
    color: var(--brand-text);
    margin-bottom: 4px;
  }}
  .step p {{
    font-size: 14px;
    color: var(--brand-text-muted);
    line-height: 1.5;
  }}
  .step code {{
    font-family: 'SF Mono', 'JetBrains Mono', monospace;
    font-size: 12.5px;
    background: rgba(255,255,255,0.06);
    color: var(--brand-text);
    padding: 1px 6px;
    border-radius: 4px;
    border: 1px solid var(--brand-border);
  }}

  .step-num {{
    flex-shrink: 0;
    width: 32px;
    height: 32px;
    border-radius: 999px;
    border: 1px solid var(--brand-border);
    color: var(--brand-text);
    font-size: 13px;
    font-weight: 500;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-top: 1px;
  }}

  /* ----- Active (in-progress) steps ----- */
  .step.active {{
    border: 1px solid rgba(255,106,0,0.35);
    background: linear-gradient(135deg, rgba(255,106,0,0.06) 0%, rgba(255,94,122,0.08) 100%), var(--brand-surface);
  }}
  .step.active::before {{
    content: '';
    position: absolute;
    inset: 0;
    background: linear-gradient(90deg,
      transparent 0%,
      rgba(255,255,255,0.04) 40%,
      rgba(255,154,46,0.08) 50%,
      rgba(255,255,255,0.04) 60%,
      transparent 100%);
    background-size: 220% 100%;
    animation: shimmer 3s ease-in-out infinite;
    pointer-events: none;
  }}
  @keyframes shimmer {{
    0% {{ background-position: 200% 0; }}
    100% {{ background-position: -200% 0; }}
  }}
  .step.active .step-num {{
    border: 0;
    background: var(--tuitiv-gradient);
    color: var(--tuitiv-white);
    font-weight: 700;
    animation: pulse 2.4s ease-in-out infinite;
    position: relative;
    z-index: 1;
  }}
  @keyframes pulse {{
    0%, 100% {{ box-shadow: 0 0 0 0 rgba(255,106,0,0.55); }}
    50%      {{ box-shadow: 0 0 0 7px rgba(255,106,0,0); }}
  }}
  .step.active > div:nth-child(2) {{ position: relative; z-index: 1; flex: 1; }}

  /* trailing animated dots after the active step's title */
  .dots {{ display: inline-block; letter-spacing: 0.05em; }}
  .dots span {{
    display: inline-block;
    opacity: 0.2;
    animation: dot 1.4s ease-in-out infinite;
  }}
  .dots span:nth-child(1) {{ animation-delay: 0s; }}
  .dots span:nth-child(2) {{ animation-delay: 0.2s; }}
  .dots span:nth-child(3) {{ animation-delay: 0.4s; }}
  @keyframes dot {{
    0%, 80%, 100% {{ opacity: 0.2; }}
    40%           {{ opacity: 1; }}
  }}

  /* ----- Section divider for next-steps ----- */
  .next-heading {{
    margin: 30px 0 14px;
    padding-top: 24px;
    border-top: 1px solid var(--brand-border);
    font-size: 13px;
    font-weight: 500;
    color: var(--brand-text-muted);
    letter-spacing: 0.02em;
  }}

  /* ----- Muted (upcoming) steps ----- */
  .step.muted {{
    background: transparent;
    border: 1px dashed rgba(255,255,255,0.14);
    opacity: 0.7;
  }}
  .step.muted .step-num {{
    background: transparent;
    border: 1px solid rgba(255,255,255,0.18);
    color: var(--brand-text-muted);
    font-weight: 400;
  }}
  .step.muted h3 {{
    color: var(--brand-text-muted);
    font-weight: 500;
  }}
  .step.muted p {{
    color: var(--brand-text-dim);
  }}

  .footer {{
    margin-top: 36px;
    padding-top: 20px;
    border-top: 1px solid var(--brand-border);
    text-align: center;
    font-size: 12px;
    color: var(--brand-text-dim);
  }}
  .terms-bubble {{
    margin-bottom: 24px;
    padding: 16px 20px;
    background: rgba(220, 38, 38, 0.06);
    border: 1.5px solid rgba(220, 38, 38, 0.55);
    border-radius: 12px;
    font-size: 12px;
    line-height: 1.55;
    color: var(--brand-text-dim);
    display: flex;
    align-items: flex-start;
    gap: 12px;
  }}
  .terms-bubble .terms-icon {{
    flex: 0 0 auto;
    width: 22px;
    height: 22px;
    border-radius: 50%;
    background: rgb(220, 38, 38);
    color: #fff;
    font-weight: 700;
    font-size: 13px;
    display: flex;
    align-items: center;
    justify-content: center;
    line-height: 1;
  }}
  .terms-bubble .terms-text {{
    flex: 1 1 auto;
  }}
  .terms-bubble code {{
    background: rgba(255,255,255,0.06);
    padding: 1px 6px;
    border-radius: 4px;
    font-size: 11px;
  }}

  .wordmark-fallback {{
    font-family: 'Baloo 2', sans-serif;
    font-weight: 800;
    font-size: 24px;
    line-height: 1;
    background: var(--tuitiv-gradient);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
  }}
</style>
</head>
<body>

<div class="brand-header">
  <div class="brand-header-inner">
    <div class="brand-header-row">
      <div class="brand-mark">{wordmark_html}</div>
      <div class="brand-meta">Setup in progress</div>
    </div>
    <div class="brand-title-row">
      <h1 class="brand-title">AI Amplified <span class="editorial">Welcome</span></h1>
      <div class="brand-stats">
        <span class="hdr-stat hdr-stat-active">Setting up now</span>
      </div>
    </div>
    <p class="brand-tagline">Hello, {first_name}. I'm setting up your AI Amplified Programme: one workspace where Claude knows your context, your voice and your priorities, so the work it does for you sounds like you.</p>
  </div>
  <div class="brand-gradient-bar"></div>
</div>

<div class="container">

  <div class="terms-bubble">
    <div class="terms-icon">!</div>
    <div class="terms-text">
      <strong>Licence terms.</strong> This programme is licensed to you for your own use. I'm stamping the full terms with your name and today's date in <code>Programme Setup/Tuitiv-AI-Amplified-Plugin-Terms.md</code>. Using the programme means you accept them.
    </div>
  </div>

  <div class="next-heading">Happening now</div>
  <div class="steps">
{now_steps}
  </div>

  <div class="next-heading">Then</div>
  <div class="steps">
{next_steps}
  </div>

  <div class="footer">Nothing you already have is overwritten. Anything replaced is kept in the archive folder.</div>

</div>
</body>
</html>"""


# ---------- COMPLETE PHASE ----------

def get_complete_html(name="there", folders_json="[]", guidance_status="created", terms_status="stamped", hyper_task="none", project="paste", folder_attached=False, sweep=False, schedules="done", workspace_path=""):
    first_name = name.split()[0] if name else "there"
    try:
        folders = json.loads(folders_json)
    except Exception:
        folders = []

    if sys.platform == "win32":
        today = datetime.now().strftime("%#d %B %Y")
    else:
        today = datetime.now().strftime("%-d %B %Y")

    logos = _logos()
    wordmark_src = logos["wordmark"]

    wordmark_html = (
        f'<img src="{wordmark_src}" alt="tuitiv" class="wordmark-img">'
        if wordmark_src
        else '<div class="wordmark-fallback">tuitiv</div>'
    )

    folder_rows = ""
    for f_ in folders:
        fname = f_.get("name", "")
        status = f_.get("status", "created")
        if status == "existed":
            symbol = "&#10003;"
            label = "Already existed"
            symbol_class = "muted"
        else:
            symbol = "&#43;"
            label = "Created"
            symbol_class = "accent"
        folder_rows += f"""
        <div class="row">
          <span class="row-icon {symbol_class}">{symbol}</span>
          <span class="row-name">{fname}/</span>
          <span class="row-status">{label}</span>
        </div>"""

    if guidance_status == "exists":
        guidance_symbol = "&#10003;"
        guidance_label = "Already configured"
        guidance_class = "muted"
    elif guidance_status in ("updated", "appended"):
        guidance_symbol = "&#8853;"
        guidance_label = "Refreshed for this version"
        guidance_class = "accent"
    else:
        guidance_symbol = "&#43;"
        guidance_label = "Created new file"
        guidance_class = "accent"

    terms_label = "Already in place" if terms_status == "exists" else "Stamped with your name"
    terms_class = "muted" if terms_status == "exists" else "accent"
    terms_symbol = "&#10003;" if terms_status == "exists" else "&#43;"
    # Hyper Task: say only what is true (0.14.5). setup passes what it checked in app/hypertask.log.
    hyper_text = {
        "running": ("Running now", "accent", "The rail is on the edge of your screen. Say \"hello\" or click its dashboard icon to see your tasks. To fine-tune your areas or how drafts sound, just tell me."),
        "not-started": ("Not started yet", "warn", "To start it: open <b>Hyper Task</b> from your Dock or Applications (Windows: the Start menu), choose your <code>AI-Amplified-Programme</code> folder and press <b>Allow and start Hyper Task</b>. Not installed yet, or stuck on a permission? Say \"set up Hyper Task\" and I'll take you through it."),
        "elsewhere": ("Kept on your other workspace", "muted", "Hyper Task is already running for another workspace on this computer, and you chose to keep it there. Say \"set up Hyper Task\" if you want it for this one."),
        "cc": ("Command Centre only", "muted", "No app to install. Say \"hello\" to see your tasks. Say \"set up Hyper Task\" when you want the daily email and calendar checks, or \"add the rail\" for the app."),
    }.get(hyper_task) if IS_PRO else None
    sched_html = ""
    if schedules == "pending":
        sched_html = """
  <div class="next-heading">One more step, about two minutes</div>

  <div class="section">
    <div class="section-title">Your schedules</div>
    <div class="skill-desc">Scheduled tasks can't reach your computer from inside a Claude project, so they're made in a chat of their own. Press the button: it opens that chat in the Claude desktop app with your folder and the message ready. Press <b>Continue</b> to let it use your folder, then <b>Send</b>. Claude shows a red \"Use caution\" note for any chat opened from a link; the message is the one below, so it's safe to send.</div>
    """ + (f'<p style="margin:12px 0"><a class="sched-btn" href="{html.escape(schedules_link(workspace_path))}">Set up my schedules</a></p>' if workspace_path else "") + """
    <div class="skill-desc">If the button doesn't open Claude: start a <b>new Cowork task that isn't in a project</b>, choose your workspace folder, and say:</div>
    <div class="paste">""" + SCHEDULES_TEXT + """</div>
    <div class="skill-desc">I'll set up your email and calendar checks and your monthly review there. You may need to pick a folder once for each in its <b>Local folder</b> setting (the checks use <code>AI-Amplified-Programme</code>, the review your whole workspace folder); then I check they work.</div>
  </div>"""
    hyper_html = ""
    if hyper_text:
        label, cls, desc = hyper_text
        if schedules == "pending":
            desc += " The daily email and calendar checks start once you've done the one step below."
        elif sweep:
            desc += (" Your email and calendar checks run as the scheduled task <b>Hyper Task: sweep</b>. To find it, "
                     "open <b>Scheduled</b> in the Claude desktop app; if it isn't listed, press <b>Show</b> on the line "
                     "about hidden tasks that Claude set up in a project.")
        hyper_html = f"""
  <div class="section">
    <div class="section-title">Hyper Task</div>
    <div class="skill-row">
      <div class="skill-row-header"><span class="skill-name">Your tasks, email and calendar</span><span class="ht-state ht-{cls}">{label}</span></div>
      <div class="skill-desc">{desc}</div>
    </div>
  </div>"""
    capture_skills = [
        {"name": "Role Capture", "cmd": "capture my role", "desc": "Your responsibilities, teams, and success measures."},
        {"name": "Business Capture", "cmd": "capture my business", "desc": "Company overview, model, structure, constraints."},
        {"name": "Brand Capture", "cmd": "capture my brand", "desc": "Your visual identity: colours, fonts, logo and rules."},
        {"name": "Objectives Capture", "cmd": "capture my objectives", "desc": "Annual priorities, milestones, and roadmap."},
        {"name": "Stakeholder Map Capture", "cmd": "map my stakeholders", "desc": "Your manager, board and peers: what each cares about and how they like to hear it."},
    ]

    skills_html = ""
    for s in capture_skills:
        skills_html += f"""
        <div class="skill-row">
          <div class="skill-row-header">
            <span class="skill-name">{s['name']}</span>
            <code class="skill-cmd">"{s['cmd']}"</code>
          </div>
          <div class="skill-desc">{s['desc']}</div>
        </div>"""

    # The Claude project (0.14.6): the plugin's start note points Claude to AGENTS.md by itself, so the
    # paste box is only the last resort.
    folder_line = "" if folder_attached else " Add your whole workspace folder to the project too."
    if project == "set":
        project_html = """
  <div class="section">
    <div class="section-title">Your Claude project</div>
    <div class="skill-desc">Done: I've added your programme to this project's instructions, so every chat here starts from it.""" + folder_line + """</div>
  </div>"""
    elif project == "auto":
        project_html = """
  <div class="section">
    <div class="section-title">Your Claude project</div>
    <div class="skill-desc">Nothing to do: every new chat with your folder connected reads your start file, <code>AGENTS.md</code>, by itself.""" + folder_line + """</div>
  </div>"""
    else:
        project_html = f"""
  <div class="next-heading">Your last step today</div>

  <div class="section">
    <div class="section-title">Your Claude project</div>
    <div class="skill-desc">Paste this into your Claude project's instructions, so every chat starts from your programme.{folder_line}</div>
    <div class="paste">{PROJECT_TEXT}</div>
  </div>"""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI Amplified Setup Complete · tuitiv</title>
<meta name="claude:search" content="The AI Amplified Programme setup complete page. It shows what was created, the licence and Command Centre status, what happens next, and the text to paste into the Claude project. Dark page with cards.">
{FONTS_LINK}
<style>
{BRAND_CSS}
  body {{ background: var(--brand-bg); }}

  /* ============== Brand header (matches programme map) ============== */
  .brand-header {{
    background: var(--tuitiv-ink);
    color: #fff;
    font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  }}
  .brand-header-inner {{
    max-width: 760px;
    margin: 0 auto;
    padding: 32px 28px 36px;
  }}
  .brand-header-row {{
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 22px;
  }}
  .brand-meta {{
    font-size: 11px; color: rgba(255,255,255,0.55);
    letter-spacing: 0.04em; text-transform: uppercase;
  }}
  .brand-title-row {{
    display: flex; justify-content: space-between; align-items: flex-end;
    gap: 16px; flex-wrap: wrap;
  }}
  .brand-title {{
    font-family: 'DM Sans', sans-serif;
    font-size: 38px; font-weight: 700;
    line-height: 1.05; letter-spacing: -0.02em; color: #fff;
  }}
  .brand-title .editorial {{
    font-family: 'Fraunces', Georgia, serif;
    font-style: italic; font-weight: 400;
    background: var(--tuitiv-gradient);
    -webkit-background-clip: text;
    background-clip: text;
    -webkit-text-fill-color: transparent;
  }}
  .brand-stats {{ display: flex; gap: 8px; flex-wrap: wrap; }}
  .hdr-stat {{
    display: inline-block;
    padding: 5px 12px;
    border-radius: 999px;
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.14);
    font-size: 12px; font-weight: 500;
    color: rgba(255,255,255,0.92);
    letter-spacing: 0.01em;
  }}
  .hdr-stat-success {{
    background: rgba(76,217,100,0.15);
    border-color: rgba(76,217,100,0.4);
    color: #8FE3A0;
  }}
  .brand-tagline {{
    margin-top: 14px;
    font-size: 14px;
    color: rgba(241,243,246,0.72);
    max-width: 640px;
    line-height: 1.55;
  }}
  .brand-gradient-bar {{
    height: 3px;
    background: var(--tuitiv-gradient);
  }}
  @media (max-width: 600px) {{
    .brand-title {{ font-size: 30px; }}
    .brand-title-row {{ align-items: flex-start; flex-direction: column; }}
  }}

  /* ============== Body content ============== */
  .container {{
    max-width: 760px;
    margin: 0 auto;
    padding: 40px 28px 64px;
  }}

  /* ----- Done blocks (workspace + CLAUDE.md) ----- */
  .done-grid {{
    display: grid;
    grid-template-columns: 1fr;
    gap: 14px;
    margin-bottom: 36px;
  }}
  .done-card {{
    position: relative;
    overflow: hidden;
    background: linear-gradient(135deg, rgba(76,217,100,0.05) 0%, rgba(76,217,100,0.02) 100%), var(--brand-surface);
    border: 1px solid rgba(76,217,100,0.25);
    border-radius: 12px;
    padding: 22px 24px;
  }}
  .done-card::before {{
    content: '';
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 3px;
    background: linear-gradient(180deg, #4CD964 0%, #8FE3A0 100%);
  }}
  .done-card-header {{
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 14px;
  }}
  .done-icon {{
    flex-shrink: 0;
    width: 28px;
    height: 28px;
    border-radius: 999px;
    background: rgba(76,217,100,0.18);
    border: 1px solid rgba(76,217,100,0.4);
    color: #8FE3A0;
    font-size: 15px;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .done-card h3 {{
    font-size: 16px;
    font-weight: 600;
    color: var(--brand-text);
  }}
  .done-card .status {{
    margin-left: auto;
    font-size: 12px;
    color: #8FE3A0;
    font-weight: 500;
    letter-spacing: 0.02em;
    text-transform: uppercase;
  }}

  .row {{
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 8px 0;
    border-bottom: 1px solid var(--brand-border);
    font-size: 14px;
  }}
  .row:last-child {{ border-bottom: none; }}
  .row-icon {{ font-size: 14px; width: 18px; text-align: center; flex-shrink: 0; }}
  .row-icon.accent {{ color: var(--tuitiv-orange); }}
  .row-icon.muted {{ color: var(--brand-text-muted); }}
  .row-name {{
    flex: 1;
    color: var(--brand-text);
    font-family: 'SF Mono', 'JetBrains Mono', monospace;
    font-size: 13px;
  }}
  .row-status {{ font-size: 13px; color: var(--brand-text-dim); white-space: nowrap; }}

  .sched-btn {{ display: inline-block; padding: 10px 20px; border-radius: 10px; background: linear-gradient(90deg,#f97316,#ec4899); color: #fff; font-weight: 600; text-decoration: none; }}
  .ht-state {{ font-size: 12px; font-weight: 600; padding: 3px 10px; border-radius: 999px; border: 1px solid currentColor; white-space: nowrap; }}
  .ht-accent {{ color: #4ade80; }} .ht-warn {{ color: #fbbf24; }} .ht-muted {{ color: #94a3b8; }}
  /* ----- Section divider for next-steps ----- */
  .next-heading {{
    margin: 0 0 18px;
    padding-top: 28px;
    border-top: 1px solid var(--brand-border);
    font-size: 13px;
    font-weight: 500;
    color: var(--brand-text-muted);
    letter-spacing: 0.02em;
  }}

  /* ----- Muted (upcoming) section ----- */
  .section.muted {{
    background: transparent;
    border: 1px dashed rgba(255,255,255,0.14);
    border-radius: 12px;
    padding: 22px 24px;
    margin-bottom: 14px;
    opacity: 0.92;
  }}
  .section.muted .section-title {{
    font-size: 12px;
    font-weight: 500;
    letter-spacing: 0.04em;
    color: var(--brand-text-muted);
    margin-bottom: 14px;
    text-transform: uppercase;
  }}

  .skill-row {{
    padding: 12px 0;
    border-bottom: 1px solid rgba(255,255,255,0.06);
  }}
  .skill-row:last-child {{ border-bottom: none; }}
  .skill-row-header {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 4px;
  }}
  .skill-name {{ font-size: 14px; font-weight: 500; color: var(--brand-text-muted); }}
  .skill-cmd {{
    font-family: 'SF Mono', 'JetBrains Mono', monospace;
    font-size: 12px;
    background: rgba(255,255,255,0.04);
    color: var(--brand-text-dim);
    padding: 3px 10px;
    border-radius: 999px;
    border: 1px solid rgba(255,255,255,0.08);
  }}
  .skill-desc {{ font-size: 13px; color: var(--brand-text-dim); }}

  .ready {{
    text-align: center;
    padding: 24px;
    background: linear-gradient(135deg, rgba(255,106,0,0.06) 0%, rgba(255,94,122,0.08) 100%);
    border: 1px solid rgba(255,106,0,0.25);
    border-radius: 12px;
    margin-bottom: 14px;
  }}
  .ready .cta {{
    display: inline-block;
    background: var(--tuitiv-gradient);
    color: var(--tuitiv-white);
    border: 0;
    border-radius: 8px;
    padding: 12px 22px;
    font-weight: 500;
    font-size: 14px;
    letter-spacing: 0.01em;
    margin-bottom: 14px;
  }}
  .ready p {{ font-size: 14px; color: var(--brand-text-muted); }}
  .ready code {{
    font-family: 'SF Mono', 'JetBrains Mono', monospace;
    background: rgba(255,255,255,0.06);
    color: var(--brand-text);
    padding: 2px 8px;
    border-radius: 6px;
    border: 1px solid var(--brand-border);
    font-size: 13px;
  }}

  .footer {{
    margin-top: 32px;
    padding-top: 18px;
    border-top: 1px solid var(--brand-border);
    text-align: center;
    font-size: 12px;
    color: var(--brand-text-dim);
  }}

  .wordmark-fallback {{
    font-family: 'Baloo 2', sans-serif;
    font-weight: 800;
    font-size: 24px;
    line-height: 1;
    background: var(--tuitiv-gradient);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
  }}
  .paste {{ margin-top: 10px; padding: 14px 16px; border-radius: 10px; background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.14); color: #e8eaf0;
    font: 13px/1.5 ui-monospace, SFMono-Regular, Menlo, monospace; white-space: pre-wrap; user-select: all; }}
</style>
</head>
<body>

<div class="brand-header">
  <div class="brand-header-inner">
    <div class="brand-header-row">
      <div class="brand-mark">{wordmark_html}</div>
      <div class="brand-meta">Setup · Complete</div>
    </div>
    <div class="brand-title-row">
      <h1 class="brand-title">AI Amplified <span class="editorial">Setup Complete</span></h1>
      <div class="brand-stats">
        <span class="hdr-stat hdr-stat-success">Ready</span>
      </div>
    </div>
    <p class="brand-tagline">You're all set, {first_name}. Your workspace is ready and Claude knows where to find everything. Here's what's in place, and what happens next.</p>
  </div>
  <div class="brand-gradient-bar"></div>
</div>

<div class="container">

  <div class="done-grid">

    <div class="done-card">
      <div class="done-card-header">
        <div class="done-icon">&#10003;</div>
        <h3>Workspace</h3>
        <span class="status">Done</span>
      </div>
      {folder_rows}
    </div>

    <div class="done-card">
      <div class="done-card-header">
        <div class="done-icon">&#10003;</div>
        <h3>Start file, licence and Command Centre</h3>
        <span class="status">Done</span>
      </div>
      <div class="row">
        <span class="row-icon {guidance_class}">{guidance_symbol}</span>
        <span class="row-name">AGENTS.md</span>
        <span class="row-status">{guidance_label}</span>
      </div>
      <div class="row">
        <span class="row-icon {terms_class}">{terms_symbol}</span>
        <span class="row-name">Licence terms</span>
        <span class="row-status">{terms_label}</span>
      </div>
      <div class="row">
        <span class="row-icon accent">&#43;</span>
        <span class="row-name">Command Centre</span>
        <span class="row-status">Say "hello" to open it</span>
      </div>
    </div>

  </div>

{hyper_html}
{sched_html}

{project_html}

  <div class="next-heading">When you have time</div>

  <div class="section">
    <div class="section-title">Your voice</div>
    <div class="skill-row">
      <div class="skill-row-header"><span class="skill-name">How you write and speak</span><code class="skill-cmd">"capture my voice"</code></div>
      <div class="skill-desc">Start here when you have about 20 minutes: it shapes everything Claude writes for you. Have 10 to 15 things you've written to hand (emails, posts, a talk), or let me read your recent sent emails if your email is connected.</div>
    </div>
  </div>

  <div class="next-heading">And later</div>

  <div class="section muted">
    <div class="section-title">Capture the rest of your context</div>
    {skills_html}
  </div>

  <div class="ready">
    <div class="cta">Or jump straight in</div>
    <p>No context needed for a brainstorm: just say <code>"let's brainstorm"</code>.</p>
  </div>

  <div class="footer">Set up on {today}</div>

</div>
</body>
</html>"""


# ---------- entry point ----------

def main():
    parser = argparse.ArgumentParser(description="Generate AI Amplified Programme welcome/setup HTML")
    parser.add_argument("output", nargs="?", default="", help="Output HTML file path (not needed with --phase link)")
    parser.add_argument("--phase", choices=["welcome", "complete", "link"], default="welcome",
                        help="link: print the schedules button's claude:// link for --workspace-path and stop")
    parser.add_argument("--name", default="there", help="User's first name")
    parser.add_argument("--folders-json", default="[]", help="JSON array of {name, status} objects")
    parser.add_argument("--guidance-status", default="created", choices=["created", "updated", "appended", "exists"])
    parser.add_argument("--spelling", default="uk", choices=["uk", "us"])
    parser.add_argument("--terms-status", default="stamped", choices=["stamped", "exists"])
    parser.add_argument("--hyper-task", default="none", choices=["running", "not-started", "elsewhere", "cc", "none"],
                        help="Pro: Hyper Task's true state, as setup checked it (none: leave the section out)")
    parser.add_argument("--project", default="paste", choices=["auto", "set", "paste"],
                        help="auto: the start note works; set: setup added the project instructions; paste: show the text to paste")
    parser.add_argument("--sweep", action="store_true", help="Pro: Hyper Task setup created the sweep task")
    parser.add_argument("--schedules", default="done", choices=["done", "pending"],
                        help="pending: setup ran in a project, so the schedules are made in an ordinary chat")
    parser.add_argument("--workspace-path", default="", help="the workspace folder's full path on the client's computer, for the schedules button")
    parser.add_argument("--folder-attached", action="store_true", help="the workspace folder is already the project's folder")

    args = parser.parse_args()
    if args.phase == "link":
        print(schedules_link(args.workspace_path))
        return

    if args.phase == "welcome":
        html = get_welcome_html(args.name)
    else:
        html = get_complete_html(args.name, args.folders_json, args.guidance_status, args.terms_status, args.hyper_task, args.project, args.folder_attached, args.sweep, args.schedules, args.workspace_path)

    if args.spelling == "us":
        d = datetime.now()
        html = to_us(html).replace(f"Set up on {d.day} {d:%B %Y}", f"Set up on {d:%B} {d.day}, {d.year}")

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"Generated {args.phase} page → {args.output}")


if __name__ == "__main__":
    main()
