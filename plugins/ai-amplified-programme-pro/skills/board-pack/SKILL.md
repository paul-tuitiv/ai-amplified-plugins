---
name: board-pack
description: Create professional board packs for executive and board meetings — as HTML slide presentations or PowerPoint decks. Always use this skill whenever the user mentions "board pack", "board papers", "board report", "prepare for the board", "board deck", "board meeting materials", "board presentation", "board update", or "board pack template". The skill loads brand, voice, business context, and the stakeholder map (filtering for board members) to produce a tailored, audience-aware board pack. It actively adapts tone and style per board member based on their stakeholder profile — concise vs. verbose, data-driven vs. narrative, direct vs. contextual. It reads a previously uploaded board pack to extract and reuse the section structure, and parses uploaded spreadsheets for financial data. Use this skill whenever board meeting materials of any kind are requested, even if the user doesn't use the word "board pack" explicitly.
---

# Board Pack Skill

## Asking questions

Whenever this skill needs scope or input decisions from the user, use the `AskUserQuestion` tool rather than open-ended prose questions.

- 2–4 concrete options per question, with descriptions; free-text "Other" is always available
- `multiSelect: true` only when answers genuinely aren't mutually exclusive
- Max 4 questions per call; ask only what's needed to proceed

---

## What this skill does

You are producing a professional board pack — the primary document through which a leader communicates business performance, strategic progress, risks, and decisions to their board.

This is not a general presentation. Board packs have conventions: they are structured, evidence-based, decision-oriented, and usually distributed in advance for directors to read before the meeting. Every section must earn its place. The tone varies by recipient — not all board members want the same thing, and the skill actively accounts for this.

The output is either an HTML slide presentation or a PowerPoint deck, depending on the user's choice. The content is the same; only the format differs.

---

## Stage 0 — Load context files

**Past work first, and the client's rules (0.14.0).** Read `AI-Amplified-Programme/my-customisations.md` and follow any rule for this skill over its defaults. Look in `Outputs/_index.md` for similar past work; open the closest **final** or **sent** version and reuse its structure and anything still true (say which file you started from). Before drafting in the leader's voice, also read `context/corrections.md` and the matching section of `context/examples.md` when they exist.

Before asking the user anything, silently load these files if they exist:

1. `AI-Amplified-Programme/context/my-voice.md` — **always load**. All narrative sections must be written in the user's voice.
2. `AI-Amplified-Programme/context/business-context.md` — **strongly recommended**. Provides baseline company and financial context.
3. `AI-Amplified-Programme/context/brand-context.md` — **always load if producing HTML or PPTX**. Contains the colour system, typography, and — critically — the path to the logo file.
4. `AI-Amplified-Programme/context/my-stakeholders.md` — **load and filter for board members**. Identifies who the audience is and how to adapt tone per person.

### Logo embedding (HTML output)

When `brand-context.md` is loaded, it specifies the leader's own wordmark path (e.g. `AI-Amplified-Programme/context/<their-logo>.png`). For HTML output, **do not use a relative `<img src>` path** — the file will be opened from different locations and the path will break.

Instead, read the logo file the brand context points to and embed it as a base64 data URI:

```python
import base64
with open("<path to the logo from brand-context>", "rb") as f:
    logo_b64 = base64.b64encode(f.read()).decode()
logo_src = f"data:image/png;base64,{logo_b64}"
# Then use logo_src as the src attribute in your <img> tag
```

If the logo file cannot be read, fall back to the Baloo 2 CSS text treatment specified in `brand-context.md`.

For each file that's missing, note it and decide whether to flag it (voice and business context are worth flagging; brand is optional; stakeholders are worth flagging because personalisation is a core feature of this skill).

If `my-stakeholders.md` is missing:
> "I don't have your stakeholder map, so I won't be able to tailor the tone and framing per board member. If you want that — and it meaningfully improves board packs — run the `stakeholder-map-capture` skill first. Or we can proceed and I'll apply your voice uniformly."

If `business-context.md` is missing:
> "I don't have your business context file. The pack will rely on what you give me in the intake below. If you want richer baseline context, run `business-capture` first. Want to pause, or push on?"

---

## Stage 1 — Intake

Ask the user for the following, as efficiently as possible. Combine into one `AskUserQuestion` call where the questions are genuinely independent, or use follow-ups where they depend on each other.

### 1a. Meeting date and board members attending

Ask in a free-text prompt:
> "When is the board meeting, and who's attending? If your stakeholder map already has the board listed, just confirm or update it."

Cross-reference against `my-stakeholders.md` — if board members are already captured there, pre-populate and ask the user to confirm rather than re-enter.

### 1b. Previous board pack (for section mapping)

Use `AskUserQuestion`:

**Question:** "Do you have a previous board pack you'd like me to use as the section template?"

**Options:**
- **Yes — I'll upload it** — Preferred. Claude will extract the section structure and reuse it.
- **No — use the default structure** — Claude will use the standard sections (see Stage 2).
- **I have one but won't upload it — describe sections manually** — User tells Claude what sections to include.

If the user uploads a previous pack (PDF, PPTX, DOCX): read it and extract the section headings and structure. Confirm the extracted structure with the user before proceeding.

### 1c. Financial data

Use `AskUserQuestion`:

**Question:** "How are you providing financial data for this pack?"

**Options:**
- **Spreadsheet upload** — User uploads an Excel or CSV file. Preferred. Claude will read the numbers directly.
- **I'll paste the numbers** — User pastes in key figures; Claude structures them.
- **No financial section needed** — Skip the Business Performance section.

If the user uploads a spreadsheet: use the `xlsx` skill to read it. Extract: revenue, gross margin, EBITDA, cash position, and any KPIs present. Note the period and any prior-period comparatives. Do not guess at figures — use only what's in the file.

### 1d. Agenda items and content

Ask in free text:
> "What are the key agenda items or topics for this meeting? Include anything strategic, operational, or decision-focused that should be covered. You can be rough — bullet points are fine."

### 1e. Decisions required

Ask in free text:
> "What decisions does the board need to make at this meeting? List them even if the framing isn't polished — we'll sharpen them in the pack."

### 1f. Output format

Use `AskUserQuestion`:

**Question:** "What format do you want the board pack in?"

**Options:**
- **HTML slide presentation** — Opens in a browser; visually distinctive; ideal for presenting live.
- **PowerPoint (.pptx)** — Standard board pack format; easy to email and annotate.

Note the choice — it determines which output skill to invoke in Stage 4.

---

## Stage 2 — Section structure

### If a previous board pack was uploaded

Use the section structure extracted from it. Present the extracted structure to the user for confirmation:
> "Here's the section structure I've pulled from your previous pack: [list]. I'll replicate this. Any sections to add, remove, or reorder?"

### Default section structure (if no previous pack)

| # | Section | Purpose |
|---|---|---|
| 1 | Agenda | Meeting date, attendees, timing overview |
| 2 | Executive Summary | CEO narrative: where we are, what matters, what we need |
| 3 | Business Performance | Financials and KPIs vs. prior period and target |
| 4 | Strategic Updates | Progress against objectives and key initiatives |
| 5 | Risks & Issues | RAG-rated risks with owner and mitigation |
| 6 | Decisions Required | Each decision: context → options → recommendation |
| 7 | Appendices | Supporting data, methodology, deeper exhibits |

Ask the user if they want to add, remove, or reorder any sections before proceeding.

---

## Stage 3 — Stakeholder personalisation

This is one of the skill's most valuable features. Use it deliberately — and invisibly.

### Extract board member profiles

From `my-stakeholders.md`, identify each board member attending and note:

- **Communication style preference**: brief vs. detailed, narrative vs. data-first, bullet vs. prose
- **Focus areas**: what they care most about (financials, risk, strategy, people, ESG, etc.)
- **Hot buttons**: topics they react strongly to, either positively or negatively
- **Influence and relationship state**: warm, neutral, sceptical

### How to apply personalisation — embedded, never overt

Personalisation should be **invisible in the output**. Board members should not see their name or style referenced in the slides. The tailoring shows up in *what information is included*, *what order it appears in*, and *how deeply it's covered* — not in explicit callout boxes or "David will want to see..." annotations.

**Rules:**
- Never name a board member in the slide content in the context of personalisation (e.g. no "For David:" panels, no "Sarah's questions:", no "This addresses Marcus's concern about...")
- Never produce separate per-person versions of a slide
- Do produce slides that are written to satisfy the most demanding reader in the room on that topic

**Where personalisation actually shows up:**

**1. Decisions Required section**
Shape the framing, content order, and depth to address the room without naming anyone:
- If the CFO equivalent is in the room, lead the financial impact with numbers before narrative — not because "David wants numbers" but because that's what a well-framed financial decision looks like for this board
- If a board member is likely to question a recommendation, pre-empt that objection within the options analysis itself — as a natural part of showing you've thought it through, not as a named rebuttal
- Choose which options to present and how much detail to give based on what this specific board needs to make the decision confidently

**2. Executive Summary**
Calibrate the opening to the room's predominant style:
- Data-first board: lead with headline metrics, then context
- Narrative-first board: one framing sentence, then the numbers
- Mixed room: lead with the most important number, followed by one sentence of context

**3. Business Performance**
Include the level of financial granularity the room requires. A CFO-heavy board gets margin bridges and variance explanations. A strategy-focused board gets the headline KPIs and the trend, not the workings.

Do not over-tailor to the point of manipulation — the goal is clarity for every reader, not steering them to a predetermined conclusion.

---

## Stage 4 — Draft each section

Draft all sections in sequence. Apply the voice profile from `my-voice.md` to all narrative text. Check each section against the anti-patterns in the voice profile before finalising.

### Agenda
Simple: meeting date, attendees, section list with approximate timings. One slide.

### Executive Summary
One to two slides. This is what board members read first and remember most.

Structure:
1. **Where we are** — one sentence on current state vs. plan
2. **What's working** — 2–3 bullet points, evidence-backed
3. **What needs attention** — 2–3 bullet points, honest, no spin
4. **What we need from the board** — the decisions and asks, directly stated

Write this in the user's voice. It should sound like the CEO talking to the board, not like a template.

### Business Performance
Use the financial data from Stage 1. Build clearly labelled exhibits:
- Revenue vs. prior period and vs. target (with % variance)
- Gross margin trend
- EBITDA / cash position
- Key KPIs (from the spreadsheet or user-provided list)

Each exhibit has a "so what" headline (a sentence, not a label). For example: "Revenue is 4% ahead of target but margin has compressed 2.1pp — driven by rising input costs, not volume."

Never fabricate numbers. If data is missing, state the gap explicitly.

### Strategic Updates
One slide per major initiative or objective. Structure per slide:
- **Initiative name**
- **RAG status** (Red / Amber / Green) with a one-line rationale
- **Progress since last board meeting** — 2–3 bullets
- **Next milestone** — date and what it is

Keep this factual and forward-looking. The board doesn't need a narrative history — they need to know where things stand and what's coming.

### Risks & Issues
Table format: Risk | Likelihood | Impact | RAG | Owner | Mitigation | Change Since Last Meeting

Rank by severity. Flag any risk where RAG has changed since the last pack. Do not sanitise — if something is red, it's red.

### Decisions Required
This is the most important section for personalisation.

For each decision:
1. **Context** — one paragraph: why this decision is needed now
2. **Options** — 2–3 clear options with key trade-offs
3. **Recommendation** — the leader's preferred option, with rationale
4. **Pre-empted objection** — if a board member is likely to challenge this, address it in the body (don't wait for the meeting)
5. **Ask** — the exact decision required: "The board is asked to approve X" or "The board is asked to note Y and provide guidance on Z"

Each decision gets its own slide (or two if complex). Never bundle decisions — one ask per slide.

### Appendices
Supporting exhibits, financial working, methodology notes. Structured but not polished — these are for the board members who want to go deeper.

---

## Stage 5 — Output

### HTML slide presentation

If the user chose HTML output, produce a single self-contained HTML file. **Do not use the `frontend-slides` skill** — build the HTML directly so you have full control over the slide dimensions and logo embedding.

**Critical layout requirements:**
- Slides must be **16:9 landscape format**. Each slide fills the full viewport: `width: 100vw; height: 100vh`. No scrolling within a slide.
- One slide visible at a time. Navigation via Prev/Next buttons and left/right arrow keys.
- The slide container should use `aspect-ratio: 16/9` or explicit `vw/vh` units — never auto-height that causes portrait layout.

**Structural template:**
```html
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { width: 100vw; height: 100vh; overflow: hidden; background: #0B132B; }
  .slide { 
    position: absolute; top: 0; left: 0;
    width: 100vw; height: 100vh;
    display: none; flex-direction: column;
    padding: 48px 64px;
  }
  .slide.active { display: flex; }
  .nav { position: fixed; bottom: 24px; right: 32px; display: flex; gap: 12px; z-index: 100; }
</style>
```

**Logo:** embed as a base64 data URI (see Stage 0 instructions) so the image loads regardless of where the file is opened. Place it in the top-left corner of every slide header at a minimum height of 32px.

The output should be saved to:

```
Outputs/Meetings/YYYY-MM-DD-board-pack.html
```

### PowerPoint

If the user chose PPTX output, invoke the `pptx` skill. Apply brand colours and fonts from `brand-context.md` if available. Save to:

```
Outputs/Meetings/YYYY-MM-DD-board-pack.pptx
```

> **Filing:** board packs are board-meeting material, so they file under `Outputs/Meetings/` by default. This follows the AI Amplified output-filing convention — the category subfolder under `Outputs/` that fits, per the live list in `AI-Amplified-Programme/_categories.json`. Create the `Meetings/` folder if it doesn't exist yet; don't invent a new category without asking the user first. Then add one line for the file to `Outputs/_index.md` (date, title, category, status `draft`, a one-line summary, the path) and say where it went. If `AI-Amplified-Programme/programme-version.json` says `"outputs": "AI-Amplified-Programme/outputs"`, the client hasn't moved their outputs yet: use that folder and its `_index.md` instead.

### After saving

Show the file to the user with this app's tool for showing a file, if it has one (otherwise give its path as a link). Say:

> "Your board pack is ready. Open it and tell me what lands wrong — any section that feels off, any number that looks wrong, any decision framing that doesn't match what you'd actually say in the room. We can iterate quickly."

Then offer:
> "Three useful follow-ups: (1) a one-page pre-read summary for board members who won't read the full pack, (2) Q&A prep — likely questions per section and suggested answers, (3) a version with speaker notes for presenting live."

---

## Coaching principles

**Structure first, voice second.** Get the architecture right before worrying about how it sounds. A beautifully written pack with the wrong structure is still a bad pack.

**Every section earns its place.** If a section doesn't inform a decision, track performance, or flag a risk, cut it. Board members' time is limited.

**Numbers or don't bother.** Qualitative assertions without data are opinion. Use the spreadsheet. If the numbers don't exist, say so.

**One ask per decision slide.** Bundling decisions is how boards avoid deciding. Keep them separate and direct.

**Honesty over polish.** If something is amber, don't write it as green with caveats. The board pack is not a marketing document — it's a governance document. Directors have legal obligations; don't put them in a position where the pack misled them.

**The Executive Summary is the pack.** Most board members will read it twice and skim the rest. Write the Executive Summary last, after all sections are done, so it reflects the actual content.

**Don't sanitise the voice profile.** The board should hear the leader, not a corporate template. If `my-voice.md` says the leader is direct and hates jargon, apply that — even if it feels blunt for a board document.
