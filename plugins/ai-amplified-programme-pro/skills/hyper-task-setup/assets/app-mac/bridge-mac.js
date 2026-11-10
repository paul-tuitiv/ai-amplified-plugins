// Hyper Task bridge for Apple Mail and Apple Calendar.
// Started by hypertask.js on the schedule in app/config.json -> bridge (mail_every, calendar_every: minutes,
// default 15, or "off"), and whenever a sweep asks for fresh data (it writes bridge/refresh-request).
// The second argument says which sources to export this time ("mail", "calendar" or "mail,calendar"). Reads only; the one thing it creates is a draft
// in Mail's Drafts mailbox when the sweep asks for one. Never sends.
//
// Writes into <Hyper Task>/bridge/:
//   mail-inbox.json   messages from APPROVED senders received in the last 3 days (max 150, bodies for the newest 80)
//   (and app/pending-senders.json: name and address only of anyone else, for the leader to approve)
//   mail-sent.json    the 15 most recent sent messages (for matching the person's voice)
//   calendar.json     events from the start of today to the end of the day after tomorrow
//   calendars.json    every calendar's name, whether it was exported, its event count and seconds taken
//                     (to choose which to leave out: bridge.calendars / bridge.skip_calendars in app/config.json)
// Processes:
//   draft-requests.json   [{id,to,subject,body,status:"pending"}] -> status "created" or "failed"
//
// macOS asks once for permission to control Mail and Calendar (System Settings > Privacy &
// Security > Automation). Accounts added to Mail and Calendar (iCloud, Google, Exchange,
// Outlook.com) are all included.
ObjC.import('Foundation');

var DIR = '', B = '';
function exists(p){ return $.NSFileManager.defaultManager.fileExistsAtPath(p); }
function readText(p){ if (!exists(p)) return null; var s = $.NSString.stringWithContentsOfFileEncodingError(p, $.NSUTF8StringEncoding, null); return s.isNil() ? null : ObjC.unwrap(s); }
function readJSON(p){ try { return JSON.parse(readText(p)); } catch(e) { return null; } }
function writeJSON(name, obj){ $(JSON.stringify(obj, null, 2) + '\n').writeToFileAtomicallyEncodingError(B + '/' + name, true, $.NSUTF8StringEncoding, null); }
function log(s){
  var p = DIR + '/app/hypertask.log', line = new Date().toISOString() + ' bridge: ' + s + '\n';
  var h = $.NSFileHandle.fileHandleForWritingAtPath(p);
  if (h.isNil()) { $(line).writeToFileAtomicallyEncodingError(p, true, $.NSUTF8StringEncoding, null); return; }
  h.seekToEndOfFile; h.writeData($(line).dataUsingEncoding($.NSUTF8StringEncoding)); h.closeFile;
}
function pad(n){ return (n < 10 ? '0' : '') + n; }
function iso(d){
  if (!d) return null; d = new Date(d);
  var o = -d.getTimezoneOffset(), s = o >= 0 ? '+' : '-'; o = Math.abs(o);
  return d.getFullYear() + '-' + pad(d.getMonth() + 1) + '-' + pad(d.getDate()) + 'T' + pad(d.getHours()) + ':' +
    pad(d.getMinutes()) + ':' + pad(d.getSeconds()) + s + pad(Math.floor(o / 60)) + ':' + pad(o % 60);
}
function clip(s, n){ s = String(s == null ? '' : s).replace(/\r/g, ''); return s.length > n ? s.slice(0, n) : s; }
function safe(f, d){ try { return f(); } catch(e) { return d; } }

// ---------- approved senders: only their mail ever leaves Mail ----------
// The leader's list is AI-Amplified-Programme/context/approved-senders.json (see shared/senders.py; the same
// rules are copied here). Mail from anyone else is never exported: no subject, no text. Only the sender's
// name and address go to app/pending-senders.json so the leader can approve them on the dashboard.
// A missing or broken list approves nobody.
var PUBLIC_DOMAINS = ['gmail.com','googlemail.com','outlook.com','hotmail.com','hotmail.co.uk','live.com','live.co.uk','msn.com',
  'yahoo.com','yahoo.co.uk','ymail.com','icloud.com','me.com','mac.com','aol.com','proton.me','protonmail.com','pm.me','gmx.com',
  'gmx.co.uk','gmx.de','mail.com','yandex.com','zoho.com','btinternet.com','sky.com','virginmedia.com','talktalk.net','fastmail.com',
  'hey.com','qq.com','163.com','web.de','orange.fr','free.fr','libero.it','tutanota.com'];
function normAddr(a){
  a = String(a || '').trim(); var m = a.match(/<([^<>]+)>\s*$/); if (m) a = m[1];
  a = a.replace(/^"|"$/g, '').trim().toLowerCase();
  return /^[a-z0-9.!#$%&'*+\/=?^_`{|}~-]+@([a-z0-9-]+\.)+[a-z]{2,}$/.test(a) ? a : '';
}
function loadApproved(){
  var d = readJSON(DIR + '/../context/approved-senders.json');
  if (!d) { log('approved-senders.json missing or unreadable: no mail exported'); return null; }
  return d;
}
function isApproved(d, addr){
  var a = normAddr(addr); if (!d || !a) return false;
  if ((d.owner || []).some(function(x){ return normAddr(x) === a; })) return true;
  var dom = a.split('@')[1];
  return (d.approved || []).some(function(e){
    var v = String(e.value || '').toLowerCase();
    if (e.type === 'address') return v === a;
    if (e.type === 'domain') return PUBLIC_DOMAINS.indexOf(v) < 0 && (dom === v || dom.slice(-(v.length + 1)) === '.' + v);
    return false;
  });
}
function notePending(list){
  var p = DIR + '/app/pending-senders.json', cur = readJSON(p) || {}, by = {};
  (cur.senders || []).forEach(function(s){ by[s.from] = s; });
  var fresh = {};                                            // count = messages in the last 3 days, not a running total
  list.forEach(function(x){
    var s = by[x.from];
    if (s && !fresh[x.from]) { s.count = 0; fresh[x.from] = 1; }
    if (!s) { s = by[x.from] = { from: x.from, from_name: clip(x.from_name, 120), first_seen: x.date, last_seen: x.date, count: 0, status: 'waiting' }; fresh[x.from] = 1; }
    s.count = (s.count || 0) + 1; if (x.date > s.last_seen) s.last_seen = x.date;
  });
  var appr = loadApproved();
  var out = Object.keys(by).map(function(k){ return by[k]; }).filter(function(s){ return !isApproved(appr, s.from); })
    .sort(function(a, b){ return String(b.last_seen).localeCompare(String(a.last_seen)); }).slice(0, 100);
  $(JSON.stringify({ updated: iso(new Date()), note: 'Senders awaiting approval. Names and addresses only: their mail is not read.',
    senders: out }, null, 2) + '\n').writeToFileAtomicallyEncodingError(p, true, $.NSUTF8StringEncoding, null);
}

function exportMail(Mail){
  var since = new Date(Date.now() - 3 * 86400000), appr = loadApproved();
  var q = Mail.inbox.messages.whose({ dateReceived: { _greaterThan: since } });
  var dates = safe(function(){ return q.dateReceived(); }, []), froms = safe(function(){ return q.sender(); }, []);
  var idx = dates.map(function(d, i){ return i; }).sort(function(a, b){ return new Date(dates[b]) - new Date(dates[a]); });
  var ok = [], waiting = [];
  idx.forEach(function(i){
    var from = String(froms[i] || ''), m = from.match(/^(.*?)\s*<([^>]+)>$/), addr = normAddr(m ? m[2] : from);
    var x = { i: i, from_name: m ? m[1].replace(/^"|"$/g, '') : '', from: addr || from, date: iso(dates[i]) };
    if (isApproved(appr, addr)) { if (ok.length < 150) ok.push(x); } else if (addr) waiting.push(x);
  });
  // Subjects and text are fetched one message at a time, and only for approved senders.
  var out = ok.map(function(x, k){
    var msg = q[x.i];
    return { id: safe(function(){ return msg.messageId(); }, String(x.i)), account: '', from_name: x.from_name, from: x.from,
      to: '', subject: safe(function(){ return msg.subject(); }, ''), date: x.date, unread: safe(function(){ return msg.readStatus(); }, true) === false,
      body: k < 80 ? clip(safe(function(){ return msg.content(); }, ''), 4000) : '' };
  });
  writeJSON('mail-inbox.json', { exported_at: iso(new Date()), source: 'apple-mail', days: 3, approved_only: true,
    held_back: waiting.length, messages: out });
  try { notePending(waiting); } catch(e) { log('pending senders: ' + e); }

  var sq = Mail.sentMailbox.messages.whose({ dateSent: { _greaterThan: new Date(Date.now() - 30 * 86400000) } });
  var sd = safe(function(){ return sq.dateSent(); }, []), ss = safe(function(){ return sq.subject(); }, []);
  var sidx = sd.map(function(d, i){ return i; }).sort(function(a, b){ return new Date(sd[b]) - new Date(sd[a]); }).slice(0, 15);
  writeJSON('mail-sent.json', { exported_at: iso(new Date()), source: 'apple-mail', messages: sidx.map(function(i){
    return { to: safe(function(){ return sq[i].toRecipients.address().join(', '); }, ''), subject: ss[i] || '',
             date: iso(sd[i]), body: clip(safe(function(){ return sq[i].content(); }, ''), 1500) };
  }) });
}

function processDrafts(Mail){
  var reqs = readJSON(B + '/draft-requests.json'); if (!reqs || !reqs.length) return;
  var changed = false;
  reqs.forEach(function(r){
    if (r.status !== 'pending') return;
    if (!isApproved(loadApproved(), r.to)) { r.status = 'failed'; r.error = 'recipient is not an approved sender'; changed = true; return; }
    try {
      var msg = Mail.OutgoingMessage({ subject: String(r.subject || ''), content: String(r.body || ''), visible: false });
      Mail.outgoingMessages.push(msg);
      msg.toRecipients.push(Mail.Recipient({ address: String(r.to || '') }));
      try { msg.save(); } catch(e1) { Mail.save(msg); }
      try { msg.close({ saving: 'yes' }); } catch(e2) {}
      r.status = 'created'; r.created_at = iso(new Date());
    } catch(e) { r.status = 'failed'; r.error = String(e); }
    changed = true;
  });
  if (changed) writeJSON('draft-requests.json', reqs);
}

// Which calendars: app/config.json -> bridge.calendars (only these names) or bridge.skip_calendars (all but
// these). Names, any case. Apple's scripting can't see which calendars are ticked in Calendar's sidebar, so
// the choice is made here (D27). Each calendar costs one query: Calendar walks every event it holds to answer
// it, so a large or long-running calendar is slow even with nothing in the next three days.
function calendarWanted(br, name){
  var n = String(name || '').trim().toLowerCase();
  var only = (br.calendars || []).map(function(x){ return String(x).trim().toLowerCase(); });
  var skip = (br.skip_calendars || []).map(function(x){ return String(x).trim().toLowerCase(); });
  if (only.length) return only.indexOf(n) >= 0;
  return skip.indexOf(n) < 0;
}
function exportCalendar(br){
  var Cal = Application('Calendar'), t0 = Date.now();
  var start = new Date(); start.setHours(0, 0, 0, 0);
  var end = new Date(start.getTime() + 3 * 86400000);
  var out = [], list = [], cals = Cal.calendars, names = safe(function(){ return cals.name(); }, []);
  names.forEach(function(cname, ci){
    var row = { name: cname, exported: calendarWanted(br, cname), events: 0, seconds: 0 };
    list.push(row);
    if (!row.exported) return;
    var c0 = Date.now();
    var q = cals[ci].events.whose({ _and: [ { startDate: { _lessThan: end } }, { endDate: { _greaterThan: start } } ] });
    // One request for all fields (0.12.16 and older asked six times, and Calendar ran the search each time).
    var props = safe(function(){ return q.properties(); }, null), evs = [];
    if (props && props.length !== undefined && (!props.length || props[0].startDate !== undefined)) {   // else the six-request way
      evs = props.map(function(p){ return { u: p.uid, t: p.summary, s: p.startDate, e: p.endDate, a: p.alldayEvent, l: p.location }; });
    } else {
      var t = safe(function(){ return q.summary(); }, []), s = safe(function(){ return q.startDate(); }, []);
      var e = safe(function(){ return q.endDate(); }, []), a = safe(function(){ return q.alldayEvent(); }, []);
      var l = safe(function(){ return q.location(); }, []), u = safe(function(){ return q.uid(); }, []);
      for (var i = 0; i < t.length; i++) evs.push({ u: u[i], t: t[i], s: s[i], e: e[i], a: a[i], l: l[i] });
    }
    evs.forEach(function(x){
      if (out.length < 200) out.push({ id: x.u || '', title: x.t || '', start: iso(x.s), end: iso(x.e), all_day: !!x.a, location: x.l || '', calendar: cname });
    });
    row.events = evs.length; row.seconds = Math.round((Date.now() - c0) / 100) / 10;
  });
  out.sort(function(x, y){ return String(x.start).localeCompare(String(y.start)); });
  writeJSON('calendar.json', { exported_at: iso(new Date()), source: 'apple-calendar', from: iso(start), to: iso(end), events: out,
    note: 'Repeating events that began before today may be missing; Apple Calendar scripting only lists their first date.' });
  writeJSON('calendars.json', { exported_at: iso(new Date()), seconds: Math.round((Date.now() - t0) / 1000),
    note: 'Leave calendars out with bridge.calendars (only these) or bridge.skip_calendars in app/config.json.', calendars: list });
  var slow = list.filter(function(r){ return r.seconds >= 30; }).map(function(r){ return r.name + ' ' + Math.round(r.seconds) + ' s'; });
  log('calendar: ' + list.filter(function(r){ return r.exported; }).length + ' of ' + list.length + ' calendars, ' + out.length +
      ' events, ' + Math.round((Date.now() - t0) / 1000) + ' s' + (slow.length ? '; slowest: ' + slow.join(', ') : ''));
}

function run(argv){
  DIR = (argv && argv[0]) || ''; if (!DIR) return 'Give the Hyper Task folder as the first argument.';
  B = DIR + '/bridge';
  $.NSFileManager.defaultManager.createDirectoryAtPathWithIntermediateDirectoriesAttributesError(B, true, $(), null);
  var cfg = readJSON(DIR + '/app/config.json') || {}, br = cfg.bridge || {};
  var only = (argv && argv[1]) ? String(argv[1]).split(',') : ['mail', 'calendar'];
  if (br.mail === 'apple' && only.indexOf('mail') >= 0) {
    var Mail = Application('Mail');
    try { exportMail(Mail); } catch(e) { log('mail: ' + e); }
    try { processDrafts(Mail); } catch(e) { log('drafts: ' + e); }
  }
  if (br.calendar === 'apple' && only.indexOf('calendar') >= 0) { try { exportCalendar(br); } catch(e) { log('calendar: ' + e); } }
  return 'ok';
}
