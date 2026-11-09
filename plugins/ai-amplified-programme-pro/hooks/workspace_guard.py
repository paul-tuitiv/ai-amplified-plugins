#!/usr/bin/env python3
"""Reject replaceable or temporary locations for durable programme data."""

from __future__ import annotations

import json
import pathlib
import sys
import tempfile


def _is_within(path: pathlib.Path, parent: pathlib.Path) -> bool:
    try:
        path.relative_to(parent)
        return True
    except ValueError:
        return False


def inspect_workspace(raw_workspace: str) -> dict:
    workspace = pathlib.Path(raw_workspace).expanduser().resolve()
    text = workspace.as_posix()
    reasons: list[str] = []

    replaceable_markers = (
        "/.codex/.chatgpt-projects/",
        "/.codex/visualizations/",
        "/.codex/plugins/cache/",
    )
    if any(marker in f"{text}/" for marker in replaceable_markers):
        reasons.append("replaceable Codex or ChatGPT generated directory")

    temp_roots = {
        pathlib.Path(tempfile.gettempdir()).resolve(),
        pathlib.Path("/tmp").resolve(),
        pathlib.Path("/private/tmp").resolve(),
    }
    if any(_is_within(workspace, root) for root in temp_roots):
        reasons.append("temporary directory")

    agents_path = workspace / "AGENTS.md"
    try:
        agents_text = agents_path.read_text(encoding="utf-8")
    except (FileNotFoundError, OSError, UnicodeError):
        agents_text = ""
    if "local mirror of the ChatGPT project" in agents_text:
        reasons.append("ChatGPT project mirror")

    unique_reasons = list(dict.fromkeys(reasons))
    return {
        "safe": not unique_reasons,
        "workspace": str(workspace),
        "programme_exists": (workspace / "AI-Amplified-Programme").is_dir(),
        "reasons": unique_reasons,
    }


def main() -> None:
    if len(sys.argv) != 2:
        print(json.dumps({"safe": False, "reason": "usage: workspace_guard.py <workspace>"}))
        raise SystemExit(2)

    result = inspect_workspace(sys.argv[1])
    print(json.dumps(result))
    raise SystemExit(0 if result["safe"] else 2)


if __name__ == "__main__":
    main()
