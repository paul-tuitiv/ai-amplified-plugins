#!/usr/bin/env python3
"""Stamp a context file's refresh date. Capture skills call this on successful
completion so the command centre's refresh nudges stay accurate.

    python set_refresh.py "<workspace-root>" <key>

<key> is one of the context-file keys, e.g. my-voice, business-context,
competitive-context, my-objectives, my-stakeholders, brand-context, my-role.

Creates refresh-state.json (and its row) if missing, fills the default cadence,
sets last_run to today, and leaves every other row untouched. Never raises.
"""
from __future__ import annotations
import sys, json, datetime, pathlib

DEFAULT_CADENCE = {
    "my-voice": 180, "my-role": 180, "business-context": 180, "brand-context": 180,
    "competitive-context": 90, "my-objectives": 30, "my-stakeholders": 180, "my-life": None,
}


def set_refresh(workspace: str, key: str) -> dict:
    try:
        p = pathlib.Path(workspace) / "AI-Amplified-Programme" / "context" / "refresh-state.json"
        state = {}
        if p.exists():
            try:
                state = json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                state = {}
        row = state.get(key, {})
        row.setdefault("frequency_days", DEFAULT_CADENCE.get(key))
        row["last_run"] = datetime.date.today().isoformat()
        state[key] = row
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
        return {"status": "ok", "key": key, "last_run": row["last_run"]}
    except Exception as exc:
        return {"status": "error", "reason": f"{type(exc).__name__}: {exc}"}


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(json.dumps({"status": "error", "reason": "usage: set_refresh.py <workspace> <key>"}))
        sys.exit(0)
    print(json.dumps(set_refresh(sys.argv[1], sys.argv[2])))
