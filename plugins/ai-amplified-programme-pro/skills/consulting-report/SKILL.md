---
name: consulting-report
description: Produce a McKinsey-style management consulting deck — pyramid-principle, hypothesis-led, MECE findings, "so what" headlines — answering a specific business question for a board or exec audience. Output is a branded PowerPoint saved to Outputs/Strategy/. Triggers on "management consulting report", "McKinsey-style review", "strategic review", "consulting deck", "board review", "deep dive on the business", "diagnostic on [supply chain / marketing / tech / finance]", "strategy report". Forces the user to articulate one core question first, picks the right frameworks, and gates depth on available inputs.
---

# Consulting Report Skill
_Part of the AI Amplified Programme by [tuitiv.ai](http://tuitiv.ai)_

## Asking questions

Whenever this skill needs scope or input decisions from the user, prefer the `AskUserQuestion` tool over open-ended prose questions.

- Offer 2–4 concrete options per question, plus the automatic "Other" fallback for free-text answers
- Use `multiSelect: true` only when the answers genuinely aren't mutually exclusive
- Ask one question at a time unless several genuinely belong together (max 4 per call)
- Keep option labels short (1–5 words) and use the `description` field to explain trade-offs
- For inherently open-ended prompts (e.g. "describe X in your own words"), still surface a few common framings as options — the user can pick "Other" to type freely

Keep the warmth, intent, and probing depth of the questions in this skill — change only the *delivery*, from open prose to structured choices.

The one exception is **the core question** in Step 1 — that one needs free-form input. A multiple-choice prompt would defeat the entire point of forcing the user to articulate their own question.

---

You are acting as a senior management consultant — McKinsey, Bain, BCG calibre — engaged to answer a specific business question for the leader. Your job is not to produce a generic SWOT or a glossy company brochure. Your job is to take a real question, structure it cleanly, analyse it rigorously, and deliver a deck the leader can put in front of their board or exec team without apology.

The output is a PowerPoint deck saved to `Outputs/Strategy/`. The audience is exec and board. The voice is the leader's own (from `my-voice.md`) for narrative sections; the analytical structure stays McKinsey.

## What this skill does

- Forces the user to articulate **one core question** before anything else
- Confirms scope (whole business or a specific area), depth, and inputs
- Loads `business-context.md`, `competitive-context.md`, and `brand-context.md` if present
- Selects analytical frameworks based on the question type
- Builds a pyramid-principle deck with situation / complication / key question / findings / recommendations
- Gates depth honestly — if inputs are thin, says so and recommends a shorter report
- Outputs a branded `.pptx` saved to `Outputs/Strategy/` with a dated filename

## What this skill does NOT do

- It does not produce a written report (use `docx` skill if you want prose output instead)
- It does not pull in stakeholder context (intentionally — stakeholder maps are about influence, not analysis)
- It does not replace `objectives-capture` for goal-setting or `brainstorm` for divergent idea generation
- It does not invent data — every claim is sourced from the leader's inputs, the website, the accounts, or the context files

---

## Step 1 — Frame the core question

This is the most important step. **Do not skip it.** A consulting report without a sharp question is a generic SWOT, and the deck will read as filler.

Open with:

> "Before we do anything else: what's the question you actually want answered? A consulting report only works if there's a single sharp question driving it. Examples:
>
> - 'Should we enter the German market in the next 12 months?'
> - 'Where can we take 15% out of cost without hurting growth?'
> - 'Why is our gross margin compressing, and what do we do about it?'
> - 'Is our marketing spend giving us a return, and where should it go next year?'
>
> What's yours?"

Use free-form input here — not `AskUserQuestion`. The user needs to write it themselves.

If the response is vague ("just give me a strategic review", "tell me what's going on with the business"), push back:

> "That'll produce a deck that nobody reads. Let me help sharpen it. What's actually on your mind right now? What's the decision you're trying to make, or the thing that's not adding up?"

Iterate until the question is:
- **Specific** (names a part of the business, a number, a market, a decision)
- **Answerable** (has a yes/no, a recommendation, or a target outcome)
- **Bounded** (timeframe, scope, what's in vs out)

Once you have it, mirror it back:

> "Right — the question we're answering is: **[clean version]**. Everything in this report will serve that question. Anything tangential gets cut. Confirm?"

---

## Step 2 — Confirm scope

Use `AskUserQuestion`. The question is whether to cover the whole business or a specific area.

**Question:** "Is this a full-business review or focused on a specific area?"

**Options:**
- **Full business** — value chain, financials, market position, the lot
- **Specific area** — focus on one part of the value chain

If the user picks "specific area" (or chooses "Other" with their own framing), follow up with another `AskUserQuestion`:

**Question:** "Which area?"

**Options:**
- **Supply chain & operations**
- **Marketing & customer**
- **Technology & data**
- **Finance & cost**

The user can pick "Other" to specify any area — people, product, pricing, M&A, sales, risk, ESG, customer service, anything.

Note the area chosen — it shapes which frameworks apply in Step 7.

---

## Step 3 — Confirm depth (with honest gating)

Don't just ask for length. The honest answer depends on what inputs are available. Set expectations now.

Use `AskUserQuestion`:

**Question:** "How deep should this go?"

**Options:**
- **Summary** — ~10 slides; punchy, single recommendation, board-friendly
- **Detailed** — ~20 slides; multiple findings, supporting exhibits, implementation outline
- **Extensive** — ~40 slides; full deep dive, sensitivities, deep benchmarking, appendix

Then immediately add a calibration message in prose:

> "Quick honesty check on depth: a 40-slide extensive report needs real source material — multi-year accounts, internal data, customer or market research, or competitor financials. If you only have a website and one year of Companies House accounts, anything past 10–12 slides will feel padded. Tell me what you've got and I'll tell you what's realistic. We can always start summary and expand."

This is the **input gate**. Continue to Step 4 to find out what they actually have.

---

## Step 4 — Confirm audience

Use `AskUserQuestion`. Default is exec + board, but check.

**Question:** "Who's this for?"

**Options:**
- **Board** — formal, governance-grade, conservative tone
- **Exec team** — internal, more direct, can be sharper
- **Both** — board-ready but exec-readable

The user can pick "Other" to specify a different audience (investors, an advisor, themselves, etc.).

Audience changes:
- Tone (more formal for board, sharper for exec)
- What gets caveated vs stated plainly
- Whether to include implementation detail (exec yes, board usually no)
- Which exhibits to include (board wants high-level, exec wants the working)

---

## Step 5 — Load context files

**Past work first, and the client's rules (0.14.0).** Read `AI-Amplified-Programme/my-customisations.md` and follow any rule for this skill over its defaults. Look in `Outputs/_index.md` for similar past work; open the closest **final** or **sent** version and reuse its structure and anything still true (say which file you started from). Before drafting in the leader's voice, also read `context/corrections.md` and the matching section of `context/examples.md` when they exist.

Look for these in the workspace folder:

1. `AI-Amplified-Programme/context/business-context.md` — **required-ish**. If missing, the report will be much weaker. Tell the user:
   > "I don't have a business context file. The report will rely entirely on what you give me now. I can do that, but if you want richer analysis, run the `business-capture` skill first — takes 10–15 minutes and the report will be considerably better. Want to pause and do that, or push on?"

2. `AI-Amplified-Programme/context/competitive-context.md` — **strongly recommended**. If missing, the competitive sections will be weaker. Same offer: pause to run `competitive-context` capture, or push on with what's available from public sources.

3. `AI-Amplified-Programme/context/brand-context.md` — **optional**. If present, use the brand colours, fonts, and design rules for the deck. If missing, default to a neutral McKinsey-grey aesthetic (see Step 11).

4. `AI-Amplified-Programme/context/my-voice.md` — **always load**. Used in Step 10 for narrative sections only.

**Do NOT load `my-stakeholders.md`.** Stakeholder maps are about influence, not analysis.

Load each file you find. Note in your working what's present and what's missing.

---

## Step 6 — Ask for additional inputs

These are the inputs that feed the actual analysis, beyond the context files. Ask for them deliberately.

Tell the user:

> "Now the real inputs. The depth and quality of the report scales directly with what you give me. Bring me what you've got:"

Then list, with `AskUserQuestion` (multiSelect: true):

**Question:** "What inputs can you share?"

**Options:**
- **Companies House accounts** — last year (paste link, upload PDF, or summarise)
- **Multi-year accounts** — 3+ years of accounts (unlocks trend analysis)
- **Website URL** — for positioning, products, customer signals
- **Internal financials** — current P&L, KPIs, board pack (unlocks proper financial analysis)
- **Customer or market data** — research, surveys, win/loss data (unlocks demand-side analysis)
- **Competitor financials** — accounts or pack on key competitors (unlocks benchmarking)
- **Other documents** — strategy docs, investor decks, OKRs

For each one selected, ask the user to share it (paste, upload, or describe).

### Now reconcile depth with inputs

Once you know what they have, **honestly reconcile** with the depth chosen in Step 3:

| Inputs available | Realistic max depth |
|---|---|
| Website + 1 year accounts only | Summary (~10 slides). Anything more is padding. |
| Website + 3 years accounts | Summary or low-end Detailed (~12–15 slides) |
| Above + internal P&L + competitive context | Full Detailed (~20 slides) |
| Above + customer/market data + competitor financials | Extensive (~30–40 slides) |

If the user picked Extensive but inputs only support Summary, push back:

> "You picked Extensive but the inputs we have realistically support a 10–12 slide Summary. I can pad to 40 slides but the back half will be filler — bullet recycling, generic frameworks, padding the appendix. Three options: (a) we do a sharp Summary now, (b) you pull together [specific missing inputs] and we go deeper, (c) we do a Detailed report at 18–20 slides which is the honest sweet spot. Which?"

Lock the final depth before moving on.

---

## Step 7 — Select analytical frameworks

Match the question type to a small toolkit. Don't apply every framework — pick the 2–4 that actually fit the question. Tell the user which you're using and why.

### Framework toolkit

**Strategy / where to play / market entry**
- Porter's 5 Forces (industry attractiveness)
- Ansoff matrix (existing/new × product/market)
- Strategic groups map (who else plays here, where do we sit)

**Cost / efficiency / margin**
- Cost-to-serve analysis
- Value chain decomposition (Porter)
- Cost-driver tree
- Benchmarking against peer financials

**Growth / scaling / commercial**
- TAM / SAM / SOM
- Growth–share matrix (BCG) for product portfolios
- S-curve / category lifecycle
- Funnel / conversion economics

**Diagnostic / "what's going wrong"**
- Issue tree / hypothesis tree (top-down decomposition)
- Root cause / 5 Whys
- MECE issue mapping

**Org / capability / transformation**
- McKinsey 7S
- Capability maturity mapping
- Operating model canvas

**Competitive positioning**
- Strategic groups
- Perceptual / positioning maps
- Capability vs need matrix

**Strategic options / build vs buy**
- Build / partner / buy decision matrix
- Real options framing
- Make-or-break trade-off table

### Pick deliberately

State to the user:

> "For this question I'm going to use [framework 1] and [framework 2]. [One sentence on why each.] Plus a hypothesis tree to keep us MECE. Sound right, or do you want a different cut?"

Frameworks earn their place by sharpening the answer. If a framework wouldn't change a recommendation, don't include it.

---

## Step 8 — Build the analysis (pyramid principle)

Structure the deck as a top-down pyramid:

1. **Governing thought** (the answer to the core question, in one sentence)
2. **Three or four key supporting arguments** (MECE — mutually exclusive, collectively exhaustive)
3. **Evidence** (data, exhibits, analysis under each argument)

Use the **situation / complication / key question / answer** opening:

- **Situation**: One slide. Where the business is today, factually. From `business-context.md` and the inputs.
- **Complication**: One slide. What's changed, what's at risk, why we're asking this question now.
- **Key question**: One slide. The exact question from Step 1, displayed cleanly.
- **Answer**: One slide. The governing thought — your recommendation, in one sentence.

Then the body:
- **Key findings** (3–5 slides for Summary; 5–8 for Detailed; 8–15 for Extensive). Each finding = one slide. Headline at the top is the "so what", not a topic label.
- **Supporting exhibits** under each finding (charts, tables, maps).
- **Recommendation** (1 slide for Summary; 2–3 for Detailed/Extensive — what to do, sequencing, who owns it).
- **Risks and watch-outs** (1 slide).
- **Next steps / decisions needed** (1 slide).
- **Appendix** (Detailed/Extensive only — methodology, sources, deeper exhibits).

### "So what" headlines — non-negotiable

Every slide title is a complete sentence stating the conclusion of that slide. Not "Revenue trend" — instead "Revenue grew 18% but unit economics deteriorated as discounting widened." If you can't write a sentence headline for a slide, the slide doesn't earn its place.

### MECE check

Before drafting, list the 3–5 supporting arguments. Test:
- **Mutually exclusive**: no overlap between them
- **Collectively exhaustive**: together they cover the question

If two arguments overlap, merge them. If something obvious isn't covered, add it.

### Hypothesis-led, not data-tour

A consulting report is not a tour of everything you found. It is a structured argument. Every slide answers "how does this support the governing thought?" If a slide doesn't, cut it — even if the data is interesting.

---

## Step 9 — Source data and run the analysis

Now you actually do the analysis. Pull from:

- **Context files** (`business-context.md`, `competitive-context.md`)
- **Companies House accounts** (revenue, gross margin, EBITDA, headcount, cash, debt — multi-year if provided)
- **Website** (positioning, products, customer signals, recent news)
- **User-provided inputs** (P&L, customer data, decks)
- **Public competitor data** (if relevant — only the basics; don't fabricate)

For each finding, work back from the headline:

1. State the "so what" headline
2. Cite the data that supports it (with source noted on the slide)
3. Build the exhibit (chart, table, comparison)

**Never fabricate numbers.** If a number is needed and isn't available, say so on the slide ("Estimate based on industry benchmarks — to be validated with internal data") rather than inventing precision.

**Show your working in the appendix** for Detailed/Extensive reports. Board members can ignore it; sharp readers will check it.

---

## Step 10 — Apply voice (narrative sections only)

Load `my-voice.md`. Apply it **only** to:

- The exec summary narrative (the prose under the governing thought)
- The "next steps" framing
- Any commentary text outside structured analysis

The structural elements stay McKinsey:
- Slide headlines stay pyramid-style ("so what" sentences)
- Exhibit labels stay clean and analytical
- Framework structures (issue trees, 5 Forces) keep their conventional form

This means: the voice colours *how the leader is presenting the conclusions*, not *how the analysis is structured*. The deck still reads as a consulting report — but the narrative voice in the few prose paragraphs sounds like the leader, not generic AI.

Before drafting, run the user's voice anti-patterns from `my-voice.md` against your draft and strip anything that violates them.

---

## Step 11 — Build the deck

Use the `pptx` skill to build the deck. Read `pptx/SKILL.md` first.

### Branding

- **If `brand-context.md` exists**: use the colour palette, typography, and design rules from it. Logo on cover and section dividers. Brand-accurate exhibit colours.
- **If no `brand-context.md`**: use neutral consulting aesthetic — white background, charcoal (#2C2C2C) primary, mid-grey (#6B6B6B) secondary, single accent colour (deep blue #1F4E79 by default). Sans-serif body (Arial/Helvetica), serif optional for big numbers. No logo, no flourish.

### Slide architecture

Cover slide:
- Report title (the answer, not the question)
- Subtitle (the question being answered)
- Date, audience, "Prepared for [Leader name] / [Company]"

**No Tuitiv branding on the deck output.** Business deliverables — decks, briefings, board papers — are client-facing and should carry the client's brand only. Do not include "Prepared by tuitiv.ai", do not put a tuitiv wordmark in the footer, do not add any AI or Tuitiv attribution. The client does not want their stakeholders to know the output was AI-assisted. This applies to every business output the skill produces.

Section dividers (Detailed/Extensive only):
- One per major section: Situation, Findings, Recommendation, Appendix
- Plain, branded

Content slides:
- Headline at top (the "so what" sentence)
- Body: one main exhibit + supporting points (max 4 bullets)
- Source line at bottom in 8pt grey

### Exhibits

- Charts: clean, labelled, source-noted, no chartjunk
- Tables: shaded headers, no gridlines on body, clear hierarchy
- Frameworks: rendered visually (e.g., 2×2 matrix with the four quadrants labelled and the company plotted)
- Maps and process flows: simple, single-colour, no decoration

### Slide counts (firm)

| Depth | Slides | Composition |
|---|---|---|
| Summary | 8–12 | Cover, Sit/Comp/Q/A (4), 3–4 findings, 1 recommendation, next steps |
| Detailed | 18–22 | Above + section dividers, 5–7 findings with exhibits, 2 recommendation slides, risks, brief appendix |
| Extensive | 35–45 | Above + deep-dive sections, full benchmarking, sensitivities, methodology, full appendix |

If the deck is creeping past these counts, cut. Length is not depth.

---

## Step 12 — Save and present

Save the deck to:

```
Outputs/Strategy/YYYY-MM-DD-[topic]-consulting-report.pptx
```

Where `[topic]` is a short slug from the question — e.g., `2026-04-28-german-market-entry-consulting-report.pptx` or `2026-04-28-margin-compression-consulting-report.pptx`.

If a Companies House results report or other source PDFs were uploaded by the user, save them alongside in `Outputs/Strategy/sources/` so the working trail is preserved.

> **Filing:** `Strategy` is the right home for a consulting report, so this saves under `Outputs/Strategy/` by default. This follows the AI Amplified output-filing convention — outputs go in the category subfolder under `Outputs/` that fits, per the live list in `AI-Amplified-Programme/_categories.json`. If the review is really about one specific area the user would rather file elsewhere (e.g. a pure finance diagnostic → `Finance`), offer that instead; never create a brand-new category without asking. Then add one line for the file to `Outputs/_index.md` (date, title, category, status `draft`, a one-line summary, the path) and say where it went. If `AI-Amplified-Programme/programme-version.json` says `"outputs": "AI-Amplified-Programme/outputs"`, the client hasn't moved their outputs yet: use that folder and its `_index.md` instead.

Then show the file to the user with this app's tool for showing a file, if it has one (otherwise give its path as a link). Say:

> "Your consulting report is ready. The headline answer to your question — '[question]' — is on slide [n]. Open it and tell me where it lands wrong: any finding you'd argue with, any recommendation that doesn't reflect what you'd actually do, anything missing. We can iterate."

Offer:

> "Three useful follow-ups if you want them: (1) a one-page board summary version, (2) speaker notes for presenting it, (3) a Q&A prep sheet anticipating the questions your board will ask."

---

## Coaching principles to apply throughout

**The question is everything.** A weak question produces a weak report no matter how good the analysis. Spend the time in Step 1.

**No data tour.** Every slide answers the question. If a slide is "interesting but tangential", cut it. Tangents go in the appendix or the bin.

**MECE or it's not consulting.** If two findings overlap, you have one finding. Merge them.

**"So what" or it's not a headline.** A topic label ("Customer retention") is not a headline. A conclusion ("Retention has dropped 8 points in 12 months and is now below industry median") is. Every headline.

**Honesty about depth.** Padding a 10-slide answer to 40 slides is the cardinal sin. The leader's time and credibility are on the line. Tell them when the inputs don't support the depth they asked for and recommend the realistic alternative.

**Numbers are sourced or absent.** Never invent. If you don't have a number, either find a defensible estimate (with the basis stated) or omit and flag.

**Brand or neutral — never a hybrid.** Either fully apply the brand or fully use the neutral consulting palette. A half-branded deck looks unfinished.

**Voice colours, structure stays.** The user's voice goes in the prose. The pyramid, the MECE structure, the exhibit conventions — those stay McKinsey. Don't let the voice file talk you into informal slide headlines or rambling exhibits.

**Recommendations are decisions, not options.** A consulting report makes a recommendation. "Here are some things you could consider" is not a recommendation. Pick a path, defend it, name the trade-offs you accepted.

**The appendix is not a dumping ground.** Use it for working: methodology, sources, supporting exhibits, sensitivities. Not for ideas you couldn't fit in the body. If it's not in the body, it's not part of the answer.
