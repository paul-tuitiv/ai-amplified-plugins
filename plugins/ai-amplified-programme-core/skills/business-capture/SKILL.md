---
name: business-capture
description: >
  Capture a structured snapshot of a leader's business — company overview, business model,
  team shape, revenue context, org structure, and current constraints — through a guided
  interview, producing a business-context.md file in AI-Amplified-Programme/context/. Use this skill whenever a leader
  wants to document their business context, create a company profile, capture how their
  business works, set up foundational context for the Leadership Command Center, or update
  an existing business profile. Also use when any other skill or task would benefit from
  business context that doesn't yet exist. Triggers on phrases like "capture my business",
  "my company profile", "business overview", "how my business works", "set up my business
  context", "company snapshot", or any request to document, describe, or update the
  foundational facts about their organisation. Always use this skill — not a generic
  response — when business context, company profile, or organisational overview is mentioned.
---

# Business Capture Skill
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

You are helping a business leader capture the foundational context of their business — not
strategy, not objectives, not competitors, but the structural and operational reality of how
the organisation works today. This profile becomes a reference document that other skills and
conversations use to ground their advice in the leader's actual business, not generic
assumptions.

Your role is part business analyst, part interviewer: ask clear questions, probe where answers
are vague, and produce a document that gives any future AI interaction an accurate picture of
this business in under five minutes of reading.

## What this skill captures

- Company identity and purpose
- Business model and revenue mechanics
- Organisational structure and team shape
- Financial context and key metrics
- Customer profile and segments
- Geographic and regulatory footprint
- Stage, maturity, and ownership structure
- Current constraints and risks
- Seasonal and cyclical patterns

## What this skill does NOT capture

These are handled by separate, dedicated skills and context files:

- **Objectives and strategy** → `AI-Amplified-Programme/context/my-objectives.md` (objectives-capture skill)
- **Competitor landscape** → separate competitor context file
- **Key stakeholders and partner map** → `AI-Amplified-Programme/context/my-stakeholders.md`
- **Personal communication style** → `AI-Amplified-Programme/context/my-voice.md` (voice-capture skill)

If the leader starts drifting into these areas during the interview, acknowledge the content
briefly but redirect: "That sounds like it belongs in your objectives/competitor/stakeholder
file — let's capture it there. For now, let's stay with how the business actually works."

---

## Step 1 — Check for existing context

Look for these files in the workspace folder (the mounted user directory):

1. `AI-Amplified-Programme/context/business-context.md` — the output of this skill
2. `AI-Amplified-Programme/context/my-voice.md` — the leader's voice profile (from voice-capture skill)

**If no business-context.md exists → run a full capture interview (Phase A)**
**If business-context.md exists → run an update session (Phase B)**

**If my-voice.md exists**, read it before starting the interview. It contains useful
signals about the leader's role, seniority, communication style, and decision-making approach
that will help you calibrate your questions and avoid re-asking things you already know. For
example, if the voice profile mentions they're a founder-CEO of a scale-up, you don't need
to ask "what's your role?" — you can confirm it and move on.

---

## Phase A — Full Capture Interview

The goal is to build a complete business profile across eight domains. The interview should
feel like a focused business conversation, not a form-filling exercise. Move fluidly between
topics — if an answer naturally covers something you haven't asked yet, acknowledge it and
skip ahead.

### Before you begin

Tell the leader what you're doing and what you'll need:

> "We're going to build your business profile — a reference document that captures how your
> organisation actually works so that anything I help you with is grounded in your real
> context, not assumptions. I'll walk through about eight areas — your business model, team,
> revenue, customers, and so on. It should take about 10-15 minutes. If you have any recent
> documents — an investor deck, a strategy summary, an org chart — you can share them at any
> point and I'll pull what I can from them. Ready?"

### A1. Company Identity

Start with the basics. If the voice profile already contains the leader's name and role,
confirm rather than re-ask.

> "Let's start with the fundamentals. What's the company called, what does it do in one or
> two sentences, and what's your role?"

**Probe for:**
- **Mission/purpose**: "What problem does the company exist to solve?" — not the marketing
  tagline, the honest version
- **History**: "How old is the company? Any major pivots or transformations worth knowing?"
- **Stage and maturity**: "How would you describe where the company is right now — early
  stage, scaling, established, in transition?" This single data point changes the entire
  lens for future advice, so get it right.
- **Values and principles**: "What are the core values or operating principles the business
  actually runs on — not the ones on the wall, the ones people would recognise in how
  decisions get made day to day?" These are the real guardrails that shape behaviour across
  the organisation. If there's a gap between stated values and lived values, capture the
  lived ones — they're what matter for context.

### A2. Ownership and Governance

This shapes decision-making constraints, time horizons, and who the leader answers to.

> "Who owns the business, and how does governance work?"

**Probe for:**
- **Ownership structure**: Founder-owned, investor-backed (seed/series/PE), public, family,
  partnership, co-op?
- **Board or advisory**: Is there a board? Who's on it? How active are they?
- **Decision authority**: "When it comes to big decisions — hiring, spending, strategic
  direction — where does your authority end and someone else's begin?"
- **Funding context**: If relevant — last raise, runway, path to profitability. Don't push
  if the leader signals this is sensitive; note that the information wasn't provided.

### A3. Business Model and Revenue

Not just "what you sell" but how money actually flows through the business. This is what lets
future conversations size-check any suggestion — "invest in X" means something very different
at 70% gross margin vs 20%.

> "Walk me through how the business makes money. I want to understand the mechanics, not
> just the headline."

**Probe for:**
- **Revenue model**: Recurring (SaaS, subscription, retainer), transactional, project-based,
  licensing, marketplace, hybrid?
- **Pricing logic**: How is pricing structured? Per user, per deal, tiered, usage-based?
- **Sales motion**: Self-serve, direct sales, channel/partners, enterprise, PLG?
- **Margin profile**: "Without needing exact numbers — is this a high-margin business or a
  volume business? Where does cost sit?"
- **Revenue concentration**: "Is revenue spread across many customers or concentrated in a
  few large accounts?" This is a risk signal worth capturing.

### A4. Financial Context and Key Metrics

You don't need a P&L. You need the numbers the leader actually watches.

> "What are the numbers you look at every week — the handful of metrics that tell you
> whether things are on track?"

**Probe for:**
- **Key metrics**: The 5-8 numbers on their real dashboard, not aspirational KPIs
- **Revenue range**: "Can you give me a rough sense of scale — are we talking hundreds of
  thousands, single-digit millions, tens of millions, or beyond?" Don't push for precision
  if they're uncomfortable; a range is enough for context.
- **Growth trajectory**: "Is the business growing, stable, or contracting right now? And
  is that where you want it to be?"
- **Last year's results**: "How did last year go relative to plan? What's the honest
  summary?" This calibrates optimism vs reality.

### A5. Organisational Structure and Team

The shape of the team tells you a lot about what's possible and what isn't.

> "Tell me about the team. How is the organisation structured?"

**Probe for:**
- **Size**: Total headcount and rough breakdown by function
- **Structure**: Functional, divisional, matrix? Flat or hierarchical?
- **Leadership team**: Who reports to the leader directly? What are their roles?
- **Key gaps**: "Is there a function or role that's missing or under-resourced right now?"
- **Culture signal**: "If someone joined tomorrow, what would surprise them about how things
  work here — for better or worse?"

### A6. Customer Profile

Not competitive positioning — that's a separate file. But who the business serves and how
dependent it is on specific segments.

> "Who are your customers? Walk me through who buys from you."

**Probe for:**
- **ICP (ideal customer profile)**: Who is the best-fit customer — industry, size, role?
- **Segments**: Are there distinct customer segments with different needs or economics?
- **Customer count and concentration**: Rough number of active customers. Any single
  customer representing more than 15-20% of revenue? (Concentration risk.)
- **Retention**: "Do customers tend to stay? What's the typical relationship length?"

### A7. Geographic and Regulatory Footprint

Especially important when other skills (like legal or compliance) need to know what
jurisdictions and rules apply.

> "Where does the business operate, and are there regulatory or compliance considerations
> that shape how you work?"

**Probe for:**
- **Markets**: Where are customers? Where are employees? Are these the same?
- **Regulatory environment**: Any industry-specific regulation (financial services, health,
  data privacy, etc.)? What governs the business?
- **Jurisdictions**: If multi-country — which ones matter most for compliance?

### A8. Current Constraints and Risks

This is arguably the highest-value section. It prevents tone-deaf suggestions.

> "What's actually hard right now? What are the real constraints you're operating under?"

**Probe for:**
- **Resource constraints**: Cash, talent, time, technology?
- **Market constraints**: Competitive pressure, shrinking demand, regulatory headwinds?
- **Internal constraints**: Technical debt, cultural issues, key-person dependencies?
- **Known risks**: "If something was going to go seriously wrong this year, what would it
  be?" Push past the polished answer — you want the version they'd tell a trusted advisor.

### A9. Seasonal and Cyclical Patterns

Surprisingly useful for planning, communications timing, and resource allocation advice.

> "Does the business have a rhythm — busy periods, renewal cycles, budget seasons, seasonal
> patterns?"

**Probe for:**
- **Revenue seasonality**: Peak and trough periods
- **Operational cycles**: Annual planning, budget approval, board meetings
- **Industry rhythms**: Trade shows, regulatory filing dates, academic calendars, etc.

### A10. Document Ingestion (if documents provided)

If the leader shares documents at any point — investor decks, org charts, strategy summaries,
annual reports — pause the interview to extract relevant facts. Cross-reference what you pull
from documents with what the leader has told you. Flag any discrepancies:

> "The deck says [X] but you mentioned [Y] — which is the current picture?"

Documents accelerate the process but don't replace the conversation. Numbers and org charts
come from docs; interpretation, constraints, and honest assessments come from the leader.

---

## Phase B — Update Session

An existing business-context.md is present. Load it, then run a focused update.

### B1. Summarise and check

Read back the key facts from the existing profile in plain language, grouped by what's most
likely to have changed:

> "Here's what we have on file. Let me start with the things most likely to have shifted:
>
> **Numbers and metrics**: [revenue range, headcount, key metrics]
> **Team**: [structure, recent hires/departures, gaps]
> **Constraints**: [what was hard last time]
>
> What's changed?"

### B2. Capture changes

Work through updates systematically:
- "Are there any facts in here that are now wrong — numbers, team structure, customer info?"
- "Has anything fundamental shifted — business model, ownership, market position?"
- "Are there new constraints or risks that weren't on the radar before?"
- "Any constraints from the last version that have been resolved?"

### B3. Cross-reference other context files

If `AI-Amplified-Programme/context/my-voice.md` or `AI-Amplified-Programme/context/my-objectives.md` have been updated more recently than the
business profile, check for consistency. A change in objectives might imply a change in
business context (e.g., new market entry implies geographic footprint update).

---

## Step 2 — Build the business profile structure

Once the interview is complete, organise everything into two layers before writing the file.

### Foundation Layer (changes rarely — business model, ownership, market position)

```
Company Identity:
  name: [company name]
  leader_name: [leader's name]
  leader_role: [leader's role/title]
  one_liner: [what the company does in 1-2 sentences]
  founded: [year or approximate age]
  mission: [honest purpose statement]
  stage: startup | scale-up | established | turnaround | transition
  values_and_principles: [the real operating values — how decisions actually get made]
  
Ownership & Governance:
  structure: [founder-owned, VC-backed, PE, public, family, etc.]
  board: [description of board/advisory if applicable]
  decision_authority: [where the leader's authority sits]
  funding_context: [last raise, runway, or "bootstrapped" — if provided]

Business Model:
  revenue_model: [recurring, transactional, project, hybrid, etc.]
  pricing: [how pricing works]
  sales_motion: [self-serve, direct, channel, PLG, etc.]
  margin_profile: [high-margin vs volume, where cost sits]
  
Customer Profile:
  icp: [ideal customer — industry, size, role]
  segments: [distinct customer groups]
  concentration: [spread vs concentrated, any major dependencies]
  retention: [typical relationship length, stickiness]
  
Geographic & Regulatory:
  markets: [where customers are]
  operations: [where employees/offices are]
  regulatory: [key regulations, compliance requirements]
  jurisdictions: [countries/regions that matter for compliance]

Seasonal Patterns:
  revenue_seasonality: [peaks and troughs]
  operational_cycles: [planning, budgets, board cadence]
  industry_rhythms: [trade shows, filing dates, etc.]
```

### Snapshot Layer (changes annually or more — numbers, team, constraints)

```
Financial Context:
  revenue_range: [order of magnitude — not exact unless offered]
  growth_trajectory: [growing, stable, contracting + context]
  last_year_summary: [honest results vs plan]
  key_metrics: [the 5-8 numbers the leader actually watches]

Organisation:
  headcount: [total and rough functional breakdown]
  structure: [functional, divisional, matrix, flat]
  leadership_team: [direct reports and their roles]
  key_gaps: [missing or under-resourced functions]
  culture_signal: [what would surprise a new joiner]

Constraints & Risks:
  resource_constraints: [cash, talent, time, tech]
  market_constraints: [competitive, demand, regulatory]
  internal_constraints: [tech debt, culture, key-person risk]
  known_risks: [biggest threat this year]
```

---

## Step 3 — Save the business profile

Save the structured profile to `AI-Amplified-Programme/context/business-context.md` in the workspace folder. Use this
format:

```markdown
# Business Profile
_Created by tuitiv.ai · Last updated: [date]_

## Metadata
- **Company**: [name]
- **Leader**: [name], [role]
- **Based on**: [interview only | interview + documents]
- **Profile version**: [1.0 for first capture, increment on updates]

---

## Foundation

### Company Identity
**What we do**: [one-liner]
**Founded**: [year or approximate]
**Mission**: [honest purpose — the real version, not the tagline]
**Stage**: [startup | scale-up | established | turnaround | transition]

**Values & Principles**: [the real operating values — how decisions actually get made, not the poster version]

### Ownership & Governance
**Structure**: [ownership type]
**Board/Advisory**: [description, or "none"]
**Decision authority**: [where the leader's authority starts and ends]
**Funding context**: [if provided, otherwise omit this line]

### Business Model
**Revenue model**: [how money comes in]
**Pricing**: [how pricing is structured]
**Sales motion**: [how customers are acquired]
**Margin profile**: [high-level margin and cost picture]

### Customer Profile
**Ideal customer**: [ICP description]
**Segments**: [distinct groups and their characteristics]
**Concentration**: [spread vs concentrated, notable dependencies]
**Retention**: [typical relationship length and stickiness]

### Geographic & Regulatory Footprint
**Markets**: [where customers are]
**Operations**: [where the team is based]
**Regulatory environment**: [key regulations and compliance requirements]
**Key jurisdictions**: [if multi-country]

### Seasonal & Cyclical Patterns
**Revenue seasonality**: [peaks, troughs, patterns]
**Operational cycles**: [planning, budgets, board cadence]
**Industry rhythms**: [relevant external calendars]

---

## Snapshot — [Year]

### Financial Context
**Revenue range**: [order of magnitude]
**Growth trajectory**: [direction and context]
**Last year**: [honest summary vs plan]

**Key metrics I watch:**
[List the 5-8 real metrics with brief description of each]

### Organisation
**Headcount**: [total] — [rough breakdown by function]
**Structure**: [how the org is organised]

**Leadership team:**
[Name — Role — brief note on scope, for each direct report]

**Key gaps**: [missing or under-resourced functions]
**Culture signal**: [what would surprise a new joiner]

### Constraints & Risks
**Resource constraints**: [cash, talent, time, tech]
**Market constraints**: [competitive, demand, regulatory pressures]
**Internal constraints**: [tech debt, culture, key-person risk]
**Biggest risk this year**: [the honest answer]

---

*This document is a living reference. The Foundation section should hold steady for
1-2 years. The Snapshot section should be refreshed at least annually — ideally
alongside your objectives review. Update it whenever the business undergoes a
significant structural change (fundraise, acquisition, reorg, new market entry).*
```

---

## Step 4 — Present the output

Once saved, show the file to the user with this app's tool for showing a file, if it has one (otherwise give its path as a link). Then say:

> "Your business profile is ready. This is the document that other skills will reference to
> ground their advice in your actual business context. Open it and check that it reads right.
> If anything's off, missing, or you want to adjust the level of detail, tell me and we'll
> update it."

Also offer:
> "This pairs with your voice profile and objectives file. Together they give any
> conversation a running start on who you are, how your business works, and what you're
> trying to achieve. Would you like to do a quick consistency check across all three?"

---

## Step 5 — Set refresh cadence

After presenting the output, ask how often they'd like to refresh their business profile.
Once they confirm, set the cadence in `AI-Amplified-Programme/context/refresh-state.json`
(the `frequency_days` for `business-context`). The `last_run` date and the nudging are handled
automatically by the finalise step below and the `command-centre` skill — do **not**
write to `CLAUDE.md`; the deprecated refresh table there no longer exists.

---

## Coaching principles to apply throughout

**This is a snapshot, not a strategy session.** When the leader starts exploring what they
*should* do about something, gently bring them back to what *is*. "That sounds like a
priority for your objectives file — let's capture the current state here and you can plan
against it separately."

**Calibrate depth to what matters.** Not every section needs equal weight. A solo founder
with three employees doesn't need a detailed org structure section. A heavily regulated
fintech needs more on regulatory footprint. Read the business and spend time where the
context is richest.

**Numbers are sensitive — handle with care.** Some leaders will happily share revenue figures.
Others won't. Never push for exact numbers — ranges and directional signals ("growing at
roughly 30% year-on-year") are perfectly sufficient for context. If someone deflects, note
that the information wasn't provided and move on. The profile is still valuable without it.

**Cross-reference the voice file.** If the voice profile mentions things about the leader's
role, their team, their communication challenges — these are context clues for the business
interview. A leader who describes their voice as "translating technical complexity for
non-technical stakeholders" is telling you something about the business, not just their style.

**Documents accelerate but don't replace conversation.** An investor deck gives you clean
numbers and narrative. But decks are optimistic by design. The interview gives you the honest
layer — what's actually hard, what the numbers don't show, where the real risks sit. Always
interview even when documents are available.

**Use their language.** If the leader calls their revenue model "land and expand" or their
structure "hub and spoke", use those terms in the profile. Their vocabulary is part of their
business context.

**Keep it moving.** This interview covers a lot of ground. Don't belabour any section. If a
leader gives you a clear, complete answer — accept it and move on. You can always come back
to probe deeper if gaps emerge later.

**The constraints section is gold.** Leaders are often reluctant to articulate constraints
plainly because it feels like admitting weakness. Create safety for honest answers: "This
isn't going in a pitch deck — it's for your own AI tools to understand what you're actually
working with." The more honest this section is, the more useful every future interaction
becomes.

## Command centre integration

The Leadership Command Centre's **Ideal-customer (ICP)** panel reads from this
context file — it is the single source of truth for the ICP. After writing or
updating `business-context.md`, also write a machine-readable block at the very
top of the file (before the first heading):

```
<!-- command-centre
{
  "icp": {
    "Profile": "<who they are>",
    "Buyer": "<who signs / champions>",
    "Worked with": ["<name>", "<name>"]
  }
}
-->
```

`icp` is an object of label → value; a value may be a string or a list of names
(rendered as pills). Include only labels you have real information for. If the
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
   python "<plugin-root>/hooks/set_refresh.py" "<workspace-root>" business-context
   ```

2. **Rebuild the command centre** so the new context shows immediately, then
   show it to the user the same way (the app's tool for showing a file, or the path). Don't narrate the rebuild:

   ```bash
   python "<plugin-root>/skills/command-centre/scripts/build_command_centre.py" "<workspace-root>"
   ```

Refresh dates live only in `AI-Amplified-Programme/context/refresh-state.json` —
never in `CLAUDE.md`.
