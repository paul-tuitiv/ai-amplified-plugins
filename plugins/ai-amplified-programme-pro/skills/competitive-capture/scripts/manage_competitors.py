#!/usr/bin/env python3
"""
Manage the competitive landscape data that feeds the command centre Competitors tab.

Single source of operational truth:
    <workspace>/AI-Amplified-Programme/command centre/command-centre-data.json
        - "competitors"           : up to 5 tracked competitors (ranked, scored here)
        - "competitor_watchlist"  : demoted / candidate competitors (name, why, score)

The narrative file (context/competitive-context.md) is authored by Claude; this helper only
keeps the data file's scores, ranking and cap honest so the tab and the drop logic stay
consistent over time.

Cap rule: at most 5 tracked competitors. This script NEVER auto-drops — if the list is over
cap it recomputes scores, names the lowest-scored as the suggested drop, and exits non-zero so
the skill asks the leader which one to retire (the "always ask" rule).

Scoring (0-100), per competitor:
    map high=3, med=2, low=1 on three axes, then
    score = round(100 * (0.45*threat + 0.35*overlap + 0.20*momentum) / 3)
Defenders of the maths: threat weighted highest, then overlap, then momentum.

Usage:
    python manage_competitors.py --workspace <root> --action sync
    python manage_competitors.py --workspace <root> --action list
    python manage_competitors.py --workspace <root> --action add  --json '{"name": "...", ...}'
    python manage_competitors.py --workspace <root> --action drop --name "Acme Co" [--why "..."]
    python manage_competitors.py --workspace <root> --action promote --name "Beta Labs"

Exit codes: 0 ok · 2 over cap (caller must resolve a drop) · 1 error.
"""

import argparse, json, os, sys, datetime

CAP = 5
LEVEL = {"high": 3, "h": 3, "med": 2, "medium": 2, "m": 2, "low": 1, "l": 1}
WEIGHTS = {"threat": 0.45, "overlap": 0.35, "momentum": 0.20}

# Complete, empty data structure — mirrors the command-centre starter so the
# command-centre build is happy if it runs later and finds this file already here.
DEFAULT_DATA = {
    "meta": {"owner": "", "updated": ""},
    "tasks": [], "objectives": [], "risks": [],
    "pipeline": {"note": "", "stages": []},
    "competitors": [], "competitor_watchlist": [],
}


def data_path(workspace):
    return os.path.join(workspace, "AI-Amplified-Programme",
                        "command centre", "command-centre-data.json")


def lvl(v):
    return LEVEL.get(str(v or "").strip().lower(), 1)


def score_of(c):
    raw = (WEIGHTS["threat"] * lvl(c.get("threat"))
           + WEIGHTS["overlap"] * lvl(c.get("overlap"))
           + WEIGHTS["momentum"] * lvl(c.get("momentum")))
    return round(100 * raw / 3)


def load(workspace):
    p = data_path(workspace)
    if not os.path.isfile(p):
        # Fresh business: the command centre may not have been built yet. Create
        # the data file so capturing competitors works regardless of order — the
        # command-centre build will use this file rather than overwrite it.
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_DATA, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print("note: created %s (command centre not built yet)." % p)
    with open(p, encoding="utf-8") as f:
        return p, json.load(f)


def save(p, data):
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
        f.write("\n")


def rescore_and_rank(comps):
    for c in comps:
        c["score"] = score_of(c)
    comps.sort(key=lambda c: c.get("score", 0), reverse=True)
    for i, c in enumerate(comps, 1):
        c["rank"] = i
    return comps


def print_table(comps, watch):
    if not comps:
        print("  (no competitors tracked yet)")
    for c in comps:
        print("  #%d  %3d  %-28s  T:%-4s O:%-4s M:%-4s" % (
            c.get("rank", 0), c.get("score", 0), (c.get("name") or "")[:28],
            c.get("threat", "?"), c.get("overlap", "?"), c.get("momentum", "?")))
    if watch:
        print("  watchlist: " + ", ".join("%s (%s)" % (w.get("name", "?"), w.get("score", "—")) for w in watch))


def do_sync(workspace, write=True):
    p, data = load(workspace)
    comps = data.get("competitors", []) or []
    watch = data.get("competitor_watchlist", []) or []
    rescore_and_rank(comps)
    if write:
        data["competitors"] = comps
        data["competitor_watchlist"] = watch
        save(p, data)
    print("Tracked competitors (%d/%d):" % (len(comps), CAP))
    print_table(comps, watch)
    if len(comps) > CAP:
        lowest = comps[-1]
        print("\nOVER CAP by %d. Suggested drop (lowest score): %s (score %d)."
              % (len(comps) - CAP, lowest.get("name"), lowest.get("score")))
        print("ASK the leader which to retire to the watchlist, then run --action drop --name \"<name>\".")
        return 2
    return 0


def do_add(workspace, payload):
    p, data = load(workspace)
    comps = data.get("competitors", []) or []
    try:
        new = json.loads(payload)
    except json.JSONDecodeError as e:
        sys.exit("error: --json is not valid JSON: %s" % e)
    if not new.get("name"):
        sys.exit("error: competitor needs a 'name'.")
    new.setdefault("updated", datetime.date.today().isoformat())
    comps = [c for c in comps if (c.get("name") or "").lower() != new["name"].lower()]
    comps.append(new)
    data["competitors"] = comps
    save(p, data)
    print("Added/updated: %s" % new["name"])
    return do_sync(workspace)


def do_drop(workspace, name, why):
    p, data = load(workspace)
    comps = data.get("competitors", []) or []
    watch = data.get("competitor_watchlist", []) or []
    hit = next((c for c in comps if (c.get("name") or "").lower() == (name or "").lower()), None)
    if not hit:
        sys.exit("error: no tracked competitor named %r." % name)
    comps = [c for c in comps if c is not hit]
    watch = [w for w in watch if (w.get("name") or "").lower() != hit["name"].lower()]
    watch.append({"name": hit["name"], "why": why or "Demoted from top five.",
                  "score": hit.get("score", score_of(hit))})
    data["competitors"] = comps
    data["competitor_watchlist"] = watch
    save(p, data)
    print("Retired to watchlist: %s" % hit["name"])
    return do_sync(workspace)


def do_promote(workspace, name):
    p, data = load(workspace)
    comps = data.get("competitors", []) or []
    watch = data.get("competitor_watchlist", []) or []
    hit = next((w for w in watch if (w.get("name") or "").lower() == (name or "").lower()), None)
    if not hit:
        sys.exit("error: no watchlist entry named %r." % name)
    watch = [w for w in watch if w is not hit]
    comps.append({"name": hit["name"], "overlap": "med", "momentum": "med", "threat": "med",
                  "updated": datetime.date.today().isoformat(),
                  "watch": "Promoted from watchlist — confirm overlap/threat/momentum."})
    data["competitors"] = comps
    data["competitor_watchlist"] = watch
    save(p, data)
    print("Promoted from watchlist: %s (set its ratings, then sync)" % hit["name"])
    return do_sync(workspace)


def main():
    ap = argparse.ArgumentParser(description="Manage competitive landscape data for the command centre.")
    ap.add_argument("--workspace", required=True)
    ap.add_argument("--action", required=True,
                    choices=["sync", "list", "add", "drop", "promote"])
    ap.add_argument("--json", help="competitor object for --action add")
    ap.add_argument("--name", help="competitor name for --action drop/promote")
    ap.add_argument("--why", help="reason, for --action drop")
    a = ap.parse_args()
    ws = os.path.abspath(a.workspace)

    if a.action == "list":
        sys.exit(do_sync(ws, write=False))
    if a.action == "sync":
        sys.exit(do_sync(ws))
    if a.action == "add":
        if not a.json:
            sys.exit("error: --action add needs --json")
        sys.exit(do_add(ws, a.json))
    if a.action == "drop":
        if not a.name:
            sys.exit("error: --action drop needs --name")
        sys.exit(do_drop(ws, a.name, a.why))
    if a.action == "promote":
        if not a.name:
            sys.exit("error: --action promote needs --name")
        sys.exit(do_promote(ws, a.name))


if __name__ == "__main__":
    main()
