#!/usr/bin/env python3
"""Turn a customer's interview answers into their Hyper Task files.

Usage:
  python3 render_setup.py --answers answers.json --out "<folder for the customer's files>"
  python3 render_setup.py --brand-file ".../context/brand-context.md"   # rail + dashboard colours only

Writes (never overwrites an existing file unless --force):
  ASSISTANT_RULES.md, app/config.json,
  prompts/sweep.txt   (the scheduled-task prompt, ready to use; from 0.12.9 the first sweep of the day
                       also writes the morning briefing, so there is no prompts/briefing.txt)
Then the setup skill copies the data and schema files and publishes the Hyper Task app (an installed
Claude artifact, built by app-artifact/build_artifact.py), which reads app/config.json.

answers.json:
{
  "owner": "Sam",                         first name used in the rules, drafts and dashboard
  "computer": "mac",                      mac | windows
  "folder": "/Users/sam/Documents/Leadership/AI-Amplified-Programme/hyper-task",
                                          absolute path of the Hyper Task folder: always the hyper-task folder
                                          inside the person's AI-Amplified-Programme folder
  "email": "gmail",                       gmail | outlook (Microsoft 365 connector)
  "calendar": "google",                   google | outlook (Microsoft 365 connector)
  "timezone": "Europe/London", "locale": "en-GB",
  "strapline": "Three things. Done well.",
  "accent": "#2d5bd7",                    main brand colour; the rest is derived
  "rail": "#14213d",                      optional: the brand's dark colour for the rail (else derived)
  "brand_file": ".../AI-Amplified-Programme/context/brand-context.md",
                                          optional: an AI Amplified Programme brand file; its colours are
                                          used for anything above that is left out (accent becomes optional)
  "areas": [ {"key": "work", "label": "Work", "icon": "work", "side": "work",
              "recognise": "Day-job emails and meetings; anything from @acme.com"} ],   1 to 5 areas;
                                          side is work or personal (personal areas show in the Life tab;
                                          left out, it is guessed from the key and label)
                                          (the rail's 6th slot is always People)
  "area_rules": ["Anything from the tax office is always high priority or above."],
  "what_matters": "money, legal, health, the children",
  "voice": "Short, warm and plain. Opens 'Hi <name>', closes 'Thanks' + 'Sam'. No exclamation marks.",
  "sweep_times": ["06:15", "12:15", "17:15"],
  "money": true,
  "habits": ["Move for 30 minutes", "No phone after 10pm"],  optional keystone habits (up to 8), ticked daily on the dashboard
  "rail": true,                           0.14.0: true = the Hyper Task rail app merges sweeps (default);
                                          false = Command Centre only: shared/inbox.py merges them
  "spelling": "uk"                        0.14.0: uk | us (from context/my-preferences.md); the app's own
                                          words follow it, and drafts are written in it
}
"""
import argparse, colorsys, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from providers import EMAIL, CALENDAR

HERE = Path(__file__).parent
PERSONAL = re.compile(r"home|family|personal|health|kids|child|life|house|private", re.I)
ICONS = {"work", "money", "home", "family", "health", "study", "travel", "ball", "leaf", "star", "bulb"}

def tint(hex_colour, lighten):
    h = hex_colour.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    hh, l, s = colorsys.rgb_to_hls(r, g, b)
    l = l + (1 - l) * lighten
    r, g, b = colorsys.hls_to_rgb(hh, l, s)
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))

def lum(hex_colour):
    h = hex_colour.lstrip("#"); return colorsys.rgb_to_hls(*(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))[1]

def shade(hex_colour, light=0.17, max_sat=0.45):
    """A dark version of a colour for the rail, so white icons and the red/amber states stay readable."""
    h = hex_colour.lstrip("#")
    hh, l, sat = colorsys.rgb_to_hls(*(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)))
    r, g, b = colorsys.hls_to_rgb(hh, min(l, light), min(sat, max_sat))
    return "#%02x%02x%02x" % (round(r * 255), round(g * 255), round(b * 255))

TILE = "#0b132b"                                   # the Tuitiv tile at the top of every rail
HEX = re.compile(r"#[0-9a-fA-F]{6}\b")

def dist(x, y):
    x, y = x.lstrip("#"), y.lstrip("#")
    return sum(abs(int(x[i:i + 2], 16) - int(y[i:i + 2], 16)) for i in (0, 2, 4))

def brand_from_context(path):
    """Read an AI Amplified Programme brand-context.md: the <!-- command-centre {json} --> block at the
    top (colors.accent, accent2, gradient, bg, surface*, ink, text), falling back to its CSS variables
    and palette table for the dark background colours. Returns only what the file really states."""
    text = Path(path).read_text(encoding="utf-8")
    out, colors = {}, {}
    m = re.search(r"<!--\s*command-centre\s*(\{.*?\})\s*-->", text, re.S)
    if m:
        try: colors = (json.loads(m.group(1)).get("brand") or {}).get("colors") or {}
        except ValueError: colors = {}
    ok = lambda v: isinstance(v, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", v.strip() or "")
    for k in ("accent", "accent2"):
        if ok(colors.get(k)): out[k] = colors[k].strip().lower()
    if isinstance(colors.get("gradient"), str) and "gradient(" in colors["gradient"]: out["gradient"] = colors["gradient"].strip()
    rows = re.findall(r"\|\s*([^|]+?)\s*\|\s*`?(#[0-9a-fA-F]{6})`?\s*\|\s*([^|]*)\|", text)
    if "accent" not in out:                           # no machine block: the palette table's accent, else primary
        for want in (r"\baccent\b|\bcta\b", r"\bprimary\b|\bidentity\b"):
            hit = next((hx for n, hx, r in rows if re.search(want, n + " " + r, re.I)), None)
            if hit: out["accent"] = hit.lower(); break
    css = {k.lower(): v.lower() for k, v in re.findall(r"--([a-z0-9-]+)\s*:\s*(#[0-9a-fA-F]{6})\b", text)}
    def pick(*names, dark=None):
        for n in names:
            v = colors.get(n)
            v = v.strip().lower() if ok(v) else css.get(n) or next((c for k, c in css.items() if k.endswith("-" + n)), None)
            if v and (dark is None or (lum(v) < 0.25) == dark): return v
        return None
    dark_bg = pick("bg", "brand-bg", "background", "surface3", "ink", "brand-ink", "navy", "black", dark=True)
    if not dark_bg:                                   # palette table rows that name a background
        for name, hx, role in rows:
            if re.search(r"background|\bink\b|\bnavy\b|charcoal", (name + " " + role), re.I) and lum(hx) < 0.25:
                dark_bg = hx.lower(); break
    surface = pick("surface", "brand-surface", "surface2", dark=True)
    if dark_bg and lum(dark_bg) < 0.25: out["rail"] = dark_bg
    if out.get("rail") and dist(out["rail"], TILE) < 30:      # same navy as the Tuitiv tile: one tier lighter
        out["rail"] = surface if surface and lum(surface) < 0.25 and dist(surface, TILE) >= 12 else tint(out["rail"], 0.07)
    light = pick("text", "mist", "brand-text-muted", "brand-text", dark=False) if out.get("rail") else None
    if light and lum(light) > 0.8: out["glyph"] = light
    return out

def derive_brand(accent, rail="", accent2="", gradient="", glyph=""):
    """The dashboard brand and the rail brand (config.json) from whatever is known."""
    accent = accent.lower(); a2 = (accent2 or tint(accent, 0.25)).lower()
    dash = {"accent": accent, "accent2": a2, "gradient": gradient or f"linear-gradient(90deg,{accent},{a2})",
            "soft": tint(accent, 0.82), "soft2": tint(accent, 0.92)}
    rail = (rail or "").lower() or shade(accent)
    if lum(rail) > 0.30: rail = shade(rail)            # keep the rail dark enough for white icons
    if dist(rail, TILE) < 12: rail = tint(rail, 0.07)  # keep the Tuitiv tile visible
    return dash, {"name": "Hyper Task", "accent": accent, "rail": rail, "glyph": (glyph or tint(rail, 0.85)).lower()}

def check(a):
    if a.get("brand_file"):
        bf = brand_from_context(a["brand_file"])
        for k in ("accent", "accent2", "gradient", "rail", "glyph"):
            if bf.get(k) and not a.get(k): a[k] = bf[k]
    need = ["owner", "timezone", "locale", "accent", "areas", "voice", "computer", "folder", "email", "calendar"]
    missing = [k for k in need if not a.get(k)]
    if missing: sys.exit("answers.json is missing: " + ", ".join(missing))
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", a["accent"]): sys.exit("accent must be a #rrggbb colour")
    if not 1 <= len(a["areas"]) <= 5: sys.exit("give 1 to 5 areas (the 6th rail slot is People)")
    if Path(a["folder"].replace("\\", "/")).name != "hyper-task" or Path(a["folder"].replace("\\", "/")).parent.name != "AI-Amplified-Programme":
        sys.exit("folder must be the hyper-task folder inside AI-Amplified-Programme, e.g. .../AI-Amplified-Programme/hyper-task")
    if a.get("rail") and not re.fullmatch(r"#[0-9a-fA-F]{6}", a["rail"]): sys.exit("rail must be a #rrggbb colour")
    if a["computer"] not in ("mac", "windows"): sys.exit("computer must be mac or windows")
    gone = {"apple-mail", "outlook-desktop", "apple-calendar"}
    for kind in ("email", "calendar"):
        if a[kind] in gone:
            sys.exit(f"{kind} '{a[kind]}' was read by the native Hyper Task app, which is no longer part of the plugin "
                     "(0.13.0). Choose a connector source: " + ", ".join(EMAIL if kind == "email" else CALENDAR))
    if a["email"] not in EMAIL: sys.exit("email must be one of: " + ", ".join(EMAIL))
    if a["calendar"] not in CALENDAR: sys.exit("calendar must be one of: " + ", ".join(CALENDAR))
    for kind, table in (("email", EMAIL), ("calendar", CALENDAR)):
        if a["computer"] not in table[a[kind]]["computers"]:
            sys.exit(f"{kind} '{a[kind]}' is not available on {a['computer']}")
    keys = [x.get("key", "") for x in a["areas"]]
    if len(set(keys)) != len(keys) or not all(re.fullmatch(r"[a-z][a-z0-9_]{1,19}", k) for k in keys):
        sys.exit("area keys must be unique, lower case, letters/digits/underscore, e.g. work, finance, home")
    if "crm" in keys: sys.exit("'crm' is reserved for the People slot; choose another area key")
    for x in a["areas"]:
        if x.get("side") and x["side"] not in ("work", "personal"): sys.exit("area side must be work or personal")

def fill(text, values):
    for k, v in values.items(): text = text.replace("{{" + k + "}}", v)
    left = re.findall(r"\{\{[A-Z_]+\}\}", text)
    if left: sys.exit("unfilled placeholders: " + ", ".join(sorted(set(left))))
    return text

def write(path, text, force):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and not force:
        print(f"kept existing {path} (use --force to replace)"); return
    tmp = path.with_suffix(path.suffix + ".tmp"); tmp.write_text(text, encoding="utf-8"); tmp.replace(path)
    print(f"wrote {path}")

MERGE_APP = ("10. Check it arrived: list hyper-task/bridge/inbox/ (device_bash, or device_list_dir on DEVICE_ROOT + \"/hyper-task/bridge/inbox\"). "
             "Wait 15 seconds and look again: if it has moved to inbox/done/ the app has merged it; if it is still in the inbox, the app isn't running "
             "and will merge it when it starts (say so); if it is in inbox/failed/, say so on the first line.")
MERGE_NO_APP = ("10. Merge it ({owner} uses the Command Centre without the Hyper Task app, so nothing else merges change files). If one shell in this "
                "session can reach both the AI Amplified plugin's own shared/inbox.py and the \"{prog}\" folder, run "
                "`python3 \"<the plugin's folder>/shared/inbox.py\" \"<the {prog} folder>\"` and report its \"merged\", \"waiting\" and \"refused\" lists. "
                "Use only the plugin's own copy: never write, copy, change or recreate that script or any other. If it can't be reached, leave the change "
                "file in hyper-task/bridge/inbox/: it is merged the next time {owner} opens the Command Centre (says hello), so say \"waiting for the next hello\".")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--answers"); ap.add_argument("--out")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--brand-file", help="print the rail and dashboard brand from a brand-context.md, then stop")
    o = ap.parse_args()
    if o.brand_file:                                  # used by the Update step on an existing install
        bf = brand_from_context(o.brand_file)
        if not bf.get("accent"): sys.exit("no accent colour found in " + o.brand_file)
        dash, rail = derive_brand(bf["accent"], bf.get("rail", ""), bf.get("accent2", ""), bf.get("gradient", ""), bf.get("glyph", ""))
        print(json.dumps({"found": bf, "config_brand": rail, "dashboard_brand": dash}, indent=2)); return
    if not (o.answers and o.out): ap.error("--answers and --out are required")
    a = json.loads(Path(o.answers).read_text(encoding="utf-8")); check(a)
    out = Path(o.out); T = HERE / "templates"
    owner, accent = a["owner"].strip(), a["accent"].lower()
    areas = [{"key": x["key"], "label": x["label"]} for x in a["areas"]]
    side = lambda x: x.get("side") or ("personal" if PERSONAL.search(x["key"] + " " + x["label"]) else "work")
    areas_icons = [{"key": x["key"], "label": x["label"], "side": side(x),
                    "icon": x.get("icon") if x.get("icon") in ICONS else "star", "aliases": x.get("aliases", [])}
                   for x in a["areas"]]
    table = "\n".join(f"| `{x['key']}` | {x['label']} ({side(x)}) | {x.get('recognise', '').strip() or '—'} |" for x in a["areas"])
    rules = "\n".join("- " + r.strip() for r in a.get("area_rules", []) if r.strip())
    sweeps = a.get("sweep_times") or ["06:15", "12:15", "17:15"]
    brand, rail_brand = derive_brand(accent, a.get("rail", ""), a.get("accent2", ""), a.get("gradient", ""), a.get("glyph", ""))
    em, ca = EMAIL[a["email"]], CALENDAR[a["calendar"]]
    folder = a["folder"].rstrip("/\\")
    folder_name = re.split(r"[\\/]", folder)[-1]
    prog_name = re.split(r"[\\/]", folder)[-2]          # AI-Amplified-Programme: the folder the scheduled tasks attach
    computer = "Mac" if a["computer"] == "mac" else "Windows PC"
    v = {"OWNER": owner, "TIMEZONE": a["timezone"], "LOCALE": a["locale"],
         "STRAPLINE": a.get("strapline", "Three things. Done well.").replace('"', "'"),
         "ACCENT": accent, "AREAS_TABLE": table, "AREA_RULES": rules,
         "WHAT_MATTERS": a.get("what_matters", "money, legal, health, family"),
         "VOICE": a["voice"].strip(), "SWEEP_TIMES": ", ".join(sweeps),
         "AREAS_JSON": json.dumps(areas), "AREAS_JSON_WITH_ICONS": json.dumps(areas_icons, indent=2),
         "BRAND_JSON": json.dumps(brand), "RAIL_BRAND_JSON": json.dumps(rail_brand), "MONEY_ON": "true" if a.get("money", True) else "false",
         "EMAIL_NAME": em["name"], "CALENDAR_NAME": ca["name"], "SOURCES": em["source"] + "\n" + ca["source"],
         "HABITS_JSON": json.dumps([{"id": "h%d" % (i + 1), "name": str(n)[:80]} for i, n in enumerate((a.get("habits") or [])[:8])]),
         "COMPUTER": computer, "FOLDER": folder, "FOLDER_NAME": folder_name, "PROG_NAME": prog_name,
         "CALENDAR_URL": {"outlook": "https://outlook.office.com/calendar/view/day"}.get(a["calendar"], "https://calendar.google.com/calendar/u/0/r/day"),
         "EMAIL_STEP": em["step"].format(owner=owner), "CALENDAR_STEP": ca["step"].format(owner=owner),
         "DRAFT_STEP": em["draft"], "CALENDAR_FALLBACK": ca["fallback"],
         "RAIL_ON": "false" if a.get("rail", True) is False else "true",
         "SPELLING": "us" if str(a.get("spelling", "uk")).lower() == "us" else "uk",
         "SPELLING_NAME": "US English" if str(a.get("spelling", "uk")).lower() == "us" else "UK English",
         "MERGE_STEP": (MERGE_APP if a.get("rail", True) is not False else MERGE_NO_APP).format(owner=owner, prog=prog_name)}
    write(out / "ASSISTANT_RULES.md", fill((T / "ASSISTANT_RULES.template.md").read_text(encoding="utf-8"), v), o.force)
    write(out / "prompts/sweep.txt", fill((T / "sweep.prompt.txt").read_text(encoding="utf-8"), v), True)
    print("connectors needed: " + (", ".join(sorted({x for x in (em["connector"], ca["connector"]) if x}))))
    for tpl, dest in (("config.template.json", "app/config.json"),):
        text = fill((T / tpl).read_text(encoding="utf-8"), v)
        json.loads(text)                         # fail loudly on broken JSON
        write(out / dest, text, o.force)

if __name__ == "__main__":
    main()
