#!/usr/bin/env python3
"""
build_dashboard.py — Render a brainstorm result as a single-file HTML dashboard.

Usage:
    python build_dashboard.py <payload.json> <output.html>

The payload JSON must match this schema:

{
  "title": "Brainstorm: How to relaunch the Tuesday newsletter",
  "problem": "One-paragraph statement of the problem as understood.",
  "context": {
    "what_good_looks_like": "Short sentence on the success criterion.",
    "constraints": ["Budget under $5k", "Two weeks", "One person"],
    "already_tried": ["Re-using the old template", "Asking the team for topics"]
  },
  "how_might_we": [
    "How might we make opening this email feel like a favour to the reader?",
    "How might we make the writer want to write it on a Monday?"
  ],
  "warmup_obviously_wrong": "Send a 40-page PDF every week. Nobody opens it. Done.",
  "themes": [
    {
      "name": "Rethink the audience",
      "ideas": [
        {
          "idea": "Cut the list in half and write only for the top quartile.",
          "vantage": "business executive",
          "pros": ["Open rate and reply rate go up immediately", "Writing is faster because you know exactly who you're talking to"],
          "cons": ["Shrinks the visible distribution number that leadership tracks"]
        }
      ]
    }
  ],
  "shortlist": [
    {
      "idea": "Cut the list in half and write only for the top quartile.",
      "why_it_made_the_cut": "Highest leverage move, zero cost, ships in a day."
    }
  ],
  "wildcard": {
    "idea": "Publish it as a voice note instead of an email.",
    "why_it_might_work": "Voice converts 3-4x better in the demographic and nobody else in the space does it."
  },

  "brand": {
    "_comment": "OPTIONAL. Omit the whole block for a neutral default theme. When present, any subset of keys overrides the default. This is the ONLY place brand colours/fonts enter the dashboard — the script ships NO company-specific values, so it works in isolation for any workspace. When running the skill, read the workspace brand-context.md (if one exists) and populate this from it; if there is no brand-context.md, omit the block entirely.",
    "_placeholders": "The values below are FAKE examples showing the format only. NEVER copy them into a real payload — every real value must come from the workspace's own brand-context.md.",
    "bg": "#111111",
    "panel": "#1a1a1a",
    "panel2": "#222222",
    "border": "rgba(255,255,255,0.10)",
    "text": "#eeeeee",
    "muted": "rgba(238,238,238,0.66)",
    "accent": "#123456",
    "gradient": "linear-gradient(90deg, #123456 0%, #654321 100%)",
    "wildcard": "#345678",
    "pro": "#7ee787",
    "con": "#ff8787",
    "warmup": "rgba(238,238,238,0.45)",
    "font_body": "Example Font Name",
    "fonts_url": "https://fonts.googleapis.com/css2?family=Example+Font+Name&display=swap",
    "footer_tagline": "Your brand tagline here"
  }
}

All top-level fields except `brand` are required. `context.constraints` and
`context.already_tried` may be empty lists. `vantage` on an idea is optional but
recommended. `brand` is optional and brand-agnostic — see the note inside it.
"""

from __future__ import annotations

import html
import json
import sys
from pathlib import Path


# Neutral, company-agnostic defaults. NOTHING here is tied to any one brand —
# a workspace with no brand-context.md renders with exactly this theme.
BRAND_DEFAULTS = {
    "bg": "#0f1115",
    "panel": "#171a21",
    "panel2": "#1e222b",
    "border": "#2a2f3a",
    "text": "#e8eaee",
    "muted": "#9aa3b2",
    "accent": "#ffb347",
    "gradient": "",          # empty -> headings use the solid accent, no gradient
    "wildcard": "#c792ea",
    "pro": "#7ee787",
    "con": "#ff8787",
    "warmup": "#6b7280",
    "font_body": "",         # empty -> system font stack
    "fonts_url": "",         # empty -> no <link> injected
    "footer_tagline": "",    # empty -> footer shows the base line only
}

SYSTEM_FONT_STACK = '-apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Roboto, sans-serif'


# Everything below :root references CSS variables only, so the theme is driven
# entirely by the :root block that build_css() prepends.
CSS_BODY = """
* { box-sizing: border-box; }
html, body {
  margin: 0;
  padding: 0;
  background: var(--bg);
  color: var(--text);
  font-family: var(--font-body);
  line-height: 1.5;
  font-size: 15px;
}
.wrap {
  max-width: 1100px;
  margin: 0 auto;
  padding: 40px 28px 80px;
}
header {
  border-bottom: 1px solid var(--border);
  padding-bottom: 24px;
  margin-bottom: 32px;
}
.eyebrow {
  color: var(--accent);
  text-transform: uppercase;
  letter-spacing: 0.12em;
  font-size: 12px;
  font-weight: 700;
}
h1 {
  font-size: 30px;
  margin: 6px 0 14px;
  line-height: 1.2;
}
.problem {
  color: var(--muted);
  font-size: 16px;
  max-width: 720px;
}
section {
  margin-top: 40px;
}
section h2 {
  font-size: 13px;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  color: var(--muted);
  margin: 0 0 14px;
  font-weight: 600;
}
.context-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
}
.context-card {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 16px 18px;
}
.context-card h3 {
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--muted);
  margin: 0 0 8px;
  font-weight: 600;
}
.context-card ul { margin: 0; padding-left: 18px; }
.context-card li { margin: 3px 0; }

.hmw-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.hmw {
  background: var(--panel);
  border: 1px solid var(--border);
  border-left: 3px solid var(--accent);
  padding: 12px 16px;
  border-radius: 6px;
  font-size: 15px;
}

.warmup {
  background: var(--panel);
  border: 1px dashed var(--warmup);
  color: var(--muted);
  padding: 14px 18px;
  border-radius: 8px;
  font-style: italic;
}
.warmup .label {
  display: inline-block;
  font-style: normal;
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--warmup);
  margin-right: 8px;
  font-weight: 600;
}

.theme {
  margin-top: 28px;
}
.theme-name {
  font-size: 18px;
  font-weight: 700;
  color: var(--accent);
  display: inline-block;
  margin: 0 0 12px;
}
.idea-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 14px;
}
.idea {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 16px 18px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.idea-text {
  font-size: 15px;
  font-weight: 500;
}
.vantage {
  display: inline-block;
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--muted);
  background: var(--panel-2);
  padding: 3px 8px;
  border-radius: 4px;
  align-self: flex-start;
}
.proscons {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  font-size: 13px;
}
.proscons h4 {
  margin: 0 0 4px;
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
}
.pros h4 { color: var(--pro); }
.cons h4 { color: var(--con); }
.proscons ul { margin: 0; padding-left: 16px; }
.proscons li { margin: 2px 0; color: var(--muted); }

.shortlist-card, .wildcard-card {
  background: var(--panel);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 18px 20px;
  margin-top: 10px;
}
.shortlist-card {
  border-left: 3px solid var(--accent);
}
.wildcard-card {
  border-left: 3px solid var(--wildcard);
}
.shortlist-card .idea-text,
.wildcard-card .idea-text {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 6px;
}
.shortlist-card .reason,
.wildcard-card .reason {
  color: var(--muted);
  font-size: 14px;
}
.wildcard-label {
  display: inline-block;
  font-size: 11px;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  color: var(--wildcard);
  font-weight: 600;
  margin-bottom: 4px;
}

.iterate {
  margin-top: 48px;
  padding: 18px 22px;
  background: var(--panel-2);
  border: 1px solid var(--border);
  border-radius: 10px;
}
.iterate h2 {
  color: var(--accent);
  margin-top: 0;
}
.iterate ul {
  margin: 8px 0 0;
  padding-left: 18px;
  color: var(--muted);
}
.iterate li { margin: 4px 0; }
.iterate code {
  background: var(--panel);
  padding: 1px 6px;
  border-radius: 4px;
  color: var(--text);
  font-size: 13px;
}

footer {
  margin-top: 60px;
  color: var(--muted);
  font-size: 12px;
  text-align: center;
}
footer .tagline { font-style: italic; }

/* Gradient accent — applied only when the brand supplies a gradient.
   Without it, the headings fall back to the solid --accent above. */
.use-gradient .eyebrow,
.use-gradient .theme-name,
.use-gradient .iterate h2 {
  background: var(--gradient);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}
"""


def resolve_brand(data: dict) -> dict:
    brand = dict(BRAND_DEFAULTS)
    supplied = data.get("brand") or {}
    for k, v in supplied.items():
        if k in brand and isinstance(v, str) and v.strip():
            brand[k] = v.strip()
    return brand


def build_css(brand: dict) -> str:
    font_body = brand["font_body"]
    font_stack = f'"{font_body}", {SYSTEM_FONT_STACK}' if font_body else SYSTEM_FONT_STACK
    gradient = brand["gradient"] or brand["accent"]
    root = f""":root {{
  --bg: {brand['bg']};
  --panel: {brand['panel']};
  --panel-2: {brand['panel2']};
  --border: {brand['border']};
  --text: {brand['text']};
  --muted: {brand['muted']};
  --accent: {brand['accent']};
  --gradient: {gradient};
  --wildcard: {brand['wildcard']};
  --pro: {brand['pro']};
  --con: {brand['con']};
  --warmup: {brand['warmup']};
  --font-body: {font_stack};
}}"""
    return root + CSS_BODY


def esc(s: str) -> str:
    return html.escape(str(s), quote=True)


def render_list(items):
    return "".join(f"<li>{esc(x)}</li>" for x in items)


def render_idea(idea: dict) -> str:
    vantage = idea.get("vantage", "")
    vantage_html = f'<span class="vantage">{esc(vantage)}</span>' if vantage else ""
    pros_html = render_list(idea.get("pros", []))
    cons_html = render_list(idea.get("cons", []))
    return f"""
    <div class="idea">
      <div class="idea-text">{esc(idea['idea'])}</div>
      {vantage_html}
      <div class="proscons">
        <div class="pros"><h4>Pros</h4><ul>{pros_html}</ul></div>
        <div class="cons"><h4>Cons</h4><ul>{cons_html}</ul></div>
      </div>
    </div>
    """


def render_theme(theme: dict) -> str:
    ideas_html = "".join(render_idea(i) for i in theme.get("ideas", []))
    return f"""
    <div class="theme">
      <div class="theme-name">{esc(theme['name'])}</div>
      <div class="idea-grid">{ideas_html}</div>
    </div>
    """


def build_html(data: dict) -> str:
    brand = resolve_brand(data)
    css = build_css(brand)
    has_gradient = bool((data.get("brand") or {}).get("gradient"))
    html_class = ' class="use-gradient"' if has_gradient else ""

    fonts_link = (
        f'\n  <link href="{esc(brand["fonts_url"])}" rel="stylesheet">'
        if brand["fonts_url"] else ""
    )

    tagline = brand["footer_tagline"]
    footer_html = "Generated by the brainstorm skill."
    if tagline:
        footer_html += f' &middot; <span class="tagline">{esc(tagline)}</span>'

    title = esc(data.get("title", "Brainstorm"))
    problem = esc(data.get("problem", ""))
    ctx = data.get("context", {}) or {}

    what_good = esc(ctx.get("what_good_looks_like", ""))
    constraints = ctx.get("constraints", []) or []
    tried = ctx.get("already_tried", []) or []

    context_section = ""
    if what_good or constraints or tried:
        cards = []
        if what_good:
            cards.append(
                f'<div class="context-card"><h3>What good looks like</h3><p>{what_good}</p></div>'
            )
        if constraints:
            cards.append(
                f'<div class="context-card"><h3>Constraints</h3><ul>{render_list(constraints)}</ul></div>'
            )
        if tried:
            cards.append(
                f'<div class="context-card"><h3>Already tried</h3><ul>{render_list(tried)}</ul></div>'
            )
        context_section = f"""
        <section>
          <h2>Context</h2>
          <div class="context-grid">{''.join(cards)}</div>
        </section>
        """

    hmw = data.get("how_might_we", []) or []
    hmw_section = ""
    if hmw:
        hmw_items = "".join(f'<div class="hmw">{esc(h)}</div>' for h in hmw)
        hmw_section = f"""
        <section>
          <h2>How might we…</h2>
          <div class="hmw-list">{hmw_items}</div>
        </section>
        """

    warmup = data.get("warmup_obviously_wrong", "")
    warmup_section = ""
    if warmup:
        warmup_section = f"""
        <section>
          <h2>Warmup</h2>
          <div class="warmup"><span class="label">Obviously wrong</span>{esc(warmup)}</div>
        </section>
        """

    themes_html = "".join(render_theme(t) for t in data.get("themes", []))
    themes_section = f"""
    <section>
      <h2>Themes and ideas</h2>
      {themes_html}
    </section>
    """

    shortlist = data.get("shortlist", []) or []
    shortlist_cards = "".join(
        f"""
        <div class="shortlist-card">
          <div class="idea-text">{esc(s['idea'])}</div>
          <div class="reason">{esc(s.get('why_it_made_the_cut', ''))}</div>
        </div>
        """
        for s in shortlist
    )
    shortlist_section = f"""
    <section>
      <h2>Shortlist — start here</h2>
      {shortlist_cards}
    </section>
    """ if shortlist else ""

    wildcard = data.get("wildcard") or {}
    wildcard_section = ""
    if wildcard:
        wildcard_section = f"""
        <section>
          <h2>Wildcard</h2>
          <div class="wildcard-card">
            <div class="wildcard-label">The one that sounds crazy</div>
            <div class="idea-text">{esc(wildcard.get('idea',''))}</div>
            <div class="reason">{esc(wildcard.get('why_it_might_work',''))}</div>
          </div>
        </section>
        """

    iterate_section = """
    <section class="iterate">
      <h2>Iterate without restarting</h2>
      <p>Come back here and say any of these. The brainstorm will update instead of starting over.</p>
      <ul>
        <li><code>more like #3</code> — get variations on a specific idea</li>
        <li><code>weirder</code> / <code>bolder</code> — push further from the safe middle</li>
        <li><code>cheaper</code> / <code>faster</code> / <code>simpler</code> — apply a constraint to the shortlist</li>
        <li><code>combine 2 and 5</code> — produce a hybrid with its own pros/cons</li>
        <li><code>what if &lt;X&gt;</code> — add a new constraint and rerun</li>
        <li><code>none of these work</code> — signal that something in the framing was off</li>
      </ul>
    </section>
    """

    return f"""<!doctype html>
<html lang="en"{html_class}>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>{fonts_link}
  <style>{css}</style>
</head>
<body>
  <div class="wrap">
    <header>
      <div class="eyebrow">Brainstorm</div>
      <h1>{title}</h1>
      <div class="problem">{problem}</div>
    </header>
    {context_section}
    {hmw_section}
    {warmup_section}
    {themes_section}
    {shortlist_section}
    {wildcard_section}
    {iterate_section}
    <footer>{footer_html}</footer>
  </div>
</body>
</html>
"""


def main() -> int:
    if len(sys.argv) != 3:
        print("Usage: python build_dashboard.py <payload.json> <output.html>", file=sys.stderr)
        return 2
    payload_path = Path(sys.argv[1])
    output_path = Path(sys.argv[2])
    data = json.loads(payload_path.read_text())
    output_path.write_text(build_html(data))
    print(f"Wrote {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
