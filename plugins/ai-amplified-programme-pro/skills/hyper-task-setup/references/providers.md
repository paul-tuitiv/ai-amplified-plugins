# Email and calendar sources

| Source | Computer | How it is read | Drafts | Setup |
|---|---|---|---|---|
| `gmail` | Mac, Windows | Gmail connector | Gmail drafts (with link) | Connect Gmail |
| `outlook` | Mac, Windows | Microsoft 365 / Outlook connector | Outlook drafts | Connect a Microsoft 365 / Outlook connector (search the registry; availability depends on their organisation) |
| `apple-mail` | Mac | Hyper Task app exports from Mail | Created in Mail's Drafts by the app | Allow "osascript" to control Mail when macOS asks |
| `outlook-desktop` | Windows | Hyper Task app exports from classic Outlook | Created in Outlook's Drafts by the app | Classic Outlook installed and signed in |
| `google` (calendar) | Mac, Windows | Google Calendar connector | — | Connect Google Calendar |
| `outlook` (calendar) | Mac, Windows | Microsoft 365 / Outlook connector | — | As above |
| `apple-calendar` | Mac | Hyper Task app exports from Calendar | — | Allow "osascript" to control Calendar when macOS asks |
| `outlook-desktop` (calendar) | Windows | Hyper Task app exports from classic Outlook | — | As above |

`assets/providers.py` holds the exact wording each source puts into the rules and prompts; edit it there,
never by hand in a person's files.

## How the local bridge works (apple-mail, apple-calendar, outlook-desktop)

The Hyper Task app runs a small exporter (`app/bridge-mac.js` or `app/bridge-outlook.ps1`) every
15 minutes and whenever the sweep writes `bridge/refresh-request`. On a Mac (0.12.17+) the interval is set per
source in `app/config.json` → `bridge` (`"mail_every"`, `"calendar_every"`: minutes or `"off"`), and
`"calendars"` / `"skip_calendars"` choose which Apple calendars are read (see SKILL.md step 4). It writes:

- `bridge/mail-inbox.json` — `{exported_at, source, days, messages:[{id, from_name, from, to, subject, date, unread, body}]}`
- `bridge/mail-sent.json` — the 15 most recent sent messages, for matching the person's voice
- `bridge/calendar.json` — `{exported_at, source, from, to, events:[{id, title, start, end, all_day, location}]}`

Drafts: the sweep appends `{id, to, subject, body, status:"pending"}` to `bridge/draft-requests.json`;
the exporter creates each draft and sets `status` to `created` or `failed`. Nothing is ever sent.

Limits to tell people about:
- The app must be running, and the computer awake, for the export to refresh.
- Apple Calendar: repeating events that began before today may be missing.
- Outlook desktop: classic Outlook only; the "new Outlook" for Windows has no scripting support. If
  they use the new Outlook, use the `outlook` connector option instead.
- macOS shows a one-time permission prompt for Mail and Calendar on the first export; it may appear
  behind other windows.

## First export check (bridge sources)
After the app starts, write `bridge/refresh-request` and check within two minutes that
`bridge/mail-inbox.json` and/or `bridge/calendar.json` exist with a fresh `exported_at` and sensible
counts. If not, read `app/hypertask.log` for a `bridge:` line and see troubleshooting.md.
