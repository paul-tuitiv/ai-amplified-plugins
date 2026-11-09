#!/usr/bin/env python3
"""One-off moves into the merged programme layout (AI Amplified Pro 0.12). Safe to re-run.

  python3 migrate_programme.py "<workspace>" --check                 report what would change, write nothing
  python3 migrate_programme.py "<workspace>"                         carry Command Centre tasks into tasks.json
  python3 migrate_programme.py "<workspace>" --hyper-task-from "<old Hyper Task folder>"
  python3 migrate_programme.py "<workspace>" --people                convert People Context folders to people.json

What it does
  1. --hyper-task-from: moves a stand-alone Hyper Task folder to AI-Amplified-Programme/hyper-task/
     (a rename on the same disk; otherwise it copies and leaves the original for the person to remove).
     Refuses when the destination already exists. Stop the Hyper Task app first.
  2. Command Centre tasks (command-centre-data.json → tasks) become tasks in hyper-task/tasks.json
     (todo→open, doing→in_progress, done→done; high/med/low → high/medium/low; the objective title
     becomes objective_id). The data file is backed up, then its task list is emptied and marked
     "tasks_moved_to". Skipped when there is no hyper-task folder (Core keeps its tasks).
  3. --people: the old one-folder-per-person layout (people/<category>/<slug>/profile.md, log.md,
     loops.md, _categories.md, _radar.md) becomes people/people.json plus people/notes/<id>.md, and
     open follow-ups (loops.md) become tasks linked to the person. The old folders move, untouched,
     into people/_before-0.12/.
Nothing is deleted. Prints a JSON report.
"""
import datetime, json, os, re, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "schema"))
from programme import paths, read_cc_block, objective_id, load_json  # noqa: E402
import validate  # noqa: E402

STATUS = {"todo": "open", "doing": "in_progress", "done": "done"}
PRIO = {"high": "high", "med": "medium", "medium": "medium", "low": "low", "urgent": "urgent"}
MONTHS = {m: i for i, m in enumerate(["january", "february", "march", "april", "may", "june", "july", "august",
                                       "september", "october", "november", "december"], 1)}


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def write_json_atomic(path, data):
    kind = validate.kind_of(data)
    if kind:
        probs = [p for p in validate.schema_problems(data, kind) if not p.startswith("note")]
        if probs:
            raise SystemExit("refusing to write %s: %s" % (path, "; ".join(probs[:5])))
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    os.replace(tmp, path)


def next_id(items, prefix):
    n = 0
    for it in items:
        m = re.fullmatch(prefix + r"(\d+)", str(it.get("id", "")))
        if m:
            n = max(n, int(m.group(1)))
    return "%s%03d" % (prefix, n + 1)


# ---------------------------------------------------------------- 1. move a stand-alone Hyper Task folder

def move_hyper_task(src, P, check):
    dst = P["hyper_task"]
    if not os.path.isdir(src):
        return {"hyper_task": "skipped", "why": "no folder at " + src}
    if os.path.exists(dst):
        return {"hyper_task": "refused", "why": "AI-Amplified-Programme/hyper-task already exists; not merging two folders"}
    if check:
        return {"hyper_task": "would move", "from": src, "to": dst}
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    try:
        os.rename(src, dst)
        return {"hyper_task": "moved", "from": src, "to": dst}
    except OSError:
        shutil.copytree(src, dst)
        return {"hyper_task": "copied", "from": src, "to": dst,
                "note": "copied because the folders are on different disks; the original is untouched and can be removed once checked"}


# ---------------------------------------------------------------- 2. Command Centre tasks → tasks.json

def objective_map(P):
    block = read_cc_block(os.path.join(P["context"], "my-objectives.md"))
    data = load_json(P["cc_data"], {}) or {}
    objs = block.get("objectives") or data.get("objectives") or []
    return {str(o.get("title", "")).strip(): objective_id(o) for o in objs}


def carry_cc_tasks(P, check):
    data = load_json(P["cc_data"])
    if not data:
        return {"cc_tasks": "skipped", "why": "no command-centre-data.json"}
    cc = data.get("tasks") or []
    if data.get("tasks_moved_to") and not cc:
        return {"cc_tasks": "already done"}
    if not cc:
        return {"cc_tasks": "nothing to move"}
    if not os.path.isdir(P["hyper_task"]):
        return {"cc_tasks": "kept", "why": "no hyper-task folder (Core edition keeps its tasks in the data file)"}
    store = load_json(P["tasks"]) or {"schema_version": 1, "updated": now(), "last_sweep": None, "tasks": [], "drafts": []}
    cfg = load_json(P["ht_config"], {}) or {}
    area = ((cfg.get("areas") or [{}])[0] or {}).get("key") or "work"
    omap = objective_map(P)
    existing = {(t.get("title"), t.get("source")) for t in store["tasks"]}
    added = []
    stamp = now()
    for t in cc:
        title = str(t.get("title", "")).strip()
        if not title or (title, "import") in existing:
            continue
        status = STATUS.get(t.get("status", "todo"), "open")
        new = {"id": next_id(store["tasks"], "t"), "title": title, "notes": t.get("detail", "") or "",
               "status": status, "priority": PRIO.get(str(t.get("priority", "med")).lower(), "medium"),
               "priority_set_by": "user", "area": area, "source": "import", "link": None,
               "work_on": None, "due": t.get("due") if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(t.get("due", ""))) else None,
               "top3": None, "created_at": stamp, "updated_at": stamp,
               "status_changed_at": stamp, "status_changed_by": "user"}
        if t.get("due") and not new["due"]:
            new["due_note"] = str(t["due"])
        if t.get("owner"):
            new["notes"] = (new["notes"] + "\nOwner: " + str(t["owner"])).strip()
        ref = str(t.get("objective", "")).strip()
        if ref:
            new["objective_id"] = omap.get(ref) or (ref if ref.startswith("obj-") else None)
        store["tasks"].append(new)
        added.append(new["id"])
    if check:
        return {"cc_tasks": "would move", "count": len(added)}
    store["updated"] = stamp
    write_json_atomic(P["tasks"], store)
    backup = P["cc_data"].replace(".json", ".before-0.12-%s.json" % datetime.date.today().isoformat())
    if not os.path.exists(backup):
        shutil.copy2(P["cc_data"], backup)
    data["tasks"] = []
    data["tasks_moved_to"] = "hyper-task/tasks.json"
    write_json_atomic(P["cc_data"], data)
    return {"cc_tasks": "moved", "count": len(added), "ids": added, "backup": os.path.basename(backup)}


# ---------------------------------------------------------------- 3. People Context folders → people.json

def parse_birthday(s):
    s = (s or "").strip()
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return s[:10]
    m = re.match(r"(\d{1,2})\s+([A-Za-z]+)", s)
    if m and m.group(2).lower() in MONTHS:
        return "%02d-%02d" % (MONTHS[m.group(2).lower()], int(m.group(1)))
    return None


def parse_profile(text):
    f = {}
    for line in text.splitlines():
        m = re.match(r"^\s*([A-Za-z /]+):\s*(.*)$", line)
        if m and not line.startswith("#"):
            f[m.group(1).strip().lower()] = m.group(2).strip()
    name = (re.search(r"^#\s+(.+)$", text, re.M) or [None, ""])[1].strip()
    return name, f


def parse_table(text):
    rows = []
    for line in text.splitlines():
        if line.strip().startswith("|") and not re.match(r"^\|\s*-", line.strip()):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            rows.append(cells)
    return rows[1:] if rows else []


def rhythm_days(text):
    t = (text or "").lower()
    m = re.search(r"(\d+)\s*(day|week|month)?", t)
    if m:
        return int(m.group(1)) * {"day": 1, "week": 7, "month": 30, None: 1}[m.group(2)]
    for word, n in (("fortnight", 14), ("week", 7), ("month", 30), ("quarter", 90), ("year", 365), ("annual", 365)):
        if word in t:
            return n
    return None


def convert_people(P, check):
    root = P["people_dir"]
    if not os.path.isdir(root):
        return {"people": "skipped", "why": "no people folder"}
    store = load_json(P["people"]) or {"schema_version": 1, "updated": now(), "last_radar": None, "categories": [], "people": []}
    cats_md = os.path.join(root, "_categories.md")
    if os.path.isfile(cats_md) and not store["categories"]:
        for r in parse_table(open(cats_md, encoding="utf-8").read()):
            if len(r) >= 3 and r[0]:
                days = re.search(r"(\d+)\s*(day|week|month)", r[2].lower())
                cad = None
                if days:
                    cad = int(days.group(1)) * {"day": 1, "week": 7, "month": 30}[days.group(2)]
                elif "week" in r[2].lower():
                    cad = 7
                store["categories"].append({"key": re.sub(r"[^a-z0-9]+", "-", r[0].lower()).strip("-"),
                                            "label": r[0], "side": "work", "cadence_days": cad,
                                            "capture": r[3] if len(r) > 3 else ""})
    tasks = load_json(P["tasks"]) if os.path.isfile(P["tasks"]) else None
    found, follow = [], 0
    folders = []
    for cat in sorted(os.listdir(root)):
        cdir = os.path.join(root, cat)
        if cat.startswith(("_", ".")) or cat == "notes" or not os.path.isdir(cdir):
            continue
        for slug_ in sorted(os.listdir(cdir)):
            pdir = os.path.join(cdir, slug_)
            prof = os.path.join(pdir, "profile.md")
            if not os.path.isfile(prof):
                continue
            folders.append(cdir)
            text = open(prof, encoding="utf-8").read()
            name, f = parse_profile(text)
            name = name or slug_
            if any(p.get("name") == name for p in store["people"]):
                continue
            pid = next_id(store["people"], "p")
            cad = rhythm_days(f.get("contact rhythm", ""))
            last = re.search(r"(\d{4}-\d{2}-\d{2})", f.get("last spoke", ""))
            src = re.search(r"source:\s*(\w+)", f.get("last spoke", ""))
            person = {"id": pid, "name": name, "side": "work", "starred": True, "status": "active",
                      "category": re.sub(r"[^a-z0-9]+", "-", (f.get("category") or cat).lower()).strip("-"),
                      "role": f.get("role / relationship") or None,
                      "cadence_days": cad,
                      "birthday": parse_birthday(f.get("birthday")),
                      "last_contact": {"date": last.group(1), "source": src.group(1) if src and src.group(1) in ("email", "calendar", "debrief", "transcript", "manual") else "manual"} if last else None,
                      "notes_file": "notes/%s.md" % pid, "created_at": now(), "updated_at": now()}
            note = text
            logf = os.path.join(pdir, "log.md")
            if os.path.isfile(logf):
                note += "\n\n## Notes\n\n" + open(logf, encoding="utf-8").read()
            found.append((person, note))
            store["people"].append(person)
            loops = os.path.join(pdir, "loops.md")
            if tasks is not None and os.path.isfile(loops):
                for line in open(loops, encoding="utf-8").read().split("## Closed")[0].splitlines():
                    m = re.match(r"^\s*-\s*\[ \]\s*(.+?)\s*\|\s*owner:\s*(me|them)(.*)$", line)
                    if not m:
                        continue
                    due = re.search(r"due:\s*(\d{4}-\d{2}-\d{2})", m.group(3))
                    t = {"id": next_id(tasks["tasks"], "t"), "title": m.group(1), "notes": "Follow-up with " + name,
                         "status": "waiting" if m.group(2) == "them" else "open", "priority": "medium",
                         "priority_set_by": "assistant", "area": "work", "source": "import", "link": None,
                         "work_on": None, "due": due.group(1) if due else None, "top3": None,
                         "people": [pid], "owner": m.group(2), "created_at": now(), "updated_at": now(),
                         "status_changed_at": now(), "status_changed_by": "assistant"}
                    if m.group(2) == "them":
                        t["waiting_on"] = name
                    tasks["tasks"].append(t)
                    follow += 1
    radar = os.path.join(root, "_radar.md")
    radar_n = 0
    if os.path.isfile(radar):
        for r in parse_table(open(radar, encoding="utf-8").read()):
            if len(r) < 8 or not r[0]:
                continue
            n90 = int(r[5]) if r[5].isdigit() else 0
            n12 = int(r[6]) if r[6].isdigit() else 0
            who = {"me": "me", "them": "them", "both": "both"}.get(r[7].strip().lower())
            radar_row = {"threads_90d": n90, "threads_12m": n12, "who_starts": who,
                         "last_email": r[4] if re.fullmatch(r"\d{4}-\d{2}-\d{2}", r[4]) else None}
            same = next((p for p in store["people"] if p.get("name") == r[0]), None)
            if same is not None:                  # a starred person: keep their card, add the email pattern
                if not same.get("radar"):
                    same["radar"] = radar_row
                    if not same.get("org") and r[1]:
                        same["org"] = r[1]
                    if not same.get("first_contact") and re.fullmatch(r"\d{4}-\d{2}-\d{2}", r[3]):
                        same["first_contact"] = r[3]
                continue
            pid = next_id(store["people"], "p")
            store["people"].append({"id": pid, "name": r[0], "org": r[1] or None, "side": "work", "starred": False,
                                    "status": "active", "category": None,
                                    "first_contact": r[3] if re.fullmatch(r"\d{4}-\d{2}-\d{2}", r[3]) else None,
                                    "radar": radar_row,
                                    "created_at": now(), "updated_at": now()})
            radar_n += 1
    if check:
        return {"people": "would convert", "starred": len(found), "radar": radar_n, "follow_ups": follow}
    os.makedirs(P["people_notes"], exist_ok=True)
    for person, note in found:
        np = os.path.join(P["people_dir"], person["notes_file"])
        if not os.path.exists(np):
            with open(np, "w", encoding="utf-8") as fh:
                fh.write(note)
    store["updated"] = now()
    write_json_atomic(P["people"], store)
    if tasks is not None and follow:
        tasks["updated"] = now()
        write_json_atomic(P["tasks"], tasks)
    old = os.path.join(root, "_before-0.12")
    moved = []
    for cdir in sorted(set(folders)):
        os.makedirs(old, exist_ok=True)
        dest = os.path.join(old, os.path.basename(cdir))
        if not os.path.exists(dest):
            os.rename(cdir, dest)
            moved.append(os.path.basename(cdir))
    return {"people": "converted", "starred": len(found), "radar": radar_n, "follow_ups": follow, "old_folders_moved_to": "_before-0.12" if moved else None}


def main(argv):
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    P = paths(argv[0])
    if not os.path.isdir(P["programme"]):
        print(json.dumps({"ok": False, "error": "no AI-Amplified-Programme folder in " + argv[0]}))
        return 1
    check = "--check" in argv
    report = {"ok": True, "check": check}
    if "--hyper-task-from" in argv:
        src = argv[argv.index("--hyper-task-from") + 1]
        report.update(move_hyper_task(src, P, check))
        if check and not os.path.isdir(P["hyper_task"]) and os.path.isdir(src):
            # Report the next steps as they would run once the folder is in place.
            P = dict(P, hyper_task=src, tasks=os.path.join(src, "tasks.json"))
    report.update(carry_cc_tasks(P, check))
    if "--people" in argv:
        report.update(convert_people(P, check))
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
