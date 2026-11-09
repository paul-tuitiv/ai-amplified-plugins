# Techniques

These are the three techniques the skill references by name in Stage 2 — Diverge. Each one unlocks a different kind of idea. Read this when you want more depth on how to apply them to a specific problem, or when the default diverge pass is producing ideas that feel flat.

## How Might We

### What it is

A rewording of the problem statement as an open-ended question starting with "How might we…". It sounds simple and corny, and that is exactly why it works — the phrasing removes the implied "here is a thing that must be done" pressure and replaces it with an invitation to generate.

The three words all pull their weight:
- **How** — assumes a path exists, turns the problem into a method question
- **Might** — gives permission for ideas that might not work; kills the evaluation reflex
- **We** — frames it as a collaborative puzzle, not an assignment

### How to use it well

Before generating ideas, write 2 to 4 different How Might We reframings of the same problem. Different reframings produce different idea sets — often radically different ones. Picking the right reframing is often more important than any single idea that falls out of it.

Rewrite the problem from different angles:

- **Zoom in**: narrow the scope to a specific user, moment, or component. "How might we make the first 30 seconds of the onboarding feel welcoming?" is better than "How might we improve onboarding?"
- **Zoom out**: widen it. "How might we make people want to recommend this to a friend?" instead of "How might we add a referral feature?"
- **Flip the frame**: if the problem is stated negatively ("users keep churning"), reframe it positively ("how might we make Tuesday the day users look forward to?").
- **Attack the assumption**: if the problem assumes a constraint, attack it. "How might we not need a sales team?" instead of "How might we make the sales team more productive?"

### What makes a bad How Might We

- Too narrow: "How might we add a share button to the footer?" — this is already a solution, not a prompt.
- Too broad: "How might we be successful?" — no grip, no direction.
- Smuggling in a solution: "How might we use AI to improve onboarding?" — you've already picked the answer.
- Negative framing: "How might we stop users from leaving?" — this narrows the idea space to defensive moves. Better: "How might we make users want to come back?"

### Example

Problem: "Our email newsletter open rate is down 40% year over year."

Weak reframing: "How might we improve the newsletter?"

Better reframings:
- How might we make opening this email feel like a favour to the reader?
- How might we make the writer want to write it on a Monday?
- How might we make the content so specific that only 200 people should ever receive it?
- How might we make the newsletter the thing people quote at dinner?

Each of these produces a completely different idea set. The last one in particular drags you out of the "improve the current thing" frame entirely.

## First principles

### What it is

Strip the problem down to the underlying truths — physics, human psychology, economics — and rebuild from there, ignoring how the problem is currently solved by you or anyone else. The phrase comes from Aristotle; the modern usage is Elon Musk's battery-cost analysis. The point is: when you ignore the inherited answers, the floor of what is possible is usually much lower than the current industry cost.

First-principles ideas are often the weirdest and most valuable ones in a brainstorm. They also have the highest rate of "wait, could we actually do that?" reactions.

### How to use it well

1. **State the problem.**
2. **List the underlying facts** — the things that are true regardless of current solutions. What does the user actually need (not want-to-buy)? What do the physics/economics/behaviour constants say? What would a Martian visiting Earth notice about this problem that a local would miss?
3. **Drop every inherited assumption.** The "of course we need a sales team", the "obviously we'd build a website", the "everyone uses Slack for this" — all of it goes.
4. **Rebuild a solution using only the underlying facts.** It will probably look strange. Good.

### Example

Problem: "We need to reduce customer support ticket volume."

Inherited assumptions: support is a team, tickets come through email or chat, each ticket takes a human ~6 minutes.

Underlying facts:
- Users create tickets because they do not know how to do something or because something is broken
- Most tickets are about the same 5-10 things
- Every support interaction is a product failure that shipped
- The cheapest ticket is the one that never gets created

First-principles ideas:
- Rebuild the product so the top 10 support topics become impossible (not just documented)
- Expose the ticket queue publicly — let users see the most common problems and solutions
- Put a one-line "is this the problem you were about to write to us about?" box in the product itself, fed by the last 1000 tickets

Notice how none of these look like "hire more support staff" or "improve the help docs." That is the signature of a first-principles pass.

## Inversion

### What it is

Instead of asking "how do we make this succeed?", ask "what would *guarantee* this fails?" Then avoid those things, or invert them into ideas. Named by Charlie Munger as one of the most useful mental models he knows.

Inversion works because the failure modes of a problem are usually clearer and more concrete than the success modes. "How do I write a bestseller" is vague. "How do I guarantee this book is unreadable" is easy — put the worst possible chapter first, bury the thesis in jargon, ignore the reader. Now invert those and you have actual rules.

### How to use it well

1. **Take the real goal of the brainstorm** — not a reframed version, the actual goal.
2. **Ask: what would guarantee this fails?** Be concrete. Generate 10+ failure modes without censoring.
3. **Group the failure modes** — most brainstorms have 3-4 real ways to fail, and the failure-mode list clusters around them.
4. **Invert each failure mode into an idea.** Some will be obvious and defensive; leave them in anyway because they become a useful checklist. Others will be surprising.

Inversion is especially useful when a brainstorm is stuck — when the ideas feel generic and you cannot tell why. Inverting usually exposes an assumption you did not realise you were making.

### Example

Goal: "Launch a conference that people talk about for a year afterwards."

What would guarantee this fails?

- The schedule is packed so nobody has time to actually talk to each other
- The speakers are the same circuit speakers everyone has already heard
- The venue is a generic hotel ballroom with no windows
- The attendee list is a lottery — you don't know who you're going to meet
- The talks are optimised for the speakers' careers, not the audience
- The Wi-Fi is bad and everyone livetweets complaints
- You serve coffee but no water

Inverted into ideas:
- Design the schedule around *hallway time*, not talk time — fewer talks, bigger gaps
- Invite 40% of speakers who have never given a conference talk before
- Use a venue with a real, specific sense of place — a ferry, a botanical garden, a decommissioned bank
- Make the attendee list legible — publish it two weeks early with short bios and let people arrange meetings
- Hide the livestream — create scarcity of information
- Make water as visible and easy to get as coffee

Notice how the inverted ideas are more specific and weirder than "make it a great conference." That is the whole point.

## When to use which

Loosely:

- **How Might We** — best as the first move of diverge, to unlock multiple starting frames for the problem. Use always.
- **First principles** — best when the current solution space feels stale or when the problem has "the way we've always done it" written all over it. Produces the weirdest ideas.
- **Inversion** — best when the brainstorm is stuck or when the real question is "what traps do we need to avoid?". Also the cheapest technique to apply — it only takes a few minutes.

If you have time for only one of the three, use How Might We to set up the problem, then inversion to pressure-test. First principles takes longer but pays off most on big strategic problems.
