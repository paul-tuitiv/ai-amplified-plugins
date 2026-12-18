"""Email and calendar sources Hyper Task supports, and the wording each one puts into the
rules and the scheduled-task prompts. One place to add a provider later.

From 0.13.0 every source is read by Claude through a connector. Apple Mail, Apple Calendar and classic
Outlook were read by the native apps' exporters, which went with the native apps (D32); they come back
when the artifact app gets its own exporters (PARKING-LOT)."""

EMAIL = {
    "gmail": {
        "name": "Gmail", "computers": ["mac", "windows"], "connector": "Gmail",
        "step": ("   Email (Gmail connector): Read ../context/approved-senders.json first: only mail from its `owner` addresses or `approved` entries (an exact address, or everyone at a listed domain or its subdomains) may be opened. If the file is missing or unreadable, read no email at all and say so on the first line of your summary. Search the inbox for messages newer than tasks.json → "
                 "last_sweep (if missing, the last 2 days) with the sender filter in the query itself: "
                 "`in:inbox after:<date> from:(a@x.com OR b@y.com OR @acme.com)`, splitting into several searches of "
                 "about 30 senders. Never run a search without the from: filter. Before opening a result, check its "
                 "sender against the list again; open a thread only if every message in it is from {owner} or an "
                 "approved sender (otherwise open just the approved messages by id, if the tool allows, or skip it). "
                 "Use the thread's Gmail URL as the task link.\n"
                 "   Newly approved senders: for any approved entry whose added_at is later than tasks.json → last_sweep, "
                 "also search `in:inbox from:<value> newer_than:7d` (or `from:@<domain>` for a domain) and treat those "
                 "results like the rest, so mail that arrived before the approval isn't missed.\n"
                 "   New senders (addresses only, never content): run one more search_threads call, "
                 "`in:inbox -category:promotions -category:social after:<same date>`, with view "
                 "THREAD_VIEW_METADATA_ONLY (pageSize 50, follow nextPageToken up to 4 pages). Never open, preview or "
                 "summarise any result, never call get_thread or get_message on them, and never repeat this search "
                 "with another view. Gmail's after: is by day, so use only result messages whose `date` is later than "
                 "tasks.json → last_sweep (if missing, the last 2 days). From each of those take only `sender` (the address, lower-cased; if it has "
                 "the form `Name <addr>`, keep only the address), `date` and `labelIds`. Skip a message whose labelIds "
                 "include CATEGORY_PROMOTIONS or CATEGORY_SOCIAL, or whose sender is {owner}'s, already approved, or "
                 "automated: a local part containing noreply, no-reply, donotreply, do-not-reply, notification, "
                 "notifications, alerts, mailer-daemon, postmaster, bounce, newsletter or marketing, or a domain "
                 "starting with email., news., mailer. or bounce. (bulk-mail subdomains). Record nothing "
                 "else (no recipients, labels, ids or links). Then list them in the change file's "
                 "pending_senders as the rules' \"New senders (Gmail)\" section says. This search previews only the first few messages of each "
                 "thread, so a new person replying late in a long thread may not appear; that is expected."),
        "draft": "Save it as a Gmail draft with the Gmail create_draft tool and put the draft's link in the drafts entry.",
        "source": "- Email: **Gmail**, through the Gmail connector. Task links are Gmail thread URLs.",
    },
    "outlook": {
        "name": "Outlook", "computers": ["mac", "windows"], "connector": "Microsoft 365 / Outlook",
        "step": ("   Email (Microsoft 365 / Outlook connector): Read ../context/approved-senders.json first: only mail from its `owner` addresses or `approved` entries (an exact address, or everyone at a listed domain or its subdomains) may be opened. If the file is missing or unreadable, read no email at all and say so on the first line of your summary. Use the Outlook mail tools available in "
                 "this session to list inbox messages received after tasks.json → last_sweep (if missing, the last 2 "
                 "days), filtering by sender in the request itself when the tool allows it. From any list, open only "
                 "messages whose sender address is approved; never open, preview or summarise anything else. Read each "
                 "approved message or conversation before deciding. Use the message's web link as the task link when the tool "
                 "gives one, otherwise \"outlook:<message id>\". If no Outlook mail tools are available in this session, "
                 "skip email this run, say so on the first line of your summary, and carry on with the other steps (the "
                 "briefing still gets written)."),
        "draft": ("Save it as an Outlook draft with the connector's create-draft or draft-reply tool and put the draft's web "
                  "link in the drafts entry when the tool returns one."),
        "source": ("- Email: **Outlook (Microsoft 365)**, through the Microsoft 365 / Outlook connector. New senders are "
                   "not listed for approval on this source yet: it is only added once the connector is confirmed to list "
                   "messages with sender and date and no subject or preview. Approve people in chat."),
    },
}

CALENDAR = {
    "google": {
        "name": "Google Calendar", "computers": ["mac", "windows"], "connector": "Google Calendar",
        "step": ("   Calendar (Google Calendar connector): list events for today plus the next 2 days. For an event "
                  "organised by someone who is not {owner} or an approved sender, use only its title, time, place and "
                  "attendee names; never read its description, notes or attachments."),
        "fallback": "check Google Calendar for today yourself (read only).",
        "source": "- Calendar: **Google Calendar**, through the Google Calendar connector.",
    },
    "outlook": {
        "name": "Outlook calendar", "computers": ["mac", "windows"], "connector": "Microsoft 365 / Outlook",
        "step": ("   Calendar (Microsoft 365 / Outlook connector): list events for today plus the next 2 days. For an event "
                 "organised by someone who is not {owner} or an approved sender, use only its title, time, place and "
                 "attendee names; never read its description, notes or attachments. If no Outlook "
                 "calendar tools are available in this session, skip the calendar this run, say so on the first line of your "
                 "summary, and carry on with the other steps (leave schedule.json out of \"files\" so the existing one stays)."),
        "fallback": "check the Outlook calendar for today yourself through the Microsoft 365 / Outlook connector (read only).",
        "source": "- Calendar: **Outlook (Microsoft 365)**, through the Microsoft 365 / Outlook connector.",
    },
}
