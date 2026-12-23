---
name: idea-brain
description: >
  AI Amplified Pro: the Idea Brain, one plain markdown file of the leader's raw ideas and notes in
  their own words, for anything: content, talks, offers, products, the team, the business, life.
  Capture on the fly ("idea:", "brain:", "add to my brain", "store this idea", or a dictated thought
  with no other ask), keep longer notes from an event, a book or a meeting ("take notes", "notes from
  the conference"), search it ("what's in my brain about X", "unused ideas", "brain review"), and pull
  from it BEFORE writing content or planning a talk, offer, product, workshop or programme, so new work
  starts from the leader's own material. Lives in AI-Amplified-Programme/context/idea-brain/. No
  scripts: the file is only ever added to, never rewritten.
---

# Idea Brain
_Part of the AI Amplified Programme by [tuitiv.ai](http://tuitiv.ai) · Pro_

Leaders have ideas all week, often on their phone or by voice: something for a post, a talk, a new
offer, a change to the team, a question for the board, something for home. Without one place to put
them they get lost. The Idea Brain holds them all as raw material, in the leader's own words. Posts,
talks, papers and plans get built from it later, and anything built from their exact phrasing sounds
like them.

Write every message in the leader's spelling (`context/my-preferences.md` → `Spelling:`), and follow
`AI-Amplified-Programme/my-customisations.md` where it says anything about ideas.

## Where it lives

```
AI-Amplified-Programme/context/idea-brain/
  ideas.md        ← one block per idea, oldest at the top, newest at the bottom
  sessions/       ← longer notes: one file per event, book, course or meeting
```

Setup creates both. If `ideas.md` is missing, create it with the heading `# Idea Brain` and a blank
line, then carry on. Never create an idea file anywhere else.

**The one rule: only ever add to the end of `ideas.md`.** Never rewrite, reorder, tidy or retype the
file, and never write it back from memory or from an earlier read, because that silently loses ideas.
Add with an append (for example `cat >> ideas.md <<'EOF'` in a shell, or the app's way of appending to
a file). Changes to an idea (its status, a note, a correction) are also added to the end, as an update
block, so the history stays whole. No scripts are needed or used.

If the folder can't be reached (the computer is asleep, a phone-only chat), say so in one line and
show the blocks formatted and ready, so the leader can resend them or a later chat can file them.
Never say something is saved when it isn't.

## The idea block

```markdown
### IDEA-014 · 2026-12-21
- tags: pricing, team, offsite
- use: talk, business
- source: own thought
- status: new

The leader's words, as they said or typed them. Fix dictation errors only.
```

| Line | What goes in it |
|---|---|
| `### IDEA-NNN · date` | The next number after the highest `IDEA-` in the file (search for it; don't count blocks), three digits or more, and today's date |
| `tags` | 3 to 6 lowercase search words, including words they didn't say but would search for. **Reuse existing tags:** search the file for `- tags:` lines first and use the same word where one fits ("pricing", not "price" if "pricing" is already there) |
| `use` | What it could become, one or more of: `content`, `talk`, `offer`, `product`, `team`, `board`, `client work`, `business`, `personal`. Best guess |
| `source` | Where it came from, if they said: own thought, a call, a meeting, a client question, something they read, an event. Leave out if unknown |
| `status` | `new` when captured |
| the words | Their words in full. This is the most valuable part. Don't summarise, improve or tidy it |

Optional lines, only when they apply: `- session: sessions/2026-11-04-conference.md` (it came from
a notes session), `- related: IDEA-009` (same thread), `- not mine: from [source]; needs my own angle`
(material from someone else).

**Update block** (status changes, a note, a correction), added to the end:

```markdown
### IDEA-014 update · 2027-01-08
- status: used
- used in: Outputs/Marketing/2027-01-08-offsite-talk.html (talk)
- note: the number was 40%, not 30%
```

When reading an idea, its latest update block wins for each line it mentions.

## Mode 1: capture

Triggered by "idea:", "brain:", "add to my brain", "store this", "save this idea", or a dictated
thought with no other ask.

1. Split the message into separate ideas: one block per idea, even if they ran them together.
2. Search `ideas.md` for an idea that makes the same point. If there is one, add an update block to it
   with the new wording as a `note`, instead of a new idea, and say so.
3. Append the blocks.
4. Confirm in one line per idea, nothing more:
   `IDEA-014 saved: talk + business, "a half-day version of the offsite for the new managers"`

Don't ask questions, improve the idea, judge it or turn it into anything. Capture has to be quicker
than not bothering. They'll ask when they want something built from it.

Things to route differently:

- **A task with a deadline** ("email John on Friday") is a task, not an idea. Say so in one line and
  offer to add it with the `hyper-task` skill. If there's an idea inside it, store that here too.
- **Anything about a client, a colleague or a candidate:** use a neutral label ("a client", "a direct
  report") unless they've said the name is fine, because ideas can end up in public content.
- **Material from someone else** (a newsletter, a talk, a book): add `- not mine:` so it gets their own
  angle before use.
- **"Remember that…" about how they like things done** is a preference or a lesson, not an idea:
  offer to add it to `my-preferences.md` or `corrections.md` instead.

## Mode 2: notes

Triggered by "take notes", "notes from [event]", "I'm at a conference", "book notes", or a long paste
of notes.

1. Create one file in `sessions/`: `YYYY-MM-DD-<short-name>.md`, headed with the event, book or meeting,
   the date and who was speaking. Add the notes to it as they come, in their words. A session file is
   theirs to tidy, so this one may be edited while the session is running; once it's over, only add.
2. When they say the session is done (or at the end of the conversation), pick out the ideas worth
   keeping: the ones that are theirs or that they reacted to. Show the list in a few lines and ask
   which to keep.
3. Add one block per kept idea to `ideas.md`, with `- session: sessions/<file>` so it links back.

## Mode 3: pull

Run this before writing any post, article, script or newsletter, and before planning a talk, workshop,
offer, product, programme, team offsite or board paper, whether or not they mention the brain.

1. Search `ideas.md` for the topic: the words, tags and use (search, don't load the whole file into a
   draft). Check each match's latest update block for its status.
2. Shortlist the ideas that really fit. `new` ideas first. A `used` idea is still fair game with a new
   angle, but check where it was used so the same thing doesn't reappear in the same form.
3. Show the shortlist in a few lines (number, the point in a few words, why it fits) and say what you
   plan to build from. If there's nothing on the topic, say so and carry on. Don't pad the list.
4. Build from their words first: lift their phrasing, numbers and asides. Pair a story or proof with a
   concept where you can; that pairing is what makes work specific.
5. If the strongest idea is thin, ask one depth question (the number, what happened next, what they'd
   disagree with) and add the answer as a `note` in an update block.
6. Once they're happy with the result, add an update block to each idea used: `status: used` and
   `used in:` with the output's path. Only after approval, so abandoned drafts don't use up good ideas.

## Mode 4: look inside

- **"What's in my brain about X":** search the file; list matches with number, the point, use and
  status.
- **"Show my unused ideas":** every idea whose latest status is `new`, grouped by use.
  "Unused talk ideas" filters to one use.
- **"Park IDEA-009", "drop IDEA-009", "that's an offer idea":** add an update block; confirm in one
  line. Never remove an idea: `dropped` keeps the history.
- **"Brain review"** (also run by the monthly `context-review`, on Pro): counts by use and status, the
  five oldest unused ideas, and clusters of three or more ideas on one thread (a sign of a series, a
  talk, an offer or a change worth making). Suggest one thing to build from the strongest cluster.
  Spot near-duplicate tags ("hiring" and "recruitment") and offer to use one from now on; old blocks
  stay as they are.

## Moving from the earlier JSON brain

Some clients have `context/idea-brain.json` from before 0.14.0. Setup converts it once (Step 4c): one
block per entry in id order, `BRAIN-007` becoming `IDEA-007`, `raw` kept in full as the words, and
`tags`, `use`, `source`, `status` and `notes` carried over (notes as a `- note:` line, `used_in` as
`- used in:`). The JSON moves to `archive/`. If you find an `idea-brain.json` and no `ideas.md`, offer
to run "update my workspace" rather than converting it here.

## Writing rules

Anything written as the leader follows `my-voice.md`, `corrections.md` and the matching part of
`examples.md`, in their chosen spelling. The idea's own words are never rewritten in `ideas.md`.
