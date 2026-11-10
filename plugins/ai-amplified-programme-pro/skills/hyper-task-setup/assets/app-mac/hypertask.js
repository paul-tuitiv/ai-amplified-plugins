// Hyper Task — the desktop half of the AI Amplified Programme (Pro).
// Rail on the right edge, the Command Centre in its own window, notifications.
// Runs on macOS's built-in JavaScript for Automation (osascript -l JavaScript). Nothing to install.
ObjC.import('Cocoa');
ObjC.import('WebKit');

var DIR = '';                        // set from the start script's argument (the Hyper Task folder)
var W = 390, H = 600;            // window: the floating rail, with its panel to the left
var hitRects = [];               // clickable areas reported by the page (CSS px, top-left origin)
var railLast = '';
var POLL = 3;                    // seconds between state checks

var app, win, web, sa, quitting = false;
var dashWin = null, dashWeb = null, dashReady = false, dashLast = '', dashGo = '';
var glass = { rail: null, pane: null, bubble: null }, glassOn = false;
var last = null, ack = '', dragOrigin = null, dragging = false, overRail = false, ready = false;

function brandName(){ var c = readJSON('app/config.json'); return (c && c.brand && c.brand.name) || 'Assistant'; }
// Log lines go straight into app/hypertask.log (appended, written at once), so the log shows how far startup
// got even if a later step never returns. With --check, or before the folder is known, they go to Terminal.
var CHECK = false, T0 = Date.now();
function log(s){
  var line = new Date().toISOString() + ' ' + s;
  if (CHECK || !DIR) { console.log(line); return; }
  try {
    var p = DIR + '/app/hypertask.log', d = $(line + '\n').dataUsingEncoding($.NSUTF8StringEncoding);
    var h = $.NSFileHandle.fileHandleForWritingAtPath(p);
    if (!h || h.isNil()) { $.NSFileManager.defaultManager.createFileAtPathContentsAttributes(p, d, $()); return; }
    h.seekToEndOfFile; h.writeData(d); h.closeFile;
  } catch(e) { console.log(line); }
}
function exists(p){ return $.NSFileManager.defaultManager.fileExistsAtPath(p); }
function readText(p){
  if (!exists(p)) return null;
  var s = $.NSString.stringWithContentsOfFileEncodingError(p, $.NSUTF8StringEncoding, null);
  return s.isNil() ? null : ObjC.unwrap(s);
}
function writeText(p, t){ $(t).writeToFileAtomicallyEncodingError(p, true, $.NSUTF8StringEncoding, null); }
// Run JavaScript in a page. WebKit always calls the completion handler when the script finishes, and the
// JavaScript bridge wraps whatever it is given (null in 0.12.10, $() in 0.12.11) in a block. Calling a block that
// wraps a non-function throws an Objective-C exception that kills the app ("Abort trap: 6" a tenth of a second
// after "rail page loaded", Apple Silicon, macOS 26.6.2; see D23). So the handler must be a real JS function.
// A JS function handed to Objective-C needs a libffi closure (executable memory). On Apple Silicon that works:
// 0.12.9 passed function(res, err){} here and ran for days on macOS 26.6.2. On Intel Macs with macOS 15
// osascript could not get one and spun for ever (0.12.9 field report, ObjC.registerSubclass), so Intel gets no
// function. On Intel (macOS 15.7.9, 0.12.10 field report, D27) the null block does not crash: WebKit's call to it
// surfaces in the main loop as a TypeError "null is not an object (evaluating 'app.nextEventMatching…')", which
// the loop counts and ignores (pageError). So Intel goes back to 0.12.10's null, the value tested there; $()
// (0.12.11 to 0.12.16) never was. One shared function, made once, not one per call.
// Which chip: asked once, from uname -m, the same way the app reads the dark-mode setting. 0.12.12 read
// NSRunningApplication.executableArchitecture instead, and that said Intel on Paul's Apple Silicon Mac mini, so
// the app took the Intel path and crashed as 0.12.11 did. Anything other than a clear "arm64" counts as Intel.
var CPU_RAW = null;
function cpuArm(){
  if (CPU_RAW === null) {
    try { CPU_RAW = String(sa.doShellScript('/usr/bin/uname -m 2>/dev/null || true')).trim() || '?'; }
    catch(e) { CPU_RAW = '?'; }
  }
  return CPU_RAW === 'arm64';
}
function cpuText(){ return (cpuArm() ? ', Apple Silicon' : ', Intel') + ' (' + CPU_RAW + ')'; }
var JS_DONE = function(res, err){};
function evalJS(view, code){
  try { view.evaluateJavaScriptCompletionHandler(code, cpuArm() ? JS_DONE : null); } catch(e) { log('page: ' + e); }
}
function js(code){ if (ready) evalJS(web, code); }

// ---------- state ----------
function briefingCheck(){
  var b; try { b = JSON.parse(readText(DIR + '/briefing.json')); } catch(e) { return; }
  var stamp = String(b.generated_at || b.date || ''); if (!stamp) return;
  var seenPath = DIR + '/app/.briefing_seen', seen = readText(seenPath);
  if (seen === stamp) return;
  writeText(seenPath, stamp);
  if (seen === null) return;                                  // first run: remember, don't announce
  var first = (b.needs_you && b.needs_you[0]) || b.headline || 'Your morning briefing is ready.';
  try { sa.displayNotification(String(first), { withTitle: 'Morning briefing', subtitle: brandName() + ' — click the sun to see today' }); }
  catch(e) { log('briefing notify failed: ' + e); }
}
// ---------- light / dark: follow the Mac's setting live, unless the person picked one ----------
// A script app doesn't always get told when the Mac switches, so check every tick and push it.
// The Command Centre's sun/moon toggle saves the choice to app/.theme ('light', 'dark', or empty =
// follow the Mac), so the rail matches the dashboard and keeps that look after a restart.
var DARK = null, THEME = null;
function themeChoice(){
  if (THEME === null) { var t = String(readText(DIR + '/app/.theme') || '').trim(); THEME = (t === 'light' || t === 'dark') ? t : ''; }
  return THEME;
}
function setThemeChoice(t){
  t = (t === 'light' || t === 'dark') ? t : '';
  if (t === themeChoice()) return;
  THEME = t; writeText(DIR + '/app/.theme', t); syncTheme(true);
}
function sysDark(){
  try { return sa.doShellScript('/usr/bin/defaults read -g AppleInterfaceStyle 2>/dev/null || true').indexOf('Dark') >= 0; }
  catch(e) { return false; }
}
function syncTheme(force){
  var d = sysDark();
  if (d === DARK && !force) return;
  DARK = d;
  var sys = d ? 'dark' : 'light', t = themeChoice() || sys;     // the person's choice wins over the Mac's
  try { $.NSApplication.sharedApplication.setAppearance($.NSAppearance.appearanceNamed(t === 'dark' ? 'NSAppearanceNameDarkAqua' : 'NSAppearanceNameAqua')); } catch(e) {}
  js('window.railTheme&&railTheme(' + JSON.stringify(t) + ')');
  try { if (dashWeb) evalJS(dashWeb, 'window.ccSysTheme&&ccSysTheme(' + JSON.stringify(sys) + ')'); } catch(e) {}
}

function tick(){
  briefingCheck();
  var raw = readText(DIR + '/state.json'), st;
  try { st = JSON.parse(raw); } catch(e) { return; }       // missing or half-written: keep last state
  var reason = String(st.reason || '');
  var state = (st.state === 'alert' && reason !== ack) ? 'alert' : 'dozing';
  var wake = state === 'alert' && (last === null || last.state !== 'alert' || last.reason !== reason);
  if (last && !wake && last.state === state && last.reason === reason) return;
  last = { state: state, reason: reason };
  js('appSet(' + JSON.stringify({ state: state, reason: reason, wake: wake }) + ')');
  if (wake) {
    try { sa.displayNotification(reason, { withTitle: 'Needs your attention', subtitle: brandName() }); }
    catch(e) { log('notify failed: ' + e); }
  }
}

// ---------- change detection: only read the files when one of them has changed ----------
// Each check just asks macOS for the files' last-modified times (no reading or parsing).
// The date is included so "today"/"tomorrow" labels refresh after midnight.
// The programme files next door: people (People Context) and the Command Centre view (rebuilt by Claude).
var PEOPLE_FILE = '../people/people.json', VIEW_FILE = '../command centre/cc-view.json';
var SENDERS_FILE = '../context/approved-senders.json', PENDING_FILE = 'app/pending-senders.json';
var WATCH = ['tasks.json', 'schedule.json', 'briefing.json', 'money.json', 'state.json', 'app/config.json', 'habits.json', PEOPLE_FILE, VIEW_FILE, PENDING_FILE];
var lastSig = '';
function mtime(p){
  var a = $.NSFileManager.defaultManager.attributesOfItemAtPathError(p, null);
  if (!a || a.isNil()) return 0;
  var d = a.objectForKey('NSFileModificationDate');
  return (d && !d.isNil()) ? d.timeIntervalSince1970 : 0;
}
function filesChanged(){
  var sig = new Date().toDateString() + '|' + WATCH.map(function(f){ return mtime(DIR + '/' + f); }).join('|');
  if (sig === lastSig) return false;
  lastSig = sig; return true;
}

// ---------- security: the scripts must match what setup installed (app/MANIFEST.json) ----------
// A changed script stops the app; a changed rules/prompt/config file raises a warning. Checked at
// start and every 15 minutes. Only the setup skill's Setup, Update and Reconfigure steps re-record it.
// The fingerprints are worked out here, in the app itself (SHA-256, same result as shasum and lock.py).
// Up to 0.12.8 this ran /usr/bin/shasum through a pipe and waited for it with no time limit; on at least one
// Mac that wait never returned, so the app hung before its first log line. Nothing here waits on another program.
// sha256:begin (pure; tested in node against Python's hashlib)
var SHA_K = [0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,
  0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,
  0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,
  0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,
  0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,
  0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2];
function sha256Hex(bytes){                                   // bytes: Uint8Array
  var n = bytes.length, total = ((n + 9 + 63) >> 6) << 6, m = new Uint8Array(total), i, j;
  m.set(bytes); m[n] = 0x80;
  var bits = n * 8; for (i = 0; i < 8; i++) { m[total - 1 - i] = bits & 0xff; bits = Math.floor(bits / 256); }
  var h = [0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19], w = new Array(64);
  for (var off = 0; off < total; off += 64) {
    for (i = 0; i < 16; i++) { j = off + i * 4; w[i] = (m[j] << 24) | (m[j + 1] << 16) | (m[j + 2] << 8) | m[j + 3]; }
    for (i = 16; i < 64; i++) {
      var x = w[i - 15], y = w[i - 2];
      var s0 = ((x >>> 7) | (x << 25)) ^ ((x >>> 18) | (x << 14)) ^ (x >>> 3);
      var s1 = ((y >>> 17) | (y << 15)) ^ ((y >>> 19) | (y << 13)) ^ (y >>> 10);
      w[i] = (w[i - 16] + s0 + w[i - 7] + s1) | 0;
    }
    var a = h[0], b = h[1], c = h[2], d = h[3], e = h[4], f = h[5], g = h[6], k = h[7];
    for (i = 0; i < 64; i++) {
      var S1 = ((e >>> 6) | (e << 26)) ^ ((e >>> 11) | (e << 21)) ^ ((e >>> 25) | (e << 7));
      var t1 = (k + S1 + ((e & f) ^ (~e & g)) + SHA_K[i] + w[i]) | 0;
      var S0 = ((a >>> 2) | (a << 30)) ^ ((a >>> 13) | (a << 19)) ^ ((a >>> 22) | (a << 10));
      var t2 = (S0 + ((a & b) ^ (a & c) ^ (b & c))) | 0;
      k = g; g = f; f = e; e = (d + t1) | 0; d = c; c = b; b = a; a = (t1 + t2) | 0;
    }
    h[0] = (h[0] + a) | 0; h[1] = (h[1] + b) | 0; h[2] = (h[2] + c) | 0; h[3] = (h[3] + d) | 0;
    h[4] = (h[4] + e) | 0; h[5] = (h[5] + f) | 0; h[6] = (h[6] + g) | 0; h[7] = (h[7] + k) | 0;
  }
  return h.map(function(v){ return ('0000000' + (v >>> 0).toString(16)).slice(-8); }).join('');
}
function b64Bytes(s){                                        // base64 text -> Uint8Array
  var A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/', map = {};
  for (var i = 0; i < 64; i++) map[A.charAt(i)] = i;
  s = String(s).replace(/[^A-Za-z0-9+\/]/g, '');
  var out = new Uint8Array(Math.floor(s.length * 3 / 4)), o = 0, buf = 0, nb = 0;
  for (i = 0; i < s.length; i++) {
    buf = ((buf << 6) | map[s.charAt(i)]) & 0xffffff; nb += 6;
    if (nb >= 8) { nb -= 8; out[o++] = (buf >> nb) & 0xff; }
  }
  return out.subarray(0, o);
}
// sha256:end
var integNext = 0, integWarned = '';
function sha256s(paths){
  var out = {};
  paths.forEach(function(p){
    try {
      var d = $.NSData.dataWithContentsOfFile(p);
      if (!d || d.isNil()) return;                           // missing or unreadable: no fingerprint, so it fails the check
      out[p] = sha256Hex(b64Bytes(ObjC.unwrap(d.base64EncodedStringWithOptions(0))));
    } catch(e) { log('integrity: ' + p + ': ' + e); }
  });
  return out;
}
function integrity(){
  var man; try { man = JSON.parse(readText(DIR + '/app/MANIFEST.json')); } catch(e) { man = null; }
  if (!man || !man.scripts) return { fatal: 'No security record (app/MANIFEST.json). Ask Claude to "update Hyper Task".' };
  var rels = Object.keys(man.scripts).concat(Object.keys(man.watched || {}));
  var got = sha256s(rels.map(function(r){ return DIR + '/' + r; }));
  var bad = Object.keys(man.scripts).filter(function(r){ return got[DIR + '/' + r] !== man.scripts[r]; });
  var warn = Object.keys(man.watched || {}).filter(function(r){ return got[DIR + '/' + r] !== man.watched[r]; });
  return { scripts: bad, watched: warn, count: rels.length };
}
function integrityCheck(atStart){
  var now = Date.now(); if (!atStart && now < integNext) return true; integNext = now + 15 * 60 * 1000;
  var t0 = Date.now(), r = integrity(), msg = '';
  if (r.fatal) msg = r.fatal;
  else if (r.scripts.length) msg = 'Hyper Task stopped: ' + r.scripts.join(', ') + ' changed outside setup. Ask Claude to "update Hyper Task".';
  if (msg) {
    log('SECURITY: ' + msg);
    if (!CHECK) try { sa.displayNotification(msg, { withTitle: 'Hyper Task security check' }); } catch(e) {}
    return false;
  }
  if (atStart) log('startup: security check passed (' + r.count + ' files, ' + (Date.now() - t0) + ' ms)');
  var sig = r.watched.join(',');
  if (sig && sig !== integWarned) {
    integWarned = sig; log('SECURITY WARNING: changed outside setup: ' + sig);
    if (!CHECK) try { sa.displayNotification(sig + ' changed outside setup. Ask Claude to "check Hyper Task security".', { withTitle: 'Hyper Task security check' }); } catch(e) {}
  }
  return true;
}

// ---------- bridge: Apple Mail / Calendar export, run in its own process so the rail never freezes ----------
// How often each source is exported is set in app/config.json -> bridge (D27):
//   "mail_every": 15         minutes between exports (default 15, at least 5)
//   "calendar_every": "off"  only when a sweep asks for fresh data (it writes bridge/refresh-request)
// A refresh request always exports every source that is switched on. Apple Calendar answers scripting slowly
// when there are many calendars, so a long interval or "off" keeps Calendar free between sweeps.
var bridgeTask = null, bridgeStart = 0, bridgeWhat = '', bridgeWhy = '', bridgeWaitLogged = false;
var bridgeDue = { mail: 0, calendar: 0 };
function everyMs(v){
  if (v === 'off' || v === false || v === 0 || v === '0') return 0;
  var n = parseFloat(v); if (!(n > 0)) n = 15;
  return Math.max(5, n) * 60000;
}
function bridgeCheck(){
  var cfg = readJSON('app/config.json') || {}, br = cfg.bridge || {};
  var on = ['mail', 'calendar'].filter(function(k){ return br[k] === 'apple'; });
  if (!on.length) return;
  var req = DIR + '/bridge/refresh-request', asked = exists(req), now = Date.now();
  if (bridgeTask) {
    if (bridgeTask.isRunning) {
      if (asked && !bridgeWaitLogged) { bridgeWaitLogged = true; log('bridge: a sweep asked for fresh data; it runs when the ' + bridgeWhat + ' export now running finishes'); }
      return;
    }
    log('bridge: ' + bridgeWhat + ' export finished in ' + Math.round((now - bridgeStart) / 1000) + ' s (' + bridgeWhy + ')');
    bridgeTask = null; bridgeWaitLogged = false;
  }
  var what = asked ? on : on.filter(function(k){ var ms = everyMs(br[k + '_every']); return ms > 0 && now >= bridgeDue[k]; });
  if (!what.length) return;
  if (asked) $.NSFileManager.defaultManager.removeItemAtPathError(req, null);
  what.forEach(function(k){ var ms = everyMs(br[k + '_every']); bridgeDue[k] = ms ? now + ms : 0; });
  var script = DIR + '/app/bridge-mac.js'; if (!exists(script)) return;
  try {
    bridgeTask = $.NSTask.alloc.init;
    bridgeTask.setLaunchPath('/usr/bin/osascript');
    bridgeTask.setArguments($(['-l', 'JavaScript', script, DIR, what.join(',')]));
    bridgeTask.launch;
    bridgeStart = now; bridgeWhat = what.join(' and '); bridgeWhy = asked ? 'a sweep asked' : 'scheduled';
  } catch(e) { log('bridge launch: ' + e); bridgeTask = null; }
}

// Where the rail sits on the edge: a share of the free height, saved by the rail page when it's dragged (D24).
// Same "f0.1234" format as Windows; anything else (or no file) means the middle.
function railPosF(){
  var t = String(readText(DIR + '/app/.railpos') || '').trim(), f = 0.5;
  if (/^f[0-9.]+$/.test(t)) { var v = parseFloat(t.slice(1)); if (v >= 0 && v <= 1) f = v; }
  return f;
}

// ---------- mouse: only catch clicks over the rail, let everything else pass through ----------
function hitTest(){
  if (overRail && ($.NSEvent.pressedMouseButtons & 1)) return;    // mid-click or mid-drag: keep the clicks (D24)
  var m = $.NSEvent.mouseLocation, f = win.frame;
  var lx = m.x - f.origin.x, ly = H - (m.y - f.origin.y);
  var over = hitRects.some(function(r){ return lx >= r.x && lx <= r.x + r.w && ly >= r.y && ly <= r.y + r.h; });
  if (over !== overRail) {
    overRail = over;
    win.setIgnoresMouseEvents(!over);
    js('railHover(' + over + ')');
  }
}

// ---------- native glass: real macOS blur behind the rail, its panel and the bubble ----------
// The page reports where each one is (CSS px, top-left origin); a rounded NSVisualEffectView sits
// under each. If anything here fails the rail still works: the page then uses a more solid fill.
function makeGlass(){
  try {
    var v = $.NSVisualEffectView.alloc.initWithFrame($.NSMakeRect(0, 0, 10, 10));
    v.setMaterial(6);            // popover: follows light and dark mode
    v.setBlendingMode(0);        // behind the window: blurs the desktop and apps underneath
    v.setState(1);               // always active, even when another app has focus
    v.setWantsLayer(true);
    v.setHidden(true);
    return v;
  } catch(e) { log('glass: ' + e); return null; }
}
function placeOne(v, r, rad){
  if (!v) return;
  if (!r || !(r.w > 0)) { v.setHidden(true); return; }
  v.setFrame($.NSMakeRect(r.x, H - r.y - r.h, r.w, r.h));
  try { v.layer.setCornerRadius(rad); v.layer.setMasksToBounds(true); } catch(e) {}
  v.setHidden(false);
}
function placeGlass(g){
  if (!glassOn) return;
  try { placeOne(glass.rail, g.rail, 26); placeOne(glass.pane, g.pane, 26); placeOne(glass.bubble, g.bubble, 18); }
  catch(e) { log('glass place: ' + e); }
}

// ---------- actions ----------
function openDashboard(tab){
  dashGo = tab || '';
  var cfg = {};
  try { cfg = JSON.parse(readText(DIR + '/app/config.json') || '{}'); } catch(e) {}
  var target = cfg.dashboard || '';
  if (target) {                                              // optional override: an external page
    var url = /^https?:|^file:/.test(target) ? $.NSURL.URLWithString(target)
            : $.NSURL.fileURLWithPath(target.charAt(0) === '/' ? target : DIR + '/' + target);
    $.NSWorkspace.sharedWorkspace.openURL(url); return;
  }
  if (!dashWin) {
    var dcfg = $.WKWebViewConfiguration.alloc.init;
    addBridge(dcfg); dashBridge = newBridgeState();
    var vf = $.NSScreen.screens.objectAtIndex(0).visibleFrame;
    var w = Math.min(1360, vf.size.width - 60), h = Math.min(900, vf.size.height - 40);
    var r = $.NSMakeRect(vf.origin.x + (vf.size.width - w) / 2, vf.origin.y + (vf.size.height - h) / 2, w, h);
    dashWin = $.NSWindow.alloc.initWithContentRectStyleMaskBackingDefer(r, 1 | 2 | 4 | 8, 2, false);
    dashWin.setTitle('Command Centre');
    dashWin.setReleasedWhenClosed(false);
    dashWin.setMinSize($.NSMakeSize(380, 560));
    dashWeb = $.WKWebView.alloc.initWithFrameConfiguration($.NSMakeRect(0, 0, w, h), dcfg);
    dashWeb.setAutoresizingMask(2 | 16);
    dashWin.setContentView(dashWeb);
    dashWeb.loadFileURLAllowingReadAccessToURL($.NSURL.fileURLWithPath(DIR + '/app/dashboard.html'),
                                               $.NSURL.fileURLWithPath(DIR + '/app'));
  }
  app.activateIgnoringOtherApps(true);
  dashWin.makeKeyAndOrderFront($());
  pushDash(true); goDash();                                  // after it is visible, so it shows fresh data
}

// ---------- dashboard data + status changes (status only; nothing is ever deleted) ----------
function goDash(){
  if (!dashGo || !dashWeb || !dashReady) return;
  var t = /^[a-z]{2,20}$/.test(dashGo) ? dashGo : 'today'; dashGo = '';
  evalJS(dashWeb, 'window.ccGo&&ccGo(' + JSON.stringify(t) + ')');
}
function readJSON(name){ try { return JSON.parse(readText(DIR + '/' + name)); } catch(e) { return null; } }
function writeJSON(name, obj){ writeText(DIR + '/' + name, JSON.stringify(obj, null, 2) + '\n'); }
function payloadStr(){
  return JSON.stringify({ tasks: readJSON('tasks.json'), schedule: readJSON('schedule.json'),
    briefing: readJSON('briefing.json'), money: readJSON('money.json'), state: readJSON('state.json'),
    config: readJSON('app/config.json'), habits: readJSON('habits.json'),
    people: readJSON(PEOPLE_FILE), view: readJSON(VIEW_FILE), senders: readJSON(PENDING_FILE),
    __theme: themeChoice(), __sys: DARK === null ? '' : (DARK ? 'dark' : 'light') });   // the saved sun/moon choice wins over the page's own memory
}

// ---------- approved senders (the leader's clicks on the dashboard) ----------
// Only addresses already on app/pending-senders.json can be approved from the page, and a whole public
// mail domain never can. The list itself is ../context/approved-senders.json (rules: shared/senders.py).
var PUBLIC_DOMAINS = ['gmail.com','googlemail.com','outlook.com','hotmail.com','hotmail.co.uk','live.com','live.co.uk','msn.com',
  'yahoo.com','yahoo.co.uk','ymail.com','icloud.com','me.com','mac.com','aol.com','proton.me','protonmail.com','pm.me','gmx.com',
  'gmx.co.uk','gmx.de','mail.com','yandex.com','zoho.com','btinternet.com','sky.com','virginmedia.com','talktalk.net','fastmail.com',
  'hey.com','qq.com','163.com','web.de','orange.fr','free.fr','libero.it','tutanota.com'];
function senderAction(m){
  var pend = readJSON(PENDING_FILE) || {}, list = pend.senders || [];
  var addr = String(m.from || '').trim().toLowerCase();
  var it = list.filter(function(x){ return String(x.from).toLowerCase() === addr; })[0];
  if (!it) { log('sender: ' + addr + ' is not waiting for approval; ignored'); return; }
  var at = new Date().toISOString();
  if (m.action === 'ignore') { it.status = 'ignored'; it.ignored_at = at; writeJSON(PENDING_FILE, pend); pushDash(true); return; }
  if (m.action !== 'approve' && m.action !== 'approve-domain') return;
  var d = readJSON(SENDERS_FILE);
  if (!d) { if (exists(DIR + '/' + SENDERS_FILE)) { log('sender: approved-senders.json unreadable; not changed'); return; } d = { version: 1, owner: [], approved: [] }; }
  d.approved = d.approved || [];
  var kind = m.action === 'approve-domain' ? 'domain' : 'address', val = kind === 'domain' ? addr.split('@')[1] : addr;
  if (kind === 'domain' && PUBLIC_DOMAINS.indexOf(val) >= 0) { log('sender: refused to approve public domain ' + val); return; }
  if (!d.approved.some(function(e){ return e.type === kind && e.value === val; }))
    d.approved.push({ value: val, type: kind, name: String(it.from_name || '').slice(0, 120), added_at: at, added_by: 'dashboard' });
  d.updated = at; writeJSON(SENDERS_FILE, d);
  pend.senders = list.filter(function(x){ var a = String(x.from).toLowerCase(); return kind === 'domain' ? a.split('@')[1] !== val : a !== addr; });
  writeJSON(PENDING_FILE, pend);
  log('sender approved from the dashboard: ' + kind + ' ' + val);
  writeText(DIR + '/bridge/refresh-request', at);                // fetch their mail on the next tick
  pushDash(true);
}
function pushRail(force){
  if (!ready) return;
  var payload = payloadStr();
  if (!force && payload === railLast) return;
  railLast = payload;
  evalJS(web, 'railData(' + payload + ')');
}
function pushDash(force){
  if (!dashWin || !dashReady || !dashWin.isVisible) return;
  var payload = payloadStr();
  if (!force && payload === dashLast) return;
  dashLast = payload;
  evalJS(dashWeb, 'dashData(' + payload + ')');
}
function settleState(tasks, reopened){
  var urgent = tasks.filter(function(t){ return (t.status === 'open' || t.status === 'in_progress') && t.priority === 'urgent'; });
  var st = readJSON('state.json') || {};
  var now = new Date().toISOString();
  if (!urgent.length && st.state === 'alert') {
    writeJSON('state.json', { updated: now, state: 'dozing', reason: '', note: 'Urgent tasks marked done on the dashboard.' });
  } else if (reopened && st.state !== 'alert') {
    writeJSON('state.json', { updated: now, state: 'alert', reason: 'Still to do: ' + reopened.title });
  }
}
function onDash(m){
  if (m.t === 'ready') { dashReady = true; pushDash(true); goDash(); syncTheme(true); return; }
  if (m.t === 'open') { if (/^(https?:|mailto:|message:)/.test(m.url)) $.NSWorkspace.sharedWorkspace.openURL($.NSURL.URLWithString(m.url)); return; }
  if (m.t === 'sender') { senderAction(m); return; }           // Approve / Ignore a waiting sender
  if (m.t === 'theme') { setThemeChoice(String(m.theme || '')); return; }   // the dashboard's sun/moon toggle
  if (m.t === 'copy') { var pb = $.NSPasteboard.generalPasteboard; pb.clearContents; pb.setStringForType(String(m.text), 'public.utf8-plain-text'); return; }
  if (m.t === 'habits') {                                    // keystone habits: names and daily ticks
    var hs = (Array.isArray(m.habits) ? m.habits : []).slice(0, 8).filter(function(h){ return h && /^[A-Za-z0-9_-]{1,40}$/.test(String(h.id)); })
      .map(function(h){ return { id: String(h.id), name: String(h.name || '').slice(0, 80) }; });
    var cut = new Date(Date.now() - 400 * 864e5).toISOString().slice(0, 10), ticks = {}, src = m.ticks || {};
    Object.keys(src).forEach(function(id){ if (!/^[A-Za-z0-9_-]{1,40}$/.test(id)) return; var d = {};
      Object.keys(src[id] || {}).forEach(function(k){ if (/^\d{4}-\d{2}-\d{2}$/.test(k) && k >= cut && src[id][k] === true) d[k] = true; }); ticks[id] = d; });
    writeJSON('habits.json', { updated: new Date().toISOString(), habits: hs, ticks: ticks });
    return;
  }
  if (m.t === 'patch') {                                     // new dashboard: several fields of one task
    var pd = readJSON('tasks.json'); if (!pd) return;
    var it = (pd.tasks || []).filter(function(x){ return x.id === m.id; })[0]; if (!it) return;
    var set = m.set || {}, at = new Date().toISOString(), changed = false, wasUrgentOpen = false;
    var OKS = ['open', 'in_progress', 'waiting', 'done', 'dismissed'];
    if ('status' in set && OKS.indexOf(set.status) >= 0 && set.status !== it.status) {
      it.status = set.status; it.status_changed_at = at; it.status_changed_by = 'dashboard'; changed = true;
      wasUrgentOpen = (set.status === 'open' || set.status === 'in_progress') && it.priority === 'urgent';
    }
    if ('work_on' in set && (set.work_on === null || /^\d{4}-\d{2}-\d{2}$/.test(String(set.work_on)))) { it.work_on = set.work_on; changed = true; }
    if ('top3' in set && [1, 2, 3, null].indexOf(set.top3) >= 0) { it.top3 = set.top3; changed = true; }
    if (set.seen === true && !it.seen_at) { it.seen_at = at; changed = true; }    // the rail stops flashing for it
    if ('title' in set && typeof set.title === 'string' && set.title.trim()) { it.title = set.title.trim().slice(0, 300); changed = true; }
    if ('notes' in set && typeof set.notes === 'string') { it.notes = set.notes.slice(0, 5000); changed = true; }
    if (!changed) return;
    it.updated_at = at; pd.updated = at;
    writeJSON('tasks.json', pd);
    settleState(pd.tasks || [], wasUrgentOpen ? it : null);
    tick(); pushDash(true); pushRail(true);
    return;
  }
  if (m.t === 'task' || m.t === 'draft') {
    var ok = m.t === 'task' ? ['open', 'in_progress', 'waiting', 'done', 'dismissed'] : ['waiting', 'sent', 'dismissed'];
    if (ok.indexOf(m.status) < 0) return;
    var data = readJSON('tasks.json'); if (!data) return;
    var list = m.t === 'task' ? (data.tasks || []) : (data.drafts || []);
    var item = list.filter(function(x){ return x.id === m.id; })[0]; if (!item) return;
    var stamp = new Date().toISOString();
    item.status = m.status; item.status_changed_at = stamp; item.status_changed_by = 'dashboard'; item.updated_at = stamp;
    data.updated = stamp;
    writeJSON('tasks.json', data);
    if (m.t === 'task') settleState(data.tasks || [], (m.status === 'open' || m.status === 'in_progress') && item.priority === 'urgent' ? item : null);
    tick(); pushDash(true); pushRail(true);
  }
}
// ---------- change files from sweeps and briefings (bridge/inbox, change-file v1) ----------
// A scheduled run (with or without a shell on this computer) never edits the data files itself: it drops one
// change file into bridge/inbox and this app merges it, so the app is the only writer and a sweep can never
// overwrite a tick made on the dashboard. Same rules as the Windows app; the format is in ASSISTANT_RULES.md.
// inbox:begin (pure merge logic; tested in node with the same cases as the Windows app)
var INBOX_RETRY_MS = 10 * 60 * 1000, INBOX_KEEP_MS = 30 * 864e5;
var TASK_SET_FIELDS = ['title', 'notes', 'status', 'waiting_on', 'priority', 'area', 'area_guessed', 'category', 'due', 'due_note',
  'minutes', 'source', 'link', 'side', 'people', 'owner', 'objective_id', 'who', 'injection_suspected'];
var TASK_STATUSES = ['open', 'in_progress', 'waiting', 'done', 'dismissed'];
var PRI_RANK = { low: 0, medium: 1, high: 2, urgent: 3 };
var MONEY_FIELDS = ['name', 'amount', 'currency', 'due_date', 'autopay', 'status', 'note', 'price_rise', 'link', 'frequency',
  'next_charge', 'previous_amount', 'trial_ends'];
var PERSON_NEW_FIELDS = ['name', 'org', 'role', 'category', 'side', 'email', 'first_contact', 'last_contact', 'radar'];
var INBOX_FILES = ['schedule.json', 'state.json', 'briefing.json'];

function ixTime(s){ if (typeof s !== 'string' || !s) return null; var t = Date.parse(s); return isNaN(t) ? null : t; }
function ixHas(o, k){ return o !== null && typeof o === 'object' && Object.prototype.hasOwnProperty.call(o, k); }
function ixNum(v){ return typeof v === 'number' && isFinite(v); }
function ixObj(v){ return v !== null && typeof v === 'object' && !Array.isArray(v); }
function ixClip(v, n){ var s = v === null || v === undefined ? '' : String(v); return s.length > n ? s.slice(0, n) : s; }
function ixArr(v){ return Array.isArray(v) ? v : (v === null || v === undefined ? [] : [v]); }
function ixNextId(items, prefix){
  var max = 0, re = new RegExp('^' + prefix + '(\\d+)$');
  items.forEach(function(x){ var m = re.exec(String(x && x.id)); if (m && +m[1] > max) max = +m[1]; });
  var n = String(max + 1); while (n.length < 3) n = '0' + n; return prefix + n;
}
// One task field from a change file: { ok, v } (ok false = leave it out).
function ixCleanTask(k, v){
  var no = { ok: false };
  switch (k) {
    case 'title': return (typeof v === 'string' && v.trim()) ? { ok: true, v: ixClip(v.trim(), 300) } : no;
    case 'notes': if (v === null || v === undefined) return { ok: true, v: '' }; return typeof v === 'string' ? { ok: true, v: ixClip(v, 5000) } : no;
    case 'status': return TASK_STATUSES.indexOf(v) >= 0 ? { ok: true, v: v } : no;
    case 'priority': return ixHas(PRI_RANK, v) ? { ok: true, v: v } : no;
    case 'area': return /^[a-z][a-z0-9_]{1,19}$/.test(String(v)) && typeof v === 'string' ? { ok: true, v: v } : no;
    case 'side': return (v === null || v === 'work' || v === 'personal') ? { ok: true, v: v } : no;
    case 'owner': return (v === null || v === 'me' || v === 'them') ? { ok: true, v: v } : no;
    case 'source': return ['email', 'calendar', 'manual', 'checkin', 'import'].indexOf(v) >= 0 ? { ok: true, v: v } : no;
    case 'due': return (v === null || (typeof v === 'string' && /^\d{4}-\d{2}-\d{2}$/.test(v))) ? { ok: true, v: v } : no;
    case 'minutes': return (v === null || (ixNum(v) && v >= 0 && v <= 10000)) ? { ok: true, v: v } : no;
    case 'link': return (v === null || v === undefined) ? { ok: true, v: null }
      : (typeof v === 'string' && /^(https:|mailto:|message:|outlook:)/.test(v) && v.length <= 2000) ? { ok: true, v: v } : no;
    case 'people': return { ok: true, v: ixArr(v).filter(function(x){ return /^p\d{1,6}$/.test(String(x)); }).map(String) };
    case 'area_guessed': case 'injection_suspected': return typeof v === 'boolean' ? { ok: true, v: v } : no;
    default: if (v === null || v === undefined) return { ok: true, v: null }; return typeof v === 'string' ? { ok: true, v: ixClip(v, 500) } : no;
  }
}
// Apply a change to one task under the rules every writer follows (SCHEMA.md). Returns true if it changed.
function ixTaskSet(it, set, started, now){
  var sca = ixTime(it.status_changed_at);
  if (started !== null && sca !== null && sca > started) return false;     // the person changed it during the run: theirs wins
  var changed = false;
  Object.keys(set || {}).forEach(function(k){
    if (TASK_SET_FIELDS.indexOf(k) < 0) return;
    var c = ixCleanTask(k, set[k]); if (!c.ok) return; var v = c.v;
    if (k === 'status') {
      if (it.status_changed_by === 'dashboard' || it.status_changed_by === 'user') return;
      if (it.status === 'done' || it.status === 'dismissed' || it.status === v) return;
      it.status = v; it.status_changed_at = now; it.status_changed_by = 'assistant'; changed = true; return;
    }
    if (k === 'priority') {
      var old = it.priority; if (old === v) return;
      var byUser = it.priority_set_by === 'user';
      if (byUser && ixHas(PRI_RANK, old) && PRI_RANK[v] < PRI_RANK[old]) return;
      if (v === 'urgent' && ixHas(it, 'seen_at')) delete it.seen_at;          // the rail flags it again
      it.priority = v; if (!byUser) it.priority_set_by = 'assistant'; changed = true; return;
    }
    if (ixHas(it, k) && JSON.stringify(it[k]) === JSON.stringify(v)) return;
    it[k] = v; changed = true;
  });
  if (changed) it.updated_at = now;
  return changed;
}
function ixNewTask(src, id, now){
  var t = { id: id, title: '', notes: '', status: 'open', waiting_on: null, priority: 'medium', priority_set_by: 'assistant',
    area: 'work', work_on: null, due: null, top3: null, source: 'email', link: null };
  Object.keys(src || {}).forEach(function(k){ if (TASK_SET_FIELDS.indexOf(k) < 0) return; var c = ixCleanTask(k, src[k]); if (c.ok) t[k] = c.v; });
  if (!t.title) return null;
  t.created_at = now; t.updated_at = now; t.status_changed_at = now; t.status_changed_by = 'assistant';
  return t;
}
function ixPlain(src, allowed){
  var o = {};
  Object.keys(src || {}).forEach(function(k){
    if (allowed.indexOf(k) < 0) return; var v = src[k];
    if (v === null || typeof v === 'boolean' || ixNum(v)) o[k] = v;
    else if (typeof v === 'string') o[k] = ixClip(v, 500);
    else if (ixObj(v)) o[k] = v;
  });
  return o;
}
function ixApproved(addr, list){
  if (!list) return false;
  if (ixArr(list.owner).some(function(o){ return String(o) === addr; })) return true;
  var dom = addr.split('@').pop();
  return ixArr(list.approved).some(function(e){
    var v = String(e && e.value || '').toLowerCase();
    return (e.type === 'address' && v === addr) || (e.type === 'domain' && (dom === v || dom.slice(-(v.length + 1)) === '.' + v));
  });
}
function ixRetry(msg){ var e = new Error(msg); e.retry = true; return e; }

// io: { read(name) -> parsed JSON | null, exists(name), write(name, obj), writeText(name, text), now() }
function applyChange(ch, io){
  if (!ixObj(ch) || ch.type !== 'hyper-task-changes' || ch.version !== 1) throw new Error('not a version 1 change file');
  if (!/^[A-Za-z0-9_-]{1,80}$/.test(String(ch.id))) throw new Error('bad id');
  var run = String(ch.run || ''), now = io.now(), started = ixTime(ch.started_at);
  if (started === null) throw new Error('started_at missing or not a time');
  var n = { 'new': 0, changed: 0, skipped: 0, drafts: 0, money: 0, people: 0, senders: 0, requests: 0, files: 0 };

  // tasks and drafts (tasks.json)
  var data = null, refs = {};
  if (ixHas(ch, 'tasks') || ixHas(ch, 'drafts') || ixHas(ch, 'last_sweep')) {
    data = io.read('tasks.json');
    if (!data) { if (io.exists('tasks.json')) throw ixRetry('tasks.json is unreadable'); data = { schema_version: 1, updated: now, last_sweep: null, tasks: [], drafts: [] }; }
    var tasks = ixArr(data.tasks).slice();
    ixArr(ch.tasks).forEach(function(e){
      if (ixHas(e, 'new')) {
        var lk = ixCleanTask('link', e['new'].link), hit = null;
        if (lk.ok && lk.v) hit = tasks.filter(function(t){ return String(t.link || '') === lk.v; })[0] || null;
        if (hit) { if (ixTaskSet(hit, e['new'], started, now)) n.changed++; else n.skipped++; if (e.ref) refs[String(e.ref)] = hit.id; return; }
        var t = ixNewTask(e['new'], ixNextId(tasks, 't'), now);
        if (!t) { n.skipped++; return; }
        tasks.push(t); n['new']++; if (e.ref) refs[String(e.ref)] = t.id;
      } else if (ixHas(e, 'id') && ixHas(e, 'set')) {
        var it = tasks.filter(function(t){ return t.id === e.id; })[0];
        if (it && ixTaskSet(it, e.set, started, now)) n.changed++; else n.skipped++;
      }
    });
    var drafts = ixArr(data.drafts).slice();
    ixArr(ch.drafts).forEach(function(e){
      if (!ixHas(e, 'new')) return;
      var s = e['new'], tid = String(s.task_id || ''); if (ixHas(refs, tid)) tid = refs[tid];
      if (!/^t\d+$/.test(tid)) tid = null;
      var br = /^[A-Za-z0-9_-]{1,40}$/.test(String(s.bridge_request || '')) ? String(s.bridge_request) : null;
      var dup = drafts.some(function(d){ return d.status === 'waiting' && ((tid && d.task_id === tid) || (br && d.bridge_request === br)); });
      if (dup || !s.subject || !s.body) { n.skipped++; return; }
      var lk = ixCleanTask('link', s.link);
      drafts.push({ id: ixNextId(drafts, 'd'), to: ixClip(s.to, 500), subject: ixClip(s.subject, 300), body: ixClip(s.body, 20000),
        area: ixClip(s.area, 20), task_id: tid, link: lk.ok ? lk.v : null, bridge_request: br, status: 'waiting', created_at: now,
        status_changed_at: now, status_changed_by: 'assistant' });
      n.drafts++;
    });
    data.tasks = tasks; data.drafts = drafts;
    if (run === 'sweep' && ixTime(ch.last_sweep) !== null) data.last_sweep = String(ch.last_sweep);
    data.updated = now;
  }

  // money.json
  var money = null;
  if (ixHas(ch, 'money')) {
    money = io.read('money.json');
    if (!money && io.exists('money.json')) throw ixRetry('money.json is unreadable');
    if (money) {
      [['bills', 'b'], ['subscriptions', 's']].forEach(function(pair){
        var key = pair[0]; if (!ixObj(ch.money) || !ixHas(ch.money, key)) return;
        var list = ixArr(money[key]).slice();
        ixArr(ch.money[key]).forEach(function(e){
          var src = null, it = null;
          if (ixHas(e, 'new')) { src = e['new']; if (src && src.link) it = list.filter(function(x){ return String(x.link || '') === String(src.link); })[0] || null; }
          else if (ixHas(e, 'id') && ixHas(e, 'set')) { src = e.set; it = list.filter(function(x){ return x.id === e.id; })[0] || null; if (!it) { n.skipped++; return; } }
          else return;
          var f = ixPlain(src, MONEY_FIELDS);
          if (it) Object.keys(f).forEach(function(k){ it[k] = f[k]; });
          else { if (!f.name) { n.skipped++; return; } var o = { id: ixNextId(list, pair[1]) }; Object.keys(f).forEach(function(k){ o[k] = f[k]; }); list.push(o); }
          n.money++;
        });
        money[key] = list;
      });
      money.updated = now;
    }
  }

  // people.json: radar fields only
  var people = null;
  if (ixHas(ch, 'people') || ixHas(ch, 'last_radar')) {
    people = io.read(PEOPLE_FILE);
    if (!people && io.exists(PEOPLE_FILE)) throw ixRetry('people.json is unreadable');
    if (people) {
      var plist = ixArr(people.people).slice();
      ixArr(ch.people).forEach(function(e){
        if (ixHas(e, 'id') && ixHas(e, 'set')) {
          var p = plist.filter(function(x){ return x.id === e.id; })[0]; if (!p) { n.skipped++; return; }
          var ua = ixTime(p.updated_at); if (ua !== null && ua > started) { n.skipped++; return; }
          var s = e.set || {}, did = false, lc = s.last_contact;
          if (ixObj(lc) && /^\d{4}-\d{2}-\d{2}/.test(String(lc.date || '')) && String(lc.date) > String((p.last_contact && p.last_contact.date) || '')) {
            p.last_contact = { date: ixClip(lc.date, 25), source: ixClip(lc.source, 20) }; did = true; }
          if (ixHas(s, 'first_contact') && !p.first_contact && /^\d{4}-\d{2}-\d{2}$/.test(String(s.first_contact))) { p.first_contact = String(s.first_contact); did = true; }
          if (ixObj(s.radar)) {
            var r = ixObj(p.radar) ? p.radar : {};
            ['threads_90d', 'threads_12m'].forEach(function(k){ if (ixNum(s.radar[k])) r[k] = s.radar[k]; });
            if (['me', 'them', 'both'].indexOf(s.radar.who_starts) >= 0) r.who_starts = s.radar.who_starts;
            if (/^\d{4}-\d{2}-\d{2}/.test(String(s.radar.last_email || ''))) r.last_email = ixClip(s.radar.last_email, 25);
            p.radar = r; did = true;
          }
          if (did) n.people++;
        } else if (ixHas(e, 'new')) {
          var nm = String((e['new'] && e['new'].name) || '').trim(); if (!nm) return;
          if (plist.some(function(x){ return String(x.name || '').trim() === nm; })) { n.skipped++; return; }
          var o = { id: ixNextId(plist, 'p') }, f = ixPlain(e['new'], PERSON_NEW_FIELDS);
          Object.keys(f).forEach(function(k){ o[k] = f[k]; });
          o.name = ixClip(nm, 120); o.starred = false; o.status = 'active'; if (o.side !== 'work' && o.side !== 'personal') o.side = 'work';
          plist.push(o); n.people++;
        }
      });
      people.people = plist;
      if (ixTime(ch.last_radar) !== null) people.last_radar = String(ch.last_radar);
      people.updated = now;
    }
  }

  // app/pending-senders.json: new waiting senders (Gmail sweeps)
  var pend = null;
  if (ixHas(ch, 'pending_senders')) {
    pend = io.read(PENDING_FILE);
    if (!pend) { if (io.exists(PENDING_FILE)) throw ixRetry('pending-senders.json is unreadable'); pend = { updated: now, note: '', senders: [] }; }
    var appr = io.read(SENDERS_FILE), slist = ixArr(pend.senders).filter(Boolean).slice();
    ixArr(ch.pending_senders).forEach(function(e){
      var a = String((e && e.from) || '').trim().toLowerCase();
      if (a.length > 254 || !/^[^@\s<>"]+@[^@\s<>"]+\.[^@\s<>"]+$/.test(a) || ixApproved(a, appr)) return;
      var d = ixTime(e.date) !== null ? String(e.date) : now;
      var cnt = (ixNum(e.count) && e.count >= 1) ? Math.floor(e.count) : 1;
      var it = slist.filter(function(x){ return String(x.from).toLowerCase() === a; })[0];
      if (it) { if (ixTime(d) > (ixTime(it.last_seen) || 0)) it.last_seen = d; it.count = (Math.floor(+it.count) || 0) + cnt; }
      else slist.push({ from: a, from_name: ixClip(String(e.from_name || '').replace(/[\x00-\x1f<>]/g, ''), 120), first_seen: d, last_seen: d, count: cnt, status: 'waiting' });
      n.senders++;
    });
    slist.sort(function(x, y){ return (ixTime(y.last_seen) || 0) - (ixTime(x.last_seen) || 0); });
    pend.senders = slist.slice(0, 100);
    pend.note = 'Senders awaiting approval. Names and addresses only: their mail is not read.'; pend.updated = now;
  }

  // bridge/draft-requests.json: drafts for the Apple Mail / classic Outlook bridge
  var reqs = null;
  if (ixHas(ch, 'draft_requests')) {
    reqs = io.read('bridge/draft-requests.json');
    if (reqs === null) { if (io.exists('bridge/draft-requests.json')) throw ixRetry('draft-requests.json is unreadable'); reqs = []; }
    reqs = ixArr(reqs).filter(Boolean).slice();
    ixArr(ch.draft_requests).forEach(function(e){
      var id = String((e && e.id) || '');
      if (!/^[A-Za-z0-9_-]{1,40}$/.test(id) || reqs.some(function(r){ return r.id === id; }) || !e.to || !e.subject) return;
      reqs.push({ id: id, to: ixClip(e.to, 500), subject: ixClip(e.subject, 300), body: ixClip(e.body, 20000), status: 'pending', requested_at: now });
      n.requests++;
    });
  }

  // whole files the run owns
  var files = {};
  if (ixHas(ch, 'files')) {
    if (!ixObj(ch.files)) throw new Error('files must be a JSON object');
    Object.keys(ch.files).forEach(function(k){
      if (INBOX_FILES.indexOf(k) < 0) throw new Error('a change file may not replace ' + k);
      if (!ixObj(ch.files[k])) throw new Error(k + ' must be a JSON object');
      files[k] = ch.files[k];
    });
  }

  // everything checked: save
  if (data) io.write('tasks.json', data);
  if (money) io.write('money.json', money);
  if (people) io.write(PEOPLE_FILE, people);
  if (pend) io.write(PENDING_FILE, pend);
  if (reqs && n.requests) { io.write('bridge/draft-requests.json', reqs); io.writeText('bridge/refresh-request', now); }
  Object.keys(files).forEach(function(k){ io.write(k, files[k]); n.files++; });
  return { counts: n, tasks: data ? data.tasks : null };
}
// inbox:end

function inboxCheck(){
  var fm = $.NSFileManager.defaultManager, ib = DIR + '/bridge/inbox';
  if (!exists(ib)) { fm.createDirectoryAtPathWithIntermediateDirectoriesAttributesError(ib, true, $(), null); return 0; }   // ready for the first sweep
  var names = ObjC.deepUnwrap(fm.contentsOfDirectoryAtPathError(ib, null)) || [], merged = 0;
  var io = { read: readJSON, exists: function(nm){ return exists(DIR + '/' + nm); }, write: writeJSON,
             writeText: function(nm, t){ writeText(DIR + '/' + nm, t); }, now: function(){ return new Date().toISOString(); } };
  function fileTo(name, sub){
    var d = ib + '/' + sub; fm.createDirectoryAtPathWithIntermediateDirectoriesAttributesError(d, true, $(), null);
    var dst = d + '/' + name; if (exists(dst)) dst = d + '/' + name.replace(/\.json$/, '') + '.' + Date.now() + '.json';
    fm.moveItemAtPathToPathError(ib + '/' + name, dst, null);
  }
  names.filter(function(nm){ return /\.json$/.test(nm); })
    .map(function(nm){ return { name: nm, t: mtime(ib + '/' + nm) }; }).sort(function(a, b){ return a.t - b.t; })
    .forEach(function(f){
      var p = ib + '/' + f.name, ch = null;
      try {
        var raw = readText(p) || '';
        if (raw.length > 2097152) throw new Error('larger than 2 MB');
        try { ch = JSON.parse(raw); } catch(e) { ch = null; }
        if (!ch) { if (Date.now() - f.t * 1000 < INBOX_RETRY_MS) return; throw new Error('not valid JSON'); }   // may still be arriving
        if (exists(ib + '/done/' + f.name)) { log('inbox: ' + f.name + ' was already merged; filed again'); fileTo(f.name, 'done'); return; }
        var res = applyChange(ch, io);
        if (res.tasks) settleState(res.tasks, null);          // nothing urgent left after the merge: back to dozing
        fileTo(f.name, 'done'); merged++;
        var c = res.counts, s = Object.keys(c).filter(function(k){ return c[k]; }).map(function(k){ return c[k] + ' ' + k; }).join(', ');
        log('inbox: merged ' + f.name + ': ' + (s || 'no changes'));
      } catch(e) {
        if (e.retry) { if (!inboxWarned[f.name]) { inboxWarned[f.name] = true; log('inbox: ' + f.name + ' waiting: ' + e.message); } return; }
        try { fileTo(f.name, 'failed'); } catch(e2) {}
        log('inbox: refused ' + f.name + ': ' + e.message);
        try { sa.displayNotification("A sweep's changes couldn't be saved (" + e.message + '). Details in app/hypertask.log.', { withTitle: 'Hyper Task' }); } catch(e3) {}
      }
    });
  ['done', 'failed'].forEach(function(sub){                   // keep the last month of processed change files
    var d = ib + '/' + sub; if (!exists(d)) return;
    (ObjC.deepUnwrap(fm.contentsOfDirectoryAtPathError(d, null)) || []).forEach(function(nm){
      if (Date.now() - mtime(d + '/' + nm) * 1000 > INBOX_KEEP_MS) fm.removeItemAtPathError(d + '/' + nm, null); });
  });
  return merged;
}
var inboxWarned = {};

function snooze(){
  var st = {}; try { st = JSON.parse(readText(DIR + '/state.json')); } catch(e) {}
  ack = String(st.reason || '');
  writeText(DIR + '/app/.seen', ack);
  last = null; tick();
  js('appSay("Got it. Nothing more for now.", 2500)');
}
// The rail's menu (right-click on the tile). A native NSMenu needs a target object for its items, which this
// app can't create (see evalJS), so it is a standard macOS list dialog instead.
function showMenu(){
  var items = ['Open dashboard', "I've seen it, go back to sleep", 'Quit ' + brandName()], pick;
  try { app.activateIgnoringOtherApps(true);
        pick = sa.chooseFromList(items, { withTitle: brandName(), withPrompt: 'Hyper Task', defaultItems: [items[0]], okButtonName: 'OK' }); }
  catch(e) { return; }
  if (!pick || !pick.length) return;
  if (pick[0] === items[0]) openDashboard('tasks');
  else if (pick[0] === items[1]) snooze();
  else if (pick[0] === items[2]) quitting = true;
}
function onMessage(m){
  if (m.t === 'ready' && CHECK) { ready = true; return; }      // --check: only note that the page loaded
  if (CHECK && m.t !== 'hit') return;                           // --check changes nothing: clicks are ignored
  if (m.t === 'ready') { if (!railLogged) { railLogged = true; log('startup: rail page loaded (' + ((Date.now() - T0) / 1000).toFixed(1) + ' s after start)'); }
    ready = true; last = null; if (glassOn) js('document.documentElement.classList.add("native-glass")'); syncTheme(true); tick(); pushRail(true); js('railPos(' + railPosF() + ')'); }
  else if (m.t === 'hit') { hitRects = m.rects || []; placeGlass(m.glass || {}); }
  else if (m.t === 'dash') { openDashboard(m.tab || 'tasks'); }
  else if (m.t === 'task' || m.t === 'draft' || m.t === 'copy' || m.t === 'open' || m.t === 'patch') { onDash(m); }
  else if (m.t === 'railpos') { var f = Number(m.f); if (f >= 0 && f <= 1) writeText(DIR + '/app/.railpos', 'f' + f.toFixed(4)); }
  else if (m.t === 'click') { openDashboard('tasks'); }
  else if (m.t === 'menu') { showMenu(); }
}

// ---------- Page bridge: page → app without a script message handler ----------
// A script injected at document start gives each page window.__htBridge.post(handler, json). Messages wait in
// a queue that the page shows in its own document title as "htb:" + base64 of the UTF-8 JSON {i: page id,
// m: [{s, h, b}]}; the app reads the web view's title every few hundredths of a second, handles messages it
// hasn't seen, and tells the page which it has done (__htBridge.ack). The page's own document.title is kept
// separately, so nothing else changes for the pages.
// 0.12.14 (D25): 0.12.10–0.12.13 put the whole queue in the title as URI-encoded JSON. On a real Mac the rail
// stopped reaching the app a few seconds after start (panel clicks fell through to the window behind, nothing
// saved). So the title now carries only the NEWEST messages that fit in about 900 characters (base64 is about
// 2.5 times smaller than the URI encoding), and a new "hit" message replaces any waiting one, since only the
// latest clickable areas matter. If acks never land, new messages still get through.
var BRIDGE_JS = "(function(){if(window.__htBridge)return;" +
  "var D=Object.getOwnPropertyDescriptor(Document.prototype,'title'),shown='',q=[],seq=0,MAX=900," +
  "id=Date.now().toString(36)+Math.random().toString(36).slice(2,8);" +
  "function enc(m){return btoa(unescape(encodeURIComponent(JSON.stringify({i:id,m:m}))));}" +
  "function show(){try{if(!q.length){D.set.call(document,shown);return;}" +
  "var m=[],t='';for(var i=q.length-1;i>=0;i--){var c=enc([q[i]].concat(m));if(m.length&&c.length>MAX)break;m.unshift(q[i]);t=c;}" +
  "D.set.call(document,'htb:'+t);}catch(e){}}" +
  "try{Object.defineProperty(document,'title',{configurable:true,get:function(){return shown;}," +
  "set:function(v){shown=String(v);if(!q.length)show();}});}catch(e){}" +
  "document.addEventListener('DOMContentLoaded',function(){var t=document.querySelector('title');if(t&&!shown&&t.textContent.slice(0,4)!=='htb:')shown=t.textContent;show();});" +
  "var HIT='{\"t\":\"hit\"';" +
  "window.__htBridge={post:function(h,raw){h=String(h);raw=String(raw);" +
  "if(raw.slice(0,HIT.length)===HIT)q=q.filter(function(x){return !(x.h===h&&x.b.slice(0,HIT.length)===HIT);});" +
  "q.push({s:++seq,h:h,b:raw});if(q.length>200)q=q.slice(-200);show();}," +
  "ack:function(n){q=q.filter(function(x){return x.s>n;});show();}};})();";
function addBridge(cfg){
  var us = $.WKUserScript.alloc.initWithSourceInjectionTimeForMainFrameOnly(BRIDGE_JS, 0, true);   // 0 = at document start
  cfg.userContentController.addUserScript(us);
}
function newBridgeState(){ return { id: '', seen: 0, lastTitle: '', ackAt: 0, badLogged: false, ackLogged: false }; }
var railBridge = newBridgeState(), dashBridge = newBridgeState();
function b64Text(s){
  var d = $.NSData.alloc.initWithBase64EncodedStringOptions($(s), 0);
  if (!d || d.isNil()) return null;
  return ObjC.unwrap($.NSString.alloc.initWithDataEncoding(d, 4));            // 4 = UTF-8
}
function readBridge(view, st, handle){
  if (!view) return;
  var t = ''; try { t = ObjC.unwrap(view.title) || ''; } catch(e) { return; }
  if (t.slice(0, 4) !== 'htb:' || t === st.lastTitle) return;
  st.lastTitle = t;
  var q = null; try { q = JSON.parse(b64Text(t.slice(4))); } catch(e) {}
  if (!q || !Array.isArray(q.m)) {                                       // cut short or half-updated: next look
    if (!st.badLogged) { st.badLogged = true; log('bridge: could not read a page message (title ' + t.length + ' characters)'); }
    return;
  }
  if (q.i !== st.id) { st.id = q.i; st.seen = 0; }                    // a new page (loaded or reloaded)
  if (q.m.length && q.m[0].s <= st.seen && st.ackAt && Date.now() - st.ackAt > 3000 && !st.ackLogged) {
    st.ackLogged = true; log('bridge: the page is not taking acks (still showing message ' + q.m[0].s + ')');
  }
  q.m.forEach(function(x){
    if (!(x.s > st.seen)) return;
    st.seen = x.s;
    try { handle(String(x.h), JSON.parse(x.b)); } catch(e) { log('msg: ' + e); }
  });
  st.ackAt = Date.now();
  evalJS(view, 'window.__htBridge&&__htBridge.ack(' + st.seen + ')');
}
function pollPages(){
  readBridge(web, railBridge, function(h, m){ if (h === 'dash') onDash(m); else onMessage(m); });
  if (dashWin) readBridge(dashWeb, dashBridge, function(h, m){ onDash(m); });
}

// Every 3 seconds: the security check (each 15 minutes), the bridge, light/dark, change files, file changes.
function tickAll(){
  if (!integrityCheck(false)) { quitting = true; return; }
  if (!ready && !railLogged && Date.now() - T0 > 20000) { railLogged = true; log('startup: the rail page has not loaded after 20 seconds (WebKit). Run Diagnose Hyper Task.'); }
  try { bridgeCheck(); } catch(e) { log('bridge: ' + e); }
  try { syncTheme(false); } catch(e) { log('theme: ' + e); }          // every tick, not only when files change
  try { inboxCheck(); } catch(e) { log('inbox: ' + e); }              // change files from sweeps and briefings
  try { if (!filesChanged()) return; tick(); pushDash(false); pushRail(false); } catch(e) { log('tick: ' + e); }
}

// Take each waiting mouse or keyboard event and pass it on, waiting at most 40 ms for the next.
var EV_MASK = null, EV_MODE = null;
function pumpEvents(){
  if (EV_MASK === null) { EV_MASK = (typeof $.NSEventMaskAny === 'number') ? $.NSEventMaskAny : 0xFFFFFFFF; EV_MODE = $.NSDefaultRunLoopMode; }
  if (!app) app = $.NSApplication.sharedApplication;
  try {
    var ev = app.nextEventMatchingMaskUntilDateInModeDequeue(EV_MASK, $.NSDate.dateWithTimeIntervalSinceNow(0.04), EV_MODE, true);
    while (ev && !ev.isNil()) {
      app.sendEvent(ev);
      ev = app.nextEventMatchingMaskUntilDateInModeDequeue(EV_MASK, $.NSDate.distantPast, EV_MODE, true);
    }
  } catch(e) { pageError(e); }
}
// On Intel, WebKit calling the null "no reply wanted" handler (see evalJS) throws here, once per page update.
// Harmless: the event loop carries on. Logged once with the reason, then as a count each hour (D27).
// Anything else is logged at most every 10 seconds.
var pageErrN = 0, pageErrSince = 0, pageErrNoted = false, otherErrAt = 0;
function pageError(e){
  var s = String(e), now = Date.now();
  if (/(null|undefined) is not an object/.test(s) && !cpuArm()) {
    if (!pageErrNoted) { pageErrNoted = true; pageErrSince = now; log('events: ' + s + ' (WebKit calling the empty reply handler on an Intel Mac; harmless, counted hourly from now on)'); return; }
    pageErrN++;
    if (now - pageErrSince >= 3600000) { log('events: ' + pageErrN + ' harmless reply-handler errors in the last hour'); pageErrN = 0; pageErrSince = now; }
    return;
  }
  if (now - otherErrAt > 10000) { otherErrAt = now; log('events: ' + s); }
  try { $.NSThread.sleepForTimeInterval(0.02); } catch(e2) {}
}

// The main loop, instead of NSApplication.run and NSTimer (both need callbacks): pass on waiting events, then do
// whatever is due. Events have their own error handling, so a failed event never skips the rail or the tick.
function mainLoop(){
  var nextTick = Date.now() + POLL * 1000, nextHit = 0, errs = 0;
  while (!quitting) {
    pumpEvents();
    try {
      var now = Date.now();
      pollPages();
      if (now >= nextHit) { nextHit = now + 80; try { hitTest(); } catch(e) {} }
      if (now >= nextTick) { nextTick = now + POLL * 1000; tickAll(); }
      errs = 0;
    } catch(e) {
      if (++errs <= 3) log('loop: ' + e);
      if (errs > 50) { log('loop: too many errors, stopping'); break; }
    }
  }
  log('Hyper Task stopped');
  app.terminate($());
}

var railLogged = false;
function macVersion(){ try { return ObjC.unwrap($.NSProcessInfo.processInfo.operatingSystemVersionString); } catch(e) { return '?'; } }
function screensText(){
  var out = [], scr = $.NSScreen.screens, n = scr.count;
  for (var i = 0; i < n; i++) {
    var s = scr.objectAtIndex(i), f = s.frame, v = s.visibleFrame;
    out.push((i === 0 ? 'main ' : '') + f.size.width + 'x' + f.size.height + ' at ' + f.origin.x + ',' + f.origin.y +
             ' (usable ' + v.size.width + 'x' + v.size.height + ', scale ' + s.backingScaleFactor + ')');
  }
  return out.join('; ');
}

// osascript -l JavaScript app/hypertask.js "<folder>" --check  (used by Diagnose Hyper Task.command)
// Runs the startup steps once, prints each to Terminal, shows the rail for a moment, then quits. Changes no files.
function checkRun(){
  log('check: Hyper Task ' + (String(readText(DIR + '/app/VERSION') || '?').trim()) + ', macOS ' + macVersion() + cpuText());
  log('check: security check ...');
  if (!integrityCheck(true)) { log('check: FAILED at the security check (see the SECURITY line above)'); return; }
  app = $.NSApplication.sharedApplication; app.setActivationPolicy(1); app.finishLaunching;
  log('check: screens: ' + screensText());
  log('check: building the rail window ...');
  buildRail();
  log('check: rail window shown; waiting up to 15 seconds for the page ...');
  var end = Date.now() + 15000;
  while (!ready && Date.now() < end) { $.NSRunLoop.currentRunLoop.runUntilDate($.NSDate.dateWithTimeIntervalSinceNow(0.1)); pollPages(); }
  if (!ready) { log('check: FAILED: the rail page did not load in 15 seconds (WebKit)'); return; }
  // Then run the real main loop for 10 seconds, sending the rail its data each second, so the page bridge and
  // evaluateJavaScript are exercised the way the running app uses them (0.12.10 crashed only from here on).
  // Read-only: no tick, no change files, no state written. If the app crashes here, Diagnose reports the exit code.
  log('check: rail page loaded; running the main loop for 10 seconds ...');
  var stop = Date.now() + 10000, nextPush = 0, pushes = 0;
  while (Date.now() < stop) {
    pumpEvents();
    pollPages();
    if (Date.now() >= nextPush) { nextPush = Date.now() + 1000; pushRail(true); pushes++; }
  }
  log('check: main loop ran 10 seconds (' + pushes + ' updates sent to the rail)');
  log('check: OK, every startup step finished');
}

function buildRail(){
  var vf = $.NSScreen.screens.objectAtIndex(0).visibleFrame;    // excludes Dock and menu bar
  H = vf.size.height;                                           // the full height, so the rail can be dragged anywhere
  var rect = $.NSMakeRect(vf.origin.x + vf.size.width - W, vf.origin.y, W, H);   // along the edge (D24); clicks still
                                                                // pass through everywhere but the rail and its panel
  win = $.NSWindow.alloc.initWithContentRectStyleMaskBackingDefer(rect, 0, 2, false);
  win.setOpaque(false);
  win.setBackgroundColor($.NSColor.clearColor);
  win.setHasShadow(false);
  win.setLevel(25);                                             // above normal windows
  win.setCollectionBehavior(1 | 16 | 256);                      // all Spaces, stationary, over full-screen apps
  win.setIgnoresMouseEvents(true);

  var cfg = $.WKWebViewConfiguration.alloc.init;
  addBridge(cfg);
  web = $.WKWebView.alloc.initWithFrameConfiguration($.NSMakeRect(0, 0, W, H), cfg);
  web.setValueForKey($.NSNumber.numberWithBool(false), 'drawsBackground');
  var box = $.NSView.alloc.initWithFrame($.NSMakeRect(0, 0, W, H));
  glass.rail = makeGlass(); glass.pane = makeGlass(); glass.bubble = makeGlass();
  glassOn = !!(glass.rail && glass.pane && glass.bubble);
  if (glassOn) { box.addSubview(glass.rail); box.addSubview(glass.pane); box.addSubview(glass.bubble); }
  box.addSubview(web);
  win.setContentView(box);
  web.loadFileURLAllowingReadAccessToURL($.NSURL.fileURLWithPath(DIR + '/app/rail.html'),
                                         $.NSURL.fileURLWithPath(DIR + '/app'));
  win.orderFrontRegardless;
}

function run(argv){
  if (argv && argv.length && argv[0]) DIR = String(argv[0]).replace(/\/+$/, '');
  CHECK = !!(argv && argv[1] === '--check');
  if (!DIR) { log('No folder given. Start Hyper Task with Start Hyper Task.command.'); return; }
  sa = Application.currentApplication(); sa.includeStandardAdditions = true;
  if (CHECK) { try { checkRun(); } catch(e) { log('check: FAILED with an error: ' + e); } return; }

  try {
    log('startup: Hyper Task ' + (String(readText(DIR + '/app/VERSION') || '?').trim()) + ' starting, macOS ' + macVersion() + cpuText());
    ack = readText(DIR + '/app/.seen') || '';
    log('startup: security check ...');
    if (!integrityCheck(true)) return;                         // refuse to run changed scripts

    app = $.NSApplication.sharedApplication;
    app.setActivationPolicy(1);                                   // accessory: no Dock icon
    app.finishLaunching;
    log('startup: screens: ' + screensText());
    log('startup: building the rail window ...');
    buildRail();
  } catch(e) {
    log('startup: FAILED: ' + e);
    try { sa.displayNotification('Hyper Task could not start: ' + e + '. Details in app/hypertask.log.', { withTitle: 'Hyper Task' }); } catch(e2) {}
    return;
  }
  log('Hyper Task started, watching ' + DIR);
  mainLoop();
}
