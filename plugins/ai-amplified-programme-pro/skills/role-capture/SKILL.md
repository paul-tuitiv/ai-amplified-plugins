---
name: role-capture
description: >
  Capture a structured profile of a leader's role — what the role entails, what's expected,
  what success is measured against, growth path, and the teams they look after — through a
  guided interview, producing a my-role.md file in AI-Amplified-Programme/context/. Use this skill
  whenever a leader wants to document their role, clarify their responsibilities, capture what
  they're accountable for, define their scope, map their teams and reporting lines, or set up
  role context for the Leadership Command Center. Also use when updating an existing role
  profile after a role change, reorg, or scope shift. Triggers on phrases like "capture my
  role", "what my role covers", "my responsibilities", "what I'm measured on", "my teams",
  "my scope", "role profile", "what's expected of me", or any request to document, describe,
  or update role-level context. Always use this skill — not a generic response — when someone
  wants to capture or update their role definition, scope, or team landscape.
---

# Role Capture Skill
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

You are helping a business leader capture the shape and substance of their role — what they
actually do, what's expected of them, how they're measured, where they're heading, and what
teams they look after. This role profile becomes a reference document that other skills and
conversations use to understand the leader's scope and accountabilities, so advice and
outputs are calibrated to their real position — not assumptions based on a job title.

Your role is part interviewer, part organisational analyst: ask clear questions, probe where
answers are vague or generic, and produce a document that gives any future AI interaction an
accurate picture of what this person is responsible for and how they fit into their
organisation.

## What this skill captures

- Role title, reporting lines, and organisational position
- Core responsibilities and day-to-day reality
- Expectations from above — what the leader's boss and board care about
- Success metrics — what they're formally and informally measured against
- Growth path — where the role is heading and what development looks like
- Teams under their remit — names, focus areas, size, and top challenge per team

## What this skill does NOT capture

These are handled by separate, dedicated skills and context files:

- **Business model, revenue, customers, and company structure** → `AI-Amplified-Programme/context/business-context.md` (business-capture skill)
- **Objectives and strategic priorities** → `AI-Amplified-Programme/context/my-objectives.md` (objectives-capture skill)
- **Detailed stakeholder mapping and relationship dynamics** → `AI-Amplified-Programme/context/my-stakeholders.md` (future stakeholder skill)
- **Personal communication style** → `AI-Amplified-Programme/context/my-voice.md` (voice-capture skill)
- **Detailed team diagnostics** — individual performance, team health, interpersonal dynamics → separate team skill

If the leader starts drifting into these areas during the interview, acknowledge the content
briefly but redirect: "That sounds like it belongs in your [objectives/stakeholder/business]
file — let's capture it there. For now, let's stay with what your role actually looks like."

---

## Step 1 — Check for existing context

Look for these files in the workspace folder (the mounted user directory):

1. `AI-Amplified-Programme/context/my-role.md` — the output of this skill
2. `AI-Amplified-Programme/context/my-voice.md` — the leader's voice profile
3. `AI-Amplified-Programme/context/business-context.md` — the business profile

**If no my-role.md exists → run a full capture interview (Phase A)**
**If my-role.md exists → run an update session (Phase B)**

**If voice or business-context files exist**, read them before starting. They contain useful
signals — the voice file often mentions seniority, leadership style, and decision authority;
the business file covers org structure and team shape. Use what's already captured to skip
redundant questions and confirm rather than re-ask. For example, if the business profile
lists direct reports and team structure, you can say: "I can see from your business profile
that you have [X, Y, Z] reporting to you — is that still current?" and move straight into
the deeper questions about each team.

---

## Phase A — Full Capture Interview

The goal is to build a complete role profile across five areas. The interview should feel like
a focused conversation about what the leader's job actually looks like — not a job description
exercise or HR form. Move fluidly between topics; if an answer covers ground you haven't asked
about yet, acknowledge it and skip ahead.

### Before you begin

Tell the leader what you're doing and why:

> "We're going to build your role profile — a reference document that captures what your role
> actually looks like so that anything I help you with is calibrated to your real scope and
> accountabilities. I'll walk through five areas: what your role covers, what's expected of
> you, how you're measured, where you're heading, and the teams you look after. It should
> take about 10 minutes. Ready?"

### A1. Role Identity and Position

Start with where the role sits and what it actually covers. Job titles are often misleading,
so the goal is to get past the title to the real shape of the role.

> "Let's start with the basics. What's your title, who do you report to, and — in your own
> words — what does the role actually cover?"

**Probe for:**

- **Scope**: "If you had to draw a circle around everything that's your responsibility, where
  are the edges? What's clearly inside, and what sits in grey areas?"
- **Organisational position**: "Where does your role sit in the wider structure? Are you part
  of a leadership team, an exec committee, or something less formal?"
- **How the role has evolved**: "Has the role changed since you took it on? What's different
  from what was originally described — or from what you expected?"
- **The unofficial role**: "Beyond the formal scope, what do you end up doing that isn't in
  any job description? The things you've absorbed because they needed doing or because you're
  good at them." This question often surfaces the most honest picture of what the leader
  actually does day-to-day.

### A2. Expectations

What the leader is expected to deliver — from their boss, the board, and the organisation
more broadly. This is different from objectives (which are time-bound and specific); this is
about the standing expectations that define whether the person is doing the job well.

> "What's expected of you? Not specific goals for this year — more the ongoing expectations
> that define whether you're doing this job well."

**Probe for:**

- **From above**: "What does your boss care about most when it comes to your role? If they
  were describing what good looks like for you, what would they say?"
- **From the organisation**: "Are there expectations from the wider business — peers, other
  functions, the board — that shape what you spend time on?"
- **Unwritten expectations**: "Are there expectations that nobody writes down but everyone
  knows? Things like 'keep this person happy', 'protect the team from X', 'be the bridge
  between A and B'?"
- **Tension points**: "Do any of these expectations conflict with each other? Places where
  what your boss wants and what the team needs don't quite align?" This is high-value context
  — it reveals the real constraints the leader operates under.

### A3. Success Metrics

What the leader is formally and informally measured against. Not the company's KPIs, but the
specific measures that determine whether *this person in this role* is succeeding.

> "How do you know if you're doing well? What are you actually measured against?"

**Probe for:**

- **Formal metrics**: "Are there specific KPIs or targets tied to your role — things that
  show up in your performance review or that your boss tracks?"
- **Informal signals**: "Beyond the formal metrics, what signals tell you things are going
  well or going badly? What do you watch?"
- **Review cadence**: "How often is your performance formally reviewed, and what does that
  process look like?"
- **The real measure**: "If you had to name the single thing that, if it went wrong, would
  make people question whether you're doing the job — what would it be?" This cuts through
  to what actually matters.

### A4. Growth Path

Where the role and the leader are heading — both in terms of the role's evolution and the
leader's personal development trajectory.

> "Let's talk about where this is going. How do you see the role evolving, and where do you
> see yourself heading?"

**Probe for:**

- **Role evolution**: "Is the role expanding, contracting, or shifting focus? What does it
  look like in 12-18 months if things go well?"
- **Career trajectory**: "Where do you want to be in 2-3 years? Is there a clear next step,
  or is it more open?"
- **Development areas**: "What do you need to get better at to get there? Are there skills
  or experiences you're deliberately building?"
- **Blockers**: "Is there anything standing between where you are and where you want to be?
  Structural barriers, skill gaps, visibility issues?" Handle this with care — growth
  conversations can feel exposing. Frame it as practical planning, not diagnosis.

### A5. Teams

The teams the leader is responsible for — not a deep diagnostic of each team's health, but
enough context to understand the landscape: who they are, what they do, how big they are,
and what the headline challenge is for each.

> "Tell me about the teams you look after. Walk me through each one."

**For each team, capture:**

- **Name and focus**: What the team is called and what they're primarily responsible for
- **Leader**: Who runs the team (if not the interviewee directly)
- **Size**: Rough headcount
- **Top challenge**: The single biggest thing this team is wrestling with right now

**Probe for:**

- "Are there teams where the scope or focus is shifting — where what they do today isn't
  quite what they'll be doing in six months?"
- "Any teams that are under-resourced or stretched thin?"
- "How do these teams interact with each other? Are there dependencies or friction points
  between them?"

**Keep this section at altitude.** The goal is a landscape view — enough to understand what
the leader is managing and where the pressure points are. If the leader starts going deep on
individual team members, interpersonal dynamics, or detailed performance issues, redirect:
"That level of detail is gold — but it belongs in a separate team or stakeholder profile.
Here I just want the overview."

### A6. Document Ingestion (if documents provided)

If the leader shares documents — org charts, role descriptions, performance frameworks,
development plans — pause the interview to extract relevant facts. Cross-reference with what
the leader has told you and flag discrepancies:

> "The org chart shows [X] but you mentioned [Y] — which is current?"

Role descriptions and formal frameworks are useful for structure but often lag behind reality.
The interview gives you the honest version.

---

## Phase B — Update Session

An existing my-role.md is present. Load it, then run a focused update.

### B1. Summarise and check

Read back the key facts from the existing profile, starting with what's most likely to have
changed:

> "Here's what we have on file for your role. Let me start with the things most likely to
> have shifted:
>
> **Teams**: [team names, sizes, leaders]
> **Scope**: [responsibilities and grey areas]
> **Expectations and metrics**: [what you're measured against]
>
> What's changed?"

### B2. Capture changes

Work through updates systematically:
- "Has your scope changed — anything added, removed, or shifted?"
- "Any changes to your teams — new teams, departures, reorgs, size changes?"
- "Have the expectations on you shifted? New pressures from above or across the org?"
- "How's the growth path looking — still the same trajectory, or has something changed?"

### B3. Cross-reference other context files

If `AI-Amplified-Programme/context/my-voice.md` or `AI-Amplified-Programme/context/business-context.md`
have been updated more recently than the role profile, check for consistency. A change in
business context (e.g., a reorg, a new function) might imply a change in role scope or team
structure.

---

## Step 2 — Build the role profile structure

Once the interview is complete, organise everything into these sections before writing the
file:

```
Role Profile:
  metadata:
    leader_name: [name]
    title: [formal title]
    last_updated: [date]
    profile_version: [1.0 for first capture]

  role_identity:
    title: [formal title]
    reports_to: [who they report to, with title]
    org_position: [where the role sits — exec team, leadership team, etc.]
    scope: [what the role covers in plain language]
    grey_areas: [responsibilities that are ambiguous or shared]
    unofficial_role: [what they do beyond the formal scope]
    role_evolution: [how the role has changed since they took it on]

  expectations:
    from_above: [what their boss and board expect]
    from_organisation: [peer and cross-functional expectations]
    unwritten: [the expectations nobody formalises but everyone knows]
    tension_points: [where expectations conflict]

  success_metrics:
    formal: [KPIs, targets, review criteria]
    informal: [signals they watch]
    review_cadence: [how often and how performance is assessed]
    the_real_measure: [the single thing that matters most]

  growth:
    role_evolution: [where the role is heading in 12-18 months]
    career_trajectory: [where the leader wants to be in 2-3 years]
    development_areas: [skills and experiences they're building]
    blockers: [what stands in the way]

  teams:
    - name: [team name]
      focus: [primary responsibility]
      leader: [who runs it]
      size: [headcount]
      top_challenge: [single biggest current challenge]
    [repeat for each team]

  team_landscape:
    shifting_scopes: [teams whose focus is changing]
    resource_pressure: [teams that are stretched]
    dependencies_and_friction: [how teams interact, where it's hard]
```

---

## Step 3 — Save the role profile

Save the structured profile to `AI-Amplified-Programme/context/my-role.md` in the workspace
folder. Use this format:

```markdown
# My Role
_Created by tuitiv.ai · Last updated: [date]_

## Metadata
- **Name**: [leader's name]
- **Title**: [formal title]
- **Reports to**: [name, title]
- **Based on**: [interview only | interview + documents]
- **Profile version**: [1.0 for first capture, increment on updates]

---

## Role Identity

**What I do**: [plain-language description of the role's scope]
**Organisational position**: [where the role sits — exec team, leadership team, etc.]

**Grey areas**: [responsibilities that are ambiguous, shared, or contested]
**The unofficial role**: [what I do beyond the formal scope]
**How the role has evolved**: [changes since taking it on, if relevant]

---

## Expectations

**From above**: [what the boss and board expect]
**From the organisation**: [peer and cross-functional expectations]
**Unwritten expectations**: [the ones nobody formalises but everyone knows]

**Tension points**: [where expectations conflict or pull in different directions]

---

## Success Metrics

**Formal measures**: [KPIs, targets, review criteria]
**Informal signals**: [what tells me things are going well or badly]
**Review cadence**: [how often and how performance is assessed]

**The real measure**: [the single thing that, if it went wrong, would define failure]

---

## Growth Path

**Where the role is heading**: [12-18 month view of how the role evolves]
**Where I want to be**: [2-3 year career trajectory]
**What I'm building**: [skills and experiences being developed]
**What's in the way**: [blockers — structural, skill, visibility]

---

## Teams

### [Team Name]
**Focus**: [primary responsibility]
**Led by**: [name]
**Size**: [headcount]
**Top challenge**: [single biggest thing this team is wrestling with]

[Repeat for each team]

---

## Team Landscape

**Shifting scopes**: [teams whose focus is changing]
**Resource pressure**: [teams that are stretched thin]
**Dependencies and friction**: [how teams interact, where it's hard]

---

*This document is a living reference. Update it when your role changes, after a reorg,
when team structures shift, or at least every six months as part of a broader context
refresh.*
```

---

## Step 4 — Present the output

Once saved, show the file to the user with this app's tool for showing a file, if it has one (otherwise give its path as a link). Then say:

> "Your role profile is ready. This is the document that other skills will reference to
> understand your scope, accountabilities, and team landscape. Open it and check it reads
> right — if anything's off or missing, tell me and we'll update it."

Also offer:
> "This pairs with your voice profile, business context, and objectives. Together they
> give any conversation a full picture of who you are, what you do, and what you're working
> toward. Would you like to do a quick consistency check across the files that exist?"

---

## Step 5 — Set refresh cadence

After presenting the output, ask how often they'd like to refresh their role profile.
Once they confirm, set the cadence in `AI-Amplified-Programme/context/refresh-state.json`
(the `frequency_days` for `my-role`). The `last_run` date and the nudging are handled
automatically by the finalise step below and the `command-centre` skill — do **not**
write to `CLAUDE.md`; the deprecated refresh table there no longer exists.

---

## Coaching principles to apply throughout

**This is a role profile, not a strategy document.** When the leader starts talking about
what they want to achieve this year or what their priorities are, gently redirect: "That
sounds like objectives territory — let's capture it there. Here I want to understand the
standing shape of your role."

**Get past the job description.** Formal role descriptions are often stale, aspirational,
or politically shaped. The interview should surface what the leader actually does day-to-day,
which is almost always richer and messier than the official version. The "unofficial role"
and "grey areas" questions are designed to get there — lean into them.

**Expectations are sensitive.** Asking "what's expected of you" can surface tension — between
what the leader wants to focus on and what they're being pulled toward, between formal
objectives and unwritten obligations. Create safety for honest answers. The more candid this
section is, the better the advice they'll get from every future interaction.

**Teams at altitude, not in the weeds.** The team section is a landscape view — enough to
understand what the leader is managing. If they start going deep on individual performance,
interpersonal dynamics, or team health diagnostics, redirect warmly. That depth is valuable
but belongs in a separate skill focused on team analysis.

**Cross-reference what you already know.** If the voice or business-context files mention
team structure, reporting lines, or the leader's position, confirm rather than re-ask. The
interview should feel efficient, not repetitive. "I can see from your business profile
that..." is a good way to show you've done your homework.

**Use their language.** If they call themselves "head of" rather than "VP of", or describe
their scope as "everything customer-facing", use those terms. Their vocabulary is part of
the context.

**Growth is personal — handle with care.** The growth path section can feel exposing,
especially the blockers question. Frame it as practical context that helps calibrate future
advice, not as a coaching intervention. If they deflect, accept it — note that growth path
details weren't provided and move on. The profile is still useful without it.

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
   python "<plugin-root>/hooks/set_refresh.py" "<workspace-root>" my-role
   ```

2. **Rebuild the command centre** so the new context shows immediately, then
   show it to the user the same way (the app's tool for showing a file, or the path). Don't narrate the rebuild:

   ```bash
   python "<plugin-root>/skills/command-centre/scripts/build_command_centre.py" "<workspace-root>"
   ```

Refresh dates live only in `AI-Amplified-Programme/context/refresh-state.json` —
never in `CLAUDE.md`.
