# HTML Preview Template Guide

Before saving the final SKILL.md, generate an HTML preview file so the user can see their brand rendered visually. This is the approval gate. Do not generate the final skill file until the user has reviewed and approved the preview.

## How to build the preview

Generate a single self-contained HTML file with all CSS inline (no external dependencies except Google Fonts). The file should look polished and professional, because it is the user's first impression of their brand as a system.

Use the user's actual Google Fonts import link in the `<head>`. Use their actual hex codes, border radii, and spacing values throughout.

## Structure of the preview

The preview has 7 sections, each showing a different aspect of the brand:

### Section 1: Header with brand name

A simple header using the primary brand color as the background, the heading font for the brand/business name, and the body font for a subtitle like "Brand Style Guide Preview." This immediately shows the user their primary color and heading font working together.

### Section 2: Color palette

Display each color as a swatch. Use a grid or flex layout.

For each color, show:
- A large square/rectangle filled with the color (at least 120x80px)
- The color name below in the body font
- The hex code below the name
- The role in smaller text (e.g., "Headlines, nav, hero backgrounds")

Group primary and secondary palettes with clear labels.

**Then show the approved background combinations.** For each combination, render a small card (200-300px wide) with:
- The background color filled
- A sample heading in the heading font using the text color
- A line of body text in the body font
- A sample button or link in the accent color
- A label like "Hero sections" or "Main content"

This is the most valuable part of the color section because it shows the user how their colors actually work together.

### Section 3: Typography

Show the full type scale rendered live:

```
DISPLAY HEADING (56-72px, heading font)
H1 HEADING (40-48px, heading font)
H2 Heading (32-40px, heading font)
H3 Heading (24-28px, heading font)
H4 Subheading (20-24px, body font semibold)
Body text lorem ipsum dolor sit amet (16px, body font regular)
Small text lorem ipsum (14px, body font regular)
CAPTION TEXT (11-12px, body font semibold, uppercase)
```

Use actual content-like text, not just "Heading 1." Use phrases that feel like the user's industry (e.g., for a coaching brand: "Leadership Starts With Clarity"). This makes the preview feel real.

If there are signature typographic treatments (italic accent words, uppercase rules, special tracking), show an example of each with a brief label explaining the rule.

### Section 4: Signature design elements

Render each signature element live. For example:

- If there is a highlight bar: show a headline with the highlight applied
- If there is an accent-edge card: show a card with the border treatment
- If there is a gradient section: render it with sample content on top

Include a small label above each element naming it and summarizing the rule (e.g., "Yellow Highlight Bar: max one per page, headlines only").

### Section 5: UI components

Show a row of buttons in each variant (primary, secondary, outline, ghost). If hover states are defined, add a note that says "hover to see the effect" and include the CSS hover transition.

Show 2-3 sample cards in their different styles (white bg, dark bg with accent edge, soft bg).

Show sample tags/pills in each color variant.

Show a sample form input with a label.

### Section 6: Photography direction (if applicable)

If the user defined photography rules, include a brief text summary of the direction (no actual photos needed, since we may not have their images). Use a placeholder area styled in the brand colors with text like:

"Photography: bright, aspirational, real. No stock. No overlays. Rounded corners (12px) in card layouts."

This reminds the user of their photo rules even though we cannot render actual images.

### Section 7: Sample page section

This is the most important part. Combine multiple elements into a realistic mini-section that looks like it could be part of an actual landing page, email, or marketing page. Include:

- A hero-style header with the primary background, a headline in the heading font (with any signature treatment applied), a subtitle in the body font, and a primary CTA button
- A content section with a secondary background, a heading, a paragraph of body text, and 2-3 cards side by side
- A footer-style bar with the primary brand color

This "sample page" is what makes the user go "yes, that's my brand" or "no, something's off." It shows the system working as a whole, not just individual pieces.

## Footer

At the bottom of the preview, include a small note in muted text:

"This is a preview of your brand style guide. Review each section and let me know if anything needs adjusting. Once approved, I will generate your final SKILL.md file."

## Generating the file

Save the HTML file to the user's workspace directory with a descriptive name like `brand-preview.html` or `[business-name]-brand-preview.html`.

Give the user the link and ask them to open it: "Here is a visual preview of your brand style guide. Take a look and let me know if the colors, fonts, and design elements feel right, or if anything needs adjusting."

## Handling feedback

If the user wants changes:
1. Update the data based on their feedback
2. Regenerate the HTML preview with the changes
3. Give them the updated link
4. Repeat until they approve

Common feedback patterns:
- "That color is too dark/light" - adjust the hex and regenerate
- "The heading font doesn't feel right" - suggest 2-3 alternatives, let them pick, regenerate
- "I don't like that design element" - swap it for an alternative, regenerate
- "It looks good but something feels off" - ask which section feels wrong, or ask if the overall energy matches their brand feel from Phase 1

Once they say something like "looks good," "approved," "yes," or "let's go," proceed to generating the final SKILL.md and saving the preview alongside it.
