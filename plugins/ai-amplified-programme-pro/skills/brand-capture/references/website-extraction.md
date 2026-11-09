# Website Extraction Guide

When a user provides their website URL, use this process to auto-extract brand elements before asking them to fill in details manually. This saves time and gives the user a strong starting point to confirm or override.

## Step 1: Fetch the website

Use whatever web-fetch capability the product provides to retrieve the homepage HTML. If the homepage does not load, try the most common pages: `/about`, `/services`, `/contact`.

If the fetch fails entirely (blocked, paywall, etc.), tell the user you could not access the site and move to manual input. Do not try alternative methods.

## Step 2: Extract colors

Parse the HTML and any inline CSS or linked stylesheets for color values.

**What to look for:**

1. **CSS custom properties (variables):** Search for `--` prefixed variables in `:root` or `body` selectors. These are often the brand palette defined by the designer.
2. **Repeated hex/rgb values:** Count occurrences of color values across the CSS. The most frequently used non-black/white colors are likely brand colors.
3. **Key selectors:** Look at colors applied to:
   - `h1, h2, h3` (heading color)
   - `a` (link color, often the accent)
   - `.btn, button, [class*="button"]` (CTA color)
   - `nav, header, footer` (navigation colors, often primary brand)
   - `body, main` (background and text colors)
4. **Meta theme-color:** Check for `<meta name="theme-color" content="#hex">` in the `<head>`.
5. **Background colors on hero/header sections:** Often the primary brand color.

**How to present findings:**

Create a table of extracted colors with:
- The hex value
- Where you found it (e.g., "Header background," "H1 text color," "Button background")
- A suggested role (Primary, Secondary, Accent, Background, Text)

Tell the user: "Here is what I found on your website. Let me know if these are right, if any are wrong, or if there are colors missing."

## Step 3: Extract typography

**What to look for:**

1. **Google Fonts imports:** Search for `fonts.googleapis.com` in `<link>` tags or `@import` rules. This gives you the exact font names and weights.
2. **@font-face declarations:** These indicate custom fonts. Note the font-family name.
3. **font-family on key elements:** Check `body`, `h1-h6`, `.btn`, and any prominent class names.
4. **font-weight and font-size patterns:** Note the weights used for headings vs. body and the size scale.

**How to present findings:**

List the fonts found, the weights loaded, and where each one is used. If Google Fonts, include the import URL.

## Step 4: Extract design patterns

Look for distinctive visual treatments that indicate brand style:

1. **Border radius:** Check button, card, and input elements. Are they sharp (0-4px), moderately rounded (8-16px), or pill-shaped (50px+/100px)?
2. **Shadow style:** Are there box-shadows? Subtle (light, diffused) or pronounced (dark, close)?
3. **Spacing:** Check padding on major sections. Generous (60px+) or compact (20-30px)?
4. **Layout patterns:** Grid-based? Card-heavy? Full-width sections?
5. **Image treatments:** Are images rounded? Do they have borders or overlays?
6. **Hover animations:** Any distinctive transitions on buttons or cards?

## Step 5: Present a summary

After extraction, present a "Brand snapshot" to the user:

```
Based on your website, here is what I found:

COLORS
- Primary: #XXXXXX (used in headers and navigation)
- Accent: #XXXXXX (used in buttons and links)
- Background: #XXXXXX (main page background)
- Text: #XXXXXX (body text)
- [Any additional colors found]

TYPOGRAPHY
- Headings: [Font Name] ([weights])
- Body: [Font Name] ([weights])
- Import: [Google Fonts URL if applicable]

DESIGN STYLE
- Corners: [sharp/rounded/pill]
- Spacing: [compact/moderate/generous]
- Shadows: [none/subtle/pronounced]
- Overall feel: [description based on what you observed]

Does this match your brand? Let me know what to keep, change, or add.
```

## Important notes

- **This is a starting point, not the final answer.** The user always gets to override what you extract. Some websites are outdated or were built by someone who did not follow the brand guidelines.
- **Do not assume the website is the complete brand.** Many businesses have brand elements (secondary colors, photography rules, specific design treatments) that are not visible on the homepage.
- **If the website is minimal or template-based,** be honest: "Your website seems to use a standard template, so the design details might not reflect your full brand. Let's build from scratch and I will use the colors I found as a starting point."
- **Respect the user's reaction.** If they say "actually, my website is outdated" or "I am rebranding," drop the extracted data and start fresh.
