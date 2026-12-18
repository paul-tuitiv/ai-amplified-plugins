# Email and calendar sources

| Source | Computer | How it is read | Drafts | Setup |
|---|---|---|---|---|
| `gmail` | Mac, Windows | Gmail connector | Gmail drafts (with link) | Connect Gmail |
| `outlook` | Mac, Windows | Microsoft 365 / Outlook connector | Outlook drafts | Connect a Microsoft 365 / Outlook connector (search the registry; availability depends on their organisation) |
| `google` (calendar) | Mac, Windows | Google Calendar connector | — | Connect Google Calendar |
| `outlook` (calendar) | Mac, Windows | Microsoft 365 / Outlook connector | — | As above |

`assets/providers.py` holds the exact wording each source puts into the rules and prompts; edit it there,
never by hand in a person's files.

## Not available from 0.13.0
Apple Mail, Apple Calendar and the classic Outlook desktop app (`apple-mail`, `apple-calendar`,
`outlook-desktop`) were read by exporters inside the native Hyper Task app, which is no longer part of the
plugin (D32). `render_setup.py` refuses them. Until the Hyper Task app gets its own exporters:
- Apple Mail and Calendar usually hold a Google or Microsoft 365 account underneath: use that account's
  connector.
- An iCloud-only mailbox or calendar can't be swept for now. Say so plainly.
- Someone who would rather wait keeps their current native app (Update stops before changing anything);
  it keeps working from their folder but gets no updates.
