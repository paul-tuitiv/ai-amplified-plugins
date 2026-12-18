#!/usr/bin/env python3
"""Build the Hyper Task artifact app (index.html, rail.html, dashboard.html) from the plugin source.

Usage:  python3 build_artifact.py <out-folder>

- index.html     = host.html (the app: window, files, change-file merge, phone view, setup screen).
- rail.html      = rail.html beside this script, with a one-line bridge shim (window.__htBridge → parent.__htMsg).
- dashboard.html = command-centre/assets/command-centre-template.html (the live page) with the same shim.
Publish the three files as one artifact with the capabilities desktop, db and user (see the
hyper-task-setup skill, "Publish and install the app").
Prints the app version (VERSION in host.html) on the last line.
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
SKILLS = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
SHIM = '<script>window.__htBridge={post:function(h,b){try{parent.__htMsg(window,String(h),String(b));}catch(e){}}};</script>'

# The rail's frame must stay see-through. Chromium paints a frame opaque when the frame's page and the
# window disagree on light/dark (color-scheme), so the rail page is pinned to "normal", like its frame.
RAIL_CSS = '<style>:root,:root[data-theme]{color-scheme:normal!important}</style>'

def with_shim(path, extra=""):
    s = open(path, encoding="utf-8").read()
    i = s.lower().index("<head>") + len("<head>")
    return s[:i] + SHIM + extra + s[i:]

def version():
    m = re.search(r'const VERSION = "([^"]+)";', open(os.path.join(HERE, "host.html"), encoding="utf-8").read())
    if not m: sys.exit("VERSION not found in host.html")
    return m.group(1)

def main(out):
    os.makedirs(out, exist_ok=True)
    host = open(os.path.join(HERE, "host.html"), encoding="utf-8").read()
    if "// inbox:begin" not in host or "// inbox:end" not in host: sys.exit("change-file merge missing from host.html")
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(host)
    open(os.path.join(out, "rail.html"), "w", encoding="utf-8").write(with_shim(os.path.join(HERE, "rail.html"), RAIL_CSS))
    open(os.path.join(out, "dashboard.html"), "w", encoding="utf-8").write(
        with_shim(os.path.join(SKILLS, "command-centre", "assets", "command-centre-template.html")))
    print("built", out)
    print("version", version())

if __name__ == "__main__":
    if len(sys.argv) != 2: sys.exit(__doc__)
    main(sys.argv[1])
