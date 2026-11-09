---
name: brainstorm
description: >-
  Structured, multi-stage problem-space exploration with diverge-then-converge phases, multi-vantage ideation, and anti-mode-collapse forcing functions. Use ONLY when the user explicitly asks to brainstorm or signals a wide ideation session, AND after confirming in Stage 0. Strong triggers (still confirm) — "brainstorm with me", "let's brainstorm", "run a brainstorm on", "I need a brainstorm", "help me generate ideas", "I'm stuck and need ideas for", "let's explore options for X". Soft signals (do NOT auto-trigger — answer the question first, then offer the skill) — "what should I do about", "any ideas on", "thoughts on", "how could I", "how might we", "I'm wrestling with", "not sure how to approach". Do NOT use for quick feedback, opinions, recommendations, factual lookups, summaries, drafting, code implementation of a known solution, or executing a decision already made. When the user wants quick feedback or a direct answer, give them that — do not push them into a structured brainstorm loop.
---

# Brainstorm
_Part of the AI Amplified Programme by [tuitiv.ai](http://tuitiv.ai)_

## Asking questions

When this skill needs *setup or scope* decisions from the user — clarifying the problem, picking a vantage to explore, choosing converge criteria — use the `AskUserQuestion` tool with 2–4 concrete options. It makes those moments cleaner and more user-friendly.

Do **not** use `AskUserQuestion` for ideation prompts themselves. Open-ended generation, the "tell me more" probes, and the diverge-stage forcing functions all rely on free-form input — boxing them into multiple choice would blunt the skill.

---

## Why this skill exists

Most AI brainstorming collapses into the same failure mode: five "balanced" ideas that all feel like the same idea in different costumes, hedged to death, impossible to act on. That is not brainstorming, it is wallpaper. This skill exists to fight that failure mode on purpose — by separating diverge from converge, by forcing the model out of its averaging instincts, and by leaving the user with something concrete they can actually do.

A good brainstorm session should feel like the user *gained optionality*. They should finish with ideas they would not have produced alone, including at least one that genuinely surprises them, and a clear sense of which ones are worth their next hour.

## The loop

There are six stages. Announce which stage you are in — not pedantically, but clearly enough that the user always knows whether you are still generating or starting to judge.

0. **Confirm** — check the user actually wants to run a structured brainstorm
1. **Clarify** — 2 or 3 sharp questions, never more
2. **Diverge** — generate wide, with forcing functions
3. **Converge** — group, pressure-test, shortlist
4. **Deliver** — render an HTML dashboard
5. **Iterate** — respond to follow-ups without restarting

## Stage 0 — Confirm

Before doing anything else, confirm the user actually wants the full structured brainstorm. This skill is a multi-stage process that ends with an HTML dashboard — it takes time, and it is overkill for quick-feedback or single-answer requests.

Use `AskUserQuestion` with options along the lines of:

- **Run the full brainstorm** — diverge wide, converge to a shortlist, deliver an HTML dashboard. (10–20 min of conversation.)
- **Just give me quick options** — a short list of 4–6 ideas in chat, no structured loop, no dashboard.
- **Actually I just want a direct answer / opinion** — skip the ideation framework, just respond to the question.

**Skip Stage 0 only when** the user has been unambiguous — they used a strong trigger phrase like "let's run a brainstorm on X" or "I want to brainstorm Y", and the request is clearly scoped. In that case, say one line acknowledging you're entering the brainstorm flow ("Running the full brainstorm — starting with a couple of clarifying questions.") and move to Stage 1.

If the user picks "quick options" or "direct answer", **do not silently downgrade and continue**. Exit this skill and respond in the lightweight format they chose. The brainstorm skill should never run partially.

## Stage 1 — Clarify

Ask at most three questions. Ask fewer if the prompt is already clear. The goal is not to interview the user — it is to make sure you are brainstorming on the right problem.

Good clarifying questions probe exactly these three things:

- **What "good" looks like.** What would make this brainstorm a win for them? What decision or output does it need to feed into?
- **Real constraints.** Money, time, people, political, technical, anything that would rule ideas in or out. Ask for the binding ones, not the theoretical ones.
- **What has already been tried or rejected — and why it did not stick.** This is the single highest-signal question. It prevents you from re-suggesting things the user has already dismissed.

If the original prompt already answers these, skip clarify entirely and say so: "I have enough to go on — jumping straight into ideas." Do not ask questions for their own sake. Momentum matters.

Keep the questions concrete and specific to what the user said. Never ask generic questions like "what is the goal?" or "tell me more about the context?" — those are filler and the user will lose faith.

## Stage 2 — Diverge

Open with a short mode banner so the user knows where they are:

> **Diverging — generating broadly, no judgment yet.**

Generate somewhere between 15 and 25 ideas. The exact number should match the problem, *never* default to five or ten. The count should feel earned, not templated.

While generating, use all of the following forcing functions. Do not skip any of them — they exist because each one pulls the model away from the default average in a different direction, and together they produce range.

### Forcing function 1 — The obviously wrong answer first

Before generating real ideas, write down the dumbest possible answer to the problem. The "obviously terrible" one. This matters because it breaks the pattern-matching reflex that leads to safe ideas. Include it in the output labelled clearly as the warmup — it is not a serious suggestion, it is there to clear the default path.

### Forcing function 2 — The four vantage points

Generate ideas explicitly from each of these four perspectives. Label each idea with the vantage it came from. Aim for roughly equal coverage — if three vantages produce one idea and a fourth produces ten, you are leaning on a default again.

- **The skeptic** — someone who thinks this problem is not worth solving at all, or that the framing is wrong. What would they suggest? ("Don't do this." "The real problem is actually X." "Stop optimising and remove the thing.")
- **A direct competitor** — someone trying to beat the user at this. What is the move that would embarrass the user if the competitor did it first?
- **An expert from a completely unrelated field** — a chef, a theatre director, a logistics engineer, a biologist, a hostage negotiator, a dungeon master. Pick the field that is furthest from the problem domain. Borrow their vocabulary and mental models.
- **A business executive** — pragmatic, ROI-focused, impatient. What is the move that is fastest to value, highest leverage, lowest-complexity to ship?

### Forcing function 3 — Safe / weird / terrible mix

Aim for roughly this distribution across the ideas you generate:

- ~40% **safe and credible** — things the user could reasonably do next week
- ~40% **weird but possible** — things that would require a mindset shift but are not fantasy
- ~20% **deliberately terrible or extreme** — ideas that are wrong but interesting, useful as a foil against which the good ideas sharpen

The terrible ones are not filler. They exist because the best idea often lives adjacent to them — "do the opposite of this" or "do 10% of this" is frequently the move.

### Forcing function 4 — Constraints as fuel

Apply at least two of these constraint flips while generating. They force you out of the default frame:

- What if the budget was zero?
- What if it had to be done in a week?
- What if you had unlimited capital but only one person?
- What if you were forbidden from doing the obvious thing?
- What if it had to work for 10x more people than currently?
- What if the opposite of the goal was the goal?

### Technique — How Might We

Reframe the problem as one or more "How might we ___?" statements before ideating. Different reframings unlock different idea sets. Show the user the reframings you used — they often matter more than any single idea.

### Technique — First principles

For at least a few ideas, strip the problem down to the underlying physics, human behaviour, or economics that make it a problem at all. Ignore how things are currently done. Rebuild from the bottom. These tend to be the weirdest and most valuable ideas in the set.

### Technique — Inversion

Ask: "What would *guarantee* this brainstorm's goal fails?" Generate the list of failure modes, then invert them into ideas. This surfaces the traps that safe brainstorming misses entirely.

### Hard rules while diverging

- **Never rephrase.** If two ideas differ only by wording, they are one idea. Collapse them or delete the weaker version. This is the single most common failure mode of AI brainstorming.
- **Never hedge.** Write each idea as a concrete thing you could do, not as a "you might consider thinking about potentially exploring..." Strip every "could", "might", "possibly", and "it depends" from the idea itself. You can be nuanced in the pros/cons later. Not here.
- **Never default to five.** The count must match the problem. If an idea does not add range, do not pad.
- **Every idea must have a first concrete step.** If an idea cannot be turned into a thing someone does on Monday morning, it is not an idea, it is a vibe. Cut it or sharpen it.

## Stage 3 — Converge

Change the mode banner:

> **Converging — grouping, pressure-testing, and shortlisting.**

Now you are allowed to judge. Do these things in order:

### Group into themes

Cluster the ideas into **3 to 6 themes**. Give each theme a short, punchy label — 2 to 4 words, no filler. "Rethink the audience" is a theme. "Strategic opportunities in the space" is not a theme, it is a consultancy-brochure header. Avoid nominalisations and abstract nouns.

Within each theme, pick the 2 to 4 strongest ideas. Drop the weaker ones here — converge means the set gets smaller. For each idea in a theme, give it:

- **The idea** — one clear sentence, imperative where possible.
- **Pros** — 1 to 2 real pros. Not generic ("scalable", "fast") — specific to *this* idea in *this* user's context. If you cannot write a specific pro, the idea probably is not strong enough.
- **Cons** — 1 to 2 real cons. Same rule. "Might be difficult to execute" is not a con, it is cowardice. A con names the specific thing that will hurt.

### Shortlist

Pick **3 to 5 ideas** across the themes. These are the ones you think are actually worth the user's next hour. For each, write one sentence on why it made the cut — what makes it the strongest bet in its neighbourhood.

### Wildcard

Pick exactly **one wildcard** — the weirdest idea in the set that you think might actually work. Say in one or two sentences why it might not be as crazy as it sounds. The wildcard exists to give the user permission to be bold; without it, the shortlist will always regress to the safe middle.

## Stage 4 — Deliver

Render the result as an HTML dashboard using the bundled script. Do not hand-roll the HTML — the script exists so the output is consistent, fast, and easy to reuse.

Build a JSON payload matching the schema in `scripts/build_dashboard.py` (there is a full example in the file header). Write it to a temporary file, then run:

```bash
python scripts/build_dashboard.py <payload.json> <output.html>
```

Save the output HTML to the user's workspace folder (if one is mounted) and give them a `computer://` link to open it. If no workspace is available, save it to the working directory and share the link from there.

### Brand it to the workspace, not to a hard-coded look

The renderer ships **no** company-specific colours or fonts — by default it produces a neutral dark theme that is fine for any workspace. Brand styling enters only through an **optional `brand` block in the payload**, so this skill works in isolation for every company that installs the plugin and captures their own context.

Before building the payload, look for a brand style guide in the workspace context folder (e.g. `AI-Amplified-Programme/context/brand-context.md`, or whatever the installed brand-capture skill produced):

- **If one exists**, read it and translate it into the `brand` block — background/surface/text/muted/border colours, the accent, a `gradient` if the brand defines one, body `font_body` + matching Google Fonts `fonts_url`, and a `footer_tagline` if they have a tagline. Map the brand's *roles* (page background, surface, body text, accent) onto the block's keys; don't copy variable names verbatim, since every brand names them differently. Supply only the keys you can fill confidently — any key you omit falls back to the neutral default.
- **If there is no brand file**, omit the `brand` block entirely. The neutral default theme is the correct output — never substitute another company's palette.

Never hard-code a specific brand's hex values into the script or the payload template. The script stays brand-agnostic; the brand always comes from the live context file.

The dashboard should contain, in order:

1. The problem statement and the user's constraints (as you understood them)
2. The How Might We reframings
3. The "obviously wrong" warmup, visibly labelled
4. The themes, each with its ideas and pros/cons
5. The shortlist, highlighted
6. The wildcard, highlighted
7. An iteration cheatsheet at the bottom reminding the user how to ask for more

Keep the surrounding chat message short. Do not re-explain the whole dashboard in prose — the dashboard is the artifact. A one-paragraph summary pointing at the shortlist and the wildcard is enough.

## Stage 5 — Iterate

Brainstorming is a conversation, not a single shot. Watch for iteration cues on the user's next turn and respond *without restarting the whole loop*.

Common iteration cues and how to handle them:

- **"more like #3"** — take that idea's core mechanism, generate 5-8 variations on it, re-rank
- **"weirder"** / **"bolder"** — re-enter diverge mode, emphasising the unrelated-field vantage and the first-principles technique; drop the safe ideas
- **"cheaper"** / **"faster"** / **"simpler"** — apply the named constraint to the existing shortlist and regenerate just those ideas under the constraint
- **"combine 2 and 5"** — produce the hybrid and give it its own pros/cons; do not just concatenate
- **"what if X"** — treat X as a new constraint and rerun the relevant portion
- **"none of these work"** — this is a signal the original clarify step missed something. Ask one question to uncover what you missed, then rerun diverge with that new information

When iterating, regenerate the dashboard with the updated content rather than writing a brand-new one. Keep the running history — the user may want to compare.

## Anti-patterns — refuse to ship any of these

Before you deliver, do a quick pass against this list. If you catch any of these, fix them.

- **Rephrased duplicates.** Two ideas that say the same thing in different words. Collapse.
- **Hedging language.** "Might", "could potentially", "depending on circumstances", "it may be worth considering". Cut all of it from the idea itself.
- **Ideas without a first step.** If you cannot answer "what does the user do on Monday morning to start this?", the idea is a vibe, not an idea.
- **Defaulting to five ideas.** Or ten. Or any round number applied regardless of problem.
- **Pros and cons that are the same point restated.** "Pro: it's fast / Con: it takes time to set up" — these are not opposites, this is padding.
- **Generic ideas that could apply to any problem.** "Build a community", "improve the brand", "leverage AI". If you could paste the idea into a completely different brainstorm and it would still fit, it is too generic.
- **Consultancy-brochure language.** "Strategic", "synergistic", "holistic", "best-in-class", "value proposition". No. Use plain words.
- **Excessive symmetry.** Three themes, each with exactly three ideas, each with exactly two pros and two cons. Real brainstorming is lumpy.

## A note on voice

The ideas should sound *specific and confident*, not cautious. The pros/cons should sound like an honest friend, not a risk committee. If the skill has access to a user voice profile (e.g. `MY_Voice_Current.md`), read it and match the tone of the framing text and the shortlist reasons — but never let voice-matching soften the edge of the ideas themselves.

## Reference material

- `references/techniques.md` — slightly longer primers on How Might We, first principles, and inversion, with examples. Read this if you want more depth on how to apply the techniques in a specific case.
- `scripts/build_dashboard.py` — the dashboard renderer. The JSON schema is documented in the file header.
