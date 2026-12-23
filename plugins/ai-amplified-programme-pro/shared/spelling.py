#!/usr/bin/env python3
"""UK or US spelling for the text the plugin shows on its own pages (0.14.0).

The plugin is written in UK English. A client who chose US English in setup (saved at the top of
AI-Amplified-Programme/context/my-preferences.md as `Spelling: US English`) sees US spelling on the
welcome and completion pages and in the Command Centre. Only display words change: folder and file
names never do, so `AI-Amplified-Programme/` and `Programme Setup/` stay exactly as they are.

    from spelling import spelling_for, to_us
    if spelling_for(workspace) == "us": html = to_us(html)

No side effects. Never raises.
"""
import os
import re

# Whole words only, case kept. Longest first so "Programmes" wins over "Programme".
_WORDS = [
    ("programmes", "programs"), ("programme", "program"),
    ("licence", "license"),
    ("organisations", "organizations"), ("organisation", "organization"),
    ("organised", "organized"), ("organises", "organizes"), ("organising", "organizing"), ("organise", "organize"),
    ("colours", "colors"), ("colour", "color"),
    ("personalised", "personalized"), ("personalise", "personalize"),
    ("prioritise", "prioritize"), ("prioritised", "prioritized"),
    ("summarise", "summarize"), ("summarised", "summarized"),
    ("recognise", "recognize"),
    ("centre", "center"), ("centres", "centers"),
    ("favourite", "favorite"), ("behaviour", "behavior"),
    ("analyse", "analyze"), ("analysed", "analyzed"),
]

# Never touched: folder and file names, and anything inside a path-like token.
_PROTECT = re.compile(
    r"AI-Amplified-Programme[^\s\"'<]*"      # the programme folder and every path under it
    r"|Programme Setup/?[^\s\"'<]*"          # the setup folder
    r"|command[- ]centre[-\w./]*\.(?:html|json)"  # file names such as command-centre-data.json
    r"|command centre/"                      # the data folder name
    r"|[\w./-]+\.(?:md|json|html|py)\b"      # any file name
)


def _swap_word(m):
    word = m.group(0)
    low = word.lower()
    for uk, us in _WORDS:
        if low == uk:
            if word.isupper():
                return us.upper()
            if word[0].isupper():
                return us[0].upper() + us[1:]
            return us
    return word


_WORD_RE = re.compile(r"\b(" + "|".join(uk for uk, _ in _WORDS) + r")\b", re.IGNORECASE)


def to_us(text):
    """Return `text` with UK display spellings changed to US, leaving paths and file names alone."""
    if not text:
        return text
    out, last = [], 0
    for m in _PROTECT.finditer(text):
        out.append(_WORD_RE.sub(_swap_word, text[last:m.start()]))
        out.append(m.group(0))
        last = m.end()
    out.append(_WORD_RE.sub(_swap_word, text[last:]))
    return "".join(out)


def spelling_for(workspace):
    """'us' or 'uk' (the default), from the first lines of context/my-preferences.md."""
    try:
        p = os.path.join(os.path.abspath(workspace), "AI-Amplified-Programme", "context", "my-preferences.md")
        with open(p, encoding="utf-8") as fh:
            head = fh.read(2000)
    except OSError:
        return "uk"
    m = re.search(r"^\s*[-*]?\s*\**Spelling\**\s*:\s*\**\s*(US|UK)\b", head, re.IGNORECASE | re.MULTILINE)
    return m.group(1).lower() if m else "uk"


if __name__ == "__main__":
    import sys
    print(to_us(sys.stdin.read()))
