#!/usr/bin/env python3
"""Shared helpers for the AI Amplified Programme: where things live, and stable objective ids.

Imported by the command-centre builder, migrate_programme.py and the people tools. No side effects.
"""
import json, os, re

PROGRAMME = "AI-Amplified-Programme"


def paths(workspace):
    """Every programme location, from the workspace root (the folder that holds AI-Amplified-Programme/)."""
    prog = os.path.join(os.path.abspath(workspace), PROGRAMME)
    ht = os.path.join(prog, "hyper-task")
    people = os.path.join(prog, "people")
    return {
        "programme": prog,
        "context": os.path.join(prog, "context"),
        "command_centre": os.path.join(prog, "command centre"),
        "cc_data": os.path.join(prog, "command centre", "command-centre-data.json"),
        "cc_view": os.path.join(prog, "command centre", "cc-view.json"),
        "cc_html": os.path.join(prog, "command centre", "command-center.html"),
        "hyper_task": ht,
        "tasks": os.path.join(ht, "tasks.json"),
        "habits": os.path.join(ht, "habits.json"),
        "schedule": os.path.join(ht, "schedule.json"),
        "briefing": os.path.join(ht, "briefing.json"),
        "money": os.path.join(ht, "money.json"),
        "state": os.path.join(ht, "state.json"),
        "ht_config": os.path.join(ht, "app", "config.json"),
        "people_dir": people,
        "people": os.path.join(people, "people.json"),
        "people_notes": os.path.join(people, "notes"),
    }


def read_cc_block(path):
    """The JSON object in a `<!-- command-centre {...} -->` comment at the top of a context file, or {}."""
    try:
        txt = open(path, encoding="utf-8").read()
    except OSError:
        return {}
    m = re.search(r"<!--\s*command-centre\s*(\{.*?\})\s*-->", txt, re.S)
    if not m:
        return {}
    try:
        return json.loads(m.group(1))
    except (ValueError, TypeError):
        return {}


def slug(text, limit=40):
    s = re.sub(r"[^a-z0-9]+", "-", str(text or "").lower()).strip("-")
    return s[:limit].strip("-") or "item"


def objective_id(o):
    """Stable id for an objective: its own `id` if the block has one, else obj-<slug of the title>.
    objectives-capture writes `id` into the block, so renaming an objective keeps its links."""
    oid = str(o.get("id") or "").strip()
    return oid if oid else "obj-" + slug(o.get("title", ""))


def load_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return default
