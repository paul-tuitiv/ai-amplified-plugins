#!/usr/bin/env python3
"""Check an AI Amplified Programme data file against its schema and the rules a schema can't express.

Usage:
  python3 validate.py tasks.json                      # task store (Hyper Task)
  python3 validate.py people.json                     # people store (People Context)
  python3 validate.py habits.json                     # keystone habits
  python3 validate.py tasks.json --people ../people/people.json   # also check people links

The kind of file is worked out from its contents. Prints one line per problem, then a summary.
Exit code 0 when clean, 1 when there are problems. Runs without jsonschema (rule checks only).
"""
import json, sys
from pathlib import Path

HERE = Path(__file__).parent
SCHEMAS = {"tasks": "task-store.schema.json", "people": "people-store.schema.json", "habits": "habits.schema.json"}


def kind_of(data):
    if isinstance(data, dict):
        if "meta" in data: return None        # the Command Centre data file, not a store
        if "tasks" in data: return "tasks"
        if "people" in data: return "people"
        if "habits" in data and "ticks" in data: return "habits"
    return None


def schema_problems(data, kind):
    try:
        import jsonschema
    except ImportError:
        return ["note: jsonschema not installed, only the rule checks ran"]
    schema = json.loads((HERE / SCHEMAS[kind]).read_text(encoding="utf-8"))
    v = jsonschema.Draft7Validator(schema)
    return ["/".join(map(str, e.path)) + ": " + e.message for e in sorted(v.iter_errors(data), key=lambda e: list(map(str, e.path)))]


def task_rules(data, people_ids=None):
    problems, tasks = [], data.get("tasks", [])
    seen_ids, seen_links = set(), {}
    for t in tasks:
        tid = t.get("id")
        if tid in seen_ids: problems.append(f"{tid}: duplicate id")
        seen_ids.add(tid)
        link = t.get("link")
        if link and t.get("status") != "dismissed":
            if link in seen_links and t.get("title") == seen_links[link]:
                problems.append(f"{tid}: same link and title as another task (possible duplicate)")
            seen_links.setdefault(link, t.get("title"))
        if t.get("status") == "waiting" and "waiting_on" not in t:
            problems.append(f"{tid}: waiting but no waiting_on field")
        if people_ids is not None:
            for p in t.get("people") or []:
                if p not in people_ids: problems.append(f"{tid}: links to {p}, who is not in people.json")
    tops = [t["top3"] for t in tasks if t.get("top3") and t.get("status") not in ("done", "dismissed")]
    if len(tops) != len(set(tops)): problems.append("top3: the same rank is used twice")
    dids = [d.get("id") for d in data.get("drafts", [])]
    if len(dids) != len(set(dids)): problems.append("drafts: duplicate id")
    return problems, f"{len(tasks)} tasks, {len(data.get('drafts', []))} drafts"


def people_rules(data):
    problems, people = [], data.get("people", [])
    ids, names = set(), {}
    cats = {c.get("key") for c in data.get("categories", []) or []}
    for p in people:
        pid = p.get("id")
        if pid in ids: problems.append(f"{pid}: duplicate id")
        ids.add(pid)
        key = (str(p.get("name", "")).strip().lower(), str(p.get("org") or "").strip().lower())
        if key in names and p.get("status") != "archived":
            problems.append(f"{pid}: same name and organisation as {names[key]} (possible duplicate)")
        names.setdefault(key, pid)
        if cats and p.get("category") and p["category"] not in cats:
            problems.append(f"{pid}: category '{p['category']}' is not one of the approved categories")
    starred = sum(1 for p in people if p.get("starred") and p.get("status") != "archived")
    return problems, f"{len(people)} people ({starred} starred)"


def habit_rules(data):
    problems = []
    ids = [h.get("id") for h in data.get("habits", [])]
    if len(ids) != len(set(ids)): problems.append("habits: duplicate id")
    return problems, f"{len(ids)} habits"


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__); return 2
    path = Path(argv[0])
    people_ids = None
    if "--people" in argv:
        pp = Path(argv[argv.index("--people") + 1])
        if pp.exists():
            people_ids = {p.get("id") for p in json.loads(pp.read_text(encoding="utf-8")).get("people", [])}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"{path.name}: cannot read as JSON ({e})"); return 1
    kind = kind_of(data)
    if not kind:
        print(f"{path.name}: not a task, people or habits file"); return 1
    problems = schema_problems(data, kind)
    rules, summary = {"tasks": lambda d: task_rules(d, people_ids), "people": people_rules, "habits": habit_rules}[kind](data)
    problems += rules
    for p in problems: print(p)
    real = [p for p in problems if not p.startswith("note")]
    print(f"{summary}: " + ("OK" if not real else f"{len(real)} problem(s)"))
    return 0 if not real else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
