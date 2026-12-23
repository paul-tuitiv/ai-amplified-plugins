#!/usr/bin/env python3
"""Create the AI Amplified Programme's folders and starter files (programme format 2, plugin 0.14.0).

Used by the setup skill for a new install, for "update my workspace" (after the update steps have
run) and on a re-run. It only ever CREATES what is missing. It never overwrites a context file, a
data file or anything the client wrote. Two exceptions, both backed up first:

  * AGENTS.md: the part between `<!-- aiap:begin ... -->` and `<!-- aiap:end -->` belongs to the
    plugin. When that part is from an older plugin version (or --refresh-agents is given) it is
    copied to archive/AGENTS-<time>.md and replaced. Everything outside it is kept as it is.
  * programme-version.json: `format`, `last_written_by`, `updated` and `outputs` are set. The format
    number is never lowered, and nothing at all is written when the folder is newer than this plugin.

Usage:
    python3 workspace_files.py "<workspace-root>" [--name "Full Name"] [--spelling uk|us]
        [--edition pro|core] [--rail yes|no] [--outputs root|legacy] [--refresh-agents] [--check]

Prints one JSON object: the folders and files with created / existed / updated, for the completion
page. Exit 0 on success, 2 when the programme is newer than this plugin, 1 on any other problem.
"""
import argparse
import datetime as _dt
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN_ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
TEMPLATES = os.path.join(HERE, "..", "assets", "templates")
sys.path.insert(0, os.path.join(PLUGIN_ROOT, "shared"))
from spelling import spelling_for  # noqa: E402

FORMAT = 2
PROG = "AI-Amplified-Programme"

CATEGORIES = {"categories": [
    {"name": "Finance", "description": "Budgets, forecasts, P&L, cashflow, CFO/finance decks, cost and pricing analysis."},
    {"name": "Sales", "description": "Proposals, quotes, sales sheets, client pitch decks and one-pagers, pipeline, account plans."},
    {"name": "Strategy", "description": "Strategic reviews, consulting reports, market and competitive analysis, GTM, business cases, board strategy papers."},
    {"name": "Projects", "description": "Project and delivery plans, status reports, SOPs, implementation, technical setup and rollout material."},
    {"name": "Meetings", "description": "Board packs, agendas and minutes, exec updates, briefings, conversation prep."},
    {"name": "Marketing", "description": "Campaigns, blog posts, newsletters, LinkedIn and social copy, website, brand assets."},
]}

REFRESH_SEED = {
    "my-voice": {"frequency_days": 180, "last_run": None},
    "my-role": {"frequency_days": 180, "last_run": None},
    "business-context": {"frequency_days": 180, "last_run": None},
    "brand-context": {"frequency_days": 180, "last_run": None},
    "competitive-context": {"frequency_days": 90, "last_run": None},
    "my-objectives": {"frequency_days": 30, "last_run": None},
    "my-stakeholders": {"frequency_days": 180, "last_run": None},
    "my-life": {"frequency_days": None, "last_run": None},
}

PRO_FILE_ROWS = (
    "| `context/idea-brain/ideas.md` | The Idea Brain: raw ideas and notes in {first}'s own words | Before content, talks, offers or plans |\n"
    "| `hyper-task/` | Tasks, habits, schedule, drafts and money (Hyper Task) | For anything about tasks or the day |\n"
    "| `people/` | The people {first} stays close to, work and personal | Before a meeting, a catch-up or a follow-up |\n"
)

PRO_RULES = """
## Ideas (the Idea Brain)

- When {first} shares an idea or a note with no other ask ("idea:", "brain:", "add to my brain"), or
  notes from an event, a book or a session, save it with the `idea-brain` skill. If that skill isn't
  available, add one block to the end of `context/idea-brain/ideas.md` in this shape, keeping
  {first}'s own words in full:

      ### IDEA-001 · YYYY-MM-DD
      - tags: pricing, team
      - use: content, offer
      - source: own thought
      - status: new

      {first}'s words, as said. Fix dictation errors only.

- Only ever add to the end of `ideas.md`. Never rewrite the whole file.
- Before writing content or planning a talk, offer, product or workshop, search `ideas.md` for ideas
  that fit and start from those.

## Tasks

- Tasks live in `hyper-task/tasks.json` and change only through the `hyper-task` skill (or the
  Hyper Task app). Never rewrite that file by hand.
"""


def now_iso():
    return _dt.datetime.now().astimezone().isoformat(timespec="seconds")


def plugin_version():
    try:
        with open(os.path.join(PLUGIN_ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8") as fh:
            return json.load(fh).get("version", "0.0.0")
    except (OSError, ValueError):
        return "0.0.0"


def read(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def load_json(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return None


def write_new(path, text, report, check):
    """Create `path` only when it doesn't exist."""
    if os.path.exists(path):
        report["files"].append({"name": path, "status": "existed"})
        return False
    if not check:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(text)
        os.replace(tmp, path)
    report["files"].append({"name": path, "status": "created"})
    return True


def mkdir(path, report, check):
    status = "existed" if os.path.isdir(path) else "created"
    if not check:
        os.makedirs(path, exist_ok=True)
    report["folders"].append({"name": path, "status": status})


def fill(text, values):
    for k, v in values.items():
        text = text.replace("{{" + k + "}}", v)
    return text


BLOCK_RE = re.compile(r"<!-- aiap:begin ([^ ]+) -->.*?<!-- aiap:end -->", re.S)


def ver_tuple(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:3]) or (0,)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("workspace")
    ap.add_argument("--name", default="")
    ap.add_argument("--spelling", choices=["uk", "us"])
    ap.add_argument("--edition", choices=["pro", "core"])
    ap.add_argument("--rail", choices=["yes", "no"])
    ap.add_argument("--outputs", choices=["root", "legacy"])
    ap.add_argument("--refresh-agents", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    ws = os.path.abspath(a.workspace)
    prog = os.path.join(ws, PROG)
    ctx = os.path.join(prog, "context")
    version = plugin_version()
    today = _dt.date.today().isoformat()
    report = {"status": "ok", "plugin_version": version, "folders": [], "files": []}

    # never write into a programme from a newer plugin
    pv_path = os.path.join(prog, "programme-version.json")
    pv = load_json(pv_path) or {}
    try:
        old_format = int(pv.get("format", 0))
    except (TypeError, ValueError):
        old_format = 0
    if old_format > FORMAT:
        print(json.dumps({"status": "newer", "format": old_format,
                          "message": "This programme was last written by a newer version of AI Amplified. Install the latest plugin first."}))
        sys.exit(2)

    edition = a.edition or ("pro" if os.path.isdir(os.path.join(PLUGIN_ROOT, "skills", "hyper-task")) else "core")
    spelling = a.spelling or spelling_for(ws)
    prog_name = "AI Amplified Program" if spelling == "us" else "AI Amplified Programme"

    # where outputs live: the root Outputs/ (format 2), or the old folder until the client moves it
    legacy_dir = os.path.join(prog, "outputs")
    root_dir = os.path.join(ws, "Outputs")
    if a.outputs:
        outputs_mode = a.outputs
    elif pv.get("outputs") == f"{PROG}/outputs" and os.path.isdir(legacy_dir):
        outputs_mode = "legacy"
    elif os.path.isdir(legacy_dir) and not os.path.isdir(root_dir):
        outputs_mode = "legacy"
    else:
        outputs_mode = "root"
    out_dir = legacy_dir if outputs_mode == "legacy" else root_dir
    out_rel = f"{PROG}/outputs/" if outputs_mode == "legacy" else "Outputs/"
    report["outputs"] = out_rel

    # folders
    for d in (prog, ctx, os.path.join(prog, "archive"), os.path.join(prog, "archive", "context"), out_dir):
        mkdir(d, report, a.check)

    # categories: programme folder from format 2; carried over from outputs/ when it was there
    cat_path = os.path.join(prog, "_categories.json")
    old_cat = os.path.join(legacy_dir, "_categories.json")
    if not os.path.exists(cat_path) and os.path.exists(old_cat):
        if not a.check:
            os.replace(old_cat, cat_path)
        report["files"].append({"name": cat_path, "status": "moved from outputs/"})
    else:
        write_new(cat_path, json.dumps(CATEGORIES, indent=2) + "\n", report, a.check)
    cats = (load_json(cat_path) or CATEGORIES).get("categories", CATEGORIES["categories"]) if not a.check else CATEGORIES["categories"]
    for c in cats:
        mkdir(os.path.join(out_dir, c["name"]), report, a.check)

    first = (a.name.split()[0] if a.name.strip() else "the client")
    who = a.name.strip() or "the client"
    values = {
        "PROGRAMME_NAME": prog_name,
        "PLUGIN_VERSION": version,
        "EDITION": "Pro" if edition == "pro" else "Core",
        "CLIENT_NAME": who,
        "CLIENT_FIRST_NAME": first,
        "SPELLING": "US English" if spelling == "us" else "UK English",
        "SPELLING_NOTE": ("Call it the \"AI Amplified Program\" and the dashboard the \"Command Center\". "
                          "Folder names stay as they are (`AI-Amplified-Programme/`)." if spelling == "us" else ""),
        "OUTPUTS_PATH": out_rel,
        "PRO_FILE_ROWS": PRO_FILE_ROWS.format(first=first) if edition == "pro" else "",
        "PRO_RULES": PRO_RULES.format(first=first) if edition == "pro" else "",
    }
    t = lambda name: fill(read(os.path.join(TEMPLATES, name)), values)  # noqa: E731

    write_new(os.path.join(ctx, "my-preferences.md"), t("my-preferences.template.md"), report, a.check)
    write_new(os.path.join(prog, "my-customisations.md"), t("my-customisations.template.md"), report, a.check)
    write_new(os.path.join(ctx, "corrections.md"), t("corrections.template.md"), report, a.check)
    write_new(os.path.join(ctx, "examples.md"), t("examples.template.md"), report, a.check)
    write_new(os.path.join(ctx, "recent-work.md"), t("recent-work.template.md"), report, a.check)
    write_new(os.path.join(ctx, "refresh-state.json"), json.dumps(REFRESH_SEED, indent=2) + "\n", report, a.check)
    write_new(os.path.join(out_dir, "_index.md"), t("outputs-index.template.md"), report, a.check)
    if edition == "pro":
        mkdir(os.path.join(ctx, "idea-brain", "sessions"), report, a.check)
        write_new(os.path.join(ctx, "idea-brain", "ideas.md"), t("ideas.template.md"), report, a.check)

    # AGENTS.md: create, or refresh the plugin's block when it is from an older version
    agents = os.path.join(prog, "AGENTS.md")
    fresh = t("AGENTS.template.md")
    if not os.path.exists(agents):
        write_new(agents, fresh, report, a.check)
    else:
        cur = read(agents)
        m = BLOCK_RE.search(cur)
        new_block = BLOCK_RE.search(fresh).group(0)
        if not m:
            report["files"].append({"name": agents, "status": "existed",
                                    "note": "no plugin block found; left as it is"})
        elif a.refresh_agents or ver_tuple(m.group(1)) < ver_tuple(version):
            if not a.check:
                backup = os.path.join(prog, "archive", f"AGENTS-{_dt.datetime.now():%Y%m%d-%H%M%S}.md")
                shutil.copy2(agents, backup)
                updated = cur[:m.start()] + new_block + cur[m.end():]
                with open(agents + ".tmp", "w", encoding="utf-8") as fh:
                    fh.write(updated)
                os.replace(agents + ".tmp", agents)
                report["agents_backup"] = backup
            report["files"].append({"name": agents, "status": "updated"})
        else:
            report["files"].append({"name": agents, "status": "existed"})

    # programme-level settings (Pro: the rail choice)
    if a.rail and edition == "pro":
        cfg_path = os.path.join(prog, "config.json")
        cfg_existed = os.path.exists(cfg_path)
        cfg = load_json(cfg_path) or {}
        ht = cfg.get("hyper_task") or {}
        ht.update({"rail": a.rail == "yes", "chosen": today})
        cfg["hyper_task"] = ht
        if not a.check:
            with open(cfg_path + ".tmp", "w", encoding="utf-8") as fh:
                json.dump(cfg, fh, indent=2)
                fh.write("\n")
            os.replace(cfg_path + ".tmp", cfg_path)
        report["files"].append({"name": cfg_path, "status": "updated" if cfg_existed else "created"})

    # the format record goes last, once everything above is in place
    pv_new = dict(pv)
    pv_new["format"] = max(FORMAT, old_format)
    pv_new["last_written_by"] = f"AI Amplified Programme plugin for Claude, v{version}"
    pv_new["updated"] = today
    pv_new["outputs"] = out_rel.rstrip("/")
    if not a.check:
        with open(pv_path + ".tmp", "w", encoding="utf-8") as fh:
            json.dump(pv_new, fh, indent=2)
            fh.write("\n")
        os.replace(pv_path + ".tmp", pv_path)
    report["files"].append({"name": pv_path, "status": "updated" if pv else "created"})
    report["format"] = {"was": old_format or None, "now": pv_new["format"]}

    # paths in the report relative to the workspace, for the completion page
    for key in ("folders", "files"):
        for row in report[key]:
            row["name"] = os.path.relpath(row["name"], ws)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as exc:  # never a stack trace in the client's chat
        print(json.dumps({"status": "error", "reason": f"{type(exc).__name__}: {exc}"}))
        sys.exit(1)
