#!/usr/bin/env python3
"""
Build the AI Amplified Command Centre.

Two outputs, one page design (assets/command-centre-template.html):

  1. AI-Amplified-Programme/command centre/cc-view.json
     Everything that comes from context files and the data file: objectives (with stable ids),
     risks, metrics, pipeline, competitors, ICP, relationships, brand, the programme map,
     connected sources and workflows. The Hyper Task app reads this file and pushes it into the
     live dashboard, so a rebuild shows up in the app within seconds, with no change to its locked
     page.

  2. AI-Amplified-Programme/command centre/command-center.html
     A self-contained snapshot: the page with cc-view.json AND a copy of the live data files
     (tasks, schedule, habits, people ...) baked in. It opens anywhere; ticks and moves only
     work inside the Hyper Task app.

Sources (single source of truth, nothing hard-coded):
  - skills: discovered from the plugin's skills/ folders, overlaid with assets/catalogue.json
  - context: AI-Amplified-Programme/context/*.md (status, and the <!-- command-centre {...} --> blocks)
  - operational data: command centre/command-centre-data.json (risks, pipeline, metrics, competitors;
    tasks only on Core, where there is no Hyper Task)
  - live data (Pro): hyper-task/tasks.json, habits.json, schedule.json, briefing.json, money.json,
    app/config.json and people/people.json

Usage:
    python build_command_centre.py <workspace_root>                     both outputs; prints the html path
    python build_command_centre.py <workspace_root> --view-only         cc-view.json only (fast, for the app)
"""

import sys, os, re, json, datetime, base64, mimetypes

SKILL_DIR   = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # skills/command-centre
PLUGIN_ROOT = os.path.dirname(os.path.dirname(SKILL_DIR))                  # plugin root
SKILLS_ROOT = os.path.join(PLUGIN_ROOT, "skills")
ASSETS      = os.path.join(SKILL_DIR, "assets")
TEMPLATE    = os.path.join(ASSETS, "command-centre-template.html")
for extra in (os.path.join(PLUGIN_ROOT, "hooks"), os.path.join(PLUGIN_ROOT, "shared")):
    if extra not in sys.path:
        sys.path.insert(0, extra)

from workspace_guard import inspect_workspace          # noqa: E402
from spelling import spelling_for, to_us                # noqa: E402
from programme import paths, read_cc_block, objective_id, load_json   # noqa: E402

PERSONAL_RX = re.compile(r"personal|life|health|family|home|wellbeing|self", re.I)

# ---------------------------------------------------------------- helpers

def read_frontmatter(path):
    try:
        txt = open(path, encoding="utf-8").read()
    except OSError:
        return None, ""
    m = re.match(r"^---\s*\n(.*?)\n---", txt, re.S)
    block = m.group(1) if m else txt
    name, desc = None, ""
    nm = re.search(r"^name:\s*(.+)$", block, re.M)
    if nm:
        name = nm.group(1).strip().strip('"').strip("'")
    dm = re.search(r"^description:\s*(>[-+]?|\|[-+]?)?[ \t]*(.*?)(?=\n[A-Za-z_][\w-]*:|\Z)", block, re.S | re.M)
    if dm:
        desc = re.sub(r"\s+", " ", dm.group(2)).strip().strip('"')
    return name, desc


def short(text, limit=200):
    text = (text or "").strip()
    if len(text) <= limit:
        return text
    cut = text[:limit]
    dot = cut.rfind(". ")
    return cut[:dot + 1] if dot > 60 else cut.rstrip() + "…"


def edition():
    """Pro ships the Hyper Task skills; Core does not."""
    return "pro" if os.path.isdir(os.path.join(SKILLS_ROOT, "hyper-task")) else "core"


def discover_skills():
    found = {}
    if not os.path.isdir(SKILLS_ROOT):
        return found
    for sid in sorted(os.listdir(SKILLS_ROOT)):
        if sid == "command-centre":
            continue
        sk = os.path.join(SKILLS_ROOT, sid, "SKILL.md")
        if os.path.isfile(sk):
            name, desc = read_frontmatter(sk)
            found[sid] = {"name": name or sid, "desc": short(desc)}
    return found


def build_map(catalogue, discovered, context_dir):
    cat_skills, cat_contexts = catalogue.get("skills", {}), catalogue.get("contexts", [])
    base, capture = [], []
    ordered = list(cat_skills.keys()) + [d for d in discovered if d not in cat_skills]
    seen = set()
    for sid in ordered:
        if sid in seen:
            continue
        seen.add(sid)
        meta = cat_skills.get(sid, {})
        edition_ = meta.get("edition", "core")
        if sid in discovered:
            status = "built"
        elif edition_ == "pro" and not meta.get("roadmap"):
            status = "pro"
        elif meta.get("roadmap"):
            status = "planned"
        else:
            continue
        node = {"id": sid, "name": meta.get("name") or discovered.get(sid, {}).get("name") or sid,
                "status": status, "edition": edition_,
                "desc": meta.get("desc") or discovered.get(sid, {}).get("desc") or "",
                "triggers": meta.get("triggers", "")}
        if (meta.get("section") or ("capture" if sid.endswith("-capture") else "base")) == "capture":
            capture.append(node)
        else:
            base.append(node)
    built = set(discovered)
    context = []
    for c in cat_contexts:
        created_by = c.get("createdBy")
        creator_edition = cat_skills.get(created_by, {}).get("edition", "core")
        fpath = os.path.join(context_dir, c.get("filename", c["id"] + ".md"))
        last_run = None
        if os.path.isfile(fpath):
            status = "captured"
            last_run = datetime.date.fromtimestamp(os.path.getmtime(fpath)).isoformat()
        elif created_by in built:
            status = "not-started"
        elif creator_edition == "pro":
            status = "pro"
        else:
            status = "planned"
        context.append({"id": c["id"], "name": c.get("name", c["id"]), "status": status,
                        "desc": c.get("desc", ""), "createdBy": created_by, "lastRun": last_run})
    rank = {"pro": 1, "planned": 2}
    for lst in (base, capture, context):
        lst.sort(key=lambda n: rank.get(n["status"], 0))
    return {"base": base, "capture": capture, "context": context}


def embed_image(path, base_dirs):
    if not path:
        return None
    cands = [path] + [os.path.join(b, path) for b in base_dirs] + [os.path.join(b, os.path.basename(path)) for b in base_dirs]
    for fp in cands:
        if os.path.isfile(fp):
            mime = mimetypes.guess_type(fp)[0] or "image/png"
            if not mime.startswith("image/"):
                return None
            with open(fp, "rb") as fh:
                return "data:%s;base64,%s" % (mime, base64.b64encode(fh.read()).decode("ascii"))
    return None


def build_brand(P, workspace):
    b = (read_cc_block(os.path.join(P["context"], "brand-context.md")).get("brand") or {})
    if not b:
        return {}
    dirs = [P["context"], P["programme"], workspace]
    out = {"company": b.get("company", ""), "tagline": b.get("tagline", ""), "colors": b.get("colors", {}) or {}}
    logo, fav = embed_image(b.get("logo"), dirs), embed_image(b.get("favicon"), dirs)
    if logo:
        out["logoDataUri"] = logo
    if fav:
        out["faviconDataUri"] = fav
    return out


def build_sources(catalogue, P, data_exists):
    rows = []
    for c in catalogue.get("contexts", []):
        fn = c.get("filename", c.get("id", "") + ".md")
        rows.append({"fn": fn, "fm": short(c.get("desc", ""), 70),
                     "status": "synced" if os.path.isfile(os.path.join(P["context"], fn)) else "not-started", "kind": "md"})
    rows.append({"fn": "command-centre-data.json", "fm": "Risks, pipeline, metrics and competitors",
                 "status": "live" if data_exists else "not-started", "kind": "json"})
    if os.path.isdir(P["hyper_task"]):
        rows.append({"fn": "hyper-task/tasks.json", "fm": "Your tasks and drafts (Hyper Task)",
                     "status": "live" if os.path.isfile(P["tasks"]) else "not-started", "kind": "json"})
    if os.path.isdir(P["people_dir"]) or edition() == "pro":
        rows.append({"fn": "people/people.json", "fm": "The people you stay close to, and your radar",
                     "status": "live" if os.path.isfile(P["people"]) else "not-started", "kind": "json"})
    return rows


def build_workflows(P):
    """Only the workflows that apply to this programme now (0.14.9): People update and Competitor refresh
    appear once People or competitors are set up, so a new client isn't shown them as missing."""
    ht = os.path.join(P["hyper_task"], "prompts")
    rows = [
        {"name": "Hyper Task sweep", "when": "Three times a day", "on": os.path.isfile(os.path.join(ht, "sweep.txt")),
         "what": "Email and calendar into tasks, drafts and clashes, plus the people radar. Nothing is ever sent."},
        {"name": "Morning briefing", "when": "With the first sweep each morning", "on": os.path.isfile(os.path.join(ht, "sweep.txt")),
         "what": "The line at the top of Today, and a notification on the rail."},
        {"name": "People update", "when": "Sunday evening", "on": os.path.isfile(P["people"]),
         "what": "Who you are meeting this week, what you owe people, birthdays, who has gone quiet."},
        {"name": "Competitor refresh", "when": "Monthly", "on": os.path.isfile(os.path.join(P["context"], "competitive-context.md")),
         "what": "Filings and signals for your five tracked competitors."},
        {"name": "Context review", "when": "First Monday of the month", "on": _has_review(P),
         "what": "Keeps your context files current and within size, writes recent work, and tidies your outputs."},
    ]
    return [r for r in rows if r["on"] or r["name"] not in ("People update", "Competitor refresh")]


def _has_review(P):
    """True once a monthly context review has written recent-work.md (beyond the starter text)."""
    try:
        with open(os.path.join(P["context"], "recent-work.md"), encoding="utf-8") as fh:
            return "## " in fh.read()
    except OSError:
        return False


def _us_view(view):
    """US spelling for the plugin's own words in the view (map, sources, workflows). Client data is never changed."""
    for lst in view["map"].values():
        for n in lst:
            for k in ("name", "desc"):
                n[k] = to_us(n.get(k, ""))
    for r in view["sources"]:
        r["fm"] = to_us(r.get("fm", ""))
    for w in view["workflows"]:
        w["name"], w["what"] = to_us(w["name"]), to_us(w["what"])
    return view


OBJ_STATUS = {"done": "good", "in-progress": "prog", "at-risk": "watch", "planned": "plan"}


def build_view(P, workspace, catalogue):
    data_exists = os.path.isfile(P["cc_data"])
    data = load_json(P["cc_data"], {}) or {}
    obj_block = read_cc_block(os.path.join(P["context"], "my-objectives.md"))
    objectives, title_to_id = [], {}
    for o in (obj_block.get("objectives") or data.get("objectives") or []):
        oid = objective_id(o)
        title = o.get("title", "")
        title_to_id[title] = oid
        kind = o.get("kind") or ("Personal" if PERSONAL_RX.search(str(o.get("pillar", ""))) else "Business")
        try:
            pct = int(o.get("progress", 0) or 0)
        except (TypeError, ValueError):
            pct = 0
        objectives.append({"id": oid, "t": title, "pillar": o.get("pillar", ""), "kind": kind,
                           "owner": o.get("owner", ""), "note": o.get("note", ""), "pct": max(0, min(100, pct)),
                           "status": OBJ_STATUS.get(o.get("status", "in-progress"), "prog")})

    def link_of(item):
        ref = str(item.get("objective", "") or "")
        return title_to_id.get(ref, ref if ref.startswith("obj-") else "")

    risks = []
    for i, r in enumerate(data.get("risks", []) or [], 1):
        risks.append({"id": "r%d" % i, "title": r.get("title", ""), "detail": r.get("detail", ""),
                      "severity": r.get("severity", "med"), "status": r.get("status", "open"), "link": link_of(r),
                      "actions": [{"text": a.get("text", ""), "done": bool(a.get("done"))} for a in r.get("actions", []) or []],
                      "comments": [{"text": c.get("text", ""), "ts": c.get("date", "")} for c in r.get("comments", []) or []]})
    cc_tasks = []
    if not os.path.isdir(P["hyper_task"]):          # Core: tasks stay in the data file
        for t in data.get("tasks", []) or []:
            cc_tasks.append({"title": t.get("title", ""), "detail": t.get("detail", ""), "owner": t.get("owner", ""),
                             "due": t.get("due", ""), "priority": t.get("priority", "med"),
                             "status": t.get("status", "todo"), "link": link_of(t)})
    stk = read_cc_block(os.path.join(P["context"], "my-stakeholders.md"))
    biz = read_cc_block(os.path.join(P["context"], "business-context.md"))
    pipeline = data.get("pipeline", {}) if isinstance(data.get("pipeline"), dict) else {}
    metrics = []
    for m in data.get("metrics", []) or []:
        if isinstance(m, dict) and m.get("label"):
            series = [x for x in (m.get("series") or []) if isinstance(x, (int, float))]
            metrics.append({"id": m.get("id") or re.sub(r"[^a-z0-9]+", "-", m["label"].lower()).strip("-"),
                            "label": m["label"], "value": str(m.get("value", "")), "delta": m.get("delta", ""),
                            "bad": bool(m.get("bad")), "series": series[-24:], "source": m.get("source", ""),
                            "updated": m.get("updated", "")})
    meta = data.get("meta", {}) or {}
    return {
        "meta": {"owner": meta.get("owner", ""), "built": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                 "edition": edition()},
        "brand": build_brand(P, workspace),
        "objectives": objectives, "risks": risks, "cc_tasks": cc_tasks,
        "competitors": sorted(data.get("competitors", []) or [], key=lambda c: c.get("score", 0) or 0, reverse=True),
        "competitor_watchlist": data.get("competitor_watchlist", []) or [],
        "pipeline": {"note": pipeline.get("note", ""), "stages": pipeline.get("stages", []) or []},
        "metrics": metrics,
        "icp": biz.get("icp") or data.get("icp") or {},
        "relationships": stk.get("relationships") or data.get("relationships") or [],
        "sources": build_sources(catalogue, P, data_exists),
        "workflows": build_workflows(P),
        "map": build_map(catalogue, discover_skills(), P["context"]),
    }


def live_snapshot(P):
    """The Hyper Task and people files, as the app would push them (snapshot only)."""
    snap = {}
    for key, path in (("tasks", P["tasks"]), ("schedule", P["schedule"]), ("briefing", P["briefing"]),
                      ("money", P["money"]), ("state", P["state"]), ("habits", P["habits"]),
                      ("config", P["ht_config"]), ("people", P["people"])):
        v = load_json(path)
        if v is not None:
            snap[key] = v
    if "config" in snap:                            # never bake bridge internals into a shareable file
        snap["config"] = {k: snap["config"].get(k) for k in ("owner", "areas", "brand", "calendar_url") if k in snap["config"]}
    return snap


def fill(template, baked, edition_):
    js = json.dumps(baked, ensure_ascii=False).replace("</", "<\\/") if baked is not None else "null"
    out, n1 = re.subn(r"/\*__BAKED__\*/.*?/\*END BAKED\*/", lambda m: "/*__BAKED__*/" + js + "/*END BAKED*/", template, count=1, flags=re.S)
    out, n2 = re.subn(r'/\*__EDITION__\*/.*?/\*END EDITION\*/', lambda m: '/*__EDITION__*/"%s"/*END EDITION*/' % edition_, out, count=1, flags=re.S)
    if n1 != 1 or n2 != 1:
        sys.exit("ERROR: template markers not found; the template does not match this builder")
    return out


def write_atomic(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        fh.write(text)
    os.replace(tmp, path)


def main(argv):
    if not argv:
        sys.exit("usage: build_command_centre.py <workspace_root> [--view-only]")
    workspace = os.path.abspath(argv[0])
    inspection = inspect_workspace(workspace)
    if not inspection["safe"]:
        sys.exit("ERROR: refusing to write programme data in an unsafe workspace: " + ", ".join(inspection["reasons"]))
    P = paths(workspace)
    os.makedirs(P["command_centre"], exist_ok=True)
    if not os.path.isfile(P["cc_data"]):
        starter = load_json(os.path.join(ASSETS, "starter-data.json"), {})
        write_atomic(P["cc_data"], json.dumps(starter, ensure_ascii=False, indent=2) + "\n")
    catalogue = load_json(os.path.join(ASSETS, "catalogue.json"), {})
    view = build_view(P, workspace, catalogue)
    view["meta"]["spelling"] = spelling_for(workspace)
    if view["meta"]["spelling"] == "us":
        view = _us_view(view)
    write_atomic(P["cc_view"], json.dumps(view, ensure_ascii=False, indent=1) + "\n")
    if "--view-only" in argv:
        print(P["cc_view"])
        return
    baked = live_snapshot(P)
    baked["view"] = view
    template = open(TEMPLATE, encoding="utf-8").read()
    write_atomic(P["cc_html"], fill(template, baked, edition()))
    print(P["cc_html"])


if __name__ == "__main__":
    main(sys.argv[1:])
