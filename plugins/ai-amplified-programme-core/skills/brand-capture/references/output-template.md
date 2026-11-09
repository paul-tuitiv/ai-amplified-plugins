# Output Template

This is the skeleton for the SKILL.md file you generate at the end of the guided process. Replace all `{{placeholders}}` with the user's actual brand details. Remove any sections the user chose to skip (e.g., Photography Direction if they do not use photos).

Personalize the opening paragraph and the description field. The description is the primary trigger mechanism, so make it specific to the user's business and the types of outputs they create.

---

```markdown
---
name: {{skill-name}}
description: "{{User's Name/Business}}'s visual brand style guide. The single source of truth for colors, typography, spacing, signature design elements, logo usage, {{photography direction if applicable,}} UI patterns, and visual do's/don'ts. Use this skill whenever creating any visual output for {{User/Business}}: HTML pages, React components, social media graphics, presentations, web designs, landing pages, email templates, workbooks, PDFs, slide decks, or any design that needs to look like {{User/Business}}'s brand. Also use when the user asks to 'make it on brand,' 'match my style guide,' 'use my brand colors,' 'make it look like my website,' or references brand consistency for any visual deliverable. This skill covers the VISUAL side of the brand. For writing voice and tone, use a voice profile skill alongside this one."
---

# {{User's Name/Business}} Brand Style Guide

{{One paragraph describing the brand's overall visual identity. What does it feel like? What is the design philosophy? What should someone creating outputs immediately understand about this brand's aesthetic? Write this in a way that gives the AI the right mental model before reading the details.}}

---

## Color System

### Primary Palette

| Name | Hex | Role |
|------|-----|------|
| {{Color Name}} | {{#HEXCODE}} | {{When and where to use this color}} |
| {{Color Name}} | {{#HEXCODE}} | {{When and where to use this color}} |
| {{Color Name}} | {{#HEXCODE}} | {{When and where to use this color}} |

### Secondary Palette

| Name | Hex | Role |
|------|-----|------|
| {{Color Name}} | {{#HEXCODE}} | {{When and where to use this color}} |
| {{Color Name}} | {{#HEXCODE}} | {{When and where to use this color}} |

### Approved Background Combinations

{{List each approved background + text + accent combination. Number them. Include enough detail that the AI can pick the right combo without guessing.}}

1. **{{Background color}} BG + {{text color}} text + {{accent color}} accent** ({{When to use}})
2. **{{Background color}} BG + {{text color}} text + {{accent color}} accent** ({{When to use}})

{{Any color prohibitions, e.g., "Red is never used as a full background."}}

### CSS Variables

```css
:root {
  --primary: {{#hex}};
  --secondary: {{#hex}};
  --accent: {{#hex}};
  --white: {{#hex}};
  --black: {{#hex}};
  /* Add all colors with semantic names */
}
```

---

## Typography

{{State the font count rule, e.g., "Two fonts only. No exceptions."}}

### Font Stack

| Role | Font | Weight | Tracking | Use |
|------|------|--------|----------|-----|
| Headings | {{Font Name}} | {{Weight}} | {{Tracking}} | {{Where to use}} |
| Subheadings | {{Font Name}} | {{Weight}} | {{Tracking}} | {{Where to use}} |
| Body | {{Font Name}} | {{Weight}} | {{Tracking}} | {{Where to use}} |
| Labels | {{Font Name}} | {{Weight}} | {{Tracking}} | {{Where to use, e.g., UPPERCASE}} |

### Font Import

```html
<link href="{{Google Fonts URL or note about custom fonts}}" rel="stylesheet">
```

### Type Scale

| Level | Size | Font |
|-------|------|------|
| Display | {{size range}} | {{Font}} |
| H1 | {{size range}} | {{Font}} |
| H2 | {{size range}} | {{Font}} |
| H3 | {{size range}} | {{Font}} |
| H4/Sub | {{size range}} | {{Font}} |
| Body | {{size}} | {{Font}} |
| Small | {{size}} | {{Font}} |
| Caption | {{size}} | {{Font}} |

{{Any signature typographic treatments, e.g., "One emphasis word per headline gets italic + accent color."}}

Body copy max-width: {{value, e.g., 640px}} for readability. Line-height for body: {{value, e.g., 1.7-1.8}}.

---

## Signature Design Elements

{{Describe 2-4 distinctive visual elements that make the brand recognizable. For each one, include: what it is, CSS/code to build it, and rules for when and how to use it.}}

### 1. {{Element Name}}

{{Description of what it is and the visual effect it creates.}}

**How to build it:**
```css
{{CSS code}}
```

**Rules:**
{{When to use, when not to use, limits on frequency, which backgrounds it works on.}}

### 2. {{Element Name}}

{{Same structure as above.}}

---

## Logo

{{If the user provided logo details, document them here. If not, remove this section.}}

### Variants

| File | Description | Use When |
|------|-------------|----------|
| {{filename}} | {{description}} | {{context}} |

### Logo Rules
{{Minimum clear space, minimum size, what never to do with it.}}

---

## UI Elements

### Buttons

All buttons use `border-radius: {{value}}`. Font: {{font and weight}}.

| Type | Background | Text | Use |
|------|-----------|------|-----|
| Primary | {{color}} | {{color}} | {{when}} |
| Secondary | {{color}} | {{color}} | {{when}} |
| Outline | {{description}} | {{color}} | {{when}} |

Hover: {{behavior}}. Transition: {{easing}}.

### Cards
- `border-radius: {{value}}`
- Padding: {{value}}
- Hover: {{behavior}}
- Styles: {{list card style variants}}

### Form Inputs
- `border-radius: {{value}}`
- Border: {{description}}
- Focus: {{description}}

### Tags & Pills
- `border-radius: {{value}}`
- Variants: {{list}}
- Font: {{font, size, tracking}}

### Border Radius Scale

| Use | Radius |
|-----|--------|
| Buttons, inputs, pills | {{value}} |
| Cards, sections | {{value}} |
| Photos, thumbnails | {{value}} |
| Inner elements, icons | {{value}} |
| Tooltips, micro UI | {{value}} |

### Spacing Scale

{{List the spacing values. 8px increments are standard.}}

{{value}} (XS), {{value}} (SM), {{value}} (MD), {{value}} (LG), {{value}} (XL), {{value}} (2XL), {{value}} (3XL), {{value}} (Section padding)

---

## Photography Direction

{{Remove this entire section if the user does not use photography.}}

### Photo Style
{{Warm/cool, natural/studio, candid/posed, overall direction.}}

### Photo Treatments
{{How photos appear in layouts: rounded corners, borders, overlays, crops.}}

### Photography Don'ts
{{What to avoid.}}

---

## Social Media

{{Optional section. Include if the user creates social media graphics.}}

### Template Types
{{List the standard social graphic formats with dimensions and descriptions.}}

### Rules for Social Graphics
{{Consistent rules for social media visual output.}}

---

## Do's and Don'ts

### Always
{{List of positive rules. Aim for 5-10.}}

### Never
{{List of prohibitions. Aim for 5-10.}}
```

---

## Notes for whoever fills this in

When filling in this template:

1. **Be specific, not generic.** "Navy blue (#181D65) for headlines" is useful. "Use brand colors for text" is not.
2. **Include CSS code for anything buildable.** If there is a signature element, a button style, or a card treatment, provide the CSS.
3. **Write the opening paragraph to set the right mental model.** A reader should understand the brand's personality before reading a single hex code.
4. **Personalize the description field.** Include the user's business name and the specific types of outputs they create most often.
5. **Remove sections that do not apply.** A clean, relevant guide is better than a comprehensive one full of empty placeholders.
6. **Use the user's own language.** If they said "warm and approachable" during the interview, use those exact words.
