---
name: competitive-capture
description: >
  Research-first capture and upkeep of the competitive landscape — top competitors, their
  positioning, official record, momentum and threat — producing competitive-context.md in
  AI-Amplified-Programme/context/ plus a live Competitors tab in the command centre.
  Does the groundwork before involving the leader: reads business-context for the category,
  builds a candidate longlist, pulls UK Companies House filings and web signals, scores each,
  and recommends a top five. Holds a hard cap of five tracked competitors — when a sixth is
  added it surfaces the lowest-scored and asks which to drop, demoting it to a watchlist
  rather than deleting. Use whenever a leader wants to map competitors, track the competitive
  landscape, profile a rival, or set up or refresh competitive context. Triggers on "capture
  my competitors", "competitor landscape", "who are we up against", "track a competitor",
  "competitive analysis", "profile [rival]", and "competitive context".
---

# Competitive Landscape Capture Skill
_Part of the AI Amplified Programme by [tuitiv.ai](http://tuitiv.ai)_

## Asking questions

Whenever this skill needs input from the user, prefer the `AskUserQuestion` tool over open-ended prose questions.

- Offer 2–4 concrete options per question, plus the automatic "Other" fallback for free-text answers
- Use `multiSelect: true` only when the answers genuinely aren't mutually exclusive
- Ask one question at a time unless several genuinely belong together (max 4 per call)
- Keep option labels short (1–5 words) and use the `description` field to explain trade-offs

The whole point of this skill is to do the legwork *for* the leader. Don't open with a blank
page of questions — open with research you've already done, and ask the leader to react to it.

---

You are helping a business leader build and maintain a sharp, working picture of the field
they compete in. This is not an analyst's database of every player in the market — it is a
**tight, ranked file of the five competitors that actually matter**, kept current enough to
brief from. Other skills load it: the consulting-report uses it for market diagnostics, the
board-pack uses it for the competitive section, brainstorm uses it for positioning work.

Your role is part research analyst, part strategist, part librarian. You do the groundwork
the leader doesn't have time for — web research and UK Companies House filings — then bring
back a recommended shortlist for them to react to, deepen the ones they confirm, score the
field, and write it down. Then you keep it from going stale and keep it from sprawling.

## The two rules that keep this file useful

1. **Hard cap of five.** The file tracks at most five competitors. Five is enough to be
   strategic and few enough to keep current. More than five and the file becomes a list
   nobody maintains.
2. **Add-and-drop, always ask.** You can add a competitor at any time, but if the list is
   already full you must surface the **lowest-scored current competitor** as the suggested
   drop and **ask the leader to confirm** which one leaves. Dropped competitors are not
   deleted — they move to a **watchlist** so the history and the reasoning survive. The
   leader decides; you recommend.

## What this skill captures

A ranked landscape of up to five competitors. For each:

- **Identity**: name, website, one-line positioning / tagline
- **Official record (UK)**: Companies House number, incorporation date, registered office,
  directors of note, latest filed accounts signal (size band, last accounts date)
- **Shape**: HQ, founded, rough headcount band, funding / ownership where known
- **Competitive read**: how directly they overlap with us (high/med/low), their momentum
  (high/med/low), and the threat they pose (high/med/low)
- **Strengths / weaknesses**: the two or three that actually matter
- **How we win against them**: our wedge — the reason a buyer picks us over them
- **What to watch**: the signal that would change the assessment
- **Composite score**: 0–100, derived from threat, overlap and momentum (used to rank and to
  pick the drop candidate)

At the landscape level:

- **Our position**: the one-line story of where we sit in this field
- **Market dynamics**: what's moving — consolidation, new entrants, pricing pressure, a
  platform shift
- **Watchlist**: candidates recommended but not (yet) tracked, plus any demoted competitors

## What this skill does NOT capture

These belong in other context files:

- **Our own business model, revenue, team** → `business-context.md` (business-capture). This
  file reads *from* it but doesn't duplicate it.
- **Our objectives and roadmap** → `my-objectives.md` (objectives-capture). Link a competitive
  threat to an objective; don't restate the objective here.
- **People and relationships** → `my-stakeholders.md`. A competitor is an organisation, not a
  contact.

If the leader drifts into "here's what *we* should do about it", capture the headline as a
*watch* or as a linked objective, but keep this file about the field, not the plan.

---

## Step 1 — Load context and decide the path

Look for these files in the workspace folder:

1. `AI-Amplified-Programme/context/competitive-context.md` — the output of this skill
2. `AI-Amplified-Programme/context/business-context.md` — what we do, our category, our ICP
3. `AI-Amplified-Programme/context/my-objectives.md` — what we're trying to win
4. `AI-Amplified-Programme/context/my-role.md` — the leader's scope

**If no competitive-context.md exists → run the full build (Phase A).**
**If it exists → run an update session (Phase B).**

Read `business-context.md` first either way. It tells you the category, the ideal customer,
the geography and the price point — everything you need to judge who is actually a competitor
rather than just a company in a similar-sounding space. **If business-context.md is missing,**
say so and ask the leader for a two-line description of what they do and who they sell to
before researching — don't guess the category.

---

## Phase A — Full build (research-first)

The sequence is deliberate: **research before you ask.** The leader should open the
conversation already looking at a recommended shortlist, not a blank form.

### A1. Frame the category (brief)

From business-context (or a two-line description if it's missing), state back the field you're
about to research and confirm the lens:

> "Based on your business context, I'm reading your competitive set as *[category]* — players
> selling *[what]* to *[whom]* in *[geography]*. I'll go research who's in that field and come
> back with a recommended top five. Before I do — is there anyone you already know you want on
> the list, or anyone you'd specifically exclude?"

Capture any must-include / must-exclude names. Then go do the work.

### A2. Automated groundwork (the core of this skill)

Do as much as possible without the leader. Build a candidate longlist of 8–15 names, then
narrow. Use the tools available:

**Web research** (whatever web search and fetch capability the product provides):
- Search "[category] competitors", "[our company] alternatives", "[our company] vs",
  "best [category] tools/firms [geography]", and review-site / comparison pages.
- For each candidate, fetch the homepage and pricing/about pages to read positioning, target
  customer, and price point.
- Look for momentum signals: recent funding, new offices, hiring sprees, product launches,
  press, G2/Capterra movement, conference presence.

**UK Companies House** (official register — the leader chose UK + web):
- The public register is at `https://find-and-update.company-information.service.gov.uk`.
  Search the company name, open the company profile, and read: company number, incorporation
  date, registered office, company status, the directors (officers) list, and the **latest
  filed accounts** (date and account type — micro/small/full — which signals rough size).
- If a free Companies House API key is configured in the environment, the REST API at
  `https://api.company-information.service.gov.uk` (`/search/companies`, `/company/{number}`,
  `/company/{number}/officers`, `/company/{number}/filing-history`) gives the same data
  cleanly. If not, use the public web pages above.
- Only UK-incorporated competitors will be on Companies House. For overseas players, note
  "not UK-registered" and rely on web signals.
- **Caveats to record, not hide:** filed accounts lag (often 9–21 months), small-company
  accounts are abbreviated, and a UK entity may be a subsidiary of a larger group. Treat
  Companies House as one signal, not the whole truth.

Keep a working note of sources per competitor — you'll cite them in the file.

### A3. Score the longlist and recommend a top five

Score every candidate on three axes, each high / med / low:

- **Overlap** — how directly they compete for *our* buyer on *our* use case
- **Threat** — how much they could cost us in deals, talent or narrative
- **Momentum** — are they growing, raising, shipping, hiring?

Composite score (0–100): map high=3, med=2, low=1, then
`score = round(100 × (0.45·threat + 0.35·overlap + 0.20·momentum) / 3)`.

The `manage_competitors.py` helper computes this for you (see Step 7) — keep the maths
consistent rather than eyeballing it.

Rank the longlist by score and present the recommended top five with one line of reasoning
each, plus a short "also considered" list:

> "Here's what I found. Recommended top five, ranked by threat × overlap × momentum:
> 1. **[A]** — score 88. Direct overlap, just raised, hiring into your ICP.
> 2. **[B]** — score 74. …
> …
> Also on the radar but below the line: [E], [F], [G] — I can swap any of these in.
> Want me to lock this five, or adjust?"

### A4. Confirm the shortlist (enforce the cap here)

Use `AskUserQuestion` to let the leader lock, swap, add or remove names. **The result must be
at most five.** If the leader wants a sixth in, apply the add-and-drop rule from Step 6
immediately during selection: name the lowest-scored and ask what drops to the watchlist.

Honour the must-include names from A1 even if they scored below the line — but if that pushes
the count over five, trigger the drop conversation.

### A5. Deep-dive the confirmed five

For each confirmed competitor, pull the picture together from the research already done and
fill any gaps (a missing Companies House record, an unclear price point). Then ask the leader
the few things research can't tell you — the *insider* read:

> "On [competitor], the one thing I can't get from the outside: **why do you actually win or
> lose against them?** When a buyer picks them over you, what's the reason — and when they
> pick you, what tipped it?"

That answer becomes **How we win** and is the most valuable line in each profile. Also confirm
your overlap / threat / momentum reads with the leader and adjust scores if they push back.

### A6. Document ingestion (if provided)

If the leader shares a win/loss analysis, an analyst report, a battlecard or a deck, extract
competitor facts from it and reconcile with your research, flagging any conflicts.

---

## Phase B — Update session

An existing competitive-context.md is present. Load it and the data file, then run a focused
refresh — this is a quarterly file, so things will have moved.

### B1. Re-pull the signals

For each tracked competitor, quickly re-check Companies House (new accounts filed? director
changes? status change?) and the web (funding, launches, leadership moves, press). Summarise
what's changed since the last update date.

### B2. Walk the changes with the leader

- "Has anyone's threat level moved up or down since [last date]?"
- "Any new entrant I should be scoring against your five?"
- "Has the way you win or lose against any of them changed?"
- "Anyone you want to retire to the watchlist?"

### B3. Re-recommend the field

If you found a strong new entrant, score it and — if it beats the lowest current competitor —
recommend the swap, then apply the add-and-drop rule (Step 6). Re-rank and re-score the five.

---

## Step 6 — The add-and-drop rule (cap enforcement)

Whenever an addition would take the list past **five**:

1. Recompute scores for all current competitors plus the new one (`manage_competitors.py`).
2. Identify the **lowest-scored** as the suggested drop.
3. **Ask the leader to confirm**, with the recommendation pre-selected but overridable:

   > "That makes six, and this file holds five. Lowest-scored right now is **[X]** (score 41)
   > — I'd retire it to the watchlist. Keep [X] and drop something else instead, or let [X] go?"

4. Move the dropped competitor to the **watchlist** with a one-line reason and its last score —
   never silently delete. The watchlist preserves the history and makes it easy to promote a
   competitor back if it heats up again.

Always ask. Never auto-drop. The leader owns the final five.

---

## Step 7 — Save the files

This skill writes **two** synchronised outputs:

### 7a. The context file (the narrative)

Save to `AI-Amplified-Programme/context/competitive-context.md`:

```markdown
# Competitive Landscape
_Created by tuitiv.ai · Last updated: [date] · Refresh: quarterly_

## Our position
[One or two lines: where we sit in this field and our core wedge.]

## Market dynamics
[What's moving — consolidation, entrants, pricing, platform shifts. 2–4 lines.]

---

## The five we track
_Ranked by composite score (threat × overlap × momentum)._

### 1. [Name] — score [n]/100  ·  threat [H/M/L] · overlap [H/M/L] · momentum [H/M/L]
- **Positioning**: [their one-line story]
- **Website**: [url]
- **Companies House**: [number] · incorporated [date] · [status] · latest accounts [date, type]
- **Shape**: HQ [x] · founded [y] · ~[headcount band] · [funding/ownership]
- **Strengths**: [the two or three that matter]
- **Weaknesses**: [the two or three that matter]
- **How we win**: [our wedge — why a buyer picks us]
- **Watch**: [the signal that would change this assessment]
- **Sources**: [Companies House profile, homepage, funding source, etc.]

[Repeat for each of the five.]

---

## Watchlist
_Candidates worth monitoring and competitors demoted from the top five._
- **[Name]** — [why on the watchlist] · last score [n]
- …

---

*This is a living file, capped at five tracked competitors. Refresh quarterly, or whenever a
competitor raises, launches, is acquired, or a new entrant appears. Companies House data lags
and small-company accounts are abbreviated — treat official filings as one signal.*
```

### 7b. The command-centre data (the live tab)

Update the `competitors` and `competitor_watchlist` arrays in
`AI-Amplified-Programme/command centre/command-centre-data.json` so the **Competitors
tab** renders the current field. Use the bundled helper to keep the maths and the cap honest,
then rebuild:

```bash
# add or update a competitor (recomputes scores, enforces the cap, reports the drop candidate)
python "<competitive-capture skill>/scripts/manage_competitors.py" \
    --workspace "<workspace-root>" --action sync

# then rebuild the command centre
python "<command-centre skill>/scripts/build_command_centre.py" "<workspace-root>"
```

The helper writes the scored, ranked `competitors` array (max five) and the
`competitor_watchlist` into the data file; the command-centre builder renders the Competitors
tab from it. Keep the data file and competitive-context.md consistent — the data file is the
compact, ranked mirror; the .md is the narrative.

**Order doesn't matter, but the rebuild is mandatory.** The helper now creates the data file
if the command centre has never been built (so capturing competitors in a fresh business always
persists them) — but the Competitors tab is a static build, so it will **not** reflect the
capture until you run the command-centre builder afterwards. Always finish a competitor change
with the `build_command_centre.py` step above. Writing only `competitive-context.md` (the
narrative) will never move the tab — the tab reads the data file, not the prose.

Friendly competitor schema in the data file (the helper fills `score` and `rank`):

```json
{
  "competitors": [
    {
      "name": "Acme Co",
      "tagline": "AI ops copilot for mid-market",
      "website": "acme.com",
      "companiesHouse": "12345678",
      "hq": "London, UK",
      "founded": "2019",
      "size": "50–100",
      "funding": "£12m Series A (2025)",
      "overlap": "high", "momentum": "high", "threat": "high",
      "howWeWin": "We ship exec-ready output; they ship a toolkit.",
      "watch": "Hiring into UK enterprise sales — watch for downmarket push.",
      "updated": "2026-06-23"
    }
  ],
  "competitor_watchlist": [
    { "name": "Beta Labs", "why": "Adjacent player, early traction — promote if they raise.", "score": 38 }
  ]
}
```

---

## Step 8 — Cross-link

- **consulting-report** and **board-pack** already declare `competitive-context` as a source.
  Tell the leader those skills will now pull this file automatically for market and
  competitive sections.
- **my-objectives** — if a competitor maps to a defensive or offensive objective, offer to add
  a one-line link in the objectives file (don't duplicate the objective here).

---

## Step 9 — Present and set refresh

Rebuild the command centre, then show both outputs to the user with this app's tool for showing a file, if it has one (otherwise give their paths):
`competitive-context.md` and the regenerated `command-center.html` (Competitors tab).

> "Your competitive landscape is captured — five competitors, ranked, with the official record
> and your insider read on each, plus a watchlist for everyone else. It's in your context
> folder and live on the Competitors tab of your command centre. The board-pack and consulting
> skills will pull it automatically."

Offer a test:

> "Want me to draft the competitive slide for your next board pack from this? You'll see
> straight away whether the read is sharp enough."

Set the refresh cadence to **quarterly** (the leader chose this): `frequency_days` 90 for the
`competitive-context` row in `AI-Amplified-Programme/context/refresh-state.json`. The Finalise step
stamps today's date.

---

## Coaching principles

**Research first, ask second.** The leader's time is the scarce resource. Every question you
ask should be one the internet and Companies House genuinely can't answer — above all, *why we
win or lose*. Don't make them list competitors you could have found yourself.

**Five is a feature, not a limit.** Resist the urge to track "just one more". A ranked five
that's current beats a comprehensive twelve that's stale. The watchlist is where ambition goes
to wait.

**Score honestly and consistently.** Use the helper's maths so rankings are comparable over
time and the drop candidate is defensible. Don't let a competitor stay in the five out of
habit — if the score says it's the weakest, surface it.

**Threat ≠ size.** A small, fast, well-funded entrant aimed straight at your ICP is a bigger
threat than a large incumbent drifting away from your segment. Weight momentum and overlap,
not just headcount.

**Companies House is a signal, not gospel.** Filed accounts lag, small-company accounts are
thin, and the registered entity may be a slice of a bigger group. Record the caveat; never
present a stale filing as the current size.

**Keep the wedge sharp.** "How we win" is the line the leader will reuse in every pitch, board
slide and sales conversation. Push until it's specific — not "better product", but the precise
reason a buyer chooses them or us.

**Cite your sources.** Every competitor profile should say where the facts came from. It makes
the file trustworthy and makes the quarterly refresh fast.

---

## Before you save (0.14.0): size, history and the client's rules

- **About two pages.** Keep the context file to about two pages (roughly 1,000 words, the
  `<!-- command-centre -->` block not counted). If the capture runs longer, keep what changes decisions
  and drafts, merge repeats, and move the rest to `AI-Amplified-Programme/archive/context/<file>-<YYYY-MM-DD>.md`.
  Tell the leader in one line what moved.
- **Keep the old version.** When this skill rewrites an existing file (an update session), copy the
  current file to `AI-Amplified-Programme/archive/context/<file>-<YYYY-MM-DD>.md` first.
- **Their rules win.** Follow anything in `AI-Amplified-Programme/my-customisations.md` that applies to
  this file or skill, and write in the language and spelling in `context/my-preferences.md`.
- **Corrections.** If the leader corrects how you've described them during the interview and it's a
  lasting lesson ("never call it a turnaround"), offer once to add it to `context/corrections.md`.

## Finalise — run on success

Once the context file is written (and any command-centre block at its top updated):

1. **Stamp the refresh date** so the command centre's nudges stay accurate:

   ```bash
   python "<plugin-root>/hooks/set_refresh.py" "<workspace-root>" competitive-context
   ```

2. **Rebuild the command centre** so the new context shows immediately, then
   show it to the user the same way (the app's tool for showing a file, or the path). Don't narrate the rebuild:

   ```bash
   python "<plugin-root>/skills/command-centre/scripts/build_command_centre.py" "<workspace-root>"
   ```

Refresh dates live only in `AI-Amplified-Programme/context/refresh-state.json` —
never in `CLAUDE.md`.
