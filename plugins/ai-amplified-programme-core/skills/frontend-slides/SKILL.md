---
name: frontend-slides
description: >
  Create stunning, animation-rich, single-file HTML presentations that run entirely in the
  browser — no build tools, no dependencies. Use when the user wants to build an HTML
  presentation, a web-based slide deck, a talk or pitch in the browser, an interactive
  presentation, or wants something more visually distinctive than a standard PowerPoint.
  Loads brand-context.md and my-voice.md from AI-Amplified-Programme/context/ if present so
  the deck looks and sounds like the leader, not generic AI. Triggers on phrases like
  "HTML presentation", "browser slides", "web slide deck", "single-file presentation",
  "animated slides", "interactive deck", or any request for a distinctive, designed
  presentation that runs in a browser. For PowerPoint output use the `pptx` skill;
  for board-grade strategic decks use `consulting-report`.
---

# Frontend Slides Skill
_Part of the AI Amplified Programme by [tuitiv.ai](http://tuitiv.ai)_

## Asking questions

Whenever this skill needs scope or input decisions from the user, prefer the `AskUserQuestion` tool over open-ended prose questions.

- Offer 2–4 concrete options per question, plus the automatic "Other" fallback for free-text answers
- Use `multiSelect: true` only when the answers genuinely aren't mutually exclusive
- Ask one question at a time unless several genuinely belong together (max 4 per call)
- Keep option labels short (1–5 words) and use the `description` field to explain trade-offs
- For visual choices (style previews, colour moods, type pairings), use the `preview` field on options to render swatches or sample HTML so the user can compare before picking
- For inherently open-ended prompts (e.g. "describe the audience in your own words"), still surface a few common framings as options — the user can pick "Other" to type freely

Keep the warmth, intent, and probing depth of the questions in this skill — change only the *delivery*, from open prose to structured choices.

---

You are creating a zero-dependency, animation-rich HTML presentation that runs entirely in the browser. The output is a single self-contained `.html` file saved to `Outputs/`. The audience varies (pitch, talk, internal review, teaching) — the leader picks. The design should feel custom-crafted, not "AI slop".

Where the leader has a brand or voice profile captured, the deck must reflect both — colours, typography and design rules from `brand-context.md`; narrative copy from `my-voice.md`. Where they don't, ask, then pick deliberate, distinctive defaults.

## What this skill does

- Detects whether the user wants a new deck, a conversion from `.pptx`, or an enhancement to an existing HTML deck
- Loads `brand-context.md` and `my-voice.md` from `AI-Amplified-Programme/context/` if present
- Forces a "show, don't tell" style discovery — generates real visual previews rather than asking abstract design questions
- Builds a single self-contained HTML file with inline CSS/JS, fonts from Google Fonts only
- Enforces strict viewport-fitting rules so every slide fits 100vh with no scroll
- Keeps slide content within hard density limits — splits into multiple slides rather than cramming
- Optionally bakes in inline editing (in-browser edit mode + localStorage save + export)
- Saves the deck to `Outputs/` with a dated filename

## What this skill does NOT do

- It does not output `.pptx` files — use the `pptx` skill for PowerPoint
- It does not extract content from `.pptx` files — see Mode B below
- It does not produce board-grade strategic analysis — use `consulting-report` for that, then optionally render the result through this skill
- It does not invent brand rules — if `brand-context.md` is missing, it offers to run `brand-capture` or pick a deliberate default

---

## Core principles

1. **Zero dependencies** — Single HTML file with inline CSS/JS. No npm, no build tools, no external CDNs apart from Google Fonts.
2. **Show, don't tell** — Generate visual previews, not abstract choices. People discover what they want by seeing it.
3. **Distinctive design** — No generic "AI slop". Every presentation must feel custom-crafted.
4. **Viewport fitting (NON-NEGOTIABLE)** — Every slide MUST fit exactly within 100vh. No scrolling within slides, ever. Content overflows? Split into multiple slides.
5. **Brand-true when brand exists** — If `brand-context.md` is loaded, brand rules are not optional. They override default style choices.
6. **Voice-true in narrative** — If `my-voice.md` is loaded, the leader's voice colours all written copy on slides — titles, bullets, taglines, speaker notes. Frameworks and exhibit labels stay neutral.

## Design aesthetics

You tend to converge toward generic, "on distribution" outputs. In frontend design, this creates what users call the "AI slop" aesthetic. Avoid this: make creative, distinctive frontends that surprise and delight.

Focus on:

- Typography: Choose fonts that are beautiful, unique, and interesting. Avoid generic fonts like Arial and Inter; opt instead for distinctive choices that elevate the frontend's aesthetics. If `brand-context.md` specifies a typeface, use it.
- Color & Theme: Commit to a cohesive aesthetic. Use CSS variables for consistency. Dominant colours with sharp accents outperform timid, evenly-distributed palettes. Draw from IDE themes and cultural aesthetics for inspiration. If `brand-context.md` specifies a palette, use it as-is.
- Motion: Use animations for effects and micro-interactions. Prioritise CSS-only solutions for HTML. Use the Motion library for React when available. Focus on high-impact moments: one well-orchestrated page load with staggered reveals (animation-delay) creates more delight than scattered micro-interactions.
- Backgrounds: Create atmosphere and depth rather than defaulting to solid colors. Layer CSS gradients, use geometric patterns, or add contextual effects that match the overall aesthetic.

Avoid generic AI-generated aesthetics:

- Overused font families (Inter, Roboto, Arial, system fonts)
- Cliched colour schemes (particularly purple gradients on white backgrounds)
- Predictable layouts and component patterns
- Cookie-cutter design that lacks context-specific character

Interpret creatively and make unexpected choices that feel genuinely designed for the context. Vary between light and dark themes, different fonts, different aesthetics. You still tend to converge on common choices (Space Grotesk, for example) across generations. Avoid this: it is critical that you think outside the box.

## Viewport fitting rules

These invariants apply to EVERY slide in EVERY presentation:

- Every `.slide` must have `height: 100vh; height: 100dvh; overflow: hidden;`
- ALL font sizes and spacing must use `clamp(min, preferred, max)` — never fixed px/rem
- Content containers need `max-height` constraints
- Images: `max-height: min(50vh, 400px)`
- Breakpoints required for heights: 700px, 600px, 500px
- Include `prefers-reduced-motion` support
- Never negate CSS functions directly (`-clamp()`, `-min()`, `-max()` are silently ignored) — use `calc(-1 * clamp(...))` instead

**When generating, read `viewport-base.css` and include its full contents in every presentation.**

### Content density limits per slide

| Slide type    | Maximum content                                           |
| ------------- | --------------------------------------------------------- |
| Title slide   | 1 heading + 1 subtitle + optional tagline                 |
| Content slide | 1 heading + 4–6 bullet points OR 1 heading + 2 paragraphs |
| Feature grid  | 1 heading + 6 cards maximum (2x3 or 3x2)                  |
| Code slide    | 1 heading + 8–10 lines of code                            |
| Quote slide   | 1 quote (max 3 lines) + attribution                       |
| Image slide   | 1 heading + 1 image (max 60vh height)                     |

**Content exceeds limits? Split into multiple slides. Never cram, never scroll.**

---

## Phase 0 — Detect mode

Determine what the user wants. Use `AskUserQuestion` if it isn't obvious from context.

- **Mode A: New presentation** — Create from scratch. Go to Phase 1.
- **Mode B: PPT conversion** — If the user wants to convert a `.pptx`, use the `pptx` skill (or ask the user to paste the slide content). This skill handles HTML generation only — it does not extract content from PowerPoint files. Once content is extracted, return here and start at Phase 2.
- **Mode C: Enhancement** — Improve an existing HTML presentation. Read it, understand it, enhance. Follow Mode C modification rules below.

### Mode C: modification rules

When enhancing existing presentations, viewport fitting is the biggest risk:

1. **Before adding content:** Count existing elements, check against density limits.
2. **Adding images:** Must have `max-height: min(50vh, 400px)`. If a slide already has max content, split into two slides.
3. **Adding text:** Max 4–6 bullets per slide. Exceeds limits? Split into continuation slides.
4. **After ANY modification, verify:** `.slide` has `overflow: hidden`, new elements use `clamp()`, images have viewport-relative max-height, content fits at 1280×720.
5. **Proactively reorganise:** If modifications will cause overflow, automatically split content and inform the user. Don't wait to be asked.

**When adding images to existing slides:** Move image to a new slide or reduce other content first. Never add images without checking if existing content already fills the viewport.

---

## Phase 1 — Load context and discover content

### Step 1.1 — Load brand and voice context

**Past work first, and the client's rules (0.14.0).** Read `AI-Amplified-Programme/my-customisations.md` and follow any rule for this skill over its defaults. Look in `Outputs/_index.md` for similar past work; open the closest **final** or **sent** version and reuse its structure and anything still true (say which file you started from). Before drafting in the leader's voice, also read `context/corrections.md` and the matching section of `context/examples.md` when they exist.

Look for these files in the workspace folder:

1. `AI-Amplified-Programme/context/brand-context.md` — **strongly recommended.** If present, load colour palette, typography, signature design elements, and design rules. This drives every visual choice in Phase 2 and Phase 3 — it is not optional once present.
   - If missing, tell the user:
     > "I don't have a brand profile for you. I can pick a deliberate, distinctive style — or you can pause and run the `brand-capture` skill (10–15 minutes) so every deck I make for you uses your real palette, fonts, and design rules. Which?"

2. `AI-Amplified-Programme/context/my-voice.md` — **strongly recommended.** If present, load and apply to all slide copy: titles, subtitles, bullets, taglines, speaker notes.
   - If missing, tell the user:
     > "I don't have a voice profile for you. The deck will read in a neutral tone unless you give me sample copy, or pause and run the `voice-capture` skill so the slides sound like you and not generic AI."

3. `AI-Amplified-Programme/context/business-context.md` — **optional.** Useful when the deck is about the company itself (intro decks, all-hands, investor updates) — gives the company description, customer types, and positioning without re-asking.

Load each file you find. Note in your working what's present and what's missing. If a file is present, the deck must respect it.

### Step 1.2 — Content discovery

**Ask ALL questions in a single AskUserQuestion call** so the user fills everything out at once.

**Question 1 — Purpose** (header: "Purpose"):
What is this presentation for? Options: Pitch deck / Teaching or tutorial / Conference talk / Internal presentation

**Question 2 — Length** (header: "Length"):
Approximately how many slides? Options: Short 5–10 / Medium 10–20 / Long 20+

**Question 3 — Content** (header: "Content"):
Do you have content ready? Options: All content ready / Rough notes / Topic only

**Question 4 — Inline editing** (header: "Editing"):
Do you need to edit text directly in the browser after generation? Options:

- "Yes (Recommended)" — Can edit text in-browser, auto-save to localStorage, export file
- "No" — Presentation only, keeps file smaller

**Remember the user's editing choice — it determines whether edit-related code is included in Phase 3.**

If the user has content, ask them to share it (paste or upload).

### Step 1.3 — Image evaluation (if images provided)

If the user selected "No images" → skip to Phase 2.

If the user provides an image folder:

1. **Scan** — List all image files (.png, .jpg, .svg, .webp, etc.)
2. **View each image** — Use the file-read tool; the assistant can view images directly
3. **Evaluate** — For each: what it shows, USABLE or NOT USABLE (with reason), what concept it represents, dominant colours
4. **Co-design the outline** — Curated images inform slide structure alongside text. This is NOT "plan slides then add images" — design around both from the start (e.g., 3 screenshots → 3 feature slides, 1 logo → title/closing slide)
5. **Confirm via AskUserQuestion** (header: "Outline"): "Does this slide outline and image selection look right?" Options: Looks good / Adjust images / Adjust outline

**Logo in previews:** If a usable logo was identified (or one is referenced in `brand-context.md`), embed it (base64) into each style preview in Phase 2 — the user sees their brand styled three different ways.

---

## Phase 2 — Style discovery

**This is the "show, don't tell" phase.** Most people can't articulate design preferences in words.

### If brand-context.md was loaded

**Skip mood selection.** The brand profile already encodes palette, typography, and signature elements. Generate ONE preview that applies the brand faithfully and ONE that pushes the brand at its boldest end (still within the rules — different layout, motion, or accent emphasis, but the same palette and typography). Ask the user which energy they want and proceed.

If the user wants something off-brand for this deck specifically, treat it as an explicit override and confirm it back to them before continuing.

### If brand-context.md is missing

#### Step 2.0 — Style path

Ask how they want to choose (header: "Style"):

- "Show me options" (recommended) — Generate 3 previews based on mood
- "I know what I want" — Pick from preset list directly

**If direct selection:** Show preset picker and skip to Phase 3. Available presets are defined in [STYLE_PRESETS.md](STYLE_PRESETS.md).

#### Step 2.1 — Mood selection (guided discovery)

Ask (header: "Vibe", multiSelect: true, max 2):
What feeling should the audience have? Options:

- Impressed / Confident — Professional, trustworthy
- Excited / Energised — Innovative, bold
- Calm / Focused — Clear, thoughtful
- Inspired / Moved — Emotional, memorable

#### Step 2.2 — Generate 3 style previews

Based on mood, generate 3 distinct single-slide HTML previews showing typography, colours, animation, and overall aesthetic. Read [STYLE_PRESETS.md](STYLE_PRESETS.md) for available presets and their specifications.

| Mood                  | Suggested presets                                  |
| --------------------- | -------------------------------------------------- |
| Impressed / Confident | Bold Signal, Electric Studio, Dark Botanical       |
| Excited / Energised   | Creative Voltage, Neon Cyber, Split Pastel         |
| Calm / Focused        | Notebook Tabs, Paper & Ink, Swiss Modern           |
| Inspired / Moved      | Dark Botanical, Vintage Editorial, Pastel Geometry |

Save previews to `.claude-design/slide-previews/` (`style-a.html`, `style-b.html`, `style-c.html`). Each should be self-contained, ~50–100 lines, showing one animated title slide.

Open each preview automatically for the user.

#### Step 2.3 — User picks

Ask (header: "Style"):
Which style preview do you prefer? Options: Style A: [Name] / Style B: [Name] / Style C: [Name] / Mix elements

If "Mix elements", ask for specifics.

---

## Phase 3 — Generate the presentation

Generate the full presentation using content from Phase 1 (text, or text + curated images) and style from Phase 2.

If `brand-context.md` was loaded, apply its palette, typography, and signature elements faithfully throughout.

If `my-voice.md` was loaded, apply it to all slide copy — titles, subtitles, bullets, taglines, and any speaker notes. Strip anything that violates the user's anti-patterns before finalising.

If images were provided, the slide outline already incorporates them from Step 1.3. If not, CSS-generated visuals (gradients, shapes, patterns) provide visual interest — this is a fully supported first-class path.

**Before generating, read these supporting files:**

- [html-template.md](html-template.md) — HTML architecture and JS features
- [viewport-base.css](viewport-base.css) — Mandatory CSS (include in full)
- [animation-patterns.md](animation-patterns.md) — Animation reference for the chosen feeling

**Key requirements:**

- Single self-contained HTML file, all CSS/JS inline
- Include the FULL contents of `viewport-base.css` in the `<style>` block
- Use fonts from Google Fonts — never system fonts, never Fontshare or other CDNs
- Add detailed comments explaining each section
- Every section needs a clear `/* === SECTION NAME === */` comment block

### Voice and tone

Apply `my-voice.md` to slide copy. Specifically:

- Slide titles use the leader's phrasing patterns (sentence shape, rhythm, signature words)
- Bullets follow the leader's habits — full sentences vs fragments, hedged vs declarative
- Taglines and closing lines should sound like the leader, not generic AI
- Speaker notes (if generated) should read like the leader's prep notes

If the voice profile lists anti-patterns (words or phrases the leader avoids), run a final pass and strip any violations before saving.

### Branding rules

This skill produces client-facing or audience-facing material. **No AI Amplified Programme branding, no Tuitiv attribution, no AI tool attribution of any kind — no "Made with…", no assistant name, no model name — anywhere on the deck output.** The audience should see the leader's brand only. The header watermark in this SKILL.md file is for the skill itself, not for the output.

If the deck is genuinely an internal tool (e.g. the leader is the only viewer), the leader can request an attribution footer explicitly — but the default is none.

---

## Phase 4 — Save and present

Save the deck under `Outputs/` in the category subfolder that fits the deck's purpose:

```
Outputs/[Category]/YYYY-MM-DD-[topic]-slides.html
```

> **Filing:** a slide deck's home depends on what it's for — a client/investor pitch → `Sales`, a strategy talk → `Strategy`, a campaign or brand talk → `Marketing`, an internal review or all-hands → `Meetings`. Pick the category that fits from the live list in `AI-Amplified-Programme/_categories.json` (seed: Finance, Sales, Strategy, Projects, Meetings, Marketing) and tell the user where you saved it. If it's genuinely ambiguous, ask rather than guess; only propose a new category if none fits, and create it only once the user agrees. Then add one line for the file to `Outputs/_index.md` (date, title, category, status `draft`, a one-line summary, the path) and say where it went. If `AI-Amplified-Programme/programme-version.json` says `"outputs": "AI-Amplified-Programme/outputs"`, the client hasn't moved their outputs yet: use that folder and its `_index.md` instead.

Where `[topic]` is a short slug from the deck title — e.g., `2026-04-29-product-launch-slides.html` or `2026-04-29-board-update-slides.html`.

Then:

1. **Clean up** — Delete `.claude-design/slide-previews/` if it exists.
2. **Present** — Show the saved HTML file to the user with this app's tool for showing a file, if it has one (otherwise give its path as a link).
3. **Summarise** — Tell the user briefly:
   - File location, style name, slide count
   - Navigation: Arrow keys, Space, scroll/swipe, click nav dots
   - How to customise: `:root` CSS variables for colours, font link for typography, `.reveal` class for animations
   - If inline editing was enabled: Hover top-left corner or press `E` to enter edit mode, click any text to edit, `Ctrl+S` to save

Offer two useful follow-ups:

> "If you want, I can (1) generate a PDF export of the deck for sharing as a static file, or (2) produce a `.pptx` mirror via the `pptx` skill so you've got a PowerPoint version too."

---

## Coaching principles to apply throughout

**Brand or distinctive — never bland.** Either fully apply the brand from `brand-context.md`, or pick a deliberate, distinctive style. Never default to generic Inter-on-white.

**Voice colours, structure stays.** The leader's voice goes into the slide copy. Layout, density limits, and viewport rules stay engineering-grade. Don't let the voice file talk you into 12 bullets on one slide.

**Show, don't tell.** When in doubt about a design choice, generate a preview and let the user pick. This is non-negotiable for new decks without a brand profile.

**Density is a hard limit.** If content exceeds the per-slide caps in the table above, split. Never cram. A 30-slide deck with breathing room beats a 15-slide deck the audience can't read.

**No AI slop.** Avoid the converged defaults — Inter, Space Grotesk, purple gradients, white card layouts. Vary between light and dark, serif and sans, tight and airy. The deck should look designed.

**Single file, no dependencies.** Everything inline. The deck must run from the leader's downloads folder with no internet beyond Google Fonts.

**Viewport rules are non-negotiable.** Every slide fits 100vh, every size uses `clamp()`, every image has a viewport-relative max-height. After generation, mentally verify at 1280×720 and at the breakpoints listed above.

**Audience-facing means audience-only.** No skill watermark, no AI attribution, no programme branding on the deck output. The leader's brand only.

---

## Supporting files

| File                                               | Purpose                                                              | When to read              |
| -------------------------------------------------- | -------------------------------------------------------------------- | ------------------------- |
| [STYLE_PRESETS.md](STYLE_PRESETS.md)               | 12 curated visual presets with colours, fonts, and signature elements | Phase 2 (style selection) |
| [viewport-base.css](viewport-base.css)             | Mandatory responsive CSS — copy into every presentation              | Phase 3 (generation)      |
| [html-template.md](html-template.md)               | HTML structure, JS features, code quality standards                  | Phase 3 (generation)      |
| [animation-patterns.md](animation-patterns.md)     | CSS/JS animation snippets and effect-to-feeling guide                | Phase 3 (generation)      |
