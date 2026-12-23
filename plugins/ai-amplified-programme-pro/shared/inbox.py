#!/usr/bin/env python3
"""Merge sweep change files when there is no Hyper Task rail app (Command Centre only, 0.14.0).

The scheduled sweep never writes the data files itself. It writes one change file into
hyper-task/bridge/inbox/, and one writer merges it (D19). With the rail, that writer is the Hyper
Task app (host.html, between `inbox:begin` and `inbox:end`). A client who chose "Command Centre
only" has no app, so this is the writer instead: a line-for-line copy of the app's merge, with the
same rules. tests/inbox-parity/ runs the same change files through both and checks they agree; change
the two together.

It runs at the end of each sweep, when the Command Centre opens ("hello"), and before Claude answers
a task question: whichever comes first merges what is waiting. Nothing is deleted. Merged files move
to bridge/inbox/done/, refused ones to bridge/inbox/failed/, and a file that can't be read yet stays
for the next run.

    python3 inbox.py "<AI-Amplified-Programme folder or the workspace>" [--check] [--force]

It refuses to run when the programme uses the rail app (AI-Amplified-Programme/config.json says
"rail": true), because the app is the writer then; --force overrides that, for a client who is moving
between the two. Prints one JSON line. Never raises.
"""
import datetime as _dt
import json
import os
import re
import sys

PEOPLE_FILE = "../people/people.json"
SENDERS_FILE = "../context/approved-senders.json"
PENDING_FILE = "app/pending-senders.json"
INBOX_RETRY_S = 10 * 60
MAX_BYTES = 2097152

TASK_SET_FIELDS = ['title', 'notes', 'status', 'waiting_on', 'priority', 'area', 'area_guessed', 'category', 'due',
                   'due_note', 'minutes', 'source', 'link', 'side', 'people', 'owner', 'objective_id', 'who',
                   'injection_suspected']
TASK_STATUSES = ['open', 'in_progress', 'waiting', 'done', 'dismissed']
PRI_RANK = {'low': 0, 'medium': 1, 'high': 2, 'urgent': 3}
MONEY_FIELDS = ['name', 'amount', 'currency', 'due_date', 'autopay', 'status', 'note', 'price_rise', 'link',
                'frequency', 'next_charge', 'previous_amount', 'trial_ends']
PERSON_NEW_FIELDS = ['name', 'org', 'role', 'category', 'side', 'email', 'first_contact', 'last_contact', 'radar']
INBOX_FILES = ['schedule.json', 'state.json', 'briefing.json']

_MISSING = object()


class Retry(Exception):
    """A data file is unreadable right now: leave the change file for the next run."""


# ---------- helpers that behave like their JavaScript twins ----------

def js_str(v):
    """JavaScript's String(v)."""
    if v is None:
        return 'null'
    if v is _MISSING:
        return 'undefined'
    if v is True:
        return 'true'
    if v is False:
        return 'false'
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    if isinstance(v, (dict, list)):
        return '[object Object]' if isinstance(v, dict) else ','.join(js_str(x) for x in v)
    return str(v)


def ix_time(s):
    """Date.parse for ISO strings: milliseconds since 1970, or None."""
    if not isinstance(s, str) or not s:
        return None
    t = s.strip()
    if t.endswith('Z') or t.endswith('z'):
        t = t[:-1] + '+00:00'
    try:
        d = _dt.datetime.fromisoformat(t)
    except ValueError:
        return None
    if d.tzinfo is None:
        if len(s) <= 10:  # a date alone is UTC in JavaScript
            d = d.replace(tzinfo=_dt.timezone.utc)
        else:             # a date-time without an offset is local time
            d = d.astimezone()
    return int(round(d.timestamp() * 1000))


def ix_has(o, k):
    return isinstance(o, dict) and k in o


def ix_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and v == v and v not in (float('inf'), float('-inf'))


def ix_obj(v):
    return isinstance(v, dict)


def ix_clip(v, n):
    s = '' if v is None or v is _MISSING else js_str(v)
    return s[:n] if len(s) > n else s


def ix_arr(v):
    if isinstance(v, list):
        return v
    return [] if v is None or v is _MISSING else [v]


def ix_next_id(items, prefix):
    mx = 0
    rx = re.compile('^' + prefix + r'(\d+)$')
    for x in items:
        m = rx.match(js_str(x.get('id', _MISSING)) if isinstance(x, dict) else js_str(x))
        if m and int(m.group(1)) > mx:
            mx = int(m.group(1))
    return prefix + str(mx + 1).rjust(3, '0')


def get(o, k):
    return o.get(k) if isinstance(o, dict) else None


def ix_clean_task(k, v):
    """One task field from a change file: (ok, value)."""
    no = (False, None)
    if k == 'title':
        return (True, ix_clip(v.strip(), 300)) if isinstance(v, str) and v.strip() else no
    if k == 'notes':
        if v is None:
            return (True, '')
        return (True, ix_clip(v, 5000)) if isinstance(v, str) else no
    if k == 'status':
        return (True, v) if isinstance(v, str) and v in TASK_STATUSES else no
    if k == 'priority':
        return (True, v) if isinstance(v, str) and v in PRI_RANK else no
    if k == 'area':
        return (True, v) if isinstance(v, str) and re.match(r'^[a-z][a-z0-9_]{1,19}$', v) else no
    if k == 'side':
        return (True, v) if v in (None, 'work', 'personal') else no
    if k == 'owner':
        return (True, v) if v in (None, 'me', 'them') else no
    if k == 'source':
        return (True, v) if isinstance(v, str) and v in ['email', 'calendar', 'manual', 'checkin', 'import'] else no
    if k == 'due':
        return (True, v) if v is None or (isinstance(v, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', v)) else no
    if k == 'minutes':
        return (True, v) if v is None or (ix_num(v) and 0 <= v <= 10000) else no
    if k == 'link':
        if v is None:
            return (True, None)
        return (True, v) if isinstance(v, str) and re.match(r'^(https:|mailto:|message:|outlook:)', v) and len(v) <= 2000 else no
    if k == 'people':
        return (True, [js_str(x) for x in ix_arr(v) if re.fullmatch(r'p\d{1,6}', js_str(x))])
    if k in ('area_guessed', 'injection_suspected'):
        return (True, v) if isinstance(v, bool) else no
    if v is None:
        return (True, None)
    return (True, ix_clip(v, 500)) if isinstance(v, str) else no


def ix_task_set(it, st, started, now):
    """Apply a change to one task under the rules every writer follows (SCHEMA.md). True if it changed."""
    sca = ix_time(it.get('status_changed_at'))
    if started is not None and sca is not None and sca > started:
        return False  # the person changed it during the run: theirs wins
    changed = False
    for k in list((st or {}).keys()) if isinstance(st, dict) else []:
        if k not in TASK_SET_FIELDS:
            continue
        ok, v = ix_clean_task(k, st[k])
        if not ok:
            continue
        if k == 'status':
            if it.get('status_changed_by') in ('dashboard', 'user'):
                continue
            if it.get('status') in ('done', 'dismissed') or it.get('status') == v:
                continue
            it['status'] = v
            it['status_changed_at'] = now
            it['status_changed_by'] = 'assistant'
            changed = True
            continue
        if k == 'priority':
            old = it.get('priority')
            if old == v:
                continue
            by_user = it.get('priority_set_by') == 'user'
            if by_user and isinstance(old, str) and old in PRI_RANK and PRI_RANK[v] < PRI_RANK[old]:
                continue
            if v == 'urgent' and 'seen_at' in it:
                del it['seen_at']  # the rail flags it again
            it['priority'] = v
            if not by_user:
                it['priority_set_by'] = 'assistant'
            changed = True
            continue
        if k in it and it[k] == v:
            continue
        it[k] = v
        changed = True
    if changed:
        it['updated_at'] = now
    return changed


def ix_new_task(src, tid, now):
    t = {'id': tid, 'title': '', 'notes': '', 'status': 'open', 'waiting_on': None, 'priority': 'medium',
         'priority_set_by': 'assistant', 'area': 'work', 'work_on': None, 'due': None, 'top3': None,
         'source': 'email', 'link': None}
    for k in (src or {}).keys() if isinstance(src, dict) else []:
        if k not in TASK_SET_FIELDS:
            continue
        ok, v = ix_clean_task(k, src[k])
        if ok:
            t[k] = v
    if not t['title']:
        return None
    t['created_at'] = now
    t['updated_at'] = now
    t['status_changed_at'] = now
    t['status_changed_by'] = 'assistant'
    return t


def ix_plain(src, allowed):
    o = {}
    for k in (src or {}).keys() if isinstance(src, dict) else []:
        if k not in allowed:
            continue
        v = src[k]
        if v is None or isinstance(v, bool) or ix_num(v):
            o[k] = v
        elif isinstance(v, str):
            o[k] = ix_clip(v, 500)
        elif ix_obj(v):
            o[k] = v
    return o


def ix_approved(addr, lst):
    if not lst:
        return False
    if any(js_str(o) == addr for o in ix_arr(get(lst, 'owner'))):
        return True
    dom = addr.split('@')[-1]
    for e in ix_arr(get(lst, 'approved')):
        v = js_str(get(e, 'value') or '').lower()
        typ = get(e, 'type')
        if (typ == 'address' and v == addr) or (typ == 'domain' and (dom == v or dom[-(len(v) + 1):] == '.' + v)):
            return True
    return False


def apply_change(ch, io):
    """The app's applyChange, in Python. io: read(name), exists(name), write(name, obj), write_text(name, text), now()."""
    if not ix_obj(ch) or ch.get('type') != 'hyper-task-changes' or ch.get('version') != 1 or isinstance(ch.get('version'), bool):
        raise ValueError('not a version 1 change file')
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,80}', js_str(ch.get('id', _MISSING))):
        raise ValueError('bad id')
    run = js_str(ch.get('run') or '')
    now = io['now']()
    started = ix_time(ch.get('started_at'))
    if started is None:
        raise ValueError('started_at missing or not a time')
    n = {'new': 0, 'changed': 0, 'skipped': 0, 'drafts': 0, 'money': 0, 'people': 0, 'senders': 0, 'requests': 0, 'files': 0}

    # tasks and drafts (tasks.json)
    data, refs = None, {}
    if ix_has(ch, 'tasks') or ix_has(ch, 'drafts') or ix_has(ch, 'last_sweep'):
        data = io['read']('tasks.json')
        if not data:
            if io['exists']('tasks.json'):
                raise Retry('tasks.json is unreadable')
            data = {'schema_version': 1, 'updated': now, 'last_sweep': None, 'tasks': [], 'drafts': []}
        tasks = list(ix_arr(data.get('tasks')))
        for e in ix_arr(ch.get('tasks')):
            if ix_has(e, 'new'):
                ok, lk = ix_clean_task('link', get(e['new'], 'link'))
                hit = None
                if ok and lk:
                    hit = next((t for t in tasks if js_str(get(t, 'link') or '') == lk), None)
                if hit is not None:
                    if ix_task_set(hit, e['new'], started, now):
                        n['changed'] += 1
                    else:
                        n['skipped'] += 1
                    if e.get('ref'):
                        refs[js_str(e['ref'])] = hit['id']
                    continue
                t = ix_new_task(e['new'], ix_next_id(tasks, 't'), now)
                if not t:
                    n['skipped'] += 1
                    continue
                tasks.append(t)
                n['new'] += 1
                if e.get('ref'):
                    refs[js_str(e['ref'])] = t['id']
            elif ix_has(e, 'id') and ix_has(e, 'set'):
                it = next((t for t in tasks if get(t, 'id') == e['id']), None)
                if it is not None and ix_task_set(it, e['set'], started, now):
                    n['changed'] += 1
                else:
                    n['skipped'] += 1
        drafts = list(ix_arr(data.get('drafts')))
        for e in ix_arr(ch.get('drafts')):
            if not ix_has(e, 'new'):
                continue
            s = e['new'] if isinstance(e['new'], dict) else {}
            tid = js_str(s.get('task_id') or '')
            if tid in refs:
                tid = refs[tid]
            if not re.fullmatch(r't\d+', tid):
                tid = None
            br_raw = js_str(s.get('bridge_request') or '')
            br = br_raw if re.fullmatch(r'[A-Za-z0-9_-]{1,40}', br_raw) else None
            dup = any(get(d, 'status') == 'waiting' and ((tid and get(d, 'task_id') == tid) or (br and get(d, 'bridge_request') == br))
                      for d in drafts)
            if dup or not s.get('subject') or not s.get('body'):
                n['skipped'] += 1
                continue
            ok, lk = ix_clean_task('link', s.get('link'))
            drafts.append({'id': ix_next_id(drafts, 'd'), 'to': ix_clip(s.get('to'), 500), 'subject': ix_clip(s.get('subject'), 300),
                           'body': ix_clip(s.get('body'), 20000), 'area': ix_clip(s.get('area'), 20), 'task_id': tid,
                           'link': lk if ok else None, 'bridge_request': br, 'status': 'waiting', 'created_at': now,
                           'status_changed_at': now, 'status_changed_by': 'assistant'})
            n['drafts'] += 1
        data['tasks'] = tasks
        data['drafts'] = drafts
        if run == 'sweep' and ix_time(ch.get('last_sweep')) is not None:
            data['last_sweep'] = js_str(ch['last_sweep'])
        data['updated'] = now

    # money.json
    money = None
    if ix_has(ch, 'money'):
        money = io['read']('money.json')
        if not money and io['exists']('money.json'):
            raise Retry('money.json is unreadable')
        if money:
            for key, prefix in (('bills', 'b'), ('subscriptions', 's')):
                if not ix_obj(ch['money']) or key not in ch['money']:
                    continue
                lst = list(ix_arr(money.get(key)))
                for e in ix_arr(ch['money'][key]):
                    src, it = None, None
                    if ix_has(e, 'new'):
                        src = e['new']
                        if src and get(src, 'link'):
                            it = next((x for x in lst if js_str(get(x, 'link') or '') == js_str(src['link'])), None)
                    elif ix_has(e, 'id') and ix_has(e, 'set'):
                        src = e['set']
                        it = next((x for x in lst if get(x, 'id') == e['id']), None)
                        if it is None:
                            n['skipped'] += 1
                            continue
                    else:
                        continue
                    f = ix_plain(src, MONEY_FIELDS)
                    if it is not None:
                        it.update(f)
                    else:
                        if not f.get('name'):
                            n['skipped'] += 1
                            continue
                        o = {'id': ix_next_id(lst, prefix)}
                        o.update(f)
                        lst.append(o)
                    n['money'] += 1
                money[key] = lst
            money['updated'] = now

    # people.json: radar fields only
    people = None
    if ix_has(ch, 'people') or ix_has(ch, 'last_radar'):
        people = io['read'](PEOPLE_FILE)
        if not people and io['exists'](PEOPLE_FILE):
            raise Retry('people.json is unreadable')
        if people:
            plist = list(ix_arr(people.get('people')))
            for e in ix_arr(ch.get('people')):
                if ix_has(e, 'id') and ix_has(e, 'set'):
                    p = next((x for x in plist if get(x, 'id') == e['id']), None)
                    if p is None:
                        n['skipped'] += 1
                        continue
                    ua = ix_time(p.get('updated_at'))
                    if ua is not None and ua > started:
                        n['skipped'] += 1
                        continue
                    s = e['set'] or {}
                    did = False
                    lc = get(s, 'last_contact')
                    if ix_obj(lc) and re.match(r'^\d{4}-\d{2}-\d{2}', js_str(lc.get('date') or '')) and \
                            js_str(lc.get('date')) > js_str(get(p.get('last_contact'), 'date') or ''):
                        p['last_contact'] = {'date': ix_clip(lc.get('date'), 25), 'source': ix_clip(lc.get('source'), 20)}
                        did = True
                    if ix_has(s, 'first_contact') and not p.get('first_contact') and re.fullmatch(r'\d{4}-\d{2}-\d{2}', js_str(s['first_contact'])):
                        p['first_contact'] = js_str(s['first_contact'])
                        did = True
                    if ix_obj(get(s, 'radar')):
                        r = p['radar'] if ix_obj(p.get('radar')) else {}
                        for k in ('threads_90d', 'threads_12m'):
                            if ix_num(s['radar'].get(k, _MISSING)):
                                r[k] = s['radar'][k]
                        if s['radar'].get('who_starts') in ('me', 'them', 'both'):
                            r['who_starts'] = s['radar']['who_starts']
                        if re.match(r'^\d{4}-\d{2}-\d{2}', js_str(s['radar'].get('last_email') or '')):
                            r['last_email'] = ix_clip(s['radar']['last_email'], 25)
                        p['radar'] = r
                        did = True
                    if did:
                        n['people'] += 1
                elif ix_has(e, 'new'):
                    nm = js_str(get(e['new'], 'name') or '').strip()
                    if not nm:
                        continue
                    if any(js_str(get(x, 'name') or '').strip() == nm for x in plist):
                        n['skipped'] += 1
                        continue
                    o = {'id': ix_next_id(plist, 'p')}
                    o.update(ix_plain(e['new'], PERSON_NEW_FIELDS))
                    o['name'] = ix_clip(nm, 120)
                    o['starred'] = False
                    o['status'] = 'active'
                    if o.get('side') not in ('work', 'personal'):
                        o['side'] = 'work'
                    plist.append(o)
                    n['people'] += 1
            people['people'] = plist
            if ix_time(ch.get('last_radar')) is not None:
                people['last_radar'] = js_str(ch['last_radar'])
            people['updated'] = now

    # app/pending-senders.json: new waiting senders (Gmail sweeps)
    pend = None
    if ix_has(ch, 'pending_senders'):
        pend = io['read'](PENDING_FILE)
        if not pend:
            if io['exists'](PENDING_FILE):
                raise Retry('pending-senders.json is unreadable')
            pend = {'updated': now, 'note': '', 'senders': []}
        appr = io['read'](SENDERS_FILE)
        slist = [x for x in ix_arr(pend.get('senders')) if x]
        for e in ix_arr(ch['pending_senders']):
            a = js_str(get(e, 'from') or '').strip().lower()
            if len(a) > 254 or not re.fullmatch(r'[^@\s<>"]+@[^@\s<>"]+\.[^@\s<>"]+', a) or ix_approved(a, appr):
                continue
            d = js_str(e['date']) if ix_time(get(e, 'date')) is not None else now
            cnt = int(e['count'] // 1) if ix_num(get(e, 'count')) and e['count'] >= 1 else 1
            it = next((x for x in slist if js_str(get(x, 'from')).lower() == a), None)
            if it is not None:
                if ix_time(d) > (ix_time(it.get('last_seen')) or 0):
                    it['last_seen'] = d
                try:
                    prev = int(float(it.get('count')) // 1)
                except (TypeError, ValueError):
                    prev = 0
                it['count'] = prev + cnt
            else:
                name = re.sub(r'[\x00-\x1f<>]', '', js_str(get(e, 'from_name') or ''))
                slist.append({'from': a, 'from_name': ix_clip(name, 120), 'first_seen': d, 'last_seen': d,
                              'count': cnt, 'status': 'waiting'})
            n['senders'] += 1
        slist.sort(key=lambda x: -(ix_time(get(x, 'last_seen')) or 0))
        pend['senders'] = slist[:100]
        pend['note'] = 'Senders awaiting approval. Names and addresses only: their mail is not read.'
        pend['updated'] = now

    # bridge/draft-requests.json: drafts for the Apple Mail / classic Outlook bridge
    reqs = None
    if ix_has(ch, 'draft_requests'):
        reqs = io['read']('bridge/draft-requests.json')
        if reqs is None:
            if io['exists']('bridge/draft-requests.json'):
                raise Retry('draft-requests.json is unreadable')
            reqs = []
        reqs = [r for r in ix_arr(reqs) if r]
        for e in ix_arr(ch['draft_requests']):
            rid = js_str(get(e, 'id') or '')
            if not re.fullmatch(r'[A-Za-z0-9_-]{1,40}', rid) or any(get(r, 'id') == rid for r in reqs) \
                    or not get(e, 'to') or not get(e, 'subject'):
                continue
            reqs.append({'id': rid, 'to': ix_clip(e['to'], 500), 'subject': ix_clip(e['subject'], 300),
                         'body': ix_clip(e.get('body'), 20000), 'status': 'pending', 'requested_at': now})
            n['requests'] += 1

    # whole files the run owns
    files = {}
    if ix_has(ch, 'files'):
        if not ix_obj(ch['files']):
            raise ValueError('files must be a JSON object')
        for k, v in ch['files'].items():
            if k not in INBOX_FILES:
                raise ValueError('a change file may not replace ' + k)
            if not ix_obj(v):
                raise ValueError(k + ' must be a JSON object')
            files[k] = v

    # everything checked: save
    if data:
        io['write']('tasks.json', data)
    if money:
        io['write']('money.json', money)
    if people:
        io['write'](PEOPLE_FILE, people)
    if pend:
        io['write'](PENDING_FILE, pend)
    if reqs is not None and n['requests']:
        io['write']('bridge/draft-requests.json', reqs)
        io['write_text']('bridge/refresh-request', now)
    for k, v in files.items():
        io['write'](k, v)
        n['files'] += 1
    return {'counts': n, 'tasks': data['tasks'] if data else None}


# ---------- running it on a folder ----------

def js_now():
    d = _dt.datetime.now(_dt.timezone.utc)
    return d.strftime('%Y-%m-%dT%H:%M:%S.') + f'{d.microsecond // 1000:03d}Z'


def dumps(o):
    return json.dumps(o, indent=2, ensure_ascii=False) + "\n"


def make_io(ht, cache, writes, now_fn=js_now):
    def read(name):
        c = cache.get(name)
        if not c or c['raw'] is None:
            return None
        try:
            return json.loads(c['raw'])
        except ValueError:
            return None
    return {
        'read': read,
        'exists': lambda name: bool(cache.get(name) and cache[name]['ex']),
        'write': lambda name, o: writes.append((name, dumps(o))),
        'write_text': lambda name, t: writes.append((name, js_str(t))),
        'now': now_fn,
    }


def _read_text(path):
    try:
        with open(path, encoding='utf-8') as fh:
            return fh.read()
    except (OSError, UnicodeError):
        return None


def _write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp-inbox'
    with open(tmp, 'w', encoding='utf-8') as fh:
        fh.write(text)
    os.replace(tmp, path)


def _file_to(ib, name, sub):
    d = os.path.join(ib, sub)
    os.makedirs(d, exist_ok=True)
    dst = os.path.join(d, name)
    if os.path.exists(dst):
        dst = os.path.join(d, name[:-5] + '.' + str(int(_dt.datetime.now().timestamp() * 1000)) + '.json')
    os.replace(os.path.join(ib, name), dst)


def settle_state(ht, tasks, now):
    urgent = [t for t in tasks if get(t, 'status') in ('open', 'in_progress') and get(t, 'priority') == 'urgent']
    try:
        st = json.loads(_read_text(os.path.join(ht, 'state.json')) or '{}')
    except ValueError:
        st = {}
    if not urgent and get(st, 'state') == 'alert':
        _write_text(os.path.join(ht, 'state.json'), dumps({'updated': now, 'state': 'dozing', 'reason': '',
                                                          'note': 'Urgent tasks marked done.'}))


def _log(ht, line):
    app = os.path.join(ht, 'app')
    if not os.path.isdir(app):
        return
    try:
        with open(os.path.join(app, 'hypertask.log'), 'a', encoding='utf-8') as fh:
            fh.write(f"{_dt.datetime.now().astimezone().isoformat(timespec='seconds')} inbox.py: {line}\n")
    except OSError:
        pass


def merge_folder(target, check=False, force=False):
    target = os.path.abspath(os.path.expanduser(target))
    if os.path.isdir(os.path.join(target, 'AI-Amplified-Programme')):
        target = os.path.join(target, 'AI-Amplified-Programme')
    prog = target if os.path.basename(target) == 'AI-Amplified-Programme' else os.path.dirname(target)
    ht = os.path.join(prog, 'hyper-task')
    ib = os.path.join(ht, 'bridge', 'inbox')
    if not os.path.isdir(ht):
        return {'status': 'noop', 'reason': 'no hyper-task folder'}
    try:
        cfg = json.loads(_read_text(os.path.join(prog, 'config.json')) or '{}')
    except ValueError:
        cfg = {}
    rail = get(get(cfg, 'hyper_task'), 'rail')
    if rail is True and not force:
        return {'status': 'noop', 'reason': 'this programme uses the Hyper Task rail app, which merges change files itself'}
    if not os.path.isdir(ib):
        return {'status': 'noop', 'reason': 'nothing waiting'}
    names = sorted((e for e in os.listdir(ib) if e.endswith('.json') and os.path.isfile(os.path.join(ib, e))),
                   key=lambda e: os.path.getmtime(os.path.join(ib, e)))
    report = {'status': 'ok', 'merged': [], 'waiting': [], 'refused': [], 'counts': {}}
    if check:
        report['status'] = 'check'
        report['waiting'] = names
        return report
    for name in names:
        path = os.path.join(ib, name)
        try:
            raw = _read_text(path) or ''
            if len(raw) > MAX_BYTES:
                raise ValueError('larger than 2 MB')
            try:
                ch = json.loads(raw)
            except ValueError:
                ch = None
            if not ch:
                if _dt.datetime.now().timestamp() - os.path.getmtime(path) < INBOX_RETRY_S:
                    report['waiting'].append(name)
                    continue
                raise ValueError('not valid JSON')
            if os.path.exists(os.path.join(ib, 'done', name)):
                _file_to(ib, name, 'done')
                report['merged'].append(name + ' (already merged; filed again)')
                continue
            cache = {}
            for f in ('tasks.json', 'money.json', PEOPLE_FILE, PENDING_FILE, SENDERS_FILE, 'bridge/draft-requests.json'):
                p = os.path.normpath(os.path.join(ht, f))
                cache[f] = {'ex': os.path.exists(p), 'raw': _read_text(p)}
            writes = []
            res = apply_change(ch, make_io(ht, cache, writes))
            for f, text in writes:
                _write_text(os.path.normpath(os.path.join(ht, f)), text)
            if res['tasks'] is not None:
                settle_state(ht, res['tasks'], js_now())
            _file_to(ib, name, 'done')
            c = res['counts']
            for k, v in c.items():
                report['counts'][k] = report['counts'].get(k, 0) + v
            summary = ', '.join(f'{v} {k}' for k, v in c.items() if v) or 'no changes'
            _log(ht, f'merged {name}: {summary}')
            report['merged'].append(name)
        except Retry as e:
            report['waiting'].append(f'{name} ({e})')
        except Exception as e:  # refused: keep the file, in failed/
            try:
                _file_to(ib, name, 'failed')
            except OSError:
                pass
            _log(ht, f'refused {name}: {e}')
            report['refused'].append(f'{name} ({e})')
    return report


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not args:
        print(json.dumps({'status': 'error', 'reason': 'usage: inbox.py <programme folder> [--check] [--force]'}))
        sys.exit(0)
    try:
        print(json.dumps(merge_folder(args[0], check='--check' in sys.argv, force='--force' in sys.argv)))
    except Exception as exc:
        print(json.dumps({'status': 'error', 'reason': f'{type(exc).__name__}: {exc}'}))
