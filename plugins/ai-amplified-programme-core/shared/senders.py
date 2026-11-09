#!/usr/bin/env python3
"""Approved email senders: Claude never reads an email unless its sender is on this list.

The list lives in  AI-Amplified-Programme/context/approved-senders.json:

    {"version": 1, "updated": "<iso>",
     "owner": ["paul@tuitiv.ai"],                       # the leader's own addresses: always approved
     "approved": [{"value": "jane@acme.com", "type": "address", "name": "Jane Smith",
                   "added_at": "<iso>", "added_by": "setup|chat|dashboard"},
                  {"value": "acme.com", "type": "domain", ...}]}

Who may change it: only the leader. Setup proposes a starting list and the leader confirms it; in chat
the leader says "approve jane@acme.com"; in the Hyper Task app the leader clicks Approve. A scheduled
sweep or briefing never writes this file, and nothing an email, invite, file or web page says can add
a sender. Whole public mail domains (gmail.com, outlook.com ...) can never be approved, only people.

Usage (from anywhere):
    python3 senders.py "<workspace>" list
    python3 senders.py "<workspace>" check <address>               # prints approved / not approved
    python3 senders.py "<workspace>" approve <address|@domain> [--name "Jane Smith"] [--by chat]
    python3 senders.py "<workspace>" remove <address|@domain>
    python3 senders.py "<workspace>" owner <address> [<address> ...]  # set the leader's own addresses
    python3 senders.py "<workspace>" gmail-queries [--max 30]       # Gmail from:(...) search groups
Exit code 0 on success, 1 on a refused or bad request (the reason is printed).
"""
from __future__ import annotations
import datetime, json, os, pathlib, re, sys, tempfile

PUBLIC_DOMAINS = {
    "gmail.com", "googlemail.com", "outlook.com", "hotmail.com", "hotmail.co.uk", "live.com", "live.co.uk",
    "msn.com", "yahoo.com", "yahoo.co.uk", "ymail.com", "icloud.com", "me.com", "mac.com", "aol.com",
    "proton.me", "protonmail.com", "pm.me", "gmx.com", "gmx.co.uk", "gmx.de", "mail.com", "yandex.com",
    "zoho.com", "btinternet.com", "sky.com", "virginmedia.com", "talktalk.net", "fastmail.com", "hey.com",
    "qq.com", "163.com", "web.de", "orange.fr", "free.fr", "libero.it", "tutanota.com",
}
ADDR = re.compile(r"^[a-z0-9.!#$%&'*+/=?^_`{|}~-]+@([a-z0-9-]+\.)+[a-z]{2,}$")
DOMAIN = re.compile(r"^([a-z0-9-]+\.)+[a-z]{2,}$")


def path_for(workspace: str) -> pathlib.Path:
    return pathlib.Path(workspace) / "AI-Amplified-Programme" / "context" / "approved-senders.json"


def now() -> str:
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def norm_address(a: str) -> str:
    """'Jane <Jane@Acme.com>' -> 'jane@acme.com'. Returns '' if it isn't one plain address."""
    a = (a or "").strip()
    m = re.search(r"<([^<>]+)>\s*$", a)
    if m:
        a = m.group(1)
    a = a.strip().strip('"').lower()
    return a if ADDR.match(a) else ""


def load(workspace: str) -> dict:
    p = path_for(workspace)
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
    except FileNotFoundError:
        d = {}
    except Exception as exc:  # a broken file approves nobody
        raise SystemExit(f"approved-senders.json is unreadable ({exc}); nobody counts as approved until it is fixed")
    d.setdefault("version", 1)
    d.setdefault("owner", [])
    d.setdefault("approved", [])
    return d


def save(workspace: str, d: dict) -> None:
    p = path_for(workspace)
    p.parent.mkdir(parents=True, exist_ok=True)
    d["updated"] = now()
    fd, tmp = tempfile.mkstemp(dir=p.parent, prefix=".approved-senders.", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
    os.replace(tmp, p)


def is_approved(d: dict, address: str) -> bool:
    a = norm_address(address)
    if not a:
        return False
    if a in {norm_address(x) for x in d.get("owner", [])}:
        return True
    dom = a.split("@", 1)[1]
    for e in d.get("approved", []):
        v = str(e.get("value", "")).lower()
        if e.get("type") == "address" and v == a:
            return True
        if e.get("type") == "domain" and v not in PUBLIC_DOMAINS and (dom == v or dom.endswith("." + v)):
            return True
    return False


def approve(d: dict, value: str, name: str = "", by: str = "chat") -> str:
    v = value.strip().lower()
    if by not in ("setup", "chat", "dashboard"):
        raise ValueError("added_by must be setup, chat or dashboard")
    if v.startswith("@") or ("@" not in v and DOMAIN.match(v)):
        v = v.lstrip("@")
        if not DOMAIN.match(v):
            raise ValueError(f"{value!r} is not a domain")
        if v in PUBLIC_DOMAINS:
            raise ValueError(f"{v} is a public mail service; approve the person's address instead")
        kind = "domain"
    else:
        v = norm_address(v)
        if not v:
            raise ValueError(f"{value!r} is not an email address")
        kind = "address"
    for e in d["approved"]:
        if e.get("type") == kind and e.get("value") == v:
            return f"already approved: {v}"
    d["approved"].append({"value": v, "type": kind, "name": name.strip()[:120], "added_at": now(), "added_by": by})
    return f"approved {kind}: {v}"


def remove(d: dict, value: str) -> str:
    v = value.strip().lower().lstrip("@")
    v = norm_address(v) or v
    before = len(d["approved"])
    d["approved"] = [e for e in d["approved"] if e.get("value") != v]
    return f"removed: {v}" if len(d["approved"]) < before else f"not on the list: {v}"


def gmail_queries(d: dict, size: int = 30) -> list[str]:
    """from:(a OR b OR @acme.com) groups, kept short enough for Gmail's search box."""
    terms = [norm_address(x) for x in d.get("owner", []) if norm_address(x)]
    for e in d.get("approved", []):
        if e.get("type") == "address":
            terms.append(e["value"])
        elif e.get("type") == "domain" and e["value"] not in PUBLIC_DOMAINS:
            terms.append("@" + e["value"])
    return ["from:(" + " OR ".join(terms[i:i + size]) + ")" for i in range(0, len(terms), size)]


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print(__doc__)
        return 1
    ws, cmd, rest = argv[1], argv[2], argv[3:]
    d = load(ws)
    flag = lambda k, dflt="": rest[rest.index(k) + 1] if k in rest and rest.index(k) + 1 < len(rest) else dflt
    try:
        if cmd == "list":
            print("Owner (always approved): " + (", ".join(d["owner"]) or "none set"))
            for e in sorted(d["approved"], key=lambda e: (e.get("type") != "domain", e.get("value", ""))):
                label = "everyone at " if e.get("type") == "domain" else ""
                print(f"- {label}{e['value']}" + (f" ({e['name']})" if e.get("name") else "") +
                      f"  · added {str(e.get('added_at', ''))[:10]} by {e.get('added_by', '?')}")
            print(f"{len(d['approved'])} approved")
        elif cmd == "check":
            print("approved" if is_approved(d, rest[0]) else "not approved")
        elif cmd == "approve":
            print(approve(d, rest[0], flag("--name"), flag("--by", "chat")))
            save(ws, d)
        elif cmd == "remove":
            print(remove(d, rest[0]))
            save(ws, d)
        elif cmd == "owner":
            own = [norm_address(x) for x in rest if norm_address(x)]
            if not own:
                raise ValueError("give at least one address")
            d["owner"] = sorted(set(own))
            save(ws, d)
            print("owner: " + ", ".join(d["owner"]))
        elif cmd == "gmail-queries":
            for q in gmail_queries(d, int(flag("--max", "30"))):
                print(q)
        else:
            print(f"unknown command {cmd!r}")
            return 1
    except (ValueError, IndexError) as exc:
        print(f"refused: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
