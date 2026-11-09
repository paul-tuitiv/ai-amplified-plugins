# What the Windows rail shows: badges per icon and the contents of each pop-out panel.
# Kept separate from the drawing code so it can be tested on its own. Mirrors app-mac/rail.html.
$PRI = @{ urgent = 0; high = 1; medium = 2; low = 3 }
function Level($t) { if ($t.priority -eq 'urgent') { return 'red' } if ($t.priority -eq 'high') { return 'amber' } return '' }
# The rail's attention states (same as the Mac rail):
#   red, flashing  an urgent task nobody has looked at yet (opening its panel marks it seen)
#   orange         urgent or high tasks not yet placed on the board (Today / This week / Later)
#   normal         everything important has a place
if (-not $script:SeenLocal) { $script:SeenLocal = @{} }
function Is-Placed($t) { return ([bool]$t.work_on -or [bool]$t.top3) }
function Needs-Place($t) { return (($t.priority -eq 'urgent' -or $t.priority -eq 'high') -and -not (Is-Placed $t)) }
function Is-Unseen($t) { return ($t.priority -eq 'urgent' -and -not $t.seen_at -and -not $script:SeenLocal.ContainsKey([string]$t.id)) }
function Attention($list) {
  if (@($list | Where-Object { (Needs-Place $_) -and (Is-Unseen $_) }).Count) { return 'red' }
  if (@($list | Where-Object { Needs-Place $_ }).Count) { return 'amber' }
  return ''
}
function Bucket-Of($t) { if (-not $t.work_on) { return '' }; $k = Day-Diff ([string]$t.work_on); if ($null -eq $k -or $k -le 0) { return 'today' }; if ($k -le 6) { return 'week' }; return 'later' }
function Rank-Key($t) { $p = 9; if ($PRI.ContainsKey([string]$t.priority)) { $p = $PRI[[string]$t.priority] }; $d = '9999'; if ($t.due) { $d = [string]$t.due }; return ('{0}|{1}' -f $p, $d) }
function Today-Iso { (Get-Date).ToString('yyyy-MM-dd') }
function Day-Diff([string]$s) { if (-not $s) { return $null } try { return [int](([datetime]::ParseExact($s.Substring(0, 10), 'yyyy-MM-dd', $null)) - (Get-Date).Date).TotalDays } catch { return $null } }
function Nice-Day([string]$s) {
  $k = Day-Diff $s; if ($null -eq $k) { return '' }
  if ($k -eq 0) { return 'today' } if ($k -eq 1) { return 'tomorrow' }
  return ([datetime]::ParseExact($s.Substring(0, 10), 'yyyy-MM-dd', $null)).ToString('ddd d MMM')
}
function Get-RailContext {
  $cfg = Read-Json 'app\config.json'; $tasks = Read-Json 'tasks.json'
  $areas = @(); $alias = @{}
  if ($cfg -and $cfg.areas) { $areas = @($cfg.areas) }
  if (-not $areas.Count) { $areas = @([pscustomobject]@{ key = 'work'; label = 'Work'; icon = 'work' }, [pscustomobject]@{ key = 'home'; label = 'Home'; icon = 'home' }) }
  foreach ($a in $areas) { foreach ($x in (As-Array $a.aliases)) { $alias[[string]$x] = [string]$a.key } }
  $all = @(); $drafts = @()
  if ($tasks) { $all = @(As-Array $tasks.tasks); $drafts = @(As-Array $tasks.drafts | Where-Object { -not $_.status -or $_.status -eq 'waiting' }) }
  $open = @($all | Where-Object { $_.status -eq 'open' -or $_.status -eq 'in_progress' } | Sort-Object { Rank-Key $_ })
  # Customer colours (as on the dashboard); red and amber stay fixed. The Tuitiv mark is the same everywhere.
  $accent = '#0B132B'; $railBg = '#3a2e25'; $glyph = '#e9dccd'; $crm = 'People'
  if ($cfg -and $cfg.brand) {
    if ([string]$cfg.brand.accent -match '^#[0-9a-fA-F]{6}$') { $accent = [string]$cfg.brand.accent }
    if ([string]$cfg.brand.rail -match '^#[0-9a-fA-F]{6}$') { $railBg = [string]$cfg.brand.rail }
    if ([string]$cfg.brand.glyph -match '^#[0-9a-fA-F]{6}$') { $glyph = [string]$cfg.brand.glyph } }
  if ($cfg -and $cfg.people -and $cfg.people.label -and [string]$cfg.people.label -ne 'CRM') { $crm = [string]$cfg.people.label }
  # People Context: the People slot lights up once there is a people file with starred people.
  $pdoc = Read-Json $PeopleFile; $people = @(); $cats = @()
  if ($pdoc) { $people = @(As-Array $pdoc.people | Where-Object { $_.starred -and $_.status -ne 'archived' }); $cats = @(As-Array $pdoc.categories) }
  $peopleOn = ($people.Count -gt 0) -or ($cfg -and $cfg.people -and $cfg.people.enabled -eq $true)
  $areas = @($areas | Where-Object { [string]$_.key -ne 'crm' } | Select-Object -First 5)
  return @{ cfg = $cfg; areas = $areas; alias = $alias; all = $all; open = $open; drafts = $drafts; accent = $accent; railBg = $railBg; glyph = $glyph; crm = $crm
            people = $people; categories = $cats; peopleOn = $peopleOn
            schedule = (Read-Json 'schedule.json'); briefing = (Read-Json 'briefing.json'); money = (Read-Json 'money.json'); state = (Get-RailState) }
}
# ---------------- people (same rules as the Mac rail and the Command Centre) ----------------
function To-Int($v) { $n = 0; if ($null -ne $v -and [int]::TryParse([string]$v, [ref]$n) -and $n -gt 0) { return $n }; return $null }
function Person-Cadence($ctx, $p) { $n = To-Int $p.cadence_days; if ($n) { return $n }
  $c = $ctx.categories | Where-Object { $_.key -eq $p.category } | Select-Object -First 1; if ($c) { return (To-Int $c.cadence_days) }; return $null }
function Person-Since($p) { if ($p.last_contact -and $p.last_contact.date) { $d = Day-Diff ([string]$p.last_contact.date); if ($null -ne $d) { return -$d } }; return $null }
function Person-Due($ctx, $p) { $c = Person-Cadence $ctx $p; $s = Person-Since $p; if (-not $c -or $null -eq $s) { return 0.0 }; return ([double]$s / $c) }
function Person-Owed($ctx, $p) { return @($ctx.open | Where-Object { (As-Array $_.people) -contains [string]$p.id -and $_.owner -ne 'them' }) }
function Person-Bday($p) {
  if (-not $p.birthday) { return $null }; $m = [regex]::Match([string]$p.birthday, '(\d{2})-(\d{2})$'); if (-not $m.Success) { return $null }
  $y = (Get-Date).Year; $k = Day-Diff ('{0}-{1}-{2}' -f $y, $m.Groups[1].Value, $m.Groups[2].Value)
  if ($null -ne $k -and $k -lt 0) { $k = Day-Diff ('{0}-{1}-{2}' -f ($y + 1), $m.Groups[1].Value, $m.Groups[2].Value) }; return $k }
function People-Need($ctx) { return @($ctx.people | Where-Object { (Person-Due $ctx $_) -ge 1 -or (Person-Owed $ctx $_).Count -or ($null -ne (Person-Bday $_) -and (Person-Bday $_) -le 7) }) }
function Canon($ctx, [string]$k) { if ($ctx.alias.ContainsKey($k)) { return $ctx.alias[$k] } return $k }
function Get-RailItems($ctx) {
  $items = @()
  $items += @{ key = 'brand'; label = 'Hyper Task by Tuitiv'; icon = 'tuitiv'; count = 0; level = '' }
  $items += @{ key = '-' }
  $lv = @($ctx.open | Where-Object { Needs-Place $_ })
  $items += @{ key = 'today'; label = 'Today: to place on the board'; icon = 'sun'; count = $lv.Count; level = (Attention $lv) }
  foreach ($a in $ctx.areas) {
    $k = [string]$a.key; $list = @($ctx.open | Where-Object { (Canon $ctx ([string]$_.area)) -eq $k -and -not (Is-Placed $_) })   # what still needs a place
    $l = Attention $list
    $ic = 'star'; if ($a.icon) { $ic = [string]$a.icon }
    $lab = $k; if ($a.label) { $lab = [string]$a.label }
    $items += @{ key = $k; label = $lab; icon = $ic; count = $list.Count; level = $l }
  }
  if ($ctx.peopleOn) { $items += @{ key = 'crm'; label = $ctx.crm; icon = 'contacts'; count = (People-Need $ctx).Count; level = '' } }
  else { $items += @{ key = 'crm'; label = 'People: say "set up people context" to Claude'; icon = 'contacts'; count = 0; level = ''; off = $true } }
  $items += @{ key = '-' }
  $items += @{ key = 'drafts'; label = 'Drafts waiting'; icon = 'drafts'; count = $ctx.drafts.Count; level = '' }
  $items += @{ key = 'dash'; label = 'Open the dashboard'; icon = 'dash'; count = 0; level = '' }
  return $items
}
function Task-Row($ctx, $t, [bool]$showArea, [bool]$canPlace = $true) {
  $meta = @()
  if ($showArea) { $a = $ctx.areas | Where-Object { $_.key -eq (Canon $ctx ([string]$t.area)) } | Select-Object -First 1; if ($a) { $meta += [string]$a.label } }
  if ($t.due) { $dd = Day-Diff ([string]$t.due); if ($null -ne $dd -and $dd -lt 0) { $meta += ('Overdue, was due ' + (Nice-Day ([string]$t.due))) } else { $meta += ('Due ' + (Nice-Day ([string]$t.due))) } }
  elseif ($t.notes) { $n = ([string]$t.notes) -replace '\s+', ' '; if ($n.Length -gt 90) { $n = $n.Substring(0, 90) + '…' }; $meta += $n }
  $link = ''; if ($t.link) { $link = [string]$t.link }
  $wo = $null; if ($t.work_on) { $wo = [string]$t.work_on }
  return @{ type = 'task'; id = [string]$t.id; title = [string]$t.title; meta = ($meta -join ' · '); level = (Level $t); link = $link; status = [string]$t.status
            bucket = (Bucket-Of $t); need = (Needs-Place $t); unseen = (Is-Unseen $t); workOn = $wo; canPlace = $canPlace }
}
function Get-Pane($ctx, [string]$key) {
  $sections = @(); $title = ''; $count = ''
  if ($key -eq 'today') {
    $title = 'Today'; $rows = @()
    $b = $ctx.briefing
    if ($b -and $b.headline -and [string]$b.date -eq (Today-Iso)) { $sections += @{ head = ''; rows = @(@{ type = 'headline'; text = [string]$b.headline }) } }
    $top = @($ctx.open | Where-Object { Needs-Place $_ } | Sort-Object { if ((Level $_) -eq 'red') { 0 } else { 1 } }, { Rank-Key $_ })
    # To place: important tasks with no place on the board yet. Once placed they leave this list.
    if ($top.Count) { $sections += @{ head = 'Put these on the board'; rows = @($top | Select-Object -First 8 | ForEach-Object { Task-Row $ctx $_ $true $true }) } }
    $tdy = @($ctx.open | Where-Object { $_.top3 -or ($_.work_on -and (Day-Diff ([string]$_.work_on)) -le 0) } | Sort-Object { if ($_.top3) { [int]$_.top3 } else { 9 } }, { Rank-Key $_ })
    $rows = @($tdy | Select-Object -First 8 | ForEach-Object { Task-Row $ctx $_ $true $false })
    if (-not $rows.Count) { $rows = @(@{ type = 'empty'; text = $(if ($top.Count) { 'Nothing placed on today yet.' } else { 'Nothing for today. Enjoy the quiet.' }) }) }
    $sections += @{ head = "On today's board"; rows = $rows }
    $ev = @(); $td = Today-Iso
    if ($ctx.schedule -and $ctx.schedule.days) {
      $day = As-Array $ctx.schedule.days | Where-Object { $_.date -eq $td } | Select-Object -First 1
      if ($day) { foreach ($e in (As-Array $day.events)) { $t = 'All day'; if ($e.start -and ([string]$e.start).Length -gt 10) { $t = ([string]$e.start).Substring(11, 5) }
          $txt = [string]$e.title; if ($e.clash) { $txt = 'Clash: ' + $txt }; $ev += @{ type = 'event'; time = $t; text = $txt } } }
    }
    $ev = @($ev | Sort-Object { $_.time })
    if (-not $ev.Count) { $ev = @(@{ type = 'empty'; text = 'Nothing scheduled.' }) }
    $sections += @{ head = 'Today'; rows = $ev }
    $count = ('{0} to place' -f $top.Count)
  } elseif ($key -eq 'crm') {
    $title = $ctx.crm
    $cold = @($ctx.people | Where-Object { (Person-Due $ctx $_) -ge 0.75 } | Sort-Object { -(Person-Due $ctx $_) } | Select-Object -First 5)
    $rows = @($cold | ForEach-Object { $d = Person-Due $ctx $_; $st = 'Due soon'; if ($d -ge 1) { $st = 'Going cold' }
        @{ type = 'person'; id = [string]$_.id; name = [string]$_.name; why = ('{0} days · usually every {1}' -f (Person-Since $_), (Person-Cadence $ctx $_)); status = $st; level = $(if ($d -ge 1) { 'red' } else { 'amber' }) } })
    if (-not $rows.Count) { $rows = @(@{ type = 'empty'; text = 'Everyone is in rhythm.' }) }
    $sections += @{ head = 'Due a catch-up'; rows = $rows }
    $ow = @($ctx.people | Where-Object { (Person-Owed $ctx $_).Count } | Select-Object -First 5)
    if ($ow.Count) { $sections += @{ head = 'You said you would'; rows = @($ow | ForEach-Object { @{ type = 'person'; id = [string]$_.id; name = [string]$_.name; why = ((Person-Owed $ctx $_ | ForEach-Object { [string]$_.title }) -join '; '); status = ''; level = '' } }) } }
    $bd = @($ctx.people | Where-Object { $null -ne (Person-Bday $_) -and (Person-Bday $_) -le 30 } | Sort-Object { Person-Bday $_ } | Select-Object -First 4)
    if ($bd.Count) { $sections += @{ head = 'Birthdays'; rows = @($bd | ForEach-Object { $k = Person-Bday $_; @{ type = 'person'; id = [string]$_.id; name = [string]$_.name; why = $(if ($k -eq 0) { 'today' } else { 'in {0} days' -f $k }); status = ''; level = '' } }) } }
    $count = ('{0} need you' -f (People-Need $ctx).Count)
  } elseif ($key -eq 'drafts') {
    $title = 'Drafts waiting'
    $rows = @($ctx.drafts | ForEach-Object { $l = ''; if ($_.link) { $l = [string]$_.link }
        @{ type = 'draft'; id = [string]$_.id; subject = [string]$_.subject; to = [string]$_.to; link = $l; body = [string]$_.body } })
    if (-not $rows.Count) { $rows = @(@{ type = 'empty'; text = 'No drafts waiting.' }) }
    $sections += @{ head = ''; rows = $rows }; $count = ('{0} waiting' -f $ctx.drafts.Count)
  } else {
    $a = $ctx.areas | Where-Object { $_.key -eq $key } | Select-Object -First 1
    $title = $key; if ($a -and $a.label) { $title = [string]$a.label }
    # Only tasks without a place on the board; choosing Today / This week / Later moves a task to the board
    $allA = @($ctx.open | Where-Object { (Canon $ctx ([string]$_.area)) -eq $key })
    $list = @($allA | Where-Object { -not (Is-Placed $_) } | Sort-Object { if (Needs-Place $_) { 0 } else { 1 } }, { Rank-Key $_ })
    $rows = @($list | ForEach-Object { Task-Row $ctx $_ $false $true })
    if (-not $rows.Count) { $rows = @(@{ type = 'empty'; text = 'Everything here has a place on the board.' }) }
    $onb = $allA.Count - $list.Count; if ($onb -gt 0) { $rows += @{ type = 'line'; text = ('{0} more already on the board (open the dashboard)' -f $onb) } }
    $sections += @{ head = ''; rows = $rows }
    $wait = @($ctx.all | Where-Object { $_.status -eq 'waiting' -and (Canon $ctx ([string]$_.area)) -eq $key } | Select-Object -First 4)
    if ($wait.Count) { $sections += @{ head = 'Waiting on others'; rows = @($wait | ForEach-Object { @{ type = 'line'; text = ('✓ ' + [string]$_.title) } }) } }
    $isMoney = ($key -eq 'finance' -or $key -eq 'money' -or ($a -and $a.icon -eq 'money'))
    if ($isMoney -and $ctx.money) {
      $cur = 'GBP'; if ($ctx.money.currency) { $cur = [string]$ctx.money.currency }
      $bills = @(As-Array $ctx.money.bills | Where-Object { $_.status -ne 'paid' -and $_.due_date } | Where-Object { $d = Day-Diff ([string]$_.due_date); $null -ne $d -and $d -ge 0 -and $d -le 30 } | Sort-Object { [string]$_.due_date })
      $brows = @($bills | ForEach-Object { $man = ''; if ($_.autopay -eq $false) { $man = ' · pay manually' }
          @{ type = 'money'; text = ((([string]$_.name) -split ' — ')[0] + ' · ' + (Nice-Day ([string]$_.due_date)) + $man); amount = (Format-Money $_.amount $cur) } })
      if (-not $brows.Count) { $brows = @(@{ type = 'empty'; text = 'No bills in the next 30 days.' }) }
      $sections += @{ head = 'Bills · next 30 days'; rows = $brows }
      $per = @{ monthly = 1.0; yearly = (1.0 / 12); weekly = (52.0 / 12); quarterly = (1.0 / 3) }; $mo = 0.0
      foreach ($s in (As-Array $ctx.money.subscriptions)) { if ($s.status -ne 'cancelled' -and $null -ne $s.amount -and $per.ContainsKey([string]$s.frequency)) { $mo += [double]$s.amount * $per[[string]$s.frequency] } }
      $sections += @{ head = ''; rows = @(@{ type = 'money'; text = 'Subscriptions per month'; amount = (Format-Money $mo $cur) }) }
    }
    $count = ('{0} to place' -f $list.Count)
  }
  return @{ key = $key; title = $title; count = $count; sections = $sections }
}
function Format-Money($n, [string]$cur) {
  if ($null -eq $n) { return '—' }
  $sym = @{ GBP = '£'; USD = '$'; EUR = '€'; AUD = 'A$'; CAD = 'C$'; NZD = 'NZ$' }[$cur]; if (-not $sym) { $sym = $cur + ' ' }
  return ($sym + ('{0:N2}' -f [double]$n))
}
