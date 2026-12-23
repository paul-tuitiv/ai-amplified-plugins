#!/usr/bin/env python3
"""
AI Amplified Programme: retire the workspace CLAUDE.md (0.14.0, programme format 2).

From 0.14.0 the programme writes no CLAUDE.md. Its start file is
AI-Amplified-Programme/AGENTS.md, and the Claude project's instructions point to it. The version
check reads AI-Amplified-Programme/programme-version.json (format 2 and up), not the old
`<!-- aiap-schema: N -->` marker in CLAUDE.md.

The setup skill runs this during "update my workspace" (format 1 to 2). It:

  * does nothing when the programme is already at format 2 or later, when there is no CLAUDE.md,
    or when the CLAUDE.md isn't ours (no "AI Amplified Programme Workspace" heading): a CLAUDE.md
    the client wrote themselves is never touched;
  * always keeps the refresh dates that older CLAUDE.md files held in a table, by merging them
    into context/refresh-state.json;
  * when every section is programme scaffolding, moves CLAUDE.md into
    AI-Amplified-Programme/archive/ (status "archived");
  * when some section is the client's own (a heading we never shipped, with content), changes
    nothing in CLAUDE.md and returns those sections (status "needs-choice"), so Claude can ask
    the client, copy their own rules into my-customisations.md, and then run it again with
    --archive-anyway.

Recognition is STRUCTURAL, not hash-based: the shipped CLAUDE.md wording changed many times, so
we split the file into sections and check each heading against the headings we ever shipped.

Moving is a rename inside the workspace (no delete). Never raises into the session: every
failure returns a status dict and leaves the workspace as it was.

Usage:
    python migrate.py "<workspace-root>"                  # archive if clean, else report
    python migrate.py "<workspace-root>" --check          # report only, write nothing
    python migrate.py "<workspace-root>" --archive-anyway # archive even with the client's own sections
    python migrate.py --classify path/to/CLAUDE.md        # debug: show section verdicts
"""

from __future__ import annotations

import datetime as _dt
import json
import pathlib
import re
import sys

FORMAT = 2  # programme format that no longer has a CLAUDE.md (programme-version.json)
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


def _programme_format(ws: pathlib.Path) -> int | None:
    """The format number in programme-version.json, or None when the file is missing or unreadable."""
    try:
        data = json.loads((ws / "AI-Amplified-Programme" / "programme-version.json").read_text(encoding="utf-8"))
        return int(data.get("format"))
    except Exception:
        return None


def _section_text(md: str, headings: list[str]) -> str:
    """The client's own sections, verbatim, for copying into my-customisations.md."""
    keep = []
    for head, body in _split_sections(md):
        if head is not None and head in headings:
            keep.append(f"## {head}\n{body.rstrip()}")
    return "\n\n".join(keep).strip()


# --------------------------------------------------------------------------- #
# main entry
# --------------------------------------------------------------------------- #
def migrate(workspace: str, check_only: bool = False, archive_anyway: bool = False) -> dict:
    """Returns a status dict; never raises. status is one of:
        noop | would-archive | archived | needs-choice | error
    """
    ws = pathlib.Path(workspace)
    guidance_md = ws / "CLAUDE.md"
    prog = ws / "AI-Amplified-Programme"
    ctx_dir = prog / "context"
    refresh_path = ctx_dir / "refresh-state.json"

    try:
        fmt = _programme_format(ws)
        if fmt is not None and fmt >= FORMAT:
            return {"status": "noop", "reason": f"programme format {fmt}"}

        if not guidance_md.exists():
            return {"status": "noop", "reason": "no CLAUDE.md"}

        md = guidance_md.read_text(encoding="utf-8")
        if PROGRAMME_MARKER not in md and "AI Amplified Exec Programme Workspace" not in md:
            return {"status": "noop", "reason": "CLAUDE.md is not an AI Amplified file; left alone"}

        parsed_dates = _parse_refresh_dates(md)
        identity = _parse_identity(md)
        foreign = _foreign_sections(md)

        if check_only:
            return {
                "status": "would-archive",
                "clean": not foreign,
                "foreign_sections": foreign,
                "parsed_dates": parsed_dates,
                "identity": identity,
            }

        # refresh dates are safe to keep in every branch
        existing_state = None
        if refresh_path.exists():
            try:
                existing_state = json.loads(refresh_path.read_text(encoding="utf-8"))
            except Exception:
                existing_state = None
        new_state = _build_refresh_state(existing_state, parsed_dates)
        ctx_dir.mkdir(parents=True, exist_ok=True)
        refresh_path.write_text(json.dumps(new_state, indent=2) + "\n", encoding="utf-8")

        if foreign and not archive_anyway:
            return {
                "status": "needs-choice",
                "identity": identity,
                "refresh_state_written": str(refresh_path),
                "foreign_sections": foreign,
                "own_text": _section_text(md, foreign),
                "message": (
                    "Your CLAUDE.md has your own section(s) as well as the programme's "
                    f"({', '.join(foreign)}). From this version the programme doesn't use "
                    "CLAUDE.md. I'd like to copy your own section(s) into "
                    "AI-Amplified-Programme/my-customisations.md, so every update keeps them, and then "
                    "move CLAUDE.md into the archive folder. Shall I?"
                ),
            }

        archive = prog / "archive"
        archive.mkdir(parents=True, exist_ok=True)
        ts = _dt.datetime.now().strftime("%Y%m%d-%H%M%S")
        dest = archive / f"CLAUDE-{ts}.md"
        if dest.exists():
            return {"status": "error", "reason": f"{dest} already exists"}
        guidance_md.rename(dest)  # a rename inside the workspace: nothing is deleted
        if guidance_md.exists() or not dest.exists():
            return {"status": "error", "reason": "the move could not be confirmed"}
        return {
            "status": "archived",
            "identity": identity,
            "archived_to": str(dest),
            "refresh_state_written": str(refresh_path),
            "message": (
                "Your old CLAUDE.md is now in AI-Amplified-Programme/archive/"
                f"{dest.name}. The programme starts from AGENTS.md from now on, and your "
                "refresh dates are kept."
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
    anyway = "--archive-anyway" in args
    workspace = next(a for a in args if not a.startswith("--"))
    print(json.dumps(migrate(workspace, check_only=check, archive_anyway=anyway), indent=2))
