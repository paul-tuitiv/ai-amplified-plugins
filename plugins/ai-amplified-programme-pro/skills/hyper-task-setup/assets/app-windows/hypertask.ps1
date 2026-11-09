<#
  Hyper Task for Windows: the desktop half of the AI Amplified Programme (Pro).
  Runs on the PowerShell that ships with Windows 10 and 11 (5.1). Nothing to install.

  - Serves the dashboard and rail pages to Microsoft Edge "app" windows from a private
    address on this computer only (127.0.0.1), protected by a random key.
  - Sits in the system tray, shows notifications when something urgent arrives or a
    new morning briefing is written, and saves the status changes made on the pages.
  - Optionally runs the classic Outlook bridge (bridge-outlook.ps1).

  Start:  powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File app\hypertask.ps1 "<Hyper Task folder>"
  Test:   add -NoUI to run only the local server, -SelfTest to print what the rail would show, or -ApplyInbox to
          merge any change files waiting in bridge\inbox and stop.
#>
param([string]$Dir = '', [switch]$NoUI, [switch]$SelfTest, [switch]$ApplyInbox, [int]$Port = 47615, [string]$Key = '')

$ErrorActionPreference = 'Stop'
# Windows PowerShell 5.1 can wrap lists as {value,Count} when saving JSON; this switches that off.
Remove-TypeData System.Array -ErrorAction SilentlyContinue
if (-not $Dir) { $Dir = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path) }
$Dir = (Resolve-Path -LiteralPath $Dir).Path
$AppDir = Join-Path $Dir 'app'
$LogPath = Join-Path $AppDir 'hypertask.log'
$Utf8 = New-Object System.Text.UTF8Encoding $false
$Latin1 = [System.Text.Encoding]::GetEncoding(28591)
if (-not $Key) { $Key = [guid]::NewGuid().ToString('N') }

function Log([string]$s) {
  try { [IO.File]::AppendAllText($LogPath, ((Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ss.fffZ') + ' ' + $s + "`r`n"), $Utf8) } catch {}
}

# ---------------- files ----------------
function Read-Text([string]$p) {
  if (-not (Test-Path -LiteralPath $p)) { return $null }
  try { return [IO.File]::ReadAllText($p, $Utf8) } catch { return $null }
}
function From-Json([string]$t) {
  if ($PSVersionTable.PSVersion.Major -ge 7) { return ($t | ConvertFrom-Json -DateKind String) }
  return ($t | ConvertFrom-Json)
}
function Read-Json([string]$name) {
  $t = Read-Text (Join-Path $Dir $name)
  if (-not $t) { return $null }
  try { return (From-Json $t) } catch { return $null }
}
function Write-TextAtomic([string]$p, [string]$text) {
  $tmp = $p + '.tmp'
  [IO.File]::WriteAllText($tmp, $text, $Utf8)
  if (Test-Path -LiteralPath $p) { [IO.File]::Replace($tmp, $p, [NullString]::Value) } else { [IO.File]::Move($tmp, $p) }
}
function Write-Json([string]$name, $obj) {
  Write-TextAtomic (Join-Path $Dir $name) ((ConvertTo-Json -InputObject $obj -Depth 30) + "`n")
}
function Set-Prop($obj, [string]$name, $value) {
  if ($obj.PSObject.Properties[$name]) { $obj.$name = $value } else { $obj | Add-Member -NotePropertyName $name -NotePropertyValue $value }
}
function Now-Iso { (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ss.fffZ') }
function As-Array($x) { if ($null -eq $x) { return @() } return @($x) }


# ---------------- security: the scripts must match what setup installed (app\MANIFEST.json) ----------------
# A changed script stops the app; a changed rules/prompt/config file raises a warning. Checked at start
# (before any other script is loaded) and every 15 minutes. Only the setup skill's Setup, Update and
# Reconfigure steps re-record it. Passing scripts are set read-only; stop.ps1 clears that for updates.
$script:IntegNext = Get-Date; $script:IntegWarned = ''
function Get-Integrity {
  $man = Read-Json 'app\MANIFEST.json'
  if (-not $man -or -not $man.scripts) { return @{ fatal = 'No security record (app\MANIFEST.json). Ask Claude to "update Hyper Task".' } }
  $bad = @(); $warn = @()
  foreach ($grp in @('scripts', 'watched')) {
    if (-not $man.PSObject.Properties[$grp]) { continue }
    foreach ($pr in $man.$grp.PSObject.Properties) {
      $p = Join-Path $Dir ($pr.Name -replace '/', '\'); $h = 'missing'
      if (Test-Path -LiteralPath $p) { $h = (Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash.ToLowerInvariant() }
      if ($h -ne [string]$pr.Value) { if ($grp -eq 'scripts') { $bad += $pr.Name } else { $warn += $pr.Name } }
    }
  }
  return @{ scripts = $bad; watched = $warn; man = $man }
}
function Test-Integrity([bool]$atStart) {
  if (-not $atStart -and (Get-Date) -lt $script:IntegNext) { return $true }
  $script:IntegNext = (Get-Date).AddMinutes(15)
  $r = Get-Integrity; $msg = ''
  if ($r.fatal) { $msg = $r.fatal }
  elseif ($r.scripts.Count) { $msg = 'Hyper Task stopped: ' + ($r.scripts -join ', ') + ' changed outside setup. Ask Claude to "update Hyper Task".' }
  if ($msg) { Log ('SECURITY: ' + $msg); Security-Alert $msg; return $false }
  if ($atStart) {
    foreach ($pr in $r.man.scripts.PSObject.Properties) {
      try { (Get-Item -LiteralPath (Join-Path $Dir ($pr.Name -replace '/', '\'))).IsReadOnly = $true } catch { } }
  }
  $sig = $r.watched -join ', '
  if ($sig -and $sig -ne $script:IntegWarned) {
    $script:IntegWarned = $sig; Log ('SECURITY WARNING: changed outside setup: ' + $sig)
    Security-Alert ($sig + ' changed outside setup. Ask Claude to "check Hyper Task security".')
  }
  return $true
}
function Security-Alert([string]$msg) {
  if ($NoUI -or $SelfTest) { Write-Host $msg; return }
  if ($script:Tray) { Notify 'Hyper Task security check' $msg; return }
  try { Add-Type -AssemblyName System.Windows.Forms; [void][System.Windows.Forms.MessageBox]::Show($msg, 'Hyper Task security check') } catch { }
}

# The programme files next door: people (People Context) and the Command Centre view (rebuilt by Claude).
$PeopleFile = '..\people\people.json'; $ViewFile = '..\command centre\cc-view.json'
$SendersFile = '..\context\approved-senders.json'; $PendingFile = 'app\pending-senders.json'
$WatchFiles = @('tasks.json', 'schedule.json', 'briefing.json', 'money.json', 'state.json', 'app\config.json', 'habits.json', $PeopleFile, $ViewFile, $PendingFile)
function Get-Sig {
  $parts = @((Get-Date).ToString('yyyy-MM-dd'))
  foreach ($f in $WatchFiles) {
    $p = Join-Path $Dir $f
    if (Test-Path -LiteralPath $p) { $parts += (Get-Item -LiteralPath $p).LastWriteTimeUtc.Ticks } else { $parts += 0 }
  }
  return ($parts -join '|')
}
$script:PendingGo = ''
# Light / dark. The person's sun/moon choice from the dashboard is saved in app\.theme ('light', 'dark', or empty =
# follow Windows). "Follow Windows" means the Windows app mode (Settings > Personalisation > Colours), for the rail
# and the dashboard alike: the app sends both to the page, because Edge can be set differently from Windows.
function Theme-Choice { try { $t = ([string](Read-Text (Join-Path $AppDir '.theme'))).Trim(); if ($t -eq 'dark' -or $t -eq 'light') { return $t } } catch {}; return '' }
function Sys-Theme { try { if ((Get-ItemPropertyValue -Path 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize' -Name AppsUseLightTheme -ErrorAction Stop) -eq 0) { return 'dark' } } catch {}; return 'light' }

function Get-PayloadJson([string]$forPage = '') {
  # Raw file text is passed through untouched, so nothing is re-serialised on the way to the page.
  $pieces = @()
  foreach ($pair in @(@('tasks', 'tasks.json'), @('schedule', 'schedule.json'), @('briefing', 'briefing.json'),
                      @('money', 'money.json'), @('state', 'state.json'), @('config', 'app\config.json'), @('habits', 'habits.json'),
                      @('people', $PeopleFile), @('view', $ViewFile), @('senders', $PendingFile))) {
    $t = Read-Text (Join-Path $Dir $pair[1])
    $ok = $false
    if ($t) { try { $null = From-Json $t; $ok = $true } catch {} }
    if (-not $ok) { $t = 'null' }
    $pieces += ('"' + $pair[0] + '":' + $t.Trim())
  }
  $st = Get-RailState
  $pieces += ('"__state":' + (ConvertTo-Json -InputObject $st -Compress))
  $go = ''; if ($forPage -eq 'dash' -and $script:PendingGo) { $go = $script:PendingGo; $script:PendingGo = '' }
  if ($go) { $pieces += ('"__go":' + (ConvertTo-Json -InputObject $go -Compress)) }
  $th = Theme-Choice; $sy = Sys-Theme
  $pieces += ('"__theme":"' + $th + '","__sys":"' + $sy + '"')
  $pieces += ('"__sig":' + (ConvertTo-Json -InputObject ((Get-Sig) + '|' + $script:Ack + '|' + $go + '|' + $th + '|' + $sy) -Compress))
  return ('{' + ($pieces -join ',') + '}')
}

# ---------------- state: alert / dozing ----------------
$script:Ack = ''
$seenPath = Join-Path $AppDir '.seen'
if (Test-Path -LiteralPath $seenPath) { $script:Ack = (Read-Text $seenPath).Trim() }
function Get-RailState {
  $st = Read-Json 'state.json'
  $reason = ''
  if ($st -and $st.reason) { $reason = [string]$st.reason }
  $state = 'dozing'
  if ($st -and $st.state -eq 'alert' -and $reason -ne $script:Ack) { $state = 'alert' }
  return @{ state = $state; reason = $reason }
}
function Settle-State($tasks, $reopened) {
  $urgent = @(As-Array $tasks | Where-Object { ($_.status -eq 'open' -or $_.status -eq 'in_progress') -and $_.priority -eq 'urgent' })
  $st = Read-Json 'state.json'
  $now = Now-Iso
  if ($urgent.Count -eq 0 -and $st -and $st.state -eq 'alert') {
    Write-Json 'state.json' ([ordered]@{ updated = $now; state = 'dozing'; reason = ''; note = 'Urgent tasks marked done on the dashboard.' })
  } elseif ($reopened -and (-not $st -or $st.state -ne 'alert')) {
    Write-Json 'state.json' ([ordered]@{ updated = $now; state = 'alert'; reason = ('Still to do: ' + $reopened.title) })
  }
}

# ---------------- changes from the pages (same rules as the Mac app) ----------------
$TaskStatuses = @('open', 'in_progress', 'waiting', 'done', 'dismissed')
$DraftStatuses = @('waiting', 'sent', 'dismissed')
function Handle-Message($m) {
  if (-not $m -or -not $m.t) { return }
  switch ([string]$m.t) {
    'open' {
      $u = [string]$m.url
      if ($u -match '^(https?:|mailto:)') { Start-Process $u }
    }
    'sender' {
      # Approve / Ignore a waiting sender from the dashboard. Only addresses already on app\pending-senders.json,
      # and never a whole public mail domain. The list is ..\context\approved-senders.json (rules: shared/senders.py).
      $public = @('gmail.com','googlemail.com','outlook.com','hotmail.com','hotmail.co.uk','live.com','live.co.uk','msn.com',
        'yahoo.com','yahoo.co.uk','ymail.com','icloud.com','me.com','mac.com','aol.com','proton.me','protonmail.com','pm.me','gmx.com',
        'gmx.co.uk','gmx.de','mail.com','yandex.com','zoho.com','btinternet.com','sky.com','virginmedia.com','talktalk.net','fastmail.com',
        'hey.com','qq.com','163.com','web.de','orange.fr','free.fr','libero.it','tutanota.com')
      $pend = Read-Json $PendingFile; if (-not $pend) { return }
      $addr = ([string]$m.from).Trim().ToLowerInvariant()
      $it = @($pend.senders) | Where-Object { $_ -and ([string]$_.from).ToLowerInvariant() -eq $addr } | Select-Object -First 1
      if (-not $it) { Log ('sender: ' + $addr + ' is not waiting for approval; ignored'); return }
      $at = Now-Iso
      if ($m.action -eq 'ignore') { Set-Prop $it 'status' 'ignored'; Set-Prop $it 'ignored_at' $at; Write-Json $PendingFile $pend; return }
      if ($m.action -ne 'approve' -and $m.action -ne 'approve-domain') { return }
      $sp = Join-Path $Dir $SendersFile; $d = Read-Json $SendersFile
      if (-not $d) { if (Test-Path -LiteralPath $sp) { Log 'sender: approved-senders.json unreadable; not changed'; return }
        $d = [pscustomobject][ordered]@{ version = 1; owner = @(); approved = @() } }
      $kind = 'address'; $val = $addr; if ($m.action -eq 'approve-domain') { $kind = 'domain'; $val = $addr.Split('@')[1] }
      if ($kind -eq 'domain' -and $public -contains $val) { Log ('sender: refused to approve public domain ' + $val); return }
      $list = @($d.approved | Where-Object { $_ })
      if (-not ($list | Where-Object { $_.type -eq $kind -and $_.value -eq $val })) {
        $nm = [string]$it.from_name; if ($nm.Length -gt 120) { $nm = $nm.Substring(0, 120) }
        $list += [pscustomobject][ordered]@{ value = $val; type = $kind; name = $nm; added_at = $at; added_by = 'dashboard' } }
      Set-Prop $d 'approved' $list; Set-Prop $d 'updated' $at
      $ctx = Split-Path -Parent $sp; if (-not (Test-Path -LiteralPath $ctx)) { New-Item -ItemType Directory -Path $ctx | Out-Null }
      Write-Json $SendersFile $d
      Set-Prop $pend 'senders' @(@($pend.senders) | Where-Object { $_ -and $(if ($kind -eq 'domain') { ([string]$_.from).ToLowerInvariant().Split('@')[1] -ne $val } else { ([string]$_.from).ToLowerInvariant() -ne $addr }) })
      Write-Json $PendingFile $pend
      Log ('sender approved from the dashboard: ' + $kind + ' ' + $val)
      try { $bd = Join-Path $Dir 'bridge'; if (Test-Path -LiteralPath $bd) { Write-TextAtomic (Join-Path $bd 'refresh-request') $at } } catch {}
    }
    'theme' {
      # The dashboard's sun/moon toggle: 'light', 'dark', or empty = follow Windows. The rail picks it up next tick.
      $t = [string]$m.theme; if ($t -ne 'light' -and $t -ne 'dark') { $t = '' }
      Write-TextAtomic (Join-Path $AppDir '.theme') $t
    }
    'habits' {
      # Keystone habits from the dashboard: up to 8 named habits and their daily ticks (last 400 days kept, for the trend line)
      $hs = @(); foreach ($h in (As-Array $m.habits | Select-Object -First 8)) {
        $id = [string]$h.id; if ($id -notmatch '^[A-Za-z0-9_-]{1,40}$') { continue }
        $nm = [string]$h.name; if ($nm.Length -gt 80) { $nm = $nm.Substring(0, 80) }; $hs += [ordered]@{ id = $id; name = $nm } }
      $cut = (Get-Date).AddDays(-400).ToString('yyyy-MM-dd'); $ticks = [ordered]@{}
      if ($m.ticks) { foreach ($pr in $m.ticks.PSObject.Properties) { if ($pr.Name -notmatch '^[A-Za-z0-9_-]{1,40}$') { continue }
          $days = [ordered]@{}; if ($pr.Value) { foreach ($d in $pr.Value.PSObject.Properties) { if ($d.Name -match '^\d{4}-\d{2}-\d{2}$' -and $d.Name -ge $cut -and $d.Value -eq $true) { $days[$d.Name] = $true } } }
          $ticks[$pr.Name] = $days } }
      Write-Json 'habits.json' ([ordered]@{ updated = (Now-Iso); habits = $hs; ticks = $ticks })
    }
    'copy' {
      if (-not $NoUI) { [System.Windows.Forms.Clipboard]::SetText([string]$m.text) }
    }
    'dash' { $tab = 'tasks'; if ($m.PSObject.Properties['tab'] -and ([string]$m.tab -match '^[a-z]{2,20}$')) { $tab = [string]$m.tab }; Open-Dashboard $tab }
    'click' { Open-Dashboard 'tasks' }
    'menu' { if ($script:Tray) { $script:Tray.ContextMenuStrip.Show([System.Windows.Forms.Cursor]::Position) } }
    'patch' {
      $data = Read-Json 'tasks.json'; if (-not $data) { return }
      $it = As-Array $data.tasks | Where-Object { $_.id -eq $m.id } | Select-Object -First 1
      if (-not $it) { return }
      $set = $m.set; if (-not $set) { return }
      $at = Now-Iso; $changed = $false; $wasUrgentOpen = $false
      if ($set.PSObject.Properties['status'] -and ($TaskStatuses -contains [string]$set.status) -and ([string]$set.status -ne [string]$it.status)) {
        Set-Prop $it 'status' ([string]$set.status); Set-Prop $it 'status_changed_at' $at; Set-Prop $it 'status_changed_by' 'dashboard'; $changed = $true
        $wasUrgentOpen = (($set.status -eq 'open' -or $set.status -eq 'in_progress') -and $it.priority -eq 'urgent')
      }
      if ($set.PSObject.Properties['work_on']) {
        $w = $set.work_on
        if ($null -eq $w -or ([string]$w -match '^\d{4}-\d{2}-\d{2}$')) { Set-Prop $it 'work_on' $w; $changed = $true }
      }
      if ($set.PSObject.Properties['top3']) {
        $tp = $set.top3
        if ($null -eq $tp -or (@(1, 2, 3) -contains $tp)) { Set-Prop $it 'top3' $tp; $changed = $true }
      }
      if ($set.PSObject.Properties['seen'] -and $set.seen -eq $true -and -not $it.seen_at) { Set-Prop $it 'seen_at' $at; $changed = $true }
      if ($set.PSObject.Properties['title'] -and ([string]$set.title).Trim()) {
        $tt = ([string]$set.title).Trim(); if ($tt.Length -gt 300) { $tt = $tt.Substring(0, 300) }
        Set-Prop $it 'title' $tt; $changed = $true
      }
      if ($set.PSObject.Properties['notes'] -and ($set.notes -is [string])) {
        $nn = [string]$set.notes; if ($nn.Length -gt 5000) { $nn = $nn.Substring(0, 5000) }
        Set-Prop $it 'notes' $nn; $changed = $true
      }
      if (-not $changed) { return }
      Set-Prop $it 'updated_at' $at; Set-Prop $data 'updated' $at
      Write-Json 'tasks.json' $data
      $reopen = $null; if ($wasUrgentOpen) { $reopen = $it }
      Settle-State $data.tasks $reopen
    }
    { $_ -eq 'task' -or $_ -eq 'draft' } {
      $ok = $TaskStatuses; $listName = 'tasks'
      if ($m.t -eq 'draft') { $ok = $DraftStatuses; $listName = 'drafts' }
      if ($ok -notcontains [string]$m.status) { return }
      $data = Read-Json 'tasks.json'; if (-not $data) { return }
      $item = As-Array $data.$listName | Where-Object { $_.id -eq $m.id } | Select-Object -First 1
      if (-not $item) { return }
      $at = Now-Iso
      Set-Prop $item 'status' ([string]$m.status); Set-Prop $item 'status_changed_at' $at
      Set-Prop $item 'status_changed_by' 'dashboard'; Set-Prop $item 'updated_at' $at; Set-Prop $data 'updated' $at
      Write-Json 'tasks.json' $data
      if ($m.t -eq 'task') {
        $reopen = $null
        if (($m.status -eq 'open' -or $m.status -eq 'in_progress') -and $item.priority -eq 'urgent') { $reopen = $item }
        Settle-State $data.tasks $reopen
      }
    }
  }
}

# ---------------- change files from sweeps and briefings (bridge\inbox, change-file v1) ----------------
# A scheduled run (with or without a shell on this computer) never edits the data files itself: it drops one
# change file into bridge\inbox and this app merges it, so the app is the only writer and a sweep can never
# overwrite a tick made on the dashboard. Same rules as the Mac app; the format is in ASSISTANT_RULES.md.
$InboxRetryMins = 10; $InboxKeepDays = 30; $script:InboxWarned = @{}
$TaskSetFields = @('title', 'notes', 'status', 'waiting_on', 'priority', 'area', 'area_guessed', 'category', 'due', 'due_note',
  'minutes', 'source', 'link', 'side', 'people', 'owner', 'objective_id', 'who', 'injection_suspected')
$PriRank = @{ low = 0; medium = 1; high = 2; urgent = 3 }
$MoneyFields = @('name', 'amount', 'currency', 'due_date', 'autopay', 'status', 'note', 'price_rise', 'link', 'frequency',
  'next_charge', 'previous_amount', 'trial_ends')
$PersonNewFields = @('name', 'org', 'role', 'category', 'side', 'email', 'first_contact', 'last_contact', 'radar')
$InboxFiles = @('schedule.json', 'state.json', 'briefing.json')

function Parse-Time($s) {
  if (-not ($s -is [string]) -or -not $s) { return $null }
  $o = [DateTimeOffset]::MinValue
  if ([DateTimeOffset]::TryParse($s, [Globalization.CultureInfo]::InvariantCulture, [Globalization.DateTimeStyles]::AssumeUniversal, [ref]$o)) { return $o }
  return $null
}
function Has($o, [string]$n) { return ($null -ne $o -and $null -ne $o.PSObject.Properties[$n]) }
function Is-Num($v) { return ($v -is [int] -or $v -is [long] -or $v -is [double] -or $v -is [decimal]) }
function Clip($v, [int]$n) { $s = [string]$v; if ($s.Length -gt $n) { $s = $s.Substring(0, $n) }; return $s }
function Next-Id($items, [string]$prefix) {
  $max = 0
  foreach ($x in (As-Array $items)) { $id = [string]$x.id; if ($id -match ('^' + $prefix + '(\d+)$')) { $n = [int]$Matches[1]; if ($n -gt $max) { $max = $n } } }
  return ($prefix + ($max + 1).ToString('000'))
}
# One task field from a change file: @{ ok; v } (ok = $false means "leave it out").
function Clean-TaskField([string]$k, $v) {
  $no = @{ ok = $false; v = $null }
  switch ($k) {
    'title' { if (-not ($v -is [string]) -or -not $v.Trim()) { return $no }; return @{ ok = $true; v = (Clip $v.Trim() 300) } }
    'notes' { if ($null -eq $v) { return @{ ok = $true; v = '' } }; if (-not ($v -is [string])) { return $no }; return @{ ok = $true; v = (Clip $v 5000) } }
    'status' { if ($TaskStatuses -contains [string]$v) { return @{ ok = $true; v = [string]$v } }; return $no }
    'priority' { if ($PriRank.ContainsKey([string]$v)) { return @{ ok = $true; v = [string]$v } }; return $no }
    'area' { if ([string]$v -match '^[a-z][a-z0-9_]{1,19}$') { return @{ ok = $true; v = [string]$v } }; return $no }
    'side' { if ($null -eq $v -or 'work', 'personal' -contains [string]$v) { return @{ ok = $true; v = $v } }; return $no }
    'owner' { if ($null -eq $v -or 'me', 'them' -contains [string]$v) { return @{ ok = $true; v = $v } }; return $no }
    'source' { if ('email', 'calendar', 'manual', 'checkin', 'import' -contains [string]$v) { return @{ ok = $true; v = [string]$v } }; return $no }
    'due' { if ($null -eq $v -or ([string]$v -match '^\d{4}-\d{2}-\d{2}$')) { return @{ ok = $true; v = $v } }; return $no }
    'minutes' { if ($null -eq $v -or ((Is-Num $v) -and $v -ge 0 -and $v -le 10000)) { return @{ ok = $true; v = $v } }; return $no }
    'link' { if ($null -eq $v -or ([string]$v -match '^(https:|mailto:|message:|outlook:)') -and ([string]$v).Length -le 2000) { return @{ ok = $true; v = $v } }; return $no }
    'people' { $ids = @(As-Array $v | Where-Object { [string]$_ -match '^p\d{1,6}$' } | ForEach-Object { [string]$_ }); return @{ ok = $true; v = $ids } }
    { $_ -eq 'area_guessed' -or $_ -eq 'injection_suspected' } { if ($v -is [bool]) { return @{ ok = $true; v = $v } }; return $no }
    default { if ($null -eq $v) { return @{ ok = $true; v = $null } }; if ($v -is [string]) { return @{ ok = $true; v = (Clip $v 500) } }; return $no }
  }
}
# Apply a change to one task under the rules every writer follows (SCHEMA.md). Returns $true if it changed.
function Apply-TaskSet($it, $set, $started, [string]$now) {
  $sca = Parse-Time ([string]$it.status_changed_at)
  if ($started -and $sca -and $sca -gt $started) { return $false }    # the person changed it during the run: theirs wins
  $changed = $false
  foreach ($pr in $set.PSObject.Properties) {
    $k = $pr.Name; if ($TaskSetFields -notcontains $k) { continue }
    $c = Clean-TaskField $k $pr.Value; if (-not $c.ok) { continue }
    $v = $c.v
    if ($k -eq 'status') {
      if ('dashboard', 'user' -contains [string]$it.status_changed_by) { continue }
      if ('done', 'dismissed' -contains [string]$it.status) { continue }
      if ([string]$it.status -eq $v) { continue }
      Set-Prop $it 'status' $v; Set-Prop $it 'status_changed_at' $now; Set-Prop $it 'status_changed_by' 'assistant'; $changed = $true; continue
    }
    if ($k -eq 'priority') {
      $old = [string]$it.priority; if ($old -eq $v) { continue }
      $byUser = ([string]$it.priority_set_by -eq 'user')
      if ($byUser -and $PriRank.ContainsKey($old) -and $PriRank[$v] -lt $PriRank[$old]) { continue }
      if ($v -eq 'urgent' -and (Has $it 'seen_at')) { $it.PSObject.Properties.Remove('seen_at') }   # the rail flags it again
      Set-Prop $it 'priority' $v; if (-not $byUser) { Set-Prop $it 'priority_set_by' 'assistant' }; $changed = $true; continue
    }
    if ((Has $it $k) -and ((ConvertTo-Json -InputObject $it.$k -Compress -Depth 5) -eq (ConvertTo-Json -InputObject $v -Compress -Depth 5))) { continue }
    Set-Prop $it $k $v; $changed = $true
  }
  if ($changed) { Set-Prop $it 'updated_at' $now }
  return $changed
}
function New-Task($src, [string]$id, [string]$now) {
  $t = [ordered]@{ id = $id; title = ''; notes = ''; status = 'open'; waiting_on = $null; priority = 'medium'; priority_set_by = 'assistant';
    area = 'work'; work_on = $null; due = $null; top3 = $null; source = 'email'; link = $null }
  foreach ($pr in $src.PSObject.Properties) {
    if ($TaskSetFields -notcontains $pr.Name) { continue }
    $c = Clean-TaskField $pr.Name $pr.Value; if ($c.ok) { $t[$pr.Name] = $c.v }
  }
  if (-not $t.title) { return $null }
  $t.created_at = $now; $t.updated_at = $now; $t.status_changed_at = $now; $t.status_changed_by = 'assistant'
  return [pscustomobject]$t
}
function Plain-Fields($src, $allowed) {
  $o = [ordered]@{}
  foreach ($pr in $src.PSObject.Properties) {
    if ($allowed -notcontains $pr.Name) { continue }
    $v = $pr.Value
    if ($null -eq $v -or $v -is [bool] -or (Is-Num $v)) { $o[$pr.Name] = $v }
    elseif ($v -is [string]) { $o[$pr.Name] = (Clip $v 500) }
    elseif ($v -is [System.Management.Automation.PSCustomObject]) { $o[$pr.Name] = $v }
  }
  return $o
}
function Is-ApprovedSender([string]$addr, $list) {
  if (-not $list) { return $false }
  foreach ($o in (As-Array $list.owner)) { if ([string]$o -eq $addr) { return $true } }
  $dom = $addr.Split('@')[-1]
  foreach ($e in (As-Array $list.approved)) {
    $v = ([string]$e.value).ToLowerInvariant()
    if ($e.type -eq 'address' -and $v -eq $addr) { return $true }
    if ($e.type -eq 'domain' -and ($dom -eq $v -or $dom.EndsWith('.' + $v))) { return $true }
  }
  return $false
}

function Apply-Change($ch) {
  if ([string]$ch.type -ne 'hyper-task-changes' -or $ch.version -ne 1) { throw 'not a version 1 change file' }
  if ([string]$ch.id -notmatch '^[A-Za-z0-9_-]{1,80}$') { throw 'bad id' }
  $run = [string]$ch.run; $now = Now-Iso
  $started = Parse-Time ([string]$ch.started_at); if (-not $started) { throw 'started_at missing or not a time' }
  $n = [ordered]@{ new = 0; changed = 0; skipped = 0; drafts = 0; money = 0; people = 0; senders = 0; requests = 0; files = 0 }

  # tasks and drafts (tasks.json)
  $data = $null; $refs = @{}
  if ((Has $ch 'tasks') -or (Has $ch 'drafts') -or (Has $ch 'last_sweep')) {
    $data = Read-Json 'tasks.json'
    if (-not $data) {
      if (Test-Path -LiteralPath (Join-Path $Dir 'tasks.json')) { throw 'RETRY: tasks.json is unreadable' }
      $data = [pscustomobject][ordered]@{ schema_version = 1; updated = $now; last_sweep = $null; tasks = @(); drafts = @() }
    }
    $tasks = New-Object System.Collections.ArrayList; foreach ($x in (As-Array $data.tasks)) { [void]$tasks.Add($x) }
    foreach ($e in (As-Array $ch.tasks)) {
      if (Has $e 'new') {
        $lk = Clean-TaskField 'link' $e.new.link; $hit = $null
        if ($lk.ok -and $lk.v) { $hit = $tasks | Where-Object { [string]$_.link -eq [string]$lk.v } | Select-Object -First 1 }
        if ($hit) {
          if (Apply-TaskSet $hit $e.new $started $now) { $n.changed++ } else { $n.skipped++ }
          if ([string]$e.ref) { $refs[[string]$e.ref] = [string]$hit.id }; continue
        }
        $t = New-Task $e.new (Next-Id $tasks 't') $now
        if (-not $t) { $n.skipped++; continue }
        [void]$tasks.Add($t); $n.new++
        if ([string]$e.ref) { $refs[[string]$e.ref] = $t.id }
      } elseif ((Has $e 'id') -and (Has $e 'set')) {
        $it = $tasks | Where-Object { $_.id -eq $e.id } | Select-Object -First 1
        if ($it -and (Apply-TaskSet $it $e.set $started $now)) { $n.changed++ } else { $n.skipped++ }
      }
    }
    $drafts = New-Object System.Collections.ArrayList; foreach ($x in (As-Array $data.drafts)) { [void]$drafts.Add($x) }
    foreach ($e in (As-Array $ch.drafts)) {
      if (-not (Has $e 'new')) { continue }
      $s = $e.new; $tid = [string]$s.task_id; if ($refs.ContainsKey($tid)) { $tid = $refs[$tid] }
      if ($tid -notmatch '^t\d+$') { $tid = $null }
      $br = $null; if ([string]$s.bridge_request -match '^[A-Za-z0-9_-]{1,40}$') { $br = [string]$s.bridge_request }
      $dup = $drafts | Where-Object { $_.status -eq 'waiting' -and (($tid -and $_.task_id -eq $tid) -or ($br -and $_.bridge_request -eq $br)) }
      if ($dup -or -not ([string]$s.subject) -or -not ([string]$s.body)) { $n.skipped++; continue }
      $lk = Clean-TaskField 'link' $s.link; $link = $null; if ($lk.ok) { $link = $lk.v }
      [void]$drafts.Add([pscustomobject][ordered]@{ id = (Next-Id $drafts 'd'); to = (Clip $s.to 500); subject = (Clip $s.subject 300); body = (Clip $s.body 20000);
        area = (Clip $s.area 20); task_id = $tid; link = $link; bridge_request = $br; status = 'waiting'; created_at = $now;
        status_changed_at = $now; status_changed_by = 'assistant' }); $n.drafts++
    }
    Set-Prop $data 'tasks' @($tasks); Set-Prop $data 'drafts' @($drafts)
    if ($run -eq 'sweep' -and (Parse-Time ([string]$ch.last_sweep))) { Set-Prop $data 'last_sweep' ([string]$ch.last_sweep) }
    Set-Prop $data 'updated' $now
  }

  # money.json
  $money = $null
  if (Has $ch 'money') {
    $money = Read-Json 'money.json'
    if (-not $money -and (Test-Path -LiteralPath (Join-Path $Dir 'money.json'))) { throw 'RETRY: money.json is unreadable' }
    if ($money) {
      foreach ($pair in @(@('bills', 'b'), @('subscriptions', 's'))) {
        $key = $pair[0]; if (-not (Has $ch.money $key)) { continue }
        $list = New-Object System.Collections.ArrayList; foreach ($x in (As-Array $money.$key)) { [void]$list.Add($x) }
        foreach ($e in (As-Array $ch.money.$key)) {
          $src = $null; $it = $null
          if (Has $e 'new') { $src = $e.new; if ([string]$src.link) { $it = $list | Where-Object { [string]$_.link -eq [string]$src.link } | Select-Object -First 1 } }
          elseif ((Has $e 'id') -and (Has $e 'set')) { $src = $e.set; $it = $list | Where-Object { $_.id -eq $e.id } | Select-Object -First 1; if (-not $it) { $n.skipped++; continue } }
          else { continue }
          $f = Plain-Fields $src $MoneyFields
          if ($it) { foreach ($k in $f.Keys) { Set-Prop $it $k $f[$k] } }
          else { if (-not $f['name']) { $n.skipped++; continue }; $o = [ordered]@{ id = (Next-Id $list $pair[1]) }; foreach ($k in $f.Keys) { $o[$k] = $f[$k] }; [void]$list.Add([pscustomobject]$o) }
          $n.money++
        }
        Set-Prop $money $key @($list)
      }
      Set-Prop $money 'updated' $now
    }
  }

  # people.json: radar fields only
  $people = $null
  if ((Has $ch 'people') -or (Has $ch 'last_radar')) {
    $people = Read-Json $PeopleFile
    if (-not $people -and (Test-Path -LiteralPath (Join-Path $Dir $PeopleFile))) { throw 'RETRY: people.json is unreadable' }
    if ($people) {
      $list = New-Object System.Collections.ArrayList; foreach ($x in (As-Array $people.people)) { [void]$list.Add($x) }
      foreach ($e in (As-Array $ch.people)) {
        if ((Has $e 'id') -and (Has $e 'set')) {
          $p = $list | Where-Object { $_.id -eq $e.id } | Select-Object -First 1; if (-not $p) { $n.skipped++; continue }
          $ua = Parse-Time ([string]$p.updated_at); if ($ua -and $ua -gt $started) { $n.skipped++; continue }
          $s = $e.set; $did = $false
          if ((Has $s 'last_contact') -and ([string]$s.last_contact.date -match '^\d{4}-\d{2}-\d{2}') -and ([string]$s.last_contact.date -gt [string]$p.last_contact.date)) {
            Set-Prop $p 'last_contact' ([pscustomobject][ordered]@{ date = (Clip $s.last_contact.date 25); source = (Clip $s.last_contact.source 20) }); $did = $true }
          if ((Has $s 'first_contact') -and -not [string]$p.first_contact -and ([string]$s.first_contact -match '^\d{4}-\d{2}-\d{2}$')) { Set-Prop $p 'first_contact' ([string]$s.first_contact); $did = $true }
          if ((Has $s 'radar') -and $s.radar) {
            $r = $p.radar; if (-not $r) { $r = [pscustomobject]@{} }
            foreach ($k in @('threads_90d', 'threads_12m')) { if ((Has $s.radar $k) -and (Is-Num $s.radar.$k)) { Set-Prop $r $k $s.radar.$k } }
            if ('me', 'them', 'both' -contains [string]$s.radar.who_starts) { Set-Prop $r 'who_starts' ([string]$s.radar.who_starts) }
            if ([string]$s.radar.last_email -match '^\d{4}-\d{2}-\d{2}') { Set-Prop $r 'last_email' (Clip $s.radar.last_email 25) }
            Set-Prop $p 'radar' $r; $did = $true
          }
          if ($did) { $n.people++ }
        } elseif (Has $e 'new') {
          $nm = ([string]$e.new.name).Trim(); if (-not $nm) { continue }
          if ($list | Where-Object { ([string]$_.name).Trim() -eq $nm }) { $n.skipped++; continue }
          $o = [ordered]@{ id = (Next-Id $list 'p') }
          $f = Plain-Fields $e.new $PersonNewFields; foreach ($k in $f.Keys) { $o[$k] = $f[$k] }
          $o.name = (Clip $nm 120); $o.starred = $false; $o.status = 'active'; if ('work', 'personal' -notcontains [string]$o.side) { $o.side = 'work' }
          [void]$list.Add([pscustomobject]$o); $n.people++
        }
      }
      Set-Prop $people 'people' @($list)
      if (Parse-Time ([string]$ch.last_radar)) { Set-Prop $people 'last_radar' ([string]$ch.last_radar) }
      Set-Prop $people 'updated' $now
    }
  }

  # app\pending-senders.json: new waiting senders (Gmail sweeps)
  $pend = $null
  if (Has $ch 'pending_senders') {
    $pend = Read-Json $PendingFile
    if (-not $pend) {
      if (Test-Path -LiteralPath (Join-Path $Dir $PendingFile)) { throw 'RETRY: pending-senders.json is unreadable' }
      $pend = [pscustomobject][ordered]@{ updated = $now; note = ''; senders = @() }
    }
    $appr = Read-Json $SendersFile
    $list = New-Object System.Collections.ArrayList; foreach ($x in (As-Array $pend.senders)) { if ($x) { [void]$list.Add($x) } }
    foreach ($e in (As-Array $ch.pending_senders)) {
      $a = ([string]$e.from).Trim().ToLowerInvariant()
      if ($a.Length -gt 254 -or $a -notmatch '^[^@\s<>"]+@[^@\s<>"]+\.[^@\s<>"]+$' -or (Is-ApprovedSender $a $appr)) { continue }
      $d = [string]$e.date; if (-not (Parse-Time $d)) { $d = $now }
      $cnt = 1; if ((Is-Num $e.count) -and $e.count -ge 1) { $cnt = [int]$e.count }
      $it = $list | Where-Object { ([string]$_.from).ToLowerInvariant() -eq $a } | Select-Object -First 1
      if ($it) {
        if ((Parse-Time $d) -gt (Parse-Time ([string]$it.last_seen))) { Set-Prop $it 'last_seen' $d }
        Set-Prop $it 'count' ([int]$it.count + $cnt)
      } else {
        $nm = ([string]$e.from_name) -replace '[\x00-\x1f<>]', ''
        [void]$list.Add([pscustomobject][ordered]@{ from = $a; from_name = (Clip $nm 120); first_seen = $d; last_seen = $d; count = $cnt; status = 'waiting' })
      }
      $n.senders++
    }
    $keep = @($list | Sort-Object -Property @{ Expression = { $t = Parse-Time ([string]$_.last_seen); if ($t) { $t.UtcTicks } else { 0 } } } -Descending | Select-Object -First 100)
    Set-Prop $pend 'senders' $keep
    Set-Prop $pend 'note' 'Senders awaiting approval. Names and addresses only: their mail is not read.'; Set-Prop $pend 'updated' $now
  }

  # bridge\draft-requests.json: drafts for the Apple Mail / classic Outlook bridge
  $reqs = $null; $reqPath = Join-Path (Join-Path $Dir 'bridge') 'draft-requests.json'
  if (Has $ch 'draft_requests') {
    $t = Read-Text $reqPath; $reqs = New-Object System.Collections.ArrayList
    if ($t) { try { foreach ($x in @(From-Json $t)) { foreach ($y in @($x)) { if ($y) { [void]$reqs.Add($y) } } } } catch { throw 'RETRY: draft-requests.json is unreadable' } }
    foreach ($e in (As-Array $ch.draft_requests)) {
      $id = [string]$e.id; if ($id -notmatch '^[A-Za-z0-9_-]{1,40}$' -or ($reqs | Where-Object { $_.id -eq $id })) { continue }
      if (-not ([string]$e.to) -or -not ([string]$e.subject)) { continue }
      [void]$reqs.Add([pscustomobject][ordered]@{ id = $id; to = (Clip $e.to 500); subject = (Clip $e.subject 300); body = (Clip $e.body 20000); status = 'pending'; requested_at = $now })
      $n.requests++
    }
  }

  # whole files the run owns
  $files = @{}
  if (Has $ch 'files') {
    foreach ($pr in $ch.files.PSObject.Properties) {
      if ($InboxFiles -notcontains $pr.Name) { throw ('a change file may not replace ' + $pr.Name) }
      if (-not ($pr.Value -is [System.Management.Automation.PSCustomObject])) { throw ($pr.Name + ' must be a JSON object') }
      $files[$pr.Name] = $pr.Value
    }
  }

  # everything checked: save
  if ($data) { Write-Json 'tasks.json' $data }
  if ($money) { Write-Json 'money.json' $money }
  if ($people) { Write-Json $PeopleFile $people }
  if ($pend) { Write-Json $PendingFile $pend }
  if ($null -ne $reqs -and $n.requests) {
    $bd = Join-Path $Dir 'bridge'; if (-not (Test-Path -LiteralPath $bd)) { New-Item -ItemType Directory -Path $bd | Out-Null }
    Write-TextAtomic $reqPath ((ConvertTo-Json -InputObject @($reqs) -Depth 10) + "`n"); Write-TextAtomic (Join-Path $bd 'refresh-request') $now
  }
  foreach ($k in $files.Keys) { Write-Json $k $files[$k]; $n.files++ }
  if ($data) { Settle-State $data.tasks $null }                 # nothing urgent left after the merge: back to dozing
  return (($n.Keys | Where-Object { $n[$_] } | ForEach-Object { [string]$n[$_] + ' ' + $_ }) -join ', ')
}

function Move-Unique([string]$src, [string]$dirPath) {
  if (-not (Test-Path -LiteralPath $dirPath)) { New-Item -ItemType Directory -Path $dirPath | Out-Null }
  $name = [IO.Path]::GetFileName($src); $dst = Join-Path $dirPath $name
  if (Test-Path -LiteralPath $dst) { $dst = Join-Path $dirPath ([IO.Path]::GetFileNameWithoutExtension($name) + '.' + (Get-Date).ToString('HHmmssfff') + '.json') }
  [IO.File]::Move($src, $dst)
}
function Process-Inbox {
  $ib = Join-Path (Join-Path $Dir 'bridge') 'inbox'
  if (-not (Test-Path -LiteralPath $ib)) { try { New-Item -ItemType Directory -Path $ib -Force | Out-Null } catch {}; return 0 }   # ready for the first sweep
  $done = Join-Path $ib 'done'; $failed = Join-Path $ib 'failed'; $count = 0
  foreach ($f in @(Get-ChildItem -LiteralPath $ib -File -Filter '*.json' | Where-Object { $_.Extension -eq '.json' } | Sort-Object LastWriteTimeUtc)) {
    $why = ''; $ch = $null
    try {
      if ($f.Length -gt 2097152) { throw 'larger than 2 MB' }
      $t = Read-Text $f.FullName
      try { $ch = From-Json $t } catch { $ch = $null }
      if (-not $ch) {
        if (((Get-Date).ToUniversalTime() - $f.LastWriteTimeUtc).TotalMinutes -lt $InboxRetryMins) { continue }   # may still be arriving
        throw 'not valid JSON'
      }
      if (Test-Path -LiteralPath (Join-Path $done $f.Name)) { Log ('inbox: ' + $f.Name + ' was already merged; filed again'); Move-Unique $f.FullName $done; continue }
      $res = Apply-Change $ch
      Move-Unique $f.FullName $done; $count++
      Log ('inbox: merged ' + $f.Name + ': ' + $(if ($res) { $res } else { 'no changes' }))
    } catch {
      $why = $_.Exception.Message
      if ($why.StartsWith('RETRY:')) {
        if (-not $script:InboxWarned[$f.Name]) { $script:InboxWarned[$f.Name] = $true; Log ('inbox: ' + $f.Name + ' waiting: ' + $why.Substring(6).Trim()) }
        continue
      }
      try { Move-Unique $f.FullName $failed } catch {}
      Log ('inbox: refused ' + $f.Name + ': ' + $why)
      try { Notify 'Hyper Task' ("A sweep's changes couldn't be saved (" + $why + '). Details in app\hypertask.log.') } catch {}
    }
  }
  # keep the last month of processed change files
  foreach ($sub in @($done, $failed)) {
    if (Test-Path -LiteralPath $sub) {
      Get-ChildItem -LiteralPath $sub -File | Where-Object { $_.LastWriteTimeUtc -lt (Get-Date).ToUniversalTime().AddDays(-$InboxKeepDays) } |
        ForEach-Object { try { Remove-Item -LiteralPath $_.FullName -Force } catch {} }
    }
  }
  return $count
}

# ---------------- pages ----------------
function Get-Shim([string]$handler) {
@"
<script>
(function(){
  var K=new URLSearchParams(location.search).get('k')||'',H='$handler',last='',lastReason=null;
  document.documentElement.classList.add('ht-windows');
  if(H==='rail') document.addEventListener('DOMContentLoaded',function(){ document.title='Hyper Task rail'; });
  function deliver(d){
    if(H==='dash'){ if(window.dashData) window.dashData(d); if(d.__go&&window.ccGo) window.ccGo(d.__go); return; }
    if(window.railData) window.railData(d);
    var s=d.__state||{state:'dozing',reason:''};
    var wake=s.state==='alert'&&s.reason!==lastReason; lastReason=s.state==='alert'?s.reason:null;
    if(window.appSet) window.appSet({state:s.state,reason:s.reason,wake:wake});
  }
  function poll(force){
    fetch('/api/data?h='+H,{headers:{'X-HT-Key':K},cache:'no-store'}).then(function(r){return r.json()}).then(function(d){
      var s=d.__sig||''; if(force||s!==last){ last=s; deliver(d); } }).catch(function(){});
  }
  function send(m){
    fetch('/api/msg',{method:'POST',headers:{'Content-Type':'application/json','X-HT-Key':K},body:JSON.stringify(m)})
      .then(function(){ poll(true); }).catch(function(){});
  }
  function handler(raw){ var m=JSON.parse(raw);
    if(m.t==='ready'){ poll(true); return; }
    if(m.t==='hit'||m.t==='dragstart'||m.t==='drag'||m.t==='dragend') return;
    send(m); }
  window.webkit={messageHandlers:{dash:{postMessage:handler},rail:{postMessage:handler}}};
  setInterval(function(){ poll(false); },3000);
  document.addEventListener('visibilitychange',function(){ if(!document.hidden) poll(true); });
})();
</script>
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Crect width='24' height='24' rx='6' fill='%233a2e25'/%3E%3Cpath d='M9.5 18h5M10.5 21h3M12 3.5a5.8 5.8 0 0 0-3.4 10.5c.6.5 1 1.2 1 2h4.8c0-.8.4-1.5 1-2A5.8 5.8 0 0 0 12 3.5z' fill='none' stroke='%23e9dccd' stroke-width='1.6' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E">
"@
}
function Get-Page([string]$file, [string]$handler) {
  $html = Read-Text (Join-Path $AppDir $file)
  if (-not $html) { return $null }
  $shim = Get-Shim $handler
  $i = $html.IndexOf('<head>', [StringComparison]::OrdinalIgnoreCase)
  if ($i -ge 0) { return $html.Insert($i + 6, $shim) }
  $j = $html.IndexOf('>') # after <!DOCTYPE html>
  if ($html.TrimStart().StartsWith('<!')) { return $html.Insert($j + 1, $shim) }
  return $shim + $html
}

# ---------------- tiny local web server (127.0.0.1 only) ----------------
$script:Listener = $null
function Start-Server {
  for ($p = $Port; $p -lt $Port + 20; $p++) {
    try {
      $l = New-Object System.Net.Sockets.TcpListener ([System.Net.IPAddress]::Loopback), $p
      $l.Start(); $script:Listener = $l; $script:Port = $p
      Log ("Hyper Task started, watching " + $Dir + " (port " + $p + ")")
      return
    } catch {}
  }
  throw 'No free local port for Hyper Task'
}
function Send-Response($stream, [int]$code, [string]$ctype, [byte[]]$body) {
  $reason = @{ 200 = 'OK'; 204 = 'No Content'; 400 = 'Bad Request'; 403 = 'Forbidden'; 404 = 'Not Found'; 500 = 'Error' }[$code]
  $head = "HTTP/1.1 $code $reason`r`nContent-Type: $ctype`r`nContent-Length: " + $body.Length +
          "`r`nCache-Control: no-store`r`nX-Content-Type-Options: nosniff`r`nConnection: close`r`n`r`n"
  $hb = $Latin1.GetBytes($head)
  $stream.Write($hb, 0, $hb.Length); if ($body.Length) { $stream.Write($body, 0, $body.Length) }
  $stream.Flush()
}
function Handle-Client($client) {
  $client.ReceiveTimeout = 3000; $client.SendTimeout = 3000
  $stream = $client.GetStream()
  try {
    $buf = New-Object byte[] 65536; $ms = New-Object System.IO.MemoryStream; $hdrEnd = -1
    while ($hdrEnd -lt 0) {
      $n = $stream.Read($buf, 0, $buf.Length); if ($n -le 0) { return }
      $ms.Write($buf, 0, $n)
      $hdrEnd = $Latin1.GetString($ms.ToArray()).IndexOf("`r`n`r`n")
      if ($ms.Length -gt 1048576) { return }
    }
    $all = $ms.ToArray(); $headText = $Latin1.GetString($all, 0, $hdrEnd)
    $lines = $headText -split "`r`n"; $first = $lines[0] -split ' '
    $method = $first[0]; $target = $first[1]
    $hdr = @{}; foreach ($ln in $lines[1..($lines.Length - 1)]) { $c = $ln.IndexOf(':'); if ($c -gt 0) { $hdr[$ln.Substring(0, $c).Trim().ToLower()] = $ln.Substring($c + 1).Trim() } }
    $len = 0; if ($hdr['content-length']) { $len = [int]$hdr['content-length'] }
    if ($len -gt 1048576) { Send-Response $stream 400 'text/plain' $Utf8.GetBytes('too large'); return }
    $bodyStart = $hdrEnd + 4; $have = $all.Length - $bodyStart
    $body = New-Object System.IO.MemoryStream; if ($have -gt 0) { $body.Write($all, $bodyStart, $have) }
    while ($body.Length -lt $len) { $n = $stream.Read($buf, 0, $buf.Length); if ($n -le 0) { break }; $body.Write($buf, 0, $n) }
    $path = $target; $query = ''; $q = $target.IndexOf('?'); if ($q -ge 0) { $path = $target.Substring(0, $q); $query = $target.Substring($q + 1) }
    $qk = ''; $qh = ''; foreach ($kv in ($query -split '&')) { if ($kv.StartsWith('k=')) { $qk = [Uri]::UnescapeDataString($kv.Substring(2)) } elseif ($kv.StartsWith('h=')) { $qh = $kv.Substring(2) } }
    $hk = ''; if ($hdr['x-ht-key']) { $hk = $hdr['x-ht-key'] }

    if ($method -eq 'GET' -and ($path -eq '/dashboard' -or $path -eq '/rail')) {
      if ($qk -ne $Key) { Send-Response $stream 403 'text/plain' $Utf8.GetBytes('forbidden'); return }
      $file = 'dashboard.html'; $h = 'dash'; if ($path -eq '/rail') { $file = 'rail.html'; $h = 'rail' }
      $page = Get-Page $file $h
      if (-not $page) { Send-Response $stream 404 'text/plain' $Utf8.GetBytes('page missing'); return }
      Send-Response $stream 200 'text/html; charset=utf-8' $Utf8.GetBytes($page); return
    }
    if ($method -eq 'GET' -and $path -eq '/api/data') {
      if ($hk -ne $Key) { Send-Response $stream 403 'text/plain' $Utf8.GetBytes('forbidden'); return }
      Send-Response $stream 200 'application/json; charset=utf-8' $Utf8.GetBytes((Get-PayloadJson $qh)); return
    }
    if ($method -eq 'POST' -and $path -eq '/api/msg') {
      if ($hk -ne $Key) { Send-Response $stream 403 'text/plain' $Utf8.GetBytes('forbidden'); return }
      $txt = $Utf8.GetString($body.ToArray())
      try { Handle-Message (From-Json $txt) } catch { Log ('message: ' + $_.Exception.Message) }
      Send-Response $stream 204 'text/plain' (New-Object byte[] 0); return
    }
    Send-Response $stream 404 'text/plain' $Utf8.GetBytes('not found')
  } catch {
    Log ('request: ' + $_.Exception.Message)
  } finally {
    try { $stream.Close() } catch {}; try { $client.Close() } catch {}
  }
}
function Pump-Server {
  $n = 0
  while ($script:Listener -and $script:Listener.Pending() -and $n -lt 20) { Handle-Client ($script:Listener.AcceptTcpClient()); $n++ }
}

# ---------------- windows, tray and notifications ----------------
function Find-Browser {
  foreach ($p in @("${env:ProgramFiles(x86)}\Microsoft\Edge\Application\msedge.exe", "$env:ProgramFiles\Microsoft\Edge\Application\msedge.exe",
                   "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe", "$env:ProgramFiles\Google\Chrome\Application\chrome.exe")) {
    if ($p -and (Test-Path -LiteralPath $p)) { return $p }
  }
  return $null
}
function Open-AppWindow([string]$page, [string]$size, [string]$pos) {
  $frag = ''; $i = $page.IndexOf('#'); if ($i -ge 0) { $frag = $page.Substring($i); $page = $page.Substring(0, $i) }
  $url = "http://127.0.0.1:$($script:Port)/$page" + '?k=' + $Key + $frag
  $b = Find-Browser
  if ($b) {
    $argv = @("--app=$url", "--window-size=$size")
    if ($pos) { $argv += "--window-position=$pos" }
    Start-Process -FilePath $b -ArgumentList $argv
  } else { Start-Process $url }
}
function Open-Dashboard([string]$tab = '') {
  # The Command Centre page titles itself "... Command Centre"; if its window is open, bring it forward
  # and switch tab on its next refresh (__go), otherwise open it on that tab.
  $script:PendingGo = $tab; $script:LastSig = ''
  if ($script:Win -and [HyperTaskWin]::Focus('Command Centre')) { return }
  $page = 'dashboard'; if ($tab) { $page = 'dashboard#' + $tab }
  Open-AppWindow $page '1360,900' ''
}
function Notify([string]$title, [string]$text) {
  if ($script:Tray) { $script:Tray.BalloonTipTitle = $title; $script:Tray.BalloonTipText = $text; $script:Tray.ShowBalloonTip(8000) }
}
function Brand-Name { $c = Read-Json 'app\config.json'; if ($c -and $c.brand -and $c.brand.name) { return [string]$c.brand.name } return 'Hyper Task' }

$script:LastSig = ''; $script:LastAlert = $null
function Check-Files {
  $sig = Get-Sig
  if ($sig -eq $script:LastSig) { return }
  $script:LastSig = $sig
  # morning briefing
  $b = Read-Json 'briefing.json'
  if ($b) {
    $stamp = [string]$b.generated_at; if (-not $stamp) { $stamp = [string]$b.date }
    if ($stamp) {
      $sp = Join-Path $AppDir '.briefing_seen'; $seen = $null; if (Test-Path -LiteralPath $sp) { $seen = (Read-Text $sp).Trim() }
      if ($seen -ne $stamp) {
        Write-TextAtomic $sp $stamp
        if ($null -ne $seen) {
          $first = ''; if ($b.needs_you -and @($b.needs_you).Count) { $first = [string]@($b.needs_you)[0] } elseif ($b.headline) { $first = [string]$b.headline } else { $first = 'Your morning briefing is ready.' }
          Notify 'Morning briefing' $first
        }
      }
    }
  }
  # alert
  $st = Get-RailState
  if ($script:Tray) {
    if ($st.state -eq 'alert') { $script:Tray.Icon = [System.Drawing.SystemIcons]::Warning; $script:Tray.Text = ((Brand-Name) + ': needs you') }
    else { $script:Tray.Icon = [System.Drawing.SystemIcons]::Information; $script:Tray.Text = ((Brand-Name) + ': all quiet') }
  }
  if ($st.state -eq 'alert' -and $st.reason -ne $script:LastAlert) { Notify 'Needs your attention' $st.reason }
  if ($st.state -eq 'alert') { $script:LastAlert = $st.reason } else { $script:LastAlert = $null }
  if ($script:Win) { Refresh-Rail }
}
function Snooze {
  $st = Read-Json 'state.json'; $script:Ack = ''; if ($st -and $st.reason) { $script:Ack = [string]$st.reason }
  Write-TextAtomic $seenPath $script:Ack; $script:LastSig = ''; Check-Files
}

# ---------------- bridge (classic Outlook) ----------------
$script:BridgeNext = Get-Date; $script:BridgeProc = $null
function Bridge-Kind {
  $c = Read-Json 'app\config.json'
  if ($c -and $c.bridge -and (($c.bridge.mail -eq 'outlook') -or ($c.bridge.calendar -eq 'outlook'))) { return 'outlook' }
  return ''
}
function Run-Bridge {
  if (Bridge-Kind -ne 'outlook') { return }
  if ($script:BridgeProc -and -not $script:BridgeProc.HasExited) { return }
  $req = Join-Path $Dir 'bridge\refresh-request'
  $due = (Get-Date) -ge $script:BridgeNext
  if (-not $due -and -not (Test-Path -LiteralPath $req)) { return }
  if (Test-Path -LiteralPath $req) { Remove-Item -LiteralPath $req -Force -ErrorAction SilentlyContinue }
  $script:BridgeNext = (Get-Date).AddMinutes(15)
  $bp = Join-Path $AppDir 'bridge-outlook.ps1'
  if (-not (Test-Path -LiteralPath $bp)) { return }
  $script:BridgeProc = Start-Process -FilePath 'powershell.exe' -WindowStyle Hidden -PassThru `
    -ArgumentList @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$bp`"", "`"$Dir`"")
}

# ---------------- main ----------------
if (-not (Test-Integrity $true)) { return }                  # refuse to run changed scripts
if ($ApplyInbox) { $c = Process-Inbox; Write-Host ('Merged ' + $c + ' change file(s). See app\hypertask.log.'); return }
. (Join-Path $PSScriptRoot 'rail-model.ps1')
if ($SelfTest) {
  $ctx = Get-RailContext
  $out = [ordered]@{ items = (Get-RailItems $ctx); panes = [ordered]@{} }
  foreach ($it in $out.items) { if ($it.key -notin @('-', 'brand', 'dash')) { $out.panes[$it.key] = Get-Pane $ctx $it.key } }
  ConvertTo-Json -InputObject $out -Depth 12; return
}
Start-Server
if ($NoUI) {
  # test mode: serve until the folder's app\stop file appears
  $stop = Join-Path $AppDir 'stop'
  while (-not (Test-Path -LiteralPath $stop)) { Pump-Server; Start-Sleep -Milliseconds 30 }
  $script:Listener.Stop(); Remove-Item -LiteralPath $stop -Force; return
}

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Text; using System.Runtime.InteropServices;
public static class HyperTaskWin {
  delegate bool EnumProc(IntPtr h, IntPtr l);
  [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc f, IntPtr l);
  [DllImport("user32.dll")] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] static extern bool ShowWindow(IntPtr h, int c);
  [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
  [DllImport("user32.dll")] static extern int GetWindowLong(IntPtr h, int i);
  [DllImport("user32.dll")] static extern int SetWindowLong(IntPtr h, int i, int v);
  public static void ToolWin(IntPtr h, bool noActivate) { int ex = GetWindowLong(h, -20) | 0x80; if (noActivate) ex |= 0x08000000; SetWindowLong(h, -20, ex); }
  static IntPtr FindTitle(string part, bool exactRail) {
    IntPtr found = IntPtr.Zero;
    EnumWindows(delegate (IntPtr h, IntPtr l) {
      if (!IsWindowVisible(h)) return true;
      var sb = new StringBuilder(512); GetWindowText(h, sb, 512); var t = sb.ToString();
      if (exactRail ? t == part : (t.IndexOf(part, StringComparison.OrdinalIgnoreCase) >= 0 && t != "Hyper Task rail")) { found = h; return false; }
      return true; }, IntPtr.Zero);
    return found;
  }
  // The live Command Centre: an Edge/Chrome app window (class Chrome_WidgetWin_1) whose title ends exactly
  // in "Command Centre". A normal browser tab ends in "- Microsoft Edge" and Explorer has another class.
  static IntPtr FindDash(string suffix) {
    IntPtr found = IntPtr.Zero;
    EnumWindows(delegate (IntPtr h, IntPtr l) {
      if (!IsWindowVisible(h)) return true;
      var cls = new StringBuilder(256); GetClassName(h, cls, 256); if (cls.ToString() != "Chrome_WidgetWin_1") return true;
      var sb = new StringBuilder(512); GetWindowText(h, sb, 512);
      if (sb.ToString().EndsWith(suffix, StringComparison.Ordinal)) { found = h; return false; }
      return true; }, IntPtr.Zero);
    return found;
  }
  public static bool Focus(string title) { var h = FindDash(title); if (h == IntPtr.Zero) return false; ShowWindow(h, 9); SetForegroundWindow(h); return true; }
  [DllImport("dwmapi.dll")] static extern int DwmSetWindowAttribute(IntPtr h, int attr, ref int val, int size);
  // Windows 11: rounded corners and the system shadow on a borderless window. Ignored on Windows 10.
  public static void Round(IntPtr h) { try { int v = 2; DwmSetWindowAttribute(h, 33, ref v, 4); } catch { } }
}
"@
$script:Win = $true
$null = [HyperTaskWin]::SetProcessDPIAware()
[System.Windows.Forms.Application]::EnableVisualStyles()
$gx = [System.Drawing.Graphics]::FromHwnd([IntPtr]::Zero); $script:Scale = $gx.DpiX / 96.0; $gx.Dispose()
. (Join-Path $PSScriptRoot 'rail-ui.ps1')

$script:Tray = New-Object System.Windows.Forms.NotifyIcon
$script:Tray.Icon = [System.Drawing.SystemIcons]::Information
$script:Tray.Text = (Brand-Name)
$menu = New-Object System.Windows.Forms.ContextMenuStrip
$null = $menu.Items.Add('Open dashboard', $null, { Open-Dashboard 'today' })
$null = $menu.Items.Add('Show or hide the rail', $null, { Toggle-Rail })
$null = $menu.Items.Add('Move rail to next screen', $null, { Move-RailToNextScreen })
$null = $menu.Items.Add('Keep rail on the main display', $null, { Use-MainScreen })
$null = $menu.Items.Add("I've seen it, go back to sleep", $null, { Snooze })
$null = $menu.Items.Add('-')
$null = $menu.Items.Add(('Quit ' + (Brand-Name)), $null, { $script:Tray.Visible = $false; [System.Windows.Forms.Application]::Exit() })
$script:Tray.ContextMenuStrip = $menu
$script:Tray.add_MouseClick({ param($s, $e) if ($e.Button -eq [System.Windows.Forms.MouseButtons]::Left) { Open-Dashboard 'today' } })
$script:Tray.add_BalloonTipClicked({ Open-Dashboard 'tasks' })
$script:Tray.Visible = $true

$serverTimer = New-Object System.Windows.Forms.Timer; $serverTimer.Interval = 40
$serverTimer.add_Tick({ try { Pump-Server } catch { Log ('server: ' + $_.Exception.Message) } })
$fileTimer = New-Object System.Windows.Forms.Timer; $fileTimer.Interval = 3000
$fileTimer.add_Tick({
  if (-not (Test-Integrity $false)) { $script:Tray.Visible = $false; [System.Windows.Forms.Application]::Exit(); return }
  try { if ($script:Rail -and (Is-Dark) -ne $script:DarkOn) { Refresh-Rail } } catch { Log ('theme: ' + $_.Exception.Message) }   # every tick, not only when files change
  try { Check-Screens } catch { Log ('screens: ' + $_.Exception.Message) }   # monitor plugged in or removed, docked, resolution changed
  try { $null = Process-Inbox } catch { Log ('inbox: ' + $_.Exception.Message) }   # change files from sweeps and briefings
  try { Check-Files; Run-Bridge } catch { Log ('tick: ' + $_.Exception.Message) } })
New-Fly; New-Rail
$cfg = Read-Json 'app\config.json'
if (-not $cfg -or -not $cfg.PSObject.Properties['rail'] -or $cfg.rail -ne $false) { $script:Rail.Show() }
$serverTimer.Start(); $fileTimer.Start()
$script:LastSig = ''; Check-Files
[System.Windows.Forms.Application]::Run()
$script:Listener.Stop()
