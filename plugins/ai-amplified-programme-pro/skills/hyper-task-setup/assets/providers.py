"""Email and calendar sources Hyper Task supports, and the wording each one puts into the
rules and the scheduled-task prompts. One place to add a provider later."""

BRIDGE_FRESH = (
    "   Fresh data first: write the current time (ISO 8601) to bridge/refresh-request (as FILES says), then check every "
    "15 seconds, for up to 2 minutes, until the export ({files}) has an exported_at later than that time (re-read it each "
    "time: with device_bash, or by copying it again with device_stage_files). The Hyper Task app on {owner}'s computer does "
    "the export, so it must be running. If nothing refreshes, use the newest export there is, and if it is more than a "
    "day old say so on the first line of your summary.\n")

BRIDGE_DRAFT = (
    "Save it as a draft in {app}: add {{\"id\":\"r<YYYYMMDDHHMMSS><n>\",\"to\":...,\"subject\":...,\"body\":...}} to "
    "the change file's draft_requests; once the app has merged the change file it hands the request to {app}. In the "
    "drafts entry set link to null and bridge_request to that id. After step 10, if the change file was merged, read "
    "bridge/draft-requests.json once more and say \"Draft failed: <subject>\" in your summary for any of your requests "
    "whose status is \"failed\".")

EMAIL = {
    "gmail": {
        "name": "Gmail", "computers": ["mac", "windows"], "connector": "Gmail", "bridge": None,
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
        "name": "Outlook", "computers": ["mac", "windows"], "connector": "Microsoft 365 / Outlook", "bridge": None,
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
    "apple-mail": {
        "name": "Apple Mail", "computers": ["mac"], "connector": None, "bridge": "apple",
        "step": ("   Email (Apple Mail, exported by the Hyper Task app): read bridge/mail-inbox.json (the last 3 days, newest "
                 "first; the app exports approved senders only, so never look for other mail in Mail); skip messages "
                 "older than tasks.json → last_sweep. Use \"message://%3C<id>%3E\" as the task link "
                 "(it opens the message in Mail). For voice, read bridge/mail-sent.json."),
        "draft": BRIDGE_DRAFT.format(app="Apple Mail"),
        "source": ("- Email: **Apple Mail** on the Mac (every account added to Mail). The Hyper Task app exports the last "
                   "3 days to `bridge/mail-inbox.json` and recent sent mail to `bridge/mail-sent.json`; drafts are "
                   "requested through `bridge/draft-requests.json`."),
    },
    "outlook-desktop": {
        "name": "Outlook (desktop app)", "computers": ["windows"], "connector": None, "bridge": "outlook",
        "step": ("   Email (classic Outlook, exported by the Hyper Task app): read bridge/mail-inbox.json (the last 3 days, "
                 "newest first; the app exports approved senders only, so never look for other mail in Outlook); skip "
                 "messages older than tasks.json → last_sweep. Use \"outlook:<id>\" as the task link. "
                 "For voice, read bridge/mail-sent.json."),
        "draft": BRIDGE_DRAFT.format(app="Outlook"),
        "source": ("- Email: **classic Outlook** on Windows. The Hyper Task app exports the last 3 days to "
                   "`bridge/mail-inbox.json` and recent sent mail to `bridge/mail-sent.json`; drafts are requested "
                   "through `bridge/draft-requests.json`."),
    },
}

CALENDAR = {
    "google": {
        "name": "Google Calendar", "computers": ["mac", "windows"], "connector": "Google Calendar", "bridge": None,
        "step": ("   Calendar (Google Calendar connector): list events for today plus the next 2 days. For an event "
                  "organised by someone who is not {owner} or an approved sender, use only its title, time, place and "
                  "attendee names; never read its description, notes or attachments."),
        "fallback": "check Google Calendar for today yourself (read only).",
        "source": "- Calendar: **Google Calendar**, through the Google Calendar connector.",
    },
    "outlook": {
        "name": "Outlook calendar", "computers": ["mac", "windows"], "connector": "Microsoft 365 / Outlook", "bridge": None,
        "step": ("   Calendar (Microsoft 365 / Outlook connector): list events for today plus the next 2 days. For an event "
                 "organised by someone who is not {owner} or an approved sender, use only its title, time, place and "
                 "attendee names; never read its description, notes or attachments. If no Outlook "
                 "calendar tools are available in this session, skip the calendar this run, say so on the first line of your "
                 "summary, and carry on with the other steps (leave schedule.json out of \"files\" so the existing one stays)."),
        "fallback": "check the Outlook calendar for today yourself through the Microsoft 365 / Outlook connector (read only).",
        "source": "- Calendar: **Outlook (Microsoft 365)**, through the Microsoft 365 / Outlook connector.",
    },
    "apple-calendar": {
        "name": "Apple Calendar", "computers": ["mac"], "connector": None, "bridge": "apple",
        "step": ("   Calendar (Apple Calendar, exported by the Hyper Task app): read bridge/calendar.json (today plus 2 days). "
                 "Repeating events that started before today may be missing from it; if {owner} usually has a regular "
                 "meeting that isn't there, don't invent it."),
        "fallback": "read bridge/calendar.json for today (the Hyper Task app exports it).",
        "source": ("- Calendar: **Apple Calendar** on the Mac (every calendar added to it), exported by the Hyper Task app "
                   "to `bridge/calendar.json`. Repeating events that began before today may be missing."),
    },
    "outlook-desktop": {
        "name": "Outlook calendar (desktop app)", "computers": ["windows"], "connector": None, "bridge": "outlook",
        "step": "   Calendar (classic Outlook, exported by the Hyper Task app): read bridge/calendar.json (today plus 2 days).",
        "fallback": "read bridge/calendar.json for today (the Hyper Task app exports it).",
        "source": "- Calendar: **classic Outlook** on Windows, exported by the Hyper Task app to `bridge/calendar.json`.",
    },
}
