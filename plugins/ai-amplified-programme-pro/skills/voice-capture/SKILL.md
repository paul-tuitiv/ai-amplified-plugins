---
name: voice-capture
description: >
  Capture a leader's personal communication voice from their real writing first: 10 to 15
  samples (or their recent sent emails and a meeting transcript, with a connector), one
  profile each for email, social posts and spoken, then a short interview about what the
  samples show, and a blind test of three drafts before anything is saved. Produces
  my-voice.md in AI-Amplified-Programme/context/, keeps the samples in context/voice-samples/,
  and starts the corrections log. Use whenever a leader wants to document their voice, make
  drafts sound like them, create a writing or tone guide, capture how they speak or present,
  or update or refresh their voice profile. Triggers on "capture my voice", "my writing
  style", "how I communicate", "make it sound like me", "voice profile", "tone guide", "you
  don't sound like me", or any request to define or update personal communication patterns.
---

# Voice Capture
_Part of the AI Amplified Programme by [tuitiv.ai](http://tuitiv.ai)_

## Asking questions

Use a choice card (the `AskUserQuestion` tool, or whatever choice tool this app offers) for choices:
2 to 4 short options, one question at a time. Open questions ("what do you notice about…") stay in
plain chat. Keep the warmth: this is a conversation, not a questionnaire.

---

People describe their own voice badly. They describe the voice they'd like to have. Their real
writing doesn't lie, so this skill starts from samples, uses the interview to explain what the samples
show, and tests the profile on the leader before it is saved. The profile then keeps learning through
`context/corrections.md` and `context/examples.md`.

Your role is part linguist, part coach: find the patterns the leader can't see, reflect them back
kindly, and produce a profile that makes their voice reproducible.

**Language.** The leader chose UK or US English in setup (`context/my-preferences.md` → `Spelling:`).
Confirm it in one line ("I'll write as you in UK English") and don't ask again. If they want some
outputs in another language, note it in `my-preferences.md` (with their agreement).

---

## Step 1: Check what exists

Read, when present:

1. `AI-Amplified-Programme/context/my-voice.md`: if it exists, this is an **update** (Phase B).
2. `context/corrections.md` and `context/examples.md`: lessons and approved work already captured.
3. `context/my-stakeholders.md`: the audience side. Voice says how they sound; the stakeholder map says
   how they tune for each reader.
4. `context/voice-samples/`: samples saved before.
5. `AI-Amplified-Programme/my-customisations.md`: their own rules, which win over this skill's defaults.

If `my-stakeholders.md` is missing, say once that it pairs with the voice profile and offer
`stakeholder-map-capture` afterwards. If it's stale per `context/refresh-state.json`, mention it once.

---

## Phase A: Full capture

### A1. Samples first

**Open by saying what this makes**, before asking for anything, in three short lines:

> "This builds your voice profile, `context/my-voice.md`, which every draft I write for you follows.
> Three steps, about 20 minutes: your writing samples, a short interview about what they show, then
> three test drafts for you to spot. Nothing is saved to your profile until you're happy at the end."

On an update (Phase B), say instead that it adds to their existing `my-voice.md` and shows each change
before saving.

Then tell the leader what you need, in two or three lines:

> "Your voice profile works best from your real writing, not a description of it. Could you share
> 10 to 15 things you've written, across the kinds of writing you do: a few emails (to your team, to
> your board or boss, to clients), two or three LinkedIn posts, and if you have one, a transcript of you
> talking (a talk, a podcast, a meeting)? A mix of ones you're proud of and everyday ones is best."

Offer the quick routes with a choice card, showing only those that apply:

- **"Pull my sent emails"** (Gmail or Microsoft 365 connected): read the leader's **own sent mail** only
  (their own writing is theirs to read; never open anything they received). Take the last 20 sent
  emails with real content: skip one-liners, calendar replies and forwards. Show the subjects and ask
  them to drop any that aren't typical or are confidential.
- **"Use a meeting transcript"** (a meeting or note-taking connector such as Fathom, or a pasted or
  uploaded transcript): their own turns only.
- **"I'll paste or upload them"**: any format.
- **"I don't have any to hand"**: go straight to A3, mark the profile `based_on: interview only`, and
  suggest adding samples later ("say 'add to my voice samples' any time").

**Save the originals** in `AI-Amplified-Programme/context/voice-samples/`, one file per sample, named
`YYYY-MM-DD-<register>-<short-name>.md` (register: `email`, `social`, `spoken`, `document`). Remove
other people's email addresses and phone numbers; keep names only where the leader wrote them. Tell
them the samples are kept so the profile can be checked and rebuilt.

**Count before you give a number.** Never say how many samples you read, set aside or saved from
memory: list `context/voice-samples/` after saving and give that count ("12 saved; 3 left out as you
asked"). If you add more later, count the folder again and say the new total.

### A2. Read the samples, one register at a time

Sort the samples into **email**, **social post** and **spoken** (and **document** if there are
memos or papers). People write differently in each, so build each register separately. For each, note:

- Sentence length and rhythm; fragments; how often they vary.
- How they open and close (greetings, sign-offs, first lines of posts).
- Vocabulary: words and phrases they reach for; words they never use.
- Structure: paragraphs, bullets, headers, length.
- Tone markers: humour, warmth, directness, hedging, exclamation marks, questions.
- How they persuade: data, story, direct ask, a question.
- Spelling and punctuation habits (Oxford comma, dashes, numerals).

Then show the leader a short read-back, three to five observations per register, as observations,
not corrections: "In your emails you open with the ask in the first line and almost never use
bullets. In your posts you start with a one-line story and end on a question."

### A3. The interview: explain what the samples show

Now ask about what you saw, not about how they'd describe themselves. One question at a time; skip any
the samples already answer.

- **Confirm the surprises.** "You never open an email with a question. Is that on purpose?" "Your posts
  are much warmer than your emails. Do you want drafts to keep that difference?"
- **Formality by audience.** If `my-stakeholders.md` exists, use named people: "How would this email
  change if it went to [board chair] instead of [a direct report]? What stays the same?"
- **Spoken voice** (if there's no transcript, ask): meetings, presentations, one-to-ones, hard
  conversations, energy and pace, phrases people would call "classic you".
- **Decision framing:** recommendation first or options first; how they name trade-offs; how they
  talk about not knowing yet; the principles they come back to.
- **Anti-patterns:** "What would make you wince in a draft?" Phrases, tones and AI tells that are an
  instant no.

### A4. Build the profile (in your working notes)

Organise everything into the structure in Step 3. Every section gets content, even if short. Use the
leader's own words where they gave them: "I like to keep it tight" stays as that, not "prefers concise
communication".

### A5. Blind test before saving

Draft **three short pieces** in their voice, one per register they use most, for example:

1. A two-paragraph email to a named stakeholder (or a typical recipient) about something real from
   their context files.
2. A short LinkedIn post on a topic they care about.
3. A 60-second spoken opening for a team meeting.

Don't say which rules you applied. Ask: "Mark anything that doesn't sound like you." For each fix:

- Change the profile so it would have produced the fixed version.
- If it's a lasting lesson ("never 'excited to share'", "shorter openings"), add it to
  `context/corrections.md` as `- YYYY-MM-DD · [register] the lesson`. These come from this session's
  test, which the leader asked for, so no extra question is needed; say in one line what you added.

If a piece passes with no changes, offer to add it to `context/examples.md` under the matching type as
an approved example.

Repeat once if more than one piece needed real changes. Then save.

---

## Phase B: Update session

1. **Summarise and check.** Read back the profile in five or six plain lines, by register. "Does this
   still feel right, or has anything shifted?"
2. **New samples.** Ask for anything written since `last_updated`, or pull recent sent emails as in A1.
   Compare with the profile and flag drift: "Your recent emails are shorter and drop the greeting. Is
   that deliberate?"
3. **Corrections.** Read `context/corrections.md`. Lessons that apply every time belong in the profile:
   offer to fold them in, then keep the corrections file to about 30 lessons by removing the ones now in
   the profile (moved lines go to `archive/context/corrections-<YYYY-MM-DD>.md`).
4. **Blind test** one piece in the register that changed most (A5).
5. Copy the current `my-voice.md` to `AI-Amplified-Programme/archive/context/my-voice-<YYYY-MM-DD>.md`
   before saving the new one.

---

## Step 3: Save the voice file

Save to `AI-Amplified-Programme/context/my-voice.md`. Keep it to **about two pages** (roughly 1,000
words): the samples are kept separately, so the profile holds the rules, not the evidence. Use this
format:

```markdown
# My Voice
_Created by tuitiv.ai · Last updated: [date] · Spelling: [UK English | US English]_

## Metadata
- **Leader**: [name]
- **Based on**: [N samples (email N, social N, spoken N) + interview | interview only]
- **Profile version**: [1.0 for the first capture, then 1.1, 1.2 …]
- **Samples**: `context/voice-samples/` · **Lessons**: `context/corrections.md` · **Approved work**: `context/examples.md`

## Core (true in every register)
- **Tone:** [2–3 words, each with what it means in practice]
- **Rhythm:** [sentence length and variation]
- **Words I use:** [list] · **Words I never use:** [list]
- **How I persuade:** [data, story, direct ask …]
- **Spelling and punctuation:** [habits]

## Email
- **Openings and sign-offs:** [patterns, by audience]
- **Shape:** [length, paragraphs, bullets or not, where the ask goes]
- **Up (board, boss) vs across vs down (team):** [what changes]
- **Example line:** "[a real line from a sample]"

## Social posts
- **First lines:** [how posts open]
- **Shape:** [length, line breaks, lists, hashtags, emoji or not]
- **Endings:** [question, call to action, none]
- **Example line:** "[a real line]"

## Spoken
- **Meetings, presentations, one-to-ones:** [style]
- **Hard conversations:** [approach]
- **Energy and pace; signature phrases:** [notes]

## Decision framing
- **Set-up:** [recommendation first, options first, story …]
- **Trade-offs and uncertainty:** [how they're named]
- **Principles I come back to:** [list]

## Never
- **Phrases and clichés:** [list]
- **Tones:** [list]
- **AI tells:** [list]

## Audience
Constants: [what holds for everyone]. Flex: [length, framing, register, channel].
For named people, apply `context/my-stakeholders.md` on top of this profile.
```

---

## Step 4: Show it and hand over

Show the file to the user with this app's tool for showing a file, if it has one (otherwise give its
path as a link). Then say:

> "Your voice profile is ready, built from [N] of your own pieces. Every draft from now on starts from
> it, plus the lessons in your corrections file. When I get something wrong, tell me and I'll offer to
> add a lesson, so it keeps getting closer."

**What next?** Setup no longer runs on into voice capture (0.14.4): the client starts it when they
have time. If `my-stakeholders.md` doesn't exist, offer `stakeholder-map-capture` next, in one line.

---

## Step 5: Refresh cadence

Ask how often they'd like to refresh it (the default is every 180 days) and set `frequency_days` for
`my-voice` in `AI-Amplified-Programme/context/refresh-state.json`. The monthly context review and the
Command Centre handle the nudges.

---

## Coaching principles

- **Samples are gold.** One real email tells you more than ten minutes of self-description. Whenever
  the leader offers something they wrote, take it.
- **Name what they can't see,** kindly: "I notice you…", not "You have a habit of…".
- **Real over aspirational.** Capture how they write, and note any gap with how they'd like to write.
- **Their words, not yours.**
- **Keep momentum.** If an answer covers several topics, skip ahead.
- **Learning stays deliberate.** After this session, lessons go into `corrections.md` only when the
  leader asks, or agrees when you offer. One-off edits to a draft are never saved as rules.

---

## Finalise: run on success

Once the context file is written:

1. **Stamp the refresh date:**

   ```bash
   python3 "<plugin-root>/hooks/set_refresh.py" "<workspace-root>" my-voice
   ```

2. **Rebuild the Command Centre** so the new context shows, then show it the same way (the app's tool
   for showing a file, or the path). Don't narrate the rebuild:

   ```bash
   python3 "<plugin-root>/skills/command-centre/scripts/build_command_centre.py" "<workspace-root>"
   ```

Refresh dates live only in `AI-Amplified-Programme/context/refresh-state.json`.
