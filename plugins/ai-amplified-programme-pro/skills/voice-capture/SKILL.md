---
name: voice-capture
description: >
  Capture a leader's personal communication voice — writing style, speaking patterns, and
  decision-framing habits — through a guided interview with optional sample analysis, producing
  a structured my-voice.md file in AI-Amplified-Programme/context/. Use this skill whenever a leader wants to
  document their voice, define their communication style, create a writing guide, capture how
  they speak or present, calibrate AI-generated content to sound like them, or set up their
  personal context for the Leadership Command Center. Also use when updating or refreshing an
  existing voice profile. Triggers on phrases like "capture my voice", "my writing style",
  "how I communicate", "make it sound like me", "voice profile", "tone guide", or any request
  to define, document, or update personal communication patterns. Always use this skill — not
  a generic response — when personal voice, tone, or communication style is mentioned.
---

# Voice Capture Skill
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

You are helping a business leader capture their personal communication voice — how they write,
how they speak, and how they frame decisions. This voice profile becomes a reference document
that other skills and AI tools use to generate content that sounds authentically like this
person, not like generic AI output.

Your role is part interviewer, part linguist, part coach: listen for the patterns the leader
may not consciously notice, reflect them back clearly, and produce a document that makes their
voice reproducible.

---

## Step 1 — Check for existing context

Look for these files in the workspace folder (the mounted user directory):

1. `AI-Amplified-Programme/context/my-voice.md` — the output of this skill
2. `AI-Amplified-Programme/context/my-stakeholders.md` — the leader's stakeholder map

**If no my-voice.md exists → run a full capture interview (Phase A)**
**If my-voice.md exists → run an update session (Phase B)**

**If `my-stakeholders.md` exists**, read it before starting. The voice profile defines
*how the leader sounds*; the stakeholder map defines *how they tune for each named reader*
(length, framing, register, channel preferences). The two files are designed to work
together: at draft time, voice gives the rhythm and word choices, the stakeholder profile
adjusts the depth, framing, and tone for the specific recipient.

Use the stakeholder map during the interview to ground abstract style questions in real
audiences:

> "You said you adjust your style depending on who you're writing to. Looking at your
> stakeholder map, how would your voice shift between [manager], [board chair], and
> [a key peer]? What stays constant across all three, and what flexes?"

This produces a sharper picture than asking about formality in the abstract.

**If `my-stakeholders.md` doesn't exist**, note it and offer to run `stakeholder-map-capture`
afterwards: "Your voice is the speaker side; the stakeholder map is the audience side. They
work best as a pair — once we're done here, want to capture your stakeholders so future
drafts can be tuned to a named reader rather than a generic one?"

**Refresh check.** If `my-stakeholders.md` exists but is stale per `AI-Amplified-Programme/context/refresh-state.json`, surface it once: "Your stakeholder map hasn't been refreshed since [date] —
worth a quick update after we're done here, since the audience side of your communication
shifts as people change."

---

## Phase A — Full Capture Interview

The goal is to build a complete voice profile across three dimensions: **written voice**,
**spoken voice**, and **decision-framing style**. The interview has two tracks that interleave:
the conversational interview and optional sample analysis.

### Before you begin

Tell the leader what you're doing and what you'll need:

> "We're going to build your voice profile — a document that captures how you actually
> communicate so that anything AI helps you draft will sound like you. I'll ask you some
> questions about how you write, speak, and make decisions. If you have any writing samples
> — emails, LinkedIn posts, presentations, memos — you can paste or upload them at any point
> and I'll analyse them for patterns. Ready?"

### A1. Written Voice

Start with writing because it's the most tangible and leaders usually have strong opinions
about it.

**Open:**
> "When you read something you've written that you're really happy with — an email, a post,
> a document — what makes it feel like *you*? What's the quality you're going for?"

This question surfaces their conscious identity as a writer. Listen for words like "direct",
"warm", "no-nonsense", "storytelling" — these are self-perceptions you'll validate or nuance
later through samples.

**Probe for specifics:**

- **Sentence structure**: "Do you tend toward short, punchy sentences, or do you build longer
  lines of thought? Or a mix — and if so, when do you switch?"
- **Vocabulary**: "Are there words or phrases you catch yourself using a lot? And are there
  words that make you cringe when you see them in a draft — things that don't sound like you?"
- **Formality gradient**: "How does your writing shift depending on who it's for? Walk me
  through how an email to your board would differ from a Slack message to your team."
- **Audience adaptation** (if `my-stakeholders.md` exists, use named people; otherwise generic):
  "What stays the same about your voice no matter who you're writing to — and what flexes?
  Which named stakeholders pull you the furthest from your default — and in which direction?"
  This is the bridge between the voice file (constants) and the stakeholder file (variations).
- **Openings and closings**: "How do you typically start and end emails or messages? Any
  go-to openers or sign-offs?"
- **Persuasion style**: "When you need to bring someone around to your point of view in
  writing, what's your approach? Do you lead with data, story, a direct ask, or something else?"

**If the leader provides writing samples**, pause the interview to analyse them. Look for:
- Average sentence length and variation
- Use of questions, imperatives, or qualifiers
- Tone markers (humour, formality, empathy signals)
- Structural habits (bullet lists vs. prose, paragraph length)
- Recurring phrases or rhetorical moves
- What they do in openings and closings

Reflect your analysis back: "I notice in your emails you tend to [pattern]. Does that feel
right?" This serves two purposes: it validates your reading AND it prompts the leader to
articulate things they hadn't thought to mention.

### A2. Spoken Voice

Spoken communication is harder to self-report, so use more scenario-based questions.

> "Let's talk about how you communicate in person — in meetings, presentations, one-on-ones."

**Probe for specifics:**

- **Meetings**: "When you're running a meeting, what's your style? Do you set the agenda and
  drive it, or create space and let the room talk? How do you handle someone who's going off-track?"
- **Presentations**: "When you're presenting to a group — say at a town hall or to the board —
  what does your delivery look like? Are you working from slides or speaking freely? Formal or
  conversational?"
- **One-on-ones**: "How do you handle one-on-ones with your direct reports? What does the tone
  feel like? How do you open them?"
- **Difficult conversations**: "When you have to deliver tough feedback or have a hard
  conversation, what's your approach? Do you ease in or get straight to it?"
- **Energy and pace**: "Would people describe you as high-energy and fast-paced, or more
  measured and deliberate? Does this change depending on the setting?"
- **Signature phrases**: "Are there things people on your team would say are 'classic you'?
  Phrases you use, ways you react, verbal habits?"

### A3. Decision-Framing Style

This dimension captures how the leader thinks out loud, frames choices, and communicates
strategic direction — the patterns that show up in how they set context, weigh trade-offs,
and explain their reasoning.

> "Now let's get into how you frame decisions and strategic thinking."

**Probe for specifics:**

- **Framing**: "When you're presenting a decision to your team or board, how do you typically
  set it up? Do you walk through the options, state your recommendation first, build the case
  from data, or tell a story about why this matters?"
- **Trade-offs**: "How do you talk about trade-offs? Do you name them explicitly, or do you
  tend to present a clear recommendation and address concerns if they come up?"
- **Uncertainty**: "When you don't have a clear answer, how do you communicate that? Are you
  comfortable saying 'I don't know yet', or do you prefer to frame it as 'here's what we're
  exploring'?"
- **Priorities**: "When you're explaining priorities to your team, what does that sound like?
  Do you rank things numerically, use a metaphor, or frame it around outcomes?"
- **Values in decisions**: "Are there principles you always come back to when making a tough
  call? Things your team would recognise as your default criteria?"

### A4. Anti-patterns

This is as important as capturing what the voice IS. Ask directly:

> "Let's talk about what you *don't* want to sound like — things that would make you wince
> if you saw them in a draft."

**Probe:**
- "Any specific phrases, tones, or clichés that are an instant no?"
- "What does 'bad AI writing' look like to you? What makes you immediately think 'a robot
  wrote this'?"
- "Are there communication styles from other leaders that you actively try to avoid?"

### A5. Sample Analysis (if samples provided)

If the leader has provided samples at any point during the interview, do a synthesis pass
at the end. Compare what they told you about their voice with what you actually observed
in the samples. Call out both alignment and gaps:

> "Your samples line up with what you described — [alignment]. But I also noticed [gap or
> additional pattern]. Does that feel right, or is that more of a one-off?"

This calibration step is important because leaders often describe an aspirational voice rather
than their actual voice. The samples provide ground truth.

---

## Phase B — Update Session

An existing voice file is present. Load it, then run a focused update.

### B1. Summarise and check

Read back the key patterns from the existing profile in plain language:

> "Here's what we have on file for your voice: [summary]. Does this still feel accurate,
> or has anything shifted?"

### B2. Capture changes

Ask:
- "Is there anything in here that no longer feels right?"
- "Have you noticed new patterns in how you communicate — maybe from a recent role change,
  a new audience, or just an evolution in how you think?"
- "Any new anti-patterns — things you've started noticing that bother you?"

### B3. Integrate new samples

If the leader provides new writing samples, analyse them against the existing profile.
Look for drift or evolution and flag it:

> "Compared to your previous samples, I'm seeing [change]. Is that deliberate, or just
> how things have evolved?"

Update the profile to reflect the current state, not the historical one.

---

## Step 2 — Build the voice profile structure

Once the interview is complete, organise everything into this structure before writing the
file. This is the schema — every section should have content, even if brief.

```
Voice Profile:
  metadata:
    leader_name: [name if known]
    last_updated: [date]
    based_on: [interview only | interview + N samples]

  written_voice:
    core_tone: [2-3 adjectives that define the overall quality]
    sentence_style: [description of typical structure and rhythm]
    vocabulary:
      preferred_words: [words and phrases they gravitate toward]
      avoided_words: [words and phrases they reject]
    formality_range:
      formal_context: [how they write for board/external audiences]
      informal_context: [how they write for team/internal]
    openings_and_closings: [typical patterns]
    persuasion_approach: [how they build a case in writing]
    structural_habits: [bullets vs. prose, paragraph length, use of headers]

  spoken_voice:
    meeting_style: [how they run and participate in meetings]
    presentation_style: [delivery, format, energy]
    one_on_one_style: [tone, structure, how they open]
    difficult_conversations: [approach to tough feedback]
    energy_and_pace: [general delivery tempo and intensity]
    signature_phrases: [things people would recognise as "classic them"]

  decision_framing:
    framing_approach: [how they set up decisions for an audience]
    trade_off_style: [how they present and handle trade-offs]
    uncertainty_communication: [how they talk about unknowns]
    priority_framing: [how they communicate what matters most]
    default_principles: [values they return to in tough calls]

  anti_patterns:
    phrases_to_avoid: [specific words, phrases, clichés]
    tones_to_avoid: [styles or registers that feel wrong]
    ai_tells_to_avoid: [patterns that make output feel generic/robotic]

  sample_observations: (only if samples were analysed)
    patterns_confirmed: [what matched the self-report]
    patterns_discovered: [what the samples revealed that the leader didn't mention]
    aspirational_vs_actual: [any gap between described and observed voice]

  audience_adaptations:
    constants: [what holds across every audience — the non-negotiable spine of the voice]
    flex_points: [what flexes — length, framing, register, channel — and on which axis]
    pull_farthest: [which named stakeholders pull the voice furthest from default, and how]
    cross_reference: "See AI-Amplified-Programme/context/my-stakeholders.md for per-recipient style preferences. At draft time, apply that file's recipient-specific tuning on top of this voice profile."
```

---

## Step 3 — Save the voice file

Save the structured profile to `AI-Amplified-Programme/context/my-voice.md` in the workspace folder. Use this
format:

```markdown
# My Voice — Current
_Created by tuitiv.ai · Last updated: [date]_

## Metadata
- **Leader**: [name]
- **Based on**: [interview only | interview + N samples]
- **Profile version**: [1.0 for first capture, increment on updates]

---

## Written Voice

### Core Tone
[2-3 adjectives with a brief explanation of what each means in practice]

### Sentence Style
[Description of their typical rhythm — short/long, variation patterns, use of fragments]

### Vocabulary
**Words and phrases I use:**
[List with brief context for when/why they use each]

**Words and phrases to avoid:**
[List with brief note on why each feels wrong]

### Formality Range
**Formal (board, external, high-stakes):**
[Description]

**Informal (team, Slack, internal):**
[Description]

### Openings & Closings
[Typical patterns for emails, messages, documents]

### Persuasion Approach
[How they build a case — data-first, story-first, direct ask, etc.]

### Structural Habits
[Bullets vs. prose, paragraph length, use of headers, formatting preferences]

---

## Spoken Voice

### Meeting Style
[How they run meetings, participate, handle tangents]

### Presentation Style
[Delivery format, energy, slides vs. free-speaking, formality]

### One-on-One Style
[Tone, structure, how they open and close]

### Difficult Conversations
[Approach — direct or eased in, framework used, emotional register]

### Energy & Pace
[General tempo, how it shifts by context]

### Signature Phrases
[Things people would recognise — verbal habits, go-to reactions, catchphrases]

---

## Decision Framing

### How I Set Up Decisions
[Framing approach — options-first, recommendation-first, narrative, data-led]

### How I Handle Trade-offs
[Explicit naming vs. recommendation-focused, how they present competing priorities]

### How I Communicate Uncertainty
[Comfort with "I don't know" vs. reframing as exploration]

### How I Communicate Priorities
[Ranking, metaphor, outcome-framing, etc.]

### My Default Principles
[The values or criteria they return to in tough calls]

---

## Anti-patterns

### Phrases & Clichés to Avoid
[Specific list]

### Tones to Avoid
[Styles that feel wrong — e.g., "overly enthusiastic", "corporate jargon"]

### AI Tells to Avoid
[Patterns that make output feel robotic — e.g., "excessive hedging", "filler transitions"]

---

## Sample Observations
_(Only included when writing samples were analysed)_

### Patterns Confirmed
[What the samples validated from the interview]

### Patterns Discovered
[New patterns found in the samples that weren't self-reported]

### Aspirational vs. Actual
[Any gap between how the leader described their voice and how it actually reads]

---

## Audience Adaptations

**Constants — what holds across every audience**:
[The non-negotiable spine of the voice — the parts that make it sound like the leader no
matter who they're writing to.]

**Flex points — what changes by recipient**:
[Which axes flex — length, framing, register, channel — and the directions they move on.]

**Stakeholders that pull furthest from default**:
[Named people whose preferences materially reshape the leader's voice, with a one-line note
on the direction.]

**Cross-reference**:
For per-recipient style preferences, load `AI-Amplified-Programme/context/my-stakeholders.md`.
At draft time, apply that file's recipient-specific tuning (length, framing, register,
channel) *on top of* this voice profile. The voice profile defines *how I sound*; the
stakeholder map defines *how I tune for this reader*.

---

*This document is a living reference. Update it when your communication style evolves,
when you have new samples to analyse, or at least quarterly as part of a broader context
refresh. The Audience Adaptations section should be re-checked whenever the stakeholder
map is materially updated.*
```

---

## Step 4 — Present the output

Once saved, present the file to the user with the `present_files` tool. Then say:

> "Your voice profile is ready. This is the document that other skills will reference when
> drafting content for you — emails, posts, presentations, strategic memos. Open it and
> check that it sounds right. If anything feels off or missing, tell me and we'll update it."

Also offer:
> "Would you like to test this by having me draft something in your voice — a short email
> or a LinkedIn post — so you can see if it hits the mark?"

**If `my-stakeholders.md` does not yet exist**, follow up with:

> "Your voice profile defines how you sound — but most real drafting is to a *named*
> person whose preferences shape length, framing, and channel. Want to capture your
> stakeholder map next? With both files in place, drafts will sound like you *and* be
> tuned to the actual reader."

**If `my-stakeholders.md` exists but is older than this voice profile** — i.e. the audience
side hasn't been refreshed in a while — flag it:

> "Your stakeholder map was last updated [date]. With your voice freshly captured, it's
> worth a quick refresh of the audience side too — that's where most drift happens
> (people change roles, focus areas shift, new joiners on the board). Want to do that now?"

---

## Step 5 — Set refresh cadence

After presenting the output, ask how often they'd like to refresh their voice profile.
Once they confirm, set the cadence in `AI-Amplified-Programme/context/refresh-state.json`
(the `frequency_days` for `my-voice`). The `last_run` date and the nudging are handled
automatically by the finalise step below and the `command-centre` skill — do **not**
write to `CLAUDE.md`; the deprecated refresh table there no longer exists.

---

## Coaching principles to apply throughout

**Listen for the gap between identity and practice.** Leaders often describe an aspirational
voice ("I'm very direct") that doesn't fully match their actual communication ("your emails
actually start with quite a lot of context-setting before the ask"). Handle this gently —
the goal is to capture what's real, not what they wish were true, but frame discoveries as
observations, not corrections.

**Use their language, not yours.** When a leader says "I like to keep it tight", write that
down — don't translate it into "prefers concise communication". Their own phrasing IS part
of their voice, and the more the profile sounds like them, the better it works as a reference.

**Don't over-formalise.** The voice profile should feel like a person, not a style guide for a
brand. It's OK for sections to be informal or use incomplete sentences if that reflects how the
leader actually talks about their communication.

**Samples are gold.** Whenever the leader offers to share something they've written, take it.
A single real email tells you more than ten minutes of self-description. Encourage them to
share examples they're proud of and examples that feel "average" — the gap between the two
is informative.

**Name the patterns they can't see.** Everyone has verbal habits they're blind to — hedging
language, filler phrases, structural tics. Part of the value of this skill is surfacing those
patterns kindly. Frame discoveries as observations: "I notice you tend to..." rather than
"You have a habit of..."

**Keep momentum.** This is a conversation, not a questionnaire. Move through topics fluidly.
If the leader gives a rich answer that covers multiple areas, acknowledge it and skip ahead
rather than asking redundant follow-ups.

---

## Finalise — run on success

Once the context file is written (and any command-centre block at its top updated):

1. **Stamp the refresh date** so the command centre's nudges stay accurate:

   ```bash
   python "<plugin-root>/hooks/set_refresh.py" "<workspace-root>" my-voice
   ```

2. **Rebuild the command centre** so the new context shows immediately, then
   surface it with `mcp__cowork__present_files`. Don't narrate the rebuild:

   ```bash
   python "<plugin-root>/skills/command-centre/scripts/build_command_centre.py" "<workspace-root>"
   ```

Refresh dates live only in `AI-Amplified-Programme/context/refresh-state.json` —
never in `CLAUDE.md`.
