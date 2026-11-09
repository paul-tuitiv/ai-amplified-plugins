#!/usr/bin/env python3
"""Lock a Hyper Task folder after setup or update, and check it later.

  python3 lock.py "<Hyper Task folder>" --computer mac|windows --version 0.12.1   # record + lock
  python3 lock.py "<Hyper Task folder>" --verify                                  # report changes
  python3 lock.py "<Hyper Task folder>" --unlock                                  # before an update copy

Recording writes app/MANIFEST.json: a SHA-256 fingerprint of every script and page the app runs
("scripts") and of the files that steer Claude ("watched": rules, prompts, configs). The app checks
it every time it starts and every 15 minutes: a changed script stops the app, a changed rules or
prompt file raises a warning. Only the setup skill's Setup, Update and Reconfigure steps run this.
Scripts are also made read-only on a Mac (on Windows the app sets the read-only flag itself).
"""
import argparse, datetime, hashlib, json, os, stat, sys
from pathlib import Path

SCRIPTS = {
    "mac": ["app/hypertask.js", "app/bridge-mac.js", "app/rail.html", "app/dashboard.html",
            "app/schema/validate.py", "Start Hyper Task.command", "Stop Hyper Task.command",
            "Diagnose Hyper Task.command"],
    "windows": ["app/hypertask.ps1", "app/rail-model.ps1", "app/rail-ui.ps1", "app/bridge-outlook.ps1",
                "app/start.ps1", "app/stop.ps1", "app/dashboard.html", "app/schema/validate.py",
                "Start Hyper Task.cmd", "Stop Hyper Task.cmd", "Debug Hyper Task.cmd", "Diagnose Hyper Task.cmd"],
}
WATCHED = ["ASSISTANT_RULES.md", "prompts/sweep.txt", "app/config.json"]   # no briefing prompt from 0.12.9
SCRIPT_EXT = {".js", ".ps1", ".psm1", ".cmd", ".bat", ".command", ".sh", ".py", ".vbs", ".applescript",
              ".scpt", ".exe", ".jxa", ".zsh", ".lnk", ".url", ".hta", ".wsf"}
SKIP_DIRS = {"bridge"}          # data written by the app's own exporters

def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""): h.update(chunk)
    return h.hexdigest()

def set_writable(p, on):
    try:
        m = os.stat(p).st_mode
        os.chmod(p, (m | stat.S_IWUSR) if on else (m & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH)))
    except OSError as e:
        print(f"  could not change permissions on {p.name}: {e}")

def unknown_scripts(root, known):
    found = []
    for dirpath, dirs, files in os.walk(root):
        rel = Path(dirpath).relative_to(root)
        dirs[:] = [d for d in dirs if not d.startswith((".", "_backup", "_staging")) and d not in SKIP_DIRS]
        for f in files:
            r = (rel / f).as_posix()
            if Path(f).suffix.lower() in SCRIPT_EXT and r not in known: found.append(r)
    return sorted(found)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder"); ap.add_argument("--computer", choices=["mac", "windows"])
    ap.add_argument("--version", default=""); ap.add_argument("--verify", action="store_true")
    ap.add_argument("--unlock", action="store_true")
    o = ap.parse_args()
    root = Path(o.folder); mpath = root / "app" / "MANIFEST.json"
    old = json.loads(mpath.read_text(encoding="utf-8")) if mpath.exists() else None
    computer = o.computer or (old or {}).get("computer")
    if not computer: sys.exit("say --computer mac or --computer windows")

    if o.unlock:
        for r in SCRIPTS[computer] + ["app/MANIFEST.json"]:
            if (root / r).exists(): set_writable(root / r, True)
        print("unlocked: scripts can be replaced by the Update step now"); return

    if o.verify:
        if not old: print("NO MANIFEST: this folder was never locked (run Update)"); sys.exit(2)
        bad = 0
        for group in ("scripts", "watched"):
            for r, h in old.get(group, {}).items():
                p = root / r
                now = sha(p) if p.exists() else "missing"
                if now != h: bad += 1; print(f"CHANGED {'script' if group == 'scripts' else 'rules/config file'}: {r}" + (" (missing)" if now == "missing" else ""))
        extra = unknown_scripts(root, set(old.get("scripts", {})))
        for r in extra: print(f"UNKNOWN SCRIPT (not installed by Hyper Task): {r}")
        print("OK: everything matches what setup installed" if not bad and not extra else
              f"{bad} changed file(s), {len(extra)} unknown script(s)")
        sys.exit(1 if bad or extra else 0)

    missing = [r for r in SCRIPTS[computer] if not (root / r).exists()]
    if missing: print("note: not present, not recorded: " + ", ".join(missing))
    man = {"version": o.version, "computer": computer,
           "created": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "scripts": {r: sha(root / r) for r in SCRIPTS[computer] if (root / r).exists()},
           "watched": {r: sha(root / r) for r in WATCHED if (root / r).exists()}}
    if mpath.exists(): set_writable(mpath, True)
    tmp = mpath.with_suffix(".tmp"); tmp.write_text(json.dumps(man, indent=2) + "\n", encoding="utf-8"); tmp.replace(mpath)
    if computer == "mac":
        for r in man["scripts"]: set_writable(root / r, False)
        set_writable(mpath, False)
    print(f"locked {len(man['scripts'])} scripts, watching {len(man['watched'])} files, version {o.version or '?'}")
    extra = unknown_scripts(root, set(man["scripts"]))
    for r in extra: print(f"UNKNOWN SCRIPT (not installed by Hyper Task): {r}")

if __name__ == "__main__":
    main()
