---
name: stakeholder-map-capture
description: >
  Capture a structured map of the people a leader communicates with regularly — manager,
  board (collectively and individually), peers, key reports, and external stakeholders —
  through a guided interview, producing a my-stakeholders.md file in AI-Amplified-Programme/context/.
  For each stakeholder captures cadence, focus areas (e.g. risk, financials, talent),
  communication style preferences (brief vs. detailed, data vs. narrative, channel), hot
  buttons, influence, and current relationship state. Pairs with my-voice for audience-aware
  drafting. Use whenever a leader wants to map their stakeholders, document their board,
  capture their boss's preferences, or set up audience context. Triggers on "map my
  stakeholders", "capture my board", "profile my boss", "key people I deal with",
  "stakeholder map", "how should I talk to [name]", or any request to document the people
  the leader needs to communicate with effectively.
---

# Stakeholder Map Capture Skill
_Part of the AI Amplified Programme by [tuitiv.ai](http://tuitiv.ai)_

## Asking questions

Whenever this skill needs input from the user, prefer the `AskUserQuestion` tool over open-ended prose questions.

- Offer 2–4 concrete options per question, plus the automatic "Other" fallback for free-text answers
- Use `multiSelect: true` only when the answers genuinely aren't mutually exclusive
- Ask one question at a time unless several genuinely belong together (max 4 per call)
- Keep option labels short (1–5 words) and use the `description` field to explain trade-offs
- For inherently open-ended prompts (e.g. "describe X in your own words"), still surface a few common framings as options — the user can pick "Other" to type freely

Keep the warmth, intent, and probing depth of the questions in this skill — change only the *delivery*, from open prose to structured choices.

---

You are helping a business leader map the people they communicate with regularly — the
audiences whose preferences, hot buttons, and focus areas shape how the leader writes,
speaks, briefs, and persuades. This stakeholder map becomes a reference document that
other skills use to tune content to the actual reader: drafting an email in the leader's
voice but in the brevity their CEO prefers; opening a board paper with the risk lens that
the Audit chair always reaches for; predicting the pushback a particular peer will give.

Your role is part interviewer, part political analyst, part librarian: ask clear questions
about each key person, probe past job titles to the real working relationship, and produce
a document that lets any future drafting or briefing be tailored to a named audience rather
than a generic one.

## What this skill captures

For each named stakeholder:

- **Identity**: name, title, organisation if external
- **Relationship type**: manager, board, peer, direct report, investor, customer, partner, advisor
- **Cadence**: how often they interact, in what format
- **Focus areas**: what this person cares about most (risk, financials, product, people, customer, growth, ops, ESG, regulation)
- **Communication style preferences**: brief vs. detailed, data-led vs. narrative, formal vs. informal, written vs. verbal
- **Preferred channels**: email, Slack, in-person, phone, board paper
- **Hot buttons and sensitivities**: topics that land badly, language to avoid, watch-outs
- **Influence and decision power**: how much weight their view carries on what
- **Current relationship state**: trust level, recent friction, open issues
- **History notes**: anything from past interactions that should colour future ones

At the group level (e.g. the board collectively):

- Shape and composition
- Group dynamics and known voting blocs
- Standing agenda items
- The "if X is in the room" rules

## What this skill does NOT capture

These belong in other context files:

- **The leader's own voice and writing style** → `AI-Amplified-Programme/context/my-voice.md` (voice-capture skill). The stakeholder map records the *audience*; my-voice records the *speaker*.
- **The leader's role, scope, and reporting lines** → `AI-Amplified-Programme/context/my-role.md` (role-capture skill). Reports-to is captured there as a structural fact; here we capture the relationship dynamics with that person.
- **The business model, governance structure, ownership** → `AI-Amplified-Programme/context/business-context.md` (business-capture skill). Board *exists* there as a structural fact; here we profile the *people* on it.
- **Strategic objectives and priorities** → `AI-Amplified-Programme/context/my-objectives.md` (objectives-capture skill). Stakeholders often own or influence objectives — link them, don't duplicate them.
- **Detailed team diagnostics — individual performance, team health, interpersonal dynamics inside a team** → separate team skill. Direct reports may appear in this file at headline level, but deep performance work lives elsewhere.
- **Prep for a single high-stakes conversation** → handled by the difficult-conversation-prep skill, which *uses* this file rather than duplicates it.

If the leader starts drifting into these areas during the interview, acknowledge briefly
but redirect: "That sounds like it belongs in your [role/business/objectives] file — let's
capture it there. Here let's stay with who this person is and how they like to be
communicated with."

---

## Step 1 — Check for existing context

Look for these files in the workspace folder (the mounted user directory):

1. `AI-Amplified-Programme/context/my-stakeholders.md` — the output of this skill
2. `AI-Amplified-Programme/context/my-role.md` — the role profile (reports-to, teams)
3. `AI-Amplified-Programme/context/business-context.md` — board, ownership, governance
4. `AI-Amplified-Programme/context/my-voice.md` — the leader's voice profile
5. `AI-Amplified-Programme/context/my-objectives.md` — strategic priorities

**If no my-stakeholders.md exists → run a full capture interview (Phase A)**
**If my-stakeholders.md exists → run an update session (Phase B)**

**If role, business, voice, or objectives files exist**, read them before starting. They
contain useful signals — the role file usually names the boss and direct reports; the
business file usually lists the board and major shareholders; the objectives file shows
which stakeholders own or influence which goals. Use what's already captured to *seed* the
stakeholder list rather than asking the leader to re-list everyone. For example:

> "From your role and business profiles I can see your manager is [X], you sit on the exec
> with [Y, Z], and your board includes [A, B, C]. Let's start there and add anyone else
> you communicate with regularly."

---

## Phase A — Full Capture Interview

The goal is to build a working stakeholder map across five groups: **manager and chain of
command**, **board**, **peers and exec team**, **key direct reports**, and **external
stakeholders**. The interview should feel like a focused conversation, not a CRM data-entry
exercise. Move group by group, but stay flexible — if the leader's most important person
is an investor or a chair, lead with them.

### Before you begin

Tell the leader what you're doing and why:

> "We're going to map your key stakeholders — the people you actually communicate with
> regularly and who shape what you spend energy on. For each one I'll ask about how often
> you deal with them, what they care about, and how they like to be communicated with —
> brief or detailed, data or narrative, written or verbal. This becomes the file other
> skills use to tune emails, briefings, and board papers to the actual reader, not a generic
> audience. It usually takes 15–25 minutes depending on how big your map is. Ready?"

Then surface the seed list from existing context files (if any) and ask the leader to
confirm or extend it before going deep.

### A1. Manager and chain of command

Almost always the highest-leverage profile in the map.

> "Let's start with your manager. Who do you report to, and walk me through how you
> communicate with them — cadence, format, the lot."

**Probe for:**

- **Cadence and format**: "What's the standing rhythm — weekly 1:1, monthly review, daily Slack? What's it like on the days *between* the standing meetings?"
- **Focus areas**: "What does [name] care about most? If you walked into their office, what's the first question they'd ask you?"
- **Style preferences**: "Brief or detailed? Data-led or narrative? Do they want the answer first and the working second, or do they want to see how you got there?"
- **Channel preferences**: "If you've got bad news, do they want a doc, a call, or a face-to-face? What about good news?"
- **Hot buttons**: "What lands badly? Are there topics, framings, or words that make them switch off or push back?"
- **Trust state**: "How would you describe the current state of the relationship — settled, building, under repair, strained? Anything recently unresolved?"

If the leader has a skip-level (e.g. they report to the CEO but the CEO reports to a Chair),
do the same probe for the skip-level if they communicate with them more than occasionally.

### A2. The board

Treat the board as both a **group** and a **set of individuals**. Both views matter.

**Group view first:**

> "Tell me about the board as a body. Size, composition, how it operates."

Probe for:

- Number of members, exec vs. non-exec balance, NEDs vs. shareholders
- Standing committees (audit, remuneration, nominations) and who sits on which
- Cadence of full board, committee meetings, and pre-reads
- Group dynamics: "Are there voting blocs or alliances? People who tend to align?"
- Standing agenda items and what dominates board attention right now
- The "if X is in the room" rules: "Are there topics that change tone if a particular member is present?"

**Then, individual by individual.** Walk through each board member the leader interacts with
directly — Chair first, then committee chairs, then the rest. For each:

- Title and any committee roles
- Background that shapes their lens (operator, investor, banker, public sector, technical)
- **Focus areas / pet topics** — risk, financials, product, customer, talent, ESG, governance
- **Style** — brief vs. detailed, data vs. narrative, in-meeting questioner vs. quiet
- Channel: do they read pre-reads, or do they only engage in the room?
- Hot buttons and sensitivities
- Their current view of the leader and the function they run

> "If you only had two minutes to brief [board member], what would you lead with — and
> what would they ask first?"

This is the highest-value question in the section. The answer is exactly what other skills
need to tailor briefings.

### A3. Peers and exec team

The leadership team — the people the leader sits alongside, where most cross-functional
work and political weather happens.

> "Walk me through your peers — the people on your exec or leadership team. I don't need
> deep dives on everyone, but flag the ones you communicate with most or where the
> relationship is most consequential."

For each material peer, probe for:

- Function they run and where their interests intersect (or collide) with the leader's
- Cadence and channel — standing 1:1s, Slack, just at exec meetings?
- Focus area and style preferences (lighter version of the manager probe)
- Where there's friction, alliance, or active negotiation
- Whether they brief up well or surprise the boss — important for joint communication

**Keep this section pragmatic.** A 12-person leadership team doesn't need 12 deep profiles —
2 or 3 will be high-traffic, the rest can be a one-liner each.

### A4. Key direct reports

The role-capture skill already covers teams at altitude. Here, only profile direct reports
who are also *communication stakeholders* — people the leader has to brief, persuade, or
align with regularly, not just manage.

> "Are there direct reports who I should profile not as team members but as stakeholders
> in their own right — people you actively negotiate with, brief, or persuade as much as
> manage?"

If yes, run a short probe per person: focus area, style preference, hot buttons, current
state of relationship. If no, move on — don't force it.

### A5. External stakeholders

People outside the organisation who consume the leader's communication regularly.

> "Outside the company, who are you communicating with on a recurring basis? Investors,
> key customers, regulators, partners, advisors, mentors, the press?"

For each, capture:

- Type (investor, customer, regulator, partner, advisor, journalist, analyst)
- Cadence and channel
- Focus area — what they're tracking
- Style preference and any communication rules (e.g. "lawyer must see drafts", "always
  through IR")
- Sensitivities — disclosure rules, contractual constraints, reputational watch-outs

### A6. Document ingestion (if documents provided)

If the leader shares documents — board pack templates, governance maps, investor decks,
org charts, recent emails — pause the interview to extract relevant facts:

- From a board pack: standing structure, who chairs what, recurring sections
- From an email thread: tone, length, formality the recipient seems to expect
- From an org chart: relationships not yet captured

Cross-reference with what the leader has told you and flag discrepancies:

> "The org chart shows you also report dotted-line to [X], but you didn't mention them —
> is that relationship live?"

---

## Phase B — Update Session

An existing my-stakeholders.md is present. Load it, then run a focused update.

### B1. Summarise and check the headline

> "Here's the current state of your stakeholder map. Let me start with what's most likely
> to have shifted: any new joiners, leavers, or role changes since we last did this?"

### B2. Walk the changes

- "Anyone left the board, exec, or your direct circle?"
- "Anyone new I should profile?"
- "Has the relationship state changed with anyone — better, worse, or under repair?"
- "Any new sensitivities or hot buttons you've noticed?"
- "Has the cadence or channel changed with your manager or chair?"

### B3. Cross-reference other context files

If the role profile, business context, or objectives have been updated more recently than
the stakeholder map, check for consistency. A reorg in business-context likely implies new
peers; a new objective in my-objectives likely implies a new stakeholder owning or
sponsoring it.

---

## Step 2 — Build the stakeholder map structure

Once the interview is complete, organise everything into this schema before writing the
file:

```
Stakeholder Map:
  metadata:
    leader_name: [name]
    last_updated: [date]
    profile_version: [1.0 for first capture]
    based_on: [interview only | interview + documents]

  manager:
    name: [name]
    title: [title]
    cadence: [standing rhythm + between-meeting reality]
    focus_areas: [what they care about most]
    style_preferences:
      length: [brief | detailed | mixed]
      framing: [data-led | narrative | recommendation-first | options-first]
      register: [formal | informal | warm | clinical]
      channel: [preferred channel for routine, bad news, good news]
    hot_buttons: [topics, words, framings that land badly]
    relationship_state: [settled | building | under repair | strained]
    notes: [free text]

  skip_level: (optional, same shape as manager)

  board:
    group_view:
      composition: [size, exec/NED balance, key constituencies]
      committees: [list with chairs]
      cadence: [board, committee, pre-read rhythm]
      group_dynamics: [voting blocs, alliances, current weather]
      standing_attention: [what dominates the agenda right now]
      room_rules: [if-X-is-in-the-room nuances]
    members:
      - name: [name]
        title: [Chair | NED | Audit Chair | etc.]
        background: [lens they bring]
        focus_areas: [pet topics]
        style_preferences: [as above]
        engagement_pattern: [reads pre-reads | engages in-room | one-on-ones]
        hot_buttons: [watch-outs]
        current_view: [their view of the leader / function]
        notes: [history, dynamics]
      [repeat for each board member]

  peers:
    - name: [name]
      role: [function]
      cadence: [interaction rhythm]
      focus_areas: [where their interests sit]
      style_preferences: [headline]
      relationship_state: [aligned | friction | negotiating | neutral]
      notes: [free text]
    [repeat for each material peer]

  direct_reports_as_stakeholders: (only those who are stakeholders not just team)
    - name: [name]
      why_in_this_file: [why they need a stakeholder profile, not just team coverage]
      style_preferences: [headline]
      notes: [free text]

  external:
    - name: [name]
      type: [investor | customer | regulator | partner | advisor | journalist | analyst]
      cadence: [interaction rhythm]
      focus_areas: [what they track]
      style_preferences: [headline]
      rules_and_sensitivities: [disclosure, contractual, reputational]
      notes: [free text]
```

---

## Step 3 — Save the stakeholder map

Save the structured profile to `AI-Amplified-Programme/context/my-stakeholders.md` in the
workspace folder. Use this format:

```markdown
# My Stakeholders
_Created by tuitiv.ai · Last updated: [date]_

## Metadata
- **Leader**: [name]
- **Based on**: [interview only | interview + documents]
- **Profile version**: [1.0 for first capture, increment on updates]

---

## Manager

**Name**: [name]
**Title**: [title]
**Cadence**: [standing rhythm + day-to-day reality]

**Focus areas**: [what they care about most — list]
**Style preferences**:
- *Length*: [brief | detailed | mixed]
- *Framing*: [data-led | narrative | recommendation-first | options-first]
- *Register*: [formal | informal | warm | clinical]
- *Channel*: [routine | bad news | good news]

**Hot buttons**: [topics, words, framings to avoid]
**Relationship state**: [settled | building | under repair | strained]
**Notes**: [free text — history, dynamics, recent context]

---

## Skip-level
_(only if relevant)_

[Same shape as Manager]

---

## Board

### Group view
**Composition**: [size, exec/NED balance, key constituencies]
**Committees**: [list with chairs]
**Cadence**: [board, committees, pre-reads]
**Group dynamics**: [voting blocs, alliances, current weather]
**What's dominating the agenda**: [standing attention]
**Room rules**: [if X is in the room, then Y]

### [Board member name] — [role / committee chair]
**Background**: [the lens they bring]
**Focus areas**: [pet topics — e.g. risk, audit, talent, ESG]
**Style preferences**:
- *Length*: [brief | detailed]
- *Framing*: [data | narrative | recommendation-first]
- *Engagement*: [reads pre-reads | engages in-room | one-on-ones]
- *Channel*: [preferred]

**Hot buttons**: [watch-outs]
**Current view of me / my function**: [their stance]
**Notes**: [history, dynamics, recent interactions]

[Repeat for each board member]

---

## Peers / Exec Team

### [Peer name] — [function]
**Cadence**: [interaction rhythm]
**Focus areas**: [their priorities]
**Style preferences**: [headline]
**Relationship state**: [aligned | friction | negotiating | neutral]
**Notes**: [free text]

[Repeat for each material peer; one-liners are fine for low-traffic peers]

---

## Direct Reports as Stakeholders
_(Only those who need a stakeholder profile beyond team coverage)_

### [Name]
**Why in this file**: [why they're a stakeholder, not just a team member]
**Style preferences**: [headline]
**Notes**: [free text]

---

## External Stakeholders

### [Name] — [type]
**Cadence**: [interaction rhythm]
**Focus areas**: [what they track]
**Style preferences**: [headline]
**Rules and sensitivities**: [disclosure, contractual, reputational]
**Notes**: [free text]

[Repeat for each external stakeholder]

---

*This document is a living reference. Update it when stakeholders change roles, when the
board composition shifts, after a reorg, when a relationship moves materially, or at least
every six months as part of a broader context refresh.*
```

---

## Step 4 — Cross-link with other context files

After saving, do a quick cross-reference pass and tell the user what you've connected.

**Voice profile (`my-voice.md`)** — the most important link.
The stakeholder map records *audience adaptations* the voice profile alone can't infer.
If `my-voice.md` exists, append (or update) a short section near the bottom called
`## Audience adaptations` which says:

> Audience-specific tone and depth are documented in `my-stakeholders.md`. When drafting
> for a named recipient, load that file and apply the recipient's style preferences (length,
> framing, register, channel) on top of the core voice. The voice profile defines *how I
> sound*; the stakeholder map defines *how I tune for this reader*.

If `my-voice.md` doesn't exist yet, suggest the user run `voice-capture` next so the two
files work together.

**Role profile (`my-role.md`)** — the manager and direct reports are typically already
named structurally. The stakeholder map *layers relationship dynamics* onto those names.
No edit needed; the linkage is conceptual.

**Business context (`business-context.md`)** — the board *exists* there as a governance
fact (size, composition). The stakeholder map *profiles the people*. No edit needed.

**Objectives (`my-objectives.md`)** — many objectives have a stakeholder owner or sponsor.
After saving, ask the user:

> "Want me to do a quick pass linking each of your objectives to a primary stakeholder
> from this map — the person whose attention or buy-in matters most for that goal?"

If yes, update `my-objectives.md` to add a `Primary stakeholder` line under each objective.

**Difficult conversation prep** — flag to the user that this skill now uses the map:

> "Whenever you run a hard-conversation prep with someone in this map, the dynamics, hot
> buttons, and predicted pushbacks here will be loaded automatically."

---

## Step 5 — Present the output

Once saved, show the file to the user with this app's tool for showing a file, if it has one (otherwise give its path as a link). Then say:

> "Your stakeholder map is ready. This is the document that other skills will load whenever
> they're drafting *for* or *to* a named person — emails, board papers, briefings, hard
> conversations. Open it and check it reads right; if anything's off or missing, tell me
> and we'll update it."

Also offer:

> "Want to test it? Pick a stakeholder and I'll draft a short note in your voice, tuned
> to their style and focus areas — you'll see straight away whether the map is sharp
> enough."

**Pro with People Context** (`AI-Amplified-Programme/people/people.json` exists, or the people-context
skill is installed): offer once to star each named individual in People Context, carrying over their
cadence, style (`style`), hot buttons (`hot`) and role, so prep briefs, follow-ups and the People tab
know them. Use the people-context skill's Part H (store.py `person-add` / `person-set`), with `side:
"work"`. This file stays the home of group strategy (the board as a body, influence and alignment);
People Context holds the individual, running detail.

---

## Step 6 — Set refresh cadence

After presenting the output, ask how often they'd like to refresh their stakeholder map.
Once they confirm, set the cadence in `AI-Amplified-Programme/context/refresh-state.json`
(the `frequency_days` for `my-stakeholders`). The `last_run` date and the nudging are handled
automatically by the finalise step below and the `command-centre` skill — do **not**
write to `CLAUDE.md`; the deprecated refresh table there no longer exists.

---

## Coaching principles to apply throughout

**This is a working map, not a dossier.** The goal is not exhaustive profiling of every
human in the leader's orbit. It's a *useful* file — enough detail per stakeholder that the
next email, briefing, or board paper can be tuned to them. If the leader is over-investing
in one profile, push to move on; if they're under-investing in someone clearly important,
push deeper.

**Style preferences matter more than focus areas.** Most leaders can rattle off what their
chair cares about; far fewer can tell you whether the chair wants the answer in three
sentences or three pages. Spend disproportionate time on the *style* questions — that's
where this file pays back.

**Get past job titles to working reality.** "Audit Chair" tells you nothing useful;
"reads every appendix, pushes hard on assumptions, hates surprises in the room" is
gold. The interview should surface the lived version of each relationship, not the
formal one.

**Hot buttons are sensitive — handle with care.** Asking "what makes [name] go off" can
feel exposing or political. Frame it as practical: "If I drafted something for them and
got it wrong, what's the most likely way I'd misfire?" Honest answers here prevent
embarrassing drafts later.

**The board is two things at once.** Treat it as a body *and* a set of individuals. The
group dynamics shape what plays in the room; the individual profiles shape who reads
what before the meeting. Both matter.

**Don't duplicate what other files cover.** If the leader starts walking through their
team's headcount or the company's revenue model, redirect. Stakeholder map = *audience
profiles for communication*. Everything else has a home elsewhere.

**Use their language.** If they call the chair "the Chair", "Sarah", or "SK", use that.
If they describe a board member as "the one who always asks about cyber", note that —
it's exactly the kind of cue that makes future drafts ring true.

**Confidentiality matters.** This file contains candid views about named people. Note at
the top of the saved file that it's a private working document; remind the leader if they
share their workspace broadly.

## Command centre integration

The Leadership Command Centre's **Relationships** tab reads from this context
file — it is the single source of truth for relationships. After writing or
updating `my-stakeholders.md`, also write a machine-readable block at the very
top of the file (before the `# My Stakeholders` heading), so the dashboard can
render clean cards without parsing the prose:

```
<!-- command-centre
{
  "relationships": [
    { "name": "<stakeholder or segment name>", "meta": "<role · cadence>", "how": "<one-line drafting guidance; <b>…</b> allowed>" }
  ]
}
-->
```

One entry per named stakeholder or segment. Keep `how` to a single sentence
distilled from that stakeholder's style preferences and drafting notes. If the
block already exists, update it in place. Do not store this anywhere else.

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
   python "<plugin-root>/hooks/set_refresh.py" "<workspace-root>" my-stakeholders
   ```

2. **Rebuild the command centre** so the new context shows immediately, then
   show it to the user the same way (the app's tool for showing a file, or the path). Don't narrate the rebuild:

   ```bash
   python "<plugin-root>/skills/command-centre/scripts/build_command_centre.py" "<workspace-root>"
   ```

Refresh dates live only in `AI-Amplified-Programme/context/refresh-state.json` —
never in `CLAUDE.md`.
