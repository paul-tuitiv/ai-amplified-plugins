<#
  Hyper Task bridge for classic Outlook on Windows.
  Run by hypertask.ps1 every 15 minutes, or when the sweep asks for fresh data
  (it writes bridge\refresh-request). Reads only; the one thing it creates is
  a draft in Outlook's Drafts folder when the sweep asks for one. Never sends.

  Writes into <Hyper Task>\bridge\:
    mail-inbox.json   messages from APPROVED senders received in the last 3 days (max 150)
                      (and app\pending-senders.json: name and address only of anyone else)
    mail-sent.json    the 15 most recent sent messages (for matching the person's voice)
    calendar.json     events from the start of today to the end of the day after tomorrow
  Processes:
    draft-requests.json   [{id,to,subject,body,status:"pending"}] -> status "created" or "failed"

  Needs classic Outlook (the "new Outlook" has no scripting support).
#>
param([string]$Dir = '')
$ErrorActionPreference = 'Stop'
Remove-TypeData System.Array -ErrorAction SilentlyContinue
if (-not $Dir) { $Dir = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path) }
$B = Join-Path $Dir 'bridge'; if (-not (Test-Path -LiteralPath $B)) { New-Item -ItemType Directory -Path $B | Out-Null }
$Utf8 = New-Object System.Text.UTF8Encoding $false
$Log = Join-Path $Dir 'app\hypertask.log'
function Log([string]$s) { try { [IO.File]::AppendAllText($Log, ((Get-Date).ToUniversalTime().ToString('o') + ' bridge: ' + $s + "`r`n"), $Utf8) } catch {} }
function Save([string]$name, $obj) {
  $p = Join-Path $B $name; $tmp = $p + '.tmp'
  [IO.File]::WriteAllText($tmp, ((ConvertTo-Json -InputObject $obj -Depth 8) + "`n"), $Utf8)
  if (Test-Path -LiteralPath $p) { [IO.File]::Replace($tmp, $p, [NullString]::Value) } else { [IO.File]::Move($tmp, $p) }
}
function Iso($d) { if ($null -eq $d) { return $null } return ([datetime]$d).ToString('yyyy-MM-ddTHH:mm:sszzz') }
function Clip([string]$s, [int]$n) { if ($null -eq $s) { return '' } $s = $s -replace "`r", ''; if ($s.Length -gt $n) { return $s.Substring(0, $n) } return $s }
function SenderAddress($m) {
  try {
    if ($m.SenderEmailType -eq 'EX') { $u = $m.Sender.GetExchangeUser(); if ($u) { return $u.PrimarySmtpAddress } }
    return $m.SenderEmailAddress
  } catch { return '' }
}
# ---------- approved senders: only their mail ever leaves Outlook ----------
# The leader's list is AI-Amplified-Programme\context\approved-senders.json (see shared/senders.py; the
# same rules are copied here). Mail from anyone else is never exported: no subject, no text. Only the
# sender's name and address go to app\pending-senders.json so the leader can approve them on the dashboard.
# A missing or broken list approves nobody.
$PublicDomains = @('gmail.com','googlemail.com','outlook.com','hotmail.com','hotmail.co.uk','live.com','live.co.uk','msn.com',
  'yahoo.com','yahoo.co.uk','ymail.com','icloud.com','me.com','mac.com','aol.com','proton.me','protonmail.com','pm.me','gmx.com',
  'gmx.co.uk','gmx.de','mail.com','yandex.com','zoho.com','btinternet.com','sky.com','virginmedia.com','talktalk.net','fastmail.com',
  'hey.com','qq.com','163.com','web.de','orange.fr','free.fr','libero.it','tutanota.com')
function Norm-Addr([string]$a) {
  if ($null -eq $a) { return '' }; $a = $a.Trim(); if ($a -match '<([^<>]+)>\s*$') { $a = $Matches[1] }
  $a = $a.Trim('"', ' ').ToLowerInvariant()
  if ($a -match '^[a-z0-9.!#$%&''*+/=?^_`{|}~-]+@([a-z0-9-]+\.)+[a-z]{2,}$') { return $a } return ''
}
function Load-Approved {
  $p = Join-Path (Split-Path -Parent $Dir) 'context\approved-senders.json'
  try { return ([IO.File]::ReadAllText($p, $Utf8) | ConvertFrom-Json) } catch { Log 'approved-senders.json missing or unreadable: no mail exported'; return $null }
}
function Is-Approved($d, [string]$addr) {
  $a = Norm-Addr $addr; if (-not $d -or -not $a) { return $false }
  foreach ($o in @($d.owner)) { if ((Norm-Addr ([string]$o)) -eq $a) { return $true } }
  $dom = $a.Split('@')[1]
  foreach ($e in @($d.approved)) {
    if (-not $e) { continue }; $v = ([string]$e.value).ToLowerInvariant()
    if ($e.type -eq 'address' -and $v -eq $a) { return $true }
    if ($e.type -eq 'domain' -and $PublicDomains -notcontains $v -and ($dom -eq $v -or $dom.EndsWith('.' + $v))) { return $true }
  }
  return $false
}
function Note-Pending($list) {
  $p = Join-Path $Dir 'app\pending-senders.json'; $by = [ordered]@{}
  try { foreach ($x in @(([IO.File]::ReadAllText($p, $Utf8) | ConvertFrom-Json).senders)) { if ($x) { $by[[string]$x.from] = $x } } } catch {}
  $fresh = @{}                                    # count = messages in the last 3 days, not a running total
  foreach ($x in $list) {
    if ($by.Contains($x.from) -and -not $fresh.ContainsKey($x.from)) { $by[$x.from].count = 0 }
    $fresh[$x.from] = $true
    if (-not $by.Contains($x.from)) { $nm = [string]$x.from_name; if ($nm.Length -gt 120) { $nm = $nm.Substring(0, 120) }
      $by[$x.from] = [pscustomobject][ordered]@{ from = $x.from; from_name = $nm; first_seen = $x.date; last_seen = $x.date; count = 0; status = 'waiting' } }
    $s = $by[$x.from]; $s.count = [int]$s.count + 1; if ([string]$x.date -gt [string]$s.last_seen) { $s.last_seen = $x.date }
  }
  $appr = Load-Approved
  $out = @($by.Values | Where-Object { -not (Is-Approved $appr ([string]$_.from)) } | Sort-Object { [string]$_.last_seen } -Descending | Select-Object -First 100)
  $tmp = $p + '.tmp'
  [IO.File]::WriteAllText($tmp, ((ConvertTo-Json -InputObject ([ordered]@{ updated = (Iso (Get-Date)); note = 'Senders awaiting approval. Names and addresses only: their mail is not read.'; senders = $out }) -Depth 5) + "`n"), $Utf8)
  if (Test-Path -LiteralPath $p) { [IO.File]::Replace($tmp, $p, [NullString]::Value) } else { [IO.File]::Move($tmp, $p) }
}

$cfgText = $null; $cp = Join-Path $Dir 'app\config.json'; if (Test-Path -LiteralPath $cp) { $cfgText = [IO.File]::ReadAllText($cp, $Utf8) }
$cfg = $null; if ($cfgText) { $cfg = $cfgText | ConvertFrom-Json }
$doMail = $cfg -and $cfg.bridge -and $cfg.bridge.mail -eq 'outlook'
$doCal = $cfg -and $cfg.bridge -and $cfg.bridge.calendar -eq 'outlook'
if (-not $doMail -and -not $doCal) { return }

try { $ol = New-Object -ComObject Outlook.Application } catch { Log ('Outlook is not available: ' + $_.Exception.Message); return }
$ns = $ol.GetNamespace('MAPI')
$now = Get-Date

if ($doMail) {
  try {
    $since = $now.AddDays(-3)
    $items = $ns.GetDefaultFolder(6).Items; $items.Sort('[ReceivedTime]', $true)
    $found = $items.Restrict("[ReceivedTime] >= '" + $since.ToString('g') + "'")
    $out = @(); $n = 0; $appr = Load-Approved; $waiting = @()
    foreach ($m in $found) {
      if ($n -ge 150) { break }
      if ($m.Class -ne 43) { continue }        # mail items only
      $addr = Norm-Addr (SenderAddress $m)
      if (-not (Is-Approved $appr $addr)) {    # not approved: name and address only, nothing else is read
        if ($addr) { $waiting += @{ from = $addr; from_name = [string]$m.SenderName; date = (Iso $m.ReceivedTime) } }; continue }
      $out += [ordered]@{ id = $m.EntryID; account = ''; from_name = $m.SenderName; from = $addr
        to = $m.To; cc = $m.CC; subject = $m.Subject; date = (Iso $m.ReceivedTime); unread = [bool]$m.UnRead
        conversation = $m.ConversationTopic; body = (Clip $m.Body 4000) }
      $n++
    }
    Save 'mail-inbox.json' ([ordered]@{ exported_at = (Iso $now); source = 'outlook-desktop'; days = 3; approved_only = $true; held_back = $waiting.Count; messages = $out })
    try { Note-Pending $waiting } catch { Log ('pending senders: ' + $_.Exception.Message) }
  } catch { Log ('inbox: ' + $_.Exception.Message) }
  try {
    $sent = $ns.GetDefaultFolder(5).Items; $sent.Sort('[SentOn]', $true)
    $out = @(); $n = 0
    foreach ($m in $sent) {
      if ($n -ge 15) { break }; if ($m.Class -ne 43) { continue }
      $out += [ordered]@{ to = $m.To; subject = $m.Subject; date = (Iso $m.SentOn); body = (Clip $m.Body 1500) }; $n++
    }
    Save 'mail-sent.json' ([ordered]@{ exported_at = (Iso $now); source = 'outlook-desktop'; messages = $out })
  } catch { Log ('sent: ' + $_.Exception.Message) }
  # drafts requested by the sweep
  $rp = Join-Path $B 'draft-requests.json'
  if (Test-Path -LiteralPath $rp) {
    try {
      $reqs = @([IO.File]::ReadAllText($rp, $Utf8) | ConvertFrom-Json); $changed = $false
      foreach ($r in $reqs) {
        if ($r.status -ne 'pending') { continue }
        if (-not (Is-Approved (Load-Approved) ([string]$r.to))) { $r.status = 'failed'; $r | Add-Member -Force -NotePropertyName error -NotePropertyValue 'recipient is not an approved sender'; $changed = $true; continue }
        try {
          $d = $ol.CreateItem(0); $d.To = [string]$r.to; $d.Subject = [string]$r.subject; $d.Body = [string]$r.body; $d.Save()
          $r.status = 'created'; $r | Add-Member -Force -NotePropertyName created_at -NotePropertyValue (Iso (Get-Date))
          $r | Add-Member -Force -NotePropertyName draft_id -NotePropertyValue $d.EntryID
        } catch {
          $r.status = 'failed'; $r | Add-Member -Force -NotePropertyName error -NotePropertyValue $_.Exception.Message
        }
        $changed = $true
      }
      if ($changed) { Save 'draft-requests.json' $reqs }
    } catch { Log ('drafts: ' + $_.Exception.Message) }
  }
}

if ($doCal) {
  try {
    $start = $now.Date; $end = $start.AddDays(3)
    $items = $ns.GetDefaultFolder(9).Items; $items.IncludeRecurrences = $true; $items.Sort('[Start]')
    $found = $items.Restrict("[Start] < '" + $end.ToString('g') + "' AND [End] > '" + $start.ToString('g') + "'")
    $out = @(); $n = 0
    foreach ($e in $found) {
      if ($n -ge 200) { break }
      $out += [ordered]@{ id = $e.GlobalAppointmentID; title = $e.Subject; start = (Iso $e.Start); end = (Iso $e.End)
        all_day = [bool]$e.AllDayEvent; location = $e.Location; organizer = $e.Organizer; busy = ($e.BusyStatus -ne 0) }
      $n++
    }
    Save 'calendar.json' ([ordered]@{ exported_at = (Iso $now); source = 'outlook-desktop'; from = (Iso $start); to = (Iso $end); events = $out })
  } catch { Log ('calendar: ' + $_.Exception.Message) }
}
