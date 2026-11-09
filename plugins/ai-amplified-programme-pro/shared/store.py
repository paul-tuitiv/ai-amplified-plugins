#!/usr/bin/env python3
"""Safe, atomic changes to the programme's data files (tasks.json, people.json, habits.json).

Every change re-reads the file from disk, applies one edit, validates the result and swaps it in with
an atomic rename, so the Hyper Task app, the scheduled sweep and a chat session can't overwrite each
other. Nothing is ever deleted. Prints one JSON line describing what happened.

  python3 store.py init   tasks|people|habits <file>                 create an empty, valid file if absent
  python3 store.py task-add       <tasks.json> '<json fields>' [--by user|assistant] [--force]
  python3 store.py task-set       <tasks.json> <id> '<json fields>' [--by user|assistant|dashboard]
  python3 store.py person-add     <people.json> '<json fields>' [--force]
  python3 store.py person-set     <people.json> <id> '<json fields>'
  python3 store.py person-contact <people.json> <id> <YYYY-MM-DD> <email|calendar|debrief|transcript|manual>
  python3 store.py find-person    <people.json> "<name or part of it>"

Rules applied (see schema/SCHEMA.md):
  - task-add de-duplicates on `link`, person-add on name + organisation (exit 3 with the existing id;
    --force adds anyway).
  - An assistant edit never changes a status the person set (status_changed_by dashboard or user),
    never reopens done/dismissed, and never lowers a priority the person set.
  - Pinning a task to top3 = n moves any other task off rank n.
  - first_contact is written once and never overwritten; last_contact only ever moves forward.
Exit codes: 0 done, 1 invalid input or validation failed (nothing written), 3 duplicate found.
"""
import json, os, re, sys, tempfile
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "schema"))
import validate  # noqa: E402

TASK_STATUSES = {"open", "in_progress", "waiting", "done", "dismissed"}
PRIORITY_RANK = {"urgent": 0, "high": 1, "medium": 2, "low": 3}
EMPTY = {
    "tasks": lambda: {"schema_version": 1, "updated": now(), "last_sweep": None, "tasks": [], "drafts": []},
    "people": lambda: {"schema_version": 1, "updated": now(), "last_radar": None, "categories": [], "people": []},
    "habits": lambda: {"updated": now(), "habits": [], "ticks": {}},
}


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def out(**kw):
    print(json.dumps(kw, ensure_ascii=False))


def fail(msg, code=1):
    out(ok=False, error=msg)
    sys.exit(code)


def load(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(f"{path} does not exist (create it with: store.py init ...)")
    except ValueError as e:
        fail(f"{path} is not valid JSON: {e}")


def save(path, data):
    """Validate, then write atomically. Nothing is written when validation fails."""
    kind = validate.kind_of(data)
    problems = validate.schema_problems(data, kind)
    rules = {"tasks": validate.task_rules, "people": validate.people_rules, "habits": validate.habit_rules}[kind](data)[0]
    real = [p for p in problems + rules if not p.startswith("note")]
    if real:
        fail("validation failed, nothing written: " + "; ".join(real[:6]))
    path = Path(path)
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=str(path.parent))
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    os.replace(tmp, path)


def parse_fields(raw):
    try:
        v = json.loads(raw)
    except ValueError as e:
        fail(f"fields are not valid JSON: {e}")
    if not isinstance(v, dict):
        fail("fields must be a JSON object")
    return v


def next_id(items, prefix):
    n = 0
    for it in items:
        m = re.fullmatch(prefix + r"(\d+)", str(it.get("id", "")))
        if m:
            n = max(n, int(m.group(1)))
    return f"{prefix}{n + 1:03d}"


def opt(flag, default=None):
    if flag in sys.argv:
        i = sys.argv.index(flag)
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return default


# ---------------------------------------------------------------- tasks

def apply_task_fields(data, t, fields, by, stamp):
    """Apply fields to task t following the person-wins rules. Returns a list of skipped fields."""
    skipped = []
    for k, v in fields.items():
        if k in ("id", "created_at"):
            continue
        if k == "status":
            if v not in TASK_STATUSES:
                fail(f"status must be one of {sorted(TASK_STATUSES)}")
            cur = t.get("status")
            if v == cur:
                continue
            if by == "assistant" and (t.get("status_changed_by") in ("dashboard", "user") or cur in ("done", "dismissed")):
                skipped.append("status (set by the person, or already finished)")
                continue
            t["status"] = v
            t["status_changed_at"] = stamp
            t["status_changed_by"] = by
            if v == "waiting" and "waiting_on" not in t and "waiting_on" not in fields:
                t["waiting_on"] = None
            continue
        if k == "priority":
            if v not in PRIORITY_RANK:
                fail(f"priority must be one of {sorted(PRIORITY_RANK)}")
            if by == "assistant" and t.get("priority_set_by") == "user" and PRIORITY_RANK[v] > PRIORITY_RANK.get(t.get("priority"), 2):
                skipped.append("priority (the person set it; never lowered)")
                continue
            t["priority"] = v
            t["priority_set_by"] = "user" if by in ("user", "dashboard") else "assistant"
            continue
        if k == "top3":
            if v not in (1, 2, 3, None):
                fail("top3 must be 1, 2, 3 or null")
            if v:
                for o in data["tasks"]:
                    if o is not t and o.get("top3") == v:
                        o["top3"] = None
                        o["updated_at"] = stamp
            t["top3"] = v
            continue
        t[k] = v
    t["updated_at"] = stamp
    return skipped


def task_add(path, raw):
    data, fields = load(path), parse_fields(raw)
    by = opt("--by", "assistant")
    if not str(fields.get("title", "")).strip():
        fail("a task needs a title")
    link = fields.get("link")
    if link and "--force" not in sys.argv:
        for t in data["tasks"]:
            if t.get("link") == link:
                out(ok=False, duplicate=True, id=t["id"], title=t.get("title"))
                sys.exit(3)
    stamp = now()
    t = {"id": next_id(data["tasks"], "t"), "title": str(fields.pop("title")).strip(), "notes": "",
         "status": "open", "priority": "medium", "priority_set_by": "assistant", "area": "work",
         "source": "manual", "link": None, "work_on": None, "due": None, "top3": None,
         "created_at": stamp, "updated_at": stamp, "status_changed_at": stamp, "status_changed_by": by}
    if "priority" in fields:
        t["priority_set_by"] = "user" if by in ("user", "dashboard") else "assistant"
    status = fields.pop("status", None)
    data["tasks"].append(t)
    apply_task_fields(data, t, fields, by, stamp)
    if status:
        t["status"] = status
        if status == "waiting":
            t.setdefault("waiting_on", fields.get("waiting_on"))
    data["updated"] = stamp
    save(path, data)
    out(ok=True, action="added", id=t["id"], title=t["title"])


def task_set(path, tid, raw):
    data, fields = load(path), parse_fields(raw)
    by = opt("--by", "assistant")
    if by not in ("user", "assistant", "dashboard"):
        fail("--by must be user, assistant or dashboard")
    t = next((x for x in data["tasks"] if x.get("id") == tid), None)
    if not t:
        fail(f"no task {tid}")
    stamp = now()
    skipped = apply_task_fields(data, t, fields, by, stamp)
    data["updated"] = stamp
    save(path, data)
    out(ok=True, action="updated", id=tid, skipped=skipped)


# ---------------------------------------------------------------- people

def person_add(path, raw):
    data, fields = load(path), parse_fields(raw)
    name = str(fields.get("name", "")).strip()
    if not name:
        fail("a person needs a name")
    key = (name.lower(), str(fields.get("org") or "").strip().lower())
    if "--force" not in sys.argv:
        for p in data["people"]:
            if (str(p.get("name", "")).strip().lower(), str(p.get("org") or "").strip().lower()) == key:
                out(ok=False, duplicate=True, id=p["id"], name=p.get("name"))
                sys.exit(3)
    stamp = now()
    p = {"id": next_id(data["people"], "p"), "name": name, "side": "work", "starred": False, "status": "active",
         "created_at": stamp, "updated_at": stamp}
    for k, v in fields.items():
        if k not in ("id", "created_at"):
            p[k] = v
    p["name"] = name
    if p.get("starred") and not p.get("notes_file"):
        p["notes_file"] = f"notes/{p['id']}.md"
    data["people"].append(p)
    data["updated"] = stamp
    save(path, data)
    out(ok=True, action="added", id=p["id"], name=name, notes_file=p.get("notes_file"))


def person_set(path, pid, raw):
    data, fields = load(path), parse_fields(raw)
    p = next((x for x in data["people"] if x.get("id") == pid), None)
    if not p:
        fail(f"no person {pid}")
    skipped = []
    for k, v in fields.items():
        if k in ("id", "created_at"):
            continue
        if k == "first_contact" and p.get("first_contact"):
            skipped.append("first_contact (recorded once)")
            continue
        if k == "last_contact" and isinstance(v, dict) and (p.get("last_contact") or {}).get("date", "") > v.get("date", ""):
            skipped.append("last_contact (older than the one on file)")
            continue
        p[k] = v
    if p.get("starred") and not p.get("notes_file"):
        p["notes_file"] = f"notes/{p['id']}.md"
    stamp = now()
    p["updated_at"] = stamp
    data["updated"] = stamp
    save(path, data)
    out(ok=True, action="updated", id=pid, skipped=skipped, notes_file=p.get("notes_file"))


def person_contact(path, pid, date, source):
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", date):
        fail("date must be YYYY-MM-DD")
    person_set(path, pid, json.dumps({"last_contact": {"date": date, "source": source}}))


def find_person(path, q):
    data = load(path)
    ql = q.strip().lower()
    hits = [p for p in data["people"] if ql in str(p.get("name", "")).lower()]
    out(ok=True, matches=[{k: p.get(k) for k in ("id", "name", "org", "category", "side", "starred", "status")} for p in hits])


def init(kind, path):
    if kind not in EMPTY:
        fail("kind must be tasks, people or habits")
    p = Path(path)
    if p.exists():
        out(ok=True, action="kept", path=str(p))
        return
    p.parent.mkdir(parents=True, exist_ok=True)
    save(p, EMPTY[kind]())
    out(ok=True, action="created", path=str(p))


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    # drop values of --by so they aren't read as positionals
    if "--by" in sys.argv:
        v = opt("--by")
        if v in a:
            a.remove(v)
    if not a:
        print(__doc__)
        sys.exit(2)
    cmd = a[0]
    try:
        if cmd == "init" and len(a) == 3: init(a[1], a[2])
        elif cmd == "task-add" and len(a) == 3: task_add(a[1], a[2])
        elif cmd == "task-set" and len(a) == 4: task_set(a[1], a[2], a[3])
        elif cmd == "person-add" and len(a) == 3: person_add(a[1], a[2])
        elif cmd == "person-set" and len(a) == 4: person_set(a[1], a[2], a[3])
        elif cmd == "person-contact" and len(a) == 5: person_contact(a[1], a[2], a[3], a[4])
        elif cmd == "find-person" and len(a) == 3: find_person(a[1], a[2])
        else:
            print(__doc__)
            sys.exit(2)
    except SystemExit:
        raise
    except Exception as e:  # never leave a half-written file; save() is atomic
        fail(f"{type(e).__name__}: {e}")


if __name__ == "__main__":
    main()
