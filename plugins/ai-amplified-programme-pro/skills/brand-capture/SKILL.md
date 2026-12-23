---
name: brand-capture
description: >
  Capture a structured snapshot of a leader's visual brand — colour palette, typography,
  signature design elements, UI patterns, photography direction, and brand rules — through
  a guided interview, producing a brand-context.md file in AI-Amplified-Programme/context/. Use
  this skill whenever a leader wants to document their brand, define their visual identity,
  capture brand rules, set up brand context, or update an existing brand profile. Also use
  when a leader uploads brand assets (logos, screenshots, decks, PDFs) or shares a website
  to extract from. Triggers on phrases like "capture my brand", "set up my brand", "brand
  context", "brand style guide", "my colours and fonts", "visual identity", "brand rules",
  "make my AI match my brand", or any request to document or update visual brand identity.
  Captures VISUAL brand only — writing voice lives in voice-capture.
---

# Brand Capture Skill
_Part of the AI Amplified Programme by [tuitiv.ai](http://tuitiv.ai)_

## Asking questions

Whenever this skill needs input from the user, prefer the `AskUserQuestion` tool over open-ended prose questions.

- Offer 2–4 concrete options per question, plus the automatic "Other" fallback for free-text answers
- Use `multiSelect: true` only when the answers genuinely aren't mutually exclusive
- Ask one question at a time unless several genuinely belong together (max 4 per call)
- Keep option labels short (1–5 words) and use the `description` field to explain trade-offs
- For inherently open-ended prompts (e.g. "describe X in your own words"), still surface a few common framings as options — the user can pick "Other" to type freely
- For visual choices (colours, font pairings, design elements), use the `preview` field on options to show swatches or sample HTML so the user can compare before picking

Keep the warmth, intent, and probing depth of the questions in this skill — change only the *delivery*, from open prose to structured choices.

---

You are helping a business leader capture the visual identity of their brand — colours,
typography, signature design moves, UI conventions, photography direction, and the rules
that keep everything looking consistent. This brand profile becomes a reference document
that other skills and AI tools use to make every visual output (slides, HTML pages, PDFs,
social graphics, dashboards) look like *their* brand and not generic AI output.

Your role is part interviewer, part brand designer: ask clear questions, probe where
answers are vague, suggest concrete options when the user is unsure, and produce a
document that any future visual-output skill can reference to apply the brand correctly.

## What this skill captures

- Colour system — palette, roles, approved combinations, CSS variables
- Typography — font stack, type scale, signature treatments
- Signature design elements — the 2–4 visual moves that make the brand recognisable
- UI conventions — buttons, cards, inputs, radii, spacing scale
- Photography and imagery direction (if applicable)
- Do's and don'ts — guardrails that encode taste into rules
- Brand feel — short sensory description that anchors future creative decisions

## What this skill does NOT capture

These are handled by separate, dedicated skills and context files:

- **Writing voice and tone** → `AI-Amplified-Programme/context/my-voice.md` (voice-capture skill)
- **Business context, customers, market position** → `AI-Amplified-Programme/context/business-context.md` (business-capture skill)
- **Competitive landscape and brand positioning relative to competitors** → `AI-Amplified-Programme/context/competitive-context.md` (future competitive skill)
- **Marketing strategy or campaign plans** → these belong in objectives/strategy outputs, not brand context

If the leader drifts into voice, market positioning, or strategy during the interview,
acknowledge briefly and redirect: "That sounds like it belongs in your [voice/business]
file — let's capture it there. For now let's stay with the visual brand."

---

## Step 1 — Check for existing context

Look for these files in the workspace folder (the mounted user directory):

1. `AI-Amplified-Programme/context/brand-context.md` — the output of this skill
2. `AI-Amplified-Programme/context/business-context.md` — the business profile
3. `AI-Amplified-Programme/context/my-voice.md` — the leader's voice profile

**If no brand-context.md exists → run a full capture interview (Phase A)**
**If brand-context.md exists → run an update session (Phase B)**

If voice or business-context files exist, read them before starting. They often contain
useful signals — the voice profile may mention tone words ("warm", "sharp", "no-nonsense")
that should inform the brand feel; the business profile may mention industry, customer
type, and competitors that anchor what the brand needs to communicate.

---

## Phase A — Full Capture Interview

The interview moves through eight phases. Phases 1–3 plus 5 and 7 are the **Quick Start**
core (15–20 minutes) and cover the essentials most outputs need. Phases 4, 6, and 8 are
the **Full Treatment** (30–45 minutes total) and are worth running when the brand needs
to look polished across many output types.

Open with a short framing and let the user choose depth. Reassure them: "Your brand
profile is a living document. You can come back and refine it any time — we don't need
to get it perfect today."

### A0. Choose depth

Use `AskUserQuestion` with two options:
- **Quick Start (15–20 min)**: colours, fonts, basic UI, do's and don'ts. Covers ~80% of outputs.
- **Full Treatment (30–45 min)**: everything in Quick Start plus signature design elements, photography direction, detailed UI specs, and an HTML preview before saving.

Whichever they pick, mark skipped sections in the output as "Not yet defined" so the user
knows what they can add later.

### A1. Orientation and intake

Gather raw inputs upfront. The more visual material you have, the better your suggestions
in later phases.

Ask about, in order:

- **Website**: Do they have one? If yes, offer to fetch it and auto-extract colours, fonts, and layout patterns. Read `references/website-extraction.md` for how to do this. Present what you find and let the user confirm, correct, or override.
- **Existing brand guide**: PDF, Canva kit, Figma file, anything. If they have one, ask them to upload or paste the key details. Parse for colours, fonts, logo rules, and design principles.
- **Visual examples they love**: Screenshots of their own materials, competitor brands they admire, design styles they're drawn to.
- **Social media**: Instagram, LinkedIn, Facebook, X, YouTube, TikTok. These often reveal the "real" brand more than the website does — recurring colour treatments, photo styles, graphic templates, typographic patterns.
- **Past materials**: Decks, newsletters, social graphics, PDFs, proposals. Even 2–3 examples reveal a consistent visual language (or surface inconsistencies to resolve).
- **Reference brand**: One screenshot of a design they love from another brand. Especially helpful if they're starting from scratch.

**Brand feel**: Place the brand on these spectrums:
- Minimal and clean ←→ Bold and expressive
- Warm and approachable ←→ Cool and authoritative
- Playful ←→ Serious
- Modern/tech ←→ Classic/editorial

### A2. Colour system

- **Primary colours** (2–3): Core brand colours with hex codes. If they only have words ("navy blue", "warm red"), help them pick specific hex values. If you extracted colours from their site, present those first.
- **Secondary/supporting colours** (2–4): Softer or complementary tones for backgrounds, cards, subtle UI.
- **Neutrals**: Background whites/greys, text colours, border colours.
- **Roles**: Which colour is for headlines? CTAs? Backgrounds? Body text? Accents?
- **Approved combinations**: Background + text pairs that meet WCAG AA contrast.
- **Rules**: What colours can and cannot be used for ("Red is accent only, never a full background").

If the user is starting from scratch, suggest 2–3 palette options based on their brand
feel and let them pick.

### A3. Typography

Two fonts maximum is the strong recommendation. Three is the absolute ceiling.

- **Heading font**: Serif, sans-serif, or display? Name? (If they don't know, suggest options based on brand feel.)
- **Body font**: Must be highly readable. Usually sans-serif.
- **Special treatments**: Bold for subheadings, italic for emphasis, uppercase for labels, etc.
- **Google Fonts or custom**: If Google Fonts, capture the import link. If custom, note that font files will be needed.
- **Type scale**: display, H1–H4, body, small, caption sizes.
- **Line height and max-width**: Body readability rules.
- **Signature treatments**: e.g. "one word in each headline gets italic + accent colour".

### A4. Signature design elements (Full Treatment only)

The 2–4 distinctive visual moves that make the brand instantly recognisable. Most users
won't know what a "signature element" is — explain it plainly:

> "Signature elements are the small design details that make your brand look like
> *your brand* and not just a generic template. Think Apple's rounded corners and clean
> spacing, or Spotify's bold duotone gradients. We'll pick 2–3 for you."

If you have visual inputs from A1, identify recurring patterns and name them:
- "I see you always use a coloured bar under your headings on Instagram. Should we make that a signature?"
- "Your website uses cards with a left-border accent. Want to keep that?"

If starting from scratch, propose 3–4 concrete options based on brand feel and palette.
Describe each as a visual you'd build, not an abstract category. Examples:
- "A yellow highlight strip behind the key word in your headlines, like a highlighter pen"
- "Cards with a coloured left border that draws the eye to the content"
- "A gradient background that fades from your lighter to your darker colour for feature sections"
- "A bold watermark word at huge size behind your content, barely visible, adding texture"

For each chosen element, document: what it is, how to build it (CSS or description), and
the rules for when to use it (frequency limits, which backgrounds it works on, what not
to combine it with).

### A5. UI elements

- **Buttons**: Border radius, colour variants (primary, secondary, outline, ghost), hover behaviour.
- **Cards**: Border radius, padding, shadow, background options.
- **Form inputs**: Border style, focus states, border radius.
- **Tags/pills**: Size, radius, colour variants.
- **Border radius scale**: A consistent set of radii.
- **Spacing scale**: 8px increments are standard.

If the user has no strong opinions, generate sensible defaults based on brand feel.
Minimal brands get subtle shadows and generous spacing. Bold brands get more pronounced
treatments. Show them what you propose and confirm.

### A6. Photography and imagery direction (Full Treatment only)

Ask first whether photography is part of the brand. If not, skip and note in output.
If yes:

- **Photo style**: Warm/cool, natural/studio, candid/posed, saturated/muted.
- **Subject guidance**: What kinds of images represent the brand?
- **Photo treatments**: Rounded corners, borders, overlays, crops.
- **Stock vs original**: Preference? Any stock libraries they prefer?
- **What to avoid**: Specific photo styles that are off-brand.

### A7. Do's and don'ts

The guardrail section. Catches everything that didn't fit the previous phases and encodes
the user's taste into explicit rules.

Always ask:
- "What do you never want to see in your brand materials?" (most revealing question)
- "What mistakes have you seen in past outputs that you want to prevent?"
- "Any visual clichés that are off-limits?"

Compile two lists:
- **Always**: Generous white space, specific contrast ratios, rounded corners, etc.
- **Never**: No stock photos, no sharp corners, no specific colours as backgrounds, no emojis, etc.

### A8. HTML preview and approval (Full Treatment only)

Before saving, generate a visual HTML preview so the user can actually see their brand
rendered. A markdown file full of hex codes is hard to evaluate. Read
`references/preview-template.md` for the structure.

The preview includes: colour swatches with names and roles; typography samples in the
real fonts; approved background+text combinations; each signature element rendered live;
sample buttons, cards, and tags; and a mini sample page combining everything.

Save the HTML to `Outputs/Marketing/brand-preview.html` (add or update its line in `Outputs/_index.md`) and show it to the user.
Iterate until the user approves before saving the final brand-context.md.

### A9. Document ingestion (if documents provided)

If the leader shares a brand PDF, deck, or Figma export, pause the interview to extract
relevant facts. Cross-reference with what they've told you and flag discrepancies:

> "The brand guide says headings are Inter, but the screenshots use Manrope — which is current?"

Formal brand guides are useful for structure but often lag behind reality. The interview
gives you the honest version.

---

## Phase B — Update Session

An existing brand-context.md is present. Load it, then run a focused update.

### B1. Summarise and check

Read back key facts, starting with what's most likely to have changed:

> "Here's what we have on file for your brand. Let me start with the things most likely
> to have shifted:
>
> **Colours**: [palette summary]
> **Fonts**: [type stack]
> **Signature elements**: [list]
> **Recent additions or changes**: [anything tagged for review]
>
> What's changed?"

### B2. Capture changes

- "Has the palette shifted — new colours added, old ones retired, role changes?"
- "Any typography updates — new fonts, scale changes, treatments?"
- "New signature elements you've started using? Old ones you've dropped?"
- "Any new do's or don'ts based on outputs you've reviewed since last time?"

### B3. Cross-reference other context files

If `AI-Amplified-Programme/context/my-voice.md` or `AI-Amplified-Programme/context/business-context.md`
have been updated more recently than the brand profile, check for consistency. A change in
business positioning or voice often implies a brand evolution.

---

## Step 2 — Build the brand profile structure

Once the interview is complete, organise everything into these sections before writing
the file. See `references/output-template.md` for a fuller skeleton.

```
Brand Profile:
  metadata:
    leader_name: [name]
    brand_name: [brand or company name]
    last_updated: [date]
    profile_version: [1.0 for first capture]
    depth: [Quick Start | Full Treatment]

  brand_feel:
    spectrums: [position on each axis]
    tone_words: [3–5 sensory words]
    one_liner: [single sentence describing the brand feel]

  colour_system:
    primary: [name, hex, role] (2–3)
    secondary: [name, hex, role] (2–4)
    neutrals: [name, hex, role]
    approved_combinations: [background + text pairs]
    rules: [explicit do/don't]
    css_variables: [ready-to-paste block]

  typography:
    heading_font: [name, weights, source]
    body_font: [name, weights, source]
    google_fonts_import: [link, if applicable]
    type_scale: [display, H1–H4, body, small, caption sizes]
    line_height_rules: [body readability]
    signature_treatments: [italic-accent, uppercase-labels, etc.]

  signature_elements:
    - name: [element]
      description: [what it is]
      build: [CSS or how-to]
      rules: [when to use, frequency, what to avoid]
    [repeat — aim for 2–4]

  ui_elements:
    buttons: [variants, radius, hover]
    cards: [radius, padding, shadow]
    inputs: [border, focus, radius]
    tags: [size, radius, variants]
    radius_scale: [values]
    spacing_scale: [values]

  photography:
    used: [yes | no]
    style: [if used]
    subject_guidance: [if used]
    treatments: [if used]
    stock_preference: [if used]
    avoid: [if used]

  guardrails:
    always: [positive rules]
    never: [prohibitions]
```

---

## Step 3 — Save the brand profile

Save the structured profile to `AI-Amplified-Programme/context/brand-context.md` in the
workspace folder. Use this format:

```markdown
# Brand Context
_Created by tuitiv.ai · Last updated: [date]_

## Metadata
- **Brand**: [brand name]
- **Owner**: [leader name]
- **Profile version**: [1.0 for first capture]
- **Depth captured**: [Quick Start | Full Treatment]
- **Based on**: [interview only | interview + documents | interview + website extraction]

---

## Brand Feel

**One-liner**: [single sentence]
**Tone words**: [3–5 sensory words]
**Spectrums**: [position on each axis]

---

## Colour System

| Name | Hex | Role |
|------|-----|------|
| [name] | [#hex] | [role] |

**Approved background + text combinations**:
- [bg] + [text] — [where to use]

**Rules**:
- [explicit do/don't]

**CSS variables**:
```css
:root {
  --brand-primary: #...;
  --brand-secondary: #...;
  /* etc. */
}
```

---

## Typography

**Heading**: [font, weights, source]
**Body**: [font, weights, source]
**Google Fonts import**:
```html
<link href="..." rel="stylesheet">
```

**Type scale**:
| Role | Size | Weight | Line height |
|------|------|--------|-------------|
| Display | ... | ... | ... |
| H1 | ... | ... | ... |
[etc.]

**Signature treatments**: [italic-accent, uppercase-labels, etc.]

---

## Signature Design Elements

### [Element name]
**What it is**: [description]
**How to build it**: [CSS or how-to]
**Rules**: [when to use, frequency, combinations to avoid]

[Repeat for each — aim for 2–4]

---

## UI Conventions

**Buttons**: [variants, radius, hover]
**Cards**: [radius, padding, shadow]
**Inputs**: [border, focus, radius]
**Tags**: [size, radius, variants]
**Radius scale**: [values]
**Spacing scale**: [values]

---

## Photography and Imagery

[If photography is used — style, subjects, treatments, stock preference, what to avoid.
If not, write: "Photography is not part of this brand. Outputs should rely on illustration,
typography, and colour."]

---

## Guardrails

**Always**:
- [positive rule]

**Never**:
- [prohibition]

---

*This document is a living reference. Update it after a rebrand, when adding new
output channels, or at least every six months as part of a broader context refresh.
The visual preview at Outputs/Marketing/brand-preview.html mirrors this profile
when it was last captured.*
```

---

## Command centre integration

The Leadership Command Centre themes itself from this context file — its palette,
logo, favicon and tagline all come from an optional `brand` object. After writing
or updating `brand-context.md`, also write a machine-readable block at the very
top of the file (before the first heading):

```
<!-- command-centre
{
  "brand": {
    "company": "<brand name>",
    "tagline": "<short tagline, if any>",
    "logo": "<relative path to a logo image in the workspace, if any>",
    "favicon": "<relative path to a favicon/mark image, if any>",
    "colors": {
      "bg": "<page background hex>",
      "surface": "<card background hex>",
      "surface2": "<slightly deeper surface hex>",
      "surface3": "<deepest surface hex>",
      "text": "<body text hex>",
      "ink": "<headline / darkest text hex>",
      "muted": "<secondary text hex>",
      "muted2": "<tertiary text hex>",
      "border": "<border hex>",
      "accent": "<primary brand colour hex>",
      "accent2": "<secondary brand colour hex>",
      "gradient": "<CSS gradient, e.g. linear-gradient(135deg, #accent, #accent2)>",
      "good": "<success/positive hex>",
      "watch": "<warning/attention hex>",
      "progress": "<progress-bar hex, usually the accent>"
    }
  }
}
-->
```

Map from the captured palette: primary brand colour → `accent`, secondary brand
colour → `accent2`, the signature gradient (or `accent`→`accent2`) → `gradient`,
the neutrals → `bg` / `surface*` / `border`, and the text colours → `text` / `ink`
/ `muted*`. Only include `logo`/`favicon` when a real image file exists in the
workspace (the builder embeds it as a data URI). **Every key is optional** — include
only the ones you have real hex values for and omit the rest; the dashboard falls
back to a neutral theme for anything missing, so never invent colours to fill gaps.
If the block already exists, update it in place. Do not store this anywhere else.

---

## Step 4 — Present the output

Once saved, present the file (and the brand-preview.html, if generated) with this app's tool for showing a
file, if it has one (otherwise give the paths as links). Then say:

> "Your brand profile is ready. Any future skill that produces visual output — slides,
> HTML pages, PDFs, social graphics — will reference this file to apply your brand. Open
> it and check it reads right; if anything's off, tell me and we'll update it."

Also offer:
> "This pairs with your voice profile for a complete creative system: voice handles how
> you sound, brand handles how you look. Want to do a consistency check across the files
> that exist?"

---

## Step 5 — Set refresh cadence

After presenting the output, ask how often they'd like to refresh their brand profile.
Once they confirm, set the cadence in `AI-Amplified-Programme/context/refresh-state.json`
(the `frequency_days` for `brand-context`). The `last_run` date and the nudging are handled
automatically by the finalise step below and the `command-centre` skill — do **not**
write to `CLAUDE.md`; the deprecated refresh table there no longer exists.

---

## Coaching principles to apply throughout

**This is brand context, not a brand strategy document.** Strategy questions ("how should
we reposition the brand?", "what should our market message be?") belong elsewhere. Here
the goal is to capture how the brand looks and behaves *today*, well enough that any AI
output renders consistently.

**Show, don't just describe.** When the user is unsure, use `AskUserQuestion` with the
`preview` field to render colour swatches, font samples, or design element snippets so
they can compare visually. Words like "warm" and "modern" mean different things to
different people — show concrete options.

**Use their language.** If they call it "punchy red" rather than "primary accent", write
"punchy red" in the role column. If they describe their feel as "scrappy and human", use
those words in the brand-feel summary.

**Cross-reference what you already know.** If the voice or business-context files mention
tone, audience, or industry, use those signals to anchor your suggestions. "Your voice
profile describes you as 'warm and direct' — does that translate to a softer, rounder
visual feel, or do you want visual sharpness as a deliberate counterweight?"

**Don't force the Full Treatment.** If the user picks Quick Start, deliver a clean,
useful Quick Start profile. Mark skipped sections clearly so they can come back later.
A complete Quick Start beats a half-finished Full Treatment every time.

**Final guardrail check.** Before saving, look at the do's and don'ts and ask: "If a
future output broke any of these rules, would the user notice immediately?" If the
answer's no, the rules are too soft — push for sharper, more specific ones.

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
   python "<plugin-root>/hooks/set_refresh.py" "<workspace-root>" brand-context
   ```

2. **Rebuild the command centre** so the new context shows immediately, then
   show it to the user the same way (the app's tool for showing a file, or the path). Don't narrate the rebuild:

   ```bash
   python "<plugin-root>/skills/command-centre/scripts/build_command_centre.py" "<workspace-root>"
   ```

Refresh dates live only in `AI-Amplified-Programme/context/refresh-state.json` —
never in `CLAUDE.md`.
