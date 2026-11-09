#!/usr/bin/env python3
"""Convert a Hyper Task v0 tasks.json to task store v1. Never modifies the input.
Usage: python3 migrate_hypertask_v0.py <old tasks.json> <new file>"""
import json, sys
from datetime import datetime, timezone
from pathlib import Path

STATUS = {"open": "open", "handled": "waiting", "done": "done"}
CHANGED_BY = {"dashboard": "dashboard", "user": "user", "assistant": "assistant", "sweep": "assistant"}

def who(v):
    """Anything that is not the dashboard or an assistant run was a person: map it to user."""
    return CHANGED_BY.get(str(v).lower(), "user") if v else "assistant"
DRAFT_STATUS = {"waiting", "sent", "dismissed"}

def main(src, dst):
    if Path(src).resolve() == Path(dst).resolve():
        sys.exit("refusing to overwrite the original; give a different output path")
    old = json.loads(Path(src).read_text(encoding="utf-8"))
    now = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    fallback = old.get("updated") or now
    tasks = []
    for t in old.get("tasks", []):
        notes = t.get("detail", "") or ""
        if t.get("note"):
            notes = (notes + "\n" if notes else "") + t["note"]
        n = {
            "id": t["id"], "title": t["title"], "notes": notes,
            "status": STATUS.get(t.get("status"), "open"),
            "priority": t.get("priority", "medium"),
            "priority_set_by": t.get("priority_set_by", "assistant"),
            "area": t.get("area", ""),
            "due": t.get("due_date"), "work_on": t.get("work_on"), "top3": t.get("top3"),
            "minutes": t.get("minutes"), "category": t.get("category"),
            "source": t.get("source", "import"), "link": t.get("link"),
            "created_at": t.get("created_at") or t.get("status_changed_at") or fallback,
            "updated_at": t.get("status_changed_at") or fallback,
        }
        if n["status"] == "waiting": n["waiting_on"] = t.get("waiting_on")
        if t.get("due_date_note"): n["due_note"] = t["due_date_note"]
        if t.get("area_guessed"): n["area_guessed"] = True
        if t.get("status_changed_at"):
            n["status_changed_at"] = t["status_changed_at"]
            n["status_changed_by"] = who(t.get("status_changed_by"))
        # keep any other fields we don't know about
        known = {"id","title","detail","note","status","priority","area","area_guessed","due_date","due_date_note",
                 "source","link","status_changed_at","status_changed_by","created_at","work_on","top3","minutes","category","priority_set_by","waiting_on"}
        for k, v in t.items():
            if k not in known: n[k] = v
        tasks.append(n)
    drafts = []
    for i, d in enumerate(old.get("drafts_awaiting_approval", []), 1):
        nd = dict(d)
        if nd.get("status_changed_by"): nd["status_changed_by"] = who(nd["status_changed_by"])
        if not str(nd.get("id", "")).startswith("d"):
            nd["legacy_id"], nd["id"] = nd.get("id"), f"d{i:03d}"
        if nd.get("status") not in DRAFT_STATUS: nd["status"] = "waiting"
        drafts.append(nd)
    new = {"schema_version": 1, "updated": now, "last_sweep": old.get("last_sweep"),
           "tasks": tasks, "drafts": drafts}
    for k, v in old.items():
        if k not in ("tasks", "drafts_awaiting_approval", "updated", "last_sweep"): new[k] = v
    tmp = Path(str(dst) + ".tmp")
    tmp.write_text(json.dumps(new, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(dst)
    print(f"wrote {dst}: {len(tasks)} tasks, {len(drafts)} drafts")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
