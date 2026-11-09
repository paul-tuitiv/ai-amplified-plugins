#!/usr/bin/env python3
"""
AI Amplified Programme — one-time workspace migration.

Upgrades a v1 workspace (fat CLAUDE.md written once at install) to the v2 layout
(thin pointer stub + plugin-provided behaviour + refresh-state.json). Designed to
be called from the command-centre skill's Step 0 (and from setup) on every
session; it is idempotent and a no-op once the workspace is at schema 2.

Recognition is STRUCTURAL, not hash-based. A shipped CLAUDE.md has changed
wording several times across the product's history, so an exact-hash allowlist
falsely flags legitimate files as "customised". Instead we split the file into
sections and check whether every section is a known programme heading:

  * All sections are programme content  -> collapse the whole file to the clean
    stub (preserving identity), because we are replacing OUR scaffolding with
    OUR stub. Status: "migrated".
  * Some section is genuinely foreign (a heading we don't ship, with real
    content) -> don't touch the prose. Move the refresh dates into
    refresh-state.json, back up, and ask the user before trimming.
    Status: "data-only".

Either way the refresh dates (which live only in the old prose table) are
preserved, and CLAUDE.md is always backed up before any write.

Never raises into the session: all failure paths return a status dict and leave
the workspace untouched (beyond a backup).

Usage:
    python migrate.py "<workspace-root>"          # perform migration
    python migrate.py "<workspace-root>" --check  # report only, write nothing
    python migrate.py --classify path/to/CLAUDE.md   # debug: show section verdicts
"""

from __future__ import annotations

import datetime as _dt
import json
import pathlib
import re
import shutil
import sys

SCHEMA_VERSION = 2
SCHEMA_MARKER = f"<!-- aiap-schema: {SCHEMA_VERSION} -->"
SCHEMA_MARKER_RE = re.compile(r"<!--\s*aiap-schema:\s*(\d+)\s*-->")
PROGRAMME_MARKER = "AI Amplified Programme Workspace"  # must appear or we don't touch the file

# Default cadences (days) for seeding refresh-state.json rows.
DEFAULT_CADENCE = {
    "my-voice": 180, "my-role": 180, "business-context": 180, "brand-context": 180,
    "competitive-context": 90, "my-objectives": 30, "my-stakeholders": 180, "my-life": None,
}

# Section headings the plugin has ever shipped in CLAUDE.md. A file whose every
# section matches one of these (case-insensitive, prefix match on the normalised
# heading) is pure programme scaffolding and safe to collapse to the stub.
KNOWN_HEADING_PREFIXES = (
    "claude instructions",
    "ai amplified programme workspace",
    "ai amplified exec programme workspace",   # legacy name
    "plugin install",
    "trigger phrases",
    "file locations",
    "instructions",
    "command centre",
    "command center",
    "keeping the programme map",   # deprecation-notes section in some ships
    "programme map",
    "refresh schedule",
    "refresh",
    "voice",
    "general principles",
    "user",           # the identity section (name/email)
    "setup",
    "live view",
)

_ISO_DATE_RE = re.compile(r"\d{4}-\d{2}-\d{2}")
_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")


# --------------------------------------------------------------------------- #
# section parsing / classification
# --------------------------------------------------------------------------- #
def _normalise_heading(text: str) -> str:
    text = text.replace("`", "").strip().lower()
    # keep only the part before an em/en dash or colon ("Claude Instructions — AI…")
    text = re.split(r"\s[—–:-]\s", text)[0]
    return text.strip()


def _split_sections(md: str):
    """Yield (heading_text_or_None, body_text) for each section. The pseudo-
    section before the first heading has heading None."""
    sections = []
    cur_head = None
    cur_lines: list[str] = []
    for line in md.splitlines():
        m = _HEADING_RE.match(line)
        if m:
            sections.append((cur_head, "\n".join(cur_lines)))
            cur_head = m.group(2).strip()
            cur_lines = []
        else:
            cur_lines.append(line)
    sections.append((cur_head, "\n".join(cur_lines)))
    return sections


def _is_known_heading(heading: str | None) -> bool:
    if heading is None:
        return True  # leading whitespace/comment block, handled by body check
    norm = _normalise_heading(heading)
    return any(norm.startswith(p) for p in KNOWN_HEADING_PREFIXES)


def _foreign_sections(md: str) -> list[str]:
    """Return the headings of sections that are NOT programme scaffolding and
    carry real content. Empty list => the file is pure programme content."""
    foreign = []
    for head, body in _split_sections(md):
        if _is_known_heading(head):
            continue
        # unknown heading — only foreign if it actually contains content
        stripped = re.sub(r"<!--.*?-->", "", body, flags=re.S).strip()
        if stripped:
            foreign.append(head or "(top of file)")
    return foreign


# --------------------------------------------------------------------------- #
# data extraction (dates live only in the old prose table)
# --------------------------------------------------------------------------- #
def _parse_refresh_dates(md: str) -> dict:
    dates: dict[str, str | None] = {}
    for raw in md.splitlines():
        line = raw.strip()
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if len(cells) < 3:
            continue
        name = cells[0].lower().replace("`", "")
        if name not in DEFAULT_CADENCE:
            continue
        m = _ISO_DATE_RE.search(line)
        dates[name] = m.group(0) if m else None
    return dates


def _parse_identity(md: str) -> dict:
    ident = {"name": None, "email": None}
    for raw in md.splitlines():
        low = raw.lower()
        if "**name**" in low or low.strip().startswith("- name"):
            m = re.search(r":\s*(.+)$", raw)
            if m:
                ident["name"] = m.group(1).strip()
        if "email" in low:
            m = re.search(r"([\w.\-+]+@[\w.\-]+)", raw)
            if m:
                ident["email"] = m.group(1).strip()
    return ident


def _build_refresh_state(existing: dict | None, parsed_dates: dict) -> dict:
    state = existing.copy() if existing else {}
    for name, cadence in DEFAULT_CADENCE.items():
        row = state.get(name, {})
        row.setdefault("frequency_days", cadence)
        if not row.get("last_run") and parsed_dates.get(name):
            row["last_run"] = parsed_dates[name]
        row.setdefault("last_run", None)
        state[name] = row
    return state


# --------------------------------------------------------------------------- #
# the clean v2 stub
# --------------------------------------------------------------------------- #
def _full_stub(identity: dict) -> str:
    name = identity.get("name") or "{{USER_NAME}}"
    email = identity.get("email") or "{{USER_EMAIL}}"
    return (
        "# Claude Instructions\n\n"
        "## AI Amplified Programme Workspace\n\n"
        f"{SCHEMA_MARKER}\n\n"
        f"- **Name**: {name}\n"
        f"- **Email**: {email}\n\n"
        "This is an AI Amplified Programme workspace. The programme's standing\n"
        "instructions — file locations, voice and drafting rules, the refresh\n"
        "schedule, and the command centre — are provided by the AI Amplified\n"
        "Programme plugin and update when the plugin updates, so they are\n"
        "deliberately not pasted here.\n\n"
        "- At the start of every session, and before drafting any content, follow\n"
        "  the AI Amplified Programme plugin's instructions. Get oriented by invoking\n"
        "  the `command-centre` skill (say \"hello\" / \"where am I\" / \"open my command\n"
        "  centre\"), which rebuilds the command centre and surfaces what's current.\n"
        "- If those skills aren't available, the plugin isn't installed — open\n"
        "  **Customize** in the sidebar, add the AI Amplified Programme plugin, then\n"
        "  reload this session.\n"
        "- Programme state (objectives, tasks, risks, refresh dates) lives in data\n"
        "  files under `AI-Amplified-Programme/`, not in this file.\n"
    )


# --------------------------------------------------------------------------- #
# main entry
# --------------------------------------------------------------------------- #
def migrate(workspace: str, check_only: bool = False) -> dict:
    """Returns a status dict; never raises. status is one of:
        noop | migrated | data-only | error
    """
    ws = pathlib.Path(workspace)
    guidance_md = ws / "CLAUDE.md"
    ctx_dir = ws / "AI-Amplified-Programme" / "context"
    refresh_path = ctx_dir / "refresh-state.json"

    try:
        if not guidance_md.exists():
            return {"status": "noop", "reason": "no CLAUDE.md"}

        md = guidance_md.read_text(encoding="utf-8")

        sm = SCHEMA_MARKER_RE.search(md)
        if sm and int(sm.group(1)) >= SCHEMA_VERSION:
            return {"status": "noop", "reason": f"already schema {SCHEMA_VERSION}"}

        if PROGRAMME_MARKER not in md:
            return {"status": "noop", "reason": "not an AI Amplified workspace file"}

        # data that lives only in the old file
        parsed_dates = _parse_refresh_dates(md)
        identity = _parse_identity(md)
        foreign = _foreign_sections(md)

        if check_only:
            return {
                "status": "would-migrate",
                "clean": not foreign,
                "foreign_sections": foreign,
                "parsed_dates": parsed_dates,
                "identity": identity,
            }

        # refresh-state is safe to write in both branches
        existing_state = None
        if refresh_path.exists():
            try:
                existing_state = json.loads(refresh_path.read_text(encoding="utf-8"))
            except Exception:
                existing_state = None
        new_state = _build_refresh_state(existing_state, parsed_dates)
        ctx_dir.mkdir(parents=True, exist_ok=True)
        refresh_path.write_text(json.dumps(new_state, indent=2) + "\n", encoding="utf-8")

        # always back up before touching CLAUDE.md
        ts = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        backup = guidance_md.with_name(f"CLAUDE.md.bak-{ts}")
        shutil.copy2(guidance_md, backup)

        if foreign:
            # genuinely foreign content — preserve prose, only dates moved
            return {
                "status": "data-only",
                "backup": str(backup),
                "refresh_state_written": str(refresh_path),
                "foreign_sections": foreign,
                "message": (
                    "Your CLAUDE.md has section(s) I don't recognise as programme "
                    f"content ({', '.join(foreign)}), so I moved your refresh dates into "
                    "refresh-state.json but left the file's text as-is rather than "
                    f"overwrite something of yours. The original is backed up as "
                    f"{backup.name}. Say the word and I'll trim the programme parts to the "
                    "new stub and keep your own section(s)."
                ),
            }

        # pure programme content -> collapse the whole file to the clean stub
        guidance_md.write_text(_full_stub(identity), encoding="utf-8")
        return {
            "status": "migrated",
            "backup": str(backup),
            "refresh_state_written": str(refresh_path),
            "message": (
                "Cleaned up your CLAUDE.md to the new pointer stub — the programme "
                "instructions now live in (and update with) the plugin. Your refresh "
                f"dates are preserved and the old file is backed up as {backup.name}."
            ),
        }

    except Exception as exc:  # never crash the session
        return {"status": "error", "reason": f"{type(exc).__name__}: {exc}"}


if __name__ == "__main__":
    args = sys.argv[1:]

    if args and args[0] == "--classify":
        src = pathlib.Path(args[1]).read_text(encoding="utf-8")
        print("foreign sections:", _foreign_sections(src) or "none (pure programme content)")
        for head, body in _split_sections(src):
            if head is None and not body.strip():
                continue
            print(f"  [{'known ' if _is_known_heading(head) else 'FOREIGN'}] {head!r}")
        sys.exit(0)

    if not args:
        print(json.dumps({"status": "error", "reason": "workspace path required"}))
        sys.exit(0)

    check = "--check" in args
    workspace = next(a for a in args if not a.startswith("--"))
    print(json.dumps(migrate(workspace, check_only=check), indent=2))
