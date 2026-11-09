# The Windows rail: a slim strip pinned to the right edge of the screen, always on top, with no
# window frame, plus the small panel that slides out beside it. Drawn with Windows Forms (built in).
# Loaded by hypertask.ps1; uses its helpers (Handle-Message, Open-Dashboard, Get-RailContext ...).

function Px([double]$n) { return [int][Math]::Round($n * $script:Scale) }
function Col([string]$hex) { return [System.Drawing.ColorTranslator]::FromHtml($hex) }
# Colours follow Windows light or dark mode (Settings > Personalisation > Colours), matching the Command
# Centre's glass look. Red (new urgent) and orange (important, not yet placed) are fixed in both.
$C = @{ urg = (Col '#E0452C'); urgLite = (Col '#F2806C'); orange = (Col '#E8792B'); amb = (Col '#C99434'); sage = (Col '#5E8A6A') }
$script:DarkOn = $null
# The Command Centre's sun/moon toggle saves the person's choice to app\.theme ('light', 'dark', or empty =
# follow Windows), so the rail matches the dashboard.
# The dashboard gets the same two values with its data (Theme-Choice, Sys-Theme in hypertask.ps1), so both always agree.
function Is-Dark { $t = Theme-Choice; if ($t) { return ($t -eq 'dark') }; return ((Sys-Theme) -eq 'dark') }
function Update-Theme {
  $d = Is-Dark; if ($d -eq $script:DarkOn) { return $false }; $script:DarkOn = $d
  if ($d) { $C.rail = Col '#1A2038'; $C.surf = Col '#161C33'; $C.line = Col '#2A314A'; $C.ink = Col '#F1F3F6'; $C.mut = Col '#A3A9BA'
            $C.glyph = Col '#F1F3F6'; $C.lens = Col '#2E3654'; $C.hover = [System.Drawing.Color]::FromArgb(22, 255, 255, 255)
            $C.sep = [System.Drawing.Color]::FromArgb(34, 255, 255, 255); $C.badge = Col '#F1F3F6'; $C.badgeFg = Col '#0B132B'; $C.chip = Col '#222944' }
  else    { $C.rail = Col '#F3F4F8'; $C.surf = Col '#FBFBFD'; $C.line = Col '#E3E6EE'; $C.ink = Col '#0B132B'; $C.mut = Col '#5D6476'
            $C.glyph = Col '#0B132B'; $C.lens = Col '#FFFFFF'; $C.hover = [System.Drawing.Color]::FromArgb(16, 11, 19, 43)
            $C.sep = [System.Drawing.Color]::FromArgb(26, 11, 19, 43); $C.badge = Col '#0B132B'; $C.badgeFg = Col '#FFFFFF'; $C.chip = Col '#EEF0F5' }
  return $true
}
$null = Update-Theme
function Round-Path([System.Drawing.Rectangle]$r, [int]$rad) {
  $p = New-Object System.Drawing.Drawing2D.GraphicsPath; $d = [Math]::Min($rad * 2, [Math]::Min($r.Width, $r.Height))
  $p.AddArc($r.X, $r.Y, $d, $d, 180, 90); $p.AddArc($r.Right - $d, $r.Y, $d, $d, 270, 90)
  $p.AddArc($r.Right - $d, $r.Bottom - $d, $d, $d, 0, 90); $p.AddArc($r.X, $r.Bottom - $d, $d, $d, 90, 90); $p.CloseFigure(); return $p }

# Rail icons: the Mac rail's 24x24 line icons as SVG path data (generated from app-mac/rail.html, so the
# two rails match), drawn with a pen. Earlier versions used an icon font, which some PCs never drew.
Add-Type -TypeDefinition @'
// Rail icons for Windows: the same 24x24 line icons the Mac rail uses (SVG path data), turned into
// cubic Bezier figures so they can be drawn with a pen. No icon font needed.
public static class HyperTaskSvg {
  // Each figure: [closed(0|1), x0, y0, then c1x c1y c2x c2y x y per segment]
  public static System.Collections.Generic.List<float[]> Parse(string d) {
    var figs = new System.Collections.Generic.List<float[]>();
    var cur = new System.Collections.Generic.List<float>();
    var ci = System.Globalization.CultureInfo.InvariantCulture;
    int i = 0, n = d.Length; char cmd = ' ';
    float x = 0, y = 0, sx = 0, sy = 0, lcx = 0, lcy = 0; char last = ' ';
    System.Func<bool> more = () => { while (i < n && (d[i] == ' ' || d[i] == ',' || d[i] == '\n' || d[i] == '\t')) i++; return i < n && (char.IsDigit(d[i]) || d[i] == '-' || d[i] == '.' || d[i] == '+'); };
    System.Func<float> num = () => {
      more(); int s = i; if (i < n && (d[i] == '-' || d[i] == '+')) i++;
      bool dot = false; while (i < n && (char.IsDigit(d[i]) || (d[i] == '.' && !dot))) { if (d[i] == '.') dot = true; i++; }
      if (i < n && (d[i] == 'e' || d[i] == 'E')) { i++; if (i < n && (d[i] == '-' || d[i] == '+')) i++; while (i < n && char.IsDigit(d[i])) i++; }
      return float.Parse(d.Substring(s, i - s), ci); };
    System.Func<float> flag = () => { more(); char c = d[i++]; return c == '1' ? 1 : 0; };
    System.Action flush = () => { if (cur.Count > 3) figs.Add(cur.ToArray()); cur = new System.Collections.Generic.List<float>(); };
    System.Action<float, float> start = (px, py) => { flush(); cur.Add(0); cur.Add(px); cur.Add(py); };
    System.Action<float, float, float, float, float, float> curve = (a, b, c, e, f, g) => {
      if (cur.Count == 0) { cur.Add(0); cur.Add(x); cur.Add(y); }
      cur.Add(a); cur.Add(b); cur.Add(c); cur.Add(e); cur.Add(f); cur.Add(g); };
    System.Action<float, float> line = (px, py) => curve(x + (px - x) / 3f, y + (py - y) / 3f, x + 2f * (px - x) / 3f, y + 2f * (py - y) / 3f, px, py);
    while (true) {
      while (i < n && (d[i] == ' ' || d[i] == ',' || d[i] == '\n' || d[i] == '\t')) i++;
      if (i >= n) break;
      if (char.IsLetter(d[i]) && d[i] != 'e' && d[i] != 'E') cmd = d[i++];
      else if (cmd == 'M') cmd = 'L'; else if (cmd == 'm') cmd = 'l';
      bool rel = char.IsLower(cmd); float ox = rel ? x : 0, oy = rel ? y : 0;
      switch (char.ToUpper(cmd)) {
        case 'M': { float px = num() + ox, py = num() + oy; start(px, py); x = sx = px; y = sy = py; break; }
        case 'L': { float px = num() + ox, py = num() + oy; line(px, py); x = px; y = py; break; }
        case 'H': { float px = num() + ox; line(px, y); x = px; break; }
        case 'V': { float py = num() + oy; line(x, py); y = py; break; }
        case 'C': { float a = num() + ox, b = num() + oy, c = num() + ox, e = num() + oy, f = num() + ox, g = num() + oy;
          curve(a, b, c, e, f, g); lcx = c; lcy = e; x = f; y = g; break; }
        case 'S': { float a = x, b = y; char lu = char.ToUpper(last); if (lu == 'C' || lu == 'S') { a = 2 * x - lcx; b = 2 * y - lcy; }
          float c = num() + ox, e = num() + oy, f = num() + ox, g = num() + oy; curve(a, b, c, e, f, g); lcx = c; lcy = e; x = f; y = g; break; }
        case 'A': { float rx = num(), ry = num(), rot = num(), la = flag(), sw = flag(), px = num() + ox, py = num() + oy;
          Arc(x, y, rx, ry, rot, la != 0, sw != 0, px, py, curve); x = px; y = py; break; }
        case 'Z': { if (cur.Count > 0) { if (x != sx || y != sy) line(sx, sy); cur[0] = 1; } x = sx; y = sy; flush(); break; }
        default: i++; break;
      }
      last = cmd;
    }
    flush();
    return figs;
  }
  static void Arc(float x1, float y1, float rx, float ry, float rotDeg, bool large, bool sweep, float x2, float y2,
                  System.Action<float, float, float, float, float, float> curve) {
    if (rx == 0 || ry == 0 || (x1 == x2 && y1 == y2)) { curve(x1, y1, x2, y2, x2, y2); return; }
    double phi = rotDeg * System.Math.PI / 180, cs = System.Math.Cos(phi), sn = System.Math.Sin(phi);
    double dx = (x1 - x2) / 2.0, dy = (y1 - y2) / 2.0, x1p = cs * dx + sn * dy, y1p = -sn * dx + cs * dy;
    double arx = System.Math.Abs(rx), ary = System.Math.Abs(ry), lam = (x1p * x1p) / (arx * arx) + (y1p * y1p) / (ary * ary);
    if (lam > 1) { arx *= System.Math.Sqrt(lam); ary *= System.Math.Sqrt(lam); }
    double num = arx * arx * ary * ary - arx * arx * y1p * y1p - ary * ary * x1p * x1p, den = arx * arx * y1p * y1p + ary * ary * x1p * x1p;
    double co = System.Math.Sqrt(System.Math.Max(0, num / den)); if (large == sweep) co = -co;
    double cxp = co * arx * y1p / ary, cyp = -co * ary * x1p / arx;
    double cx = cs * cxp - sn * cyp + (x1 + x2) / 2.0, cy = sn * cxp + cs * cyp + (y1 + y2) / 2.0;
    double t1 = System.Math.Atan2((y1p - cyp) / ary, (x1p - cxp) / arx), t2 = System.Math.Atan2((-y1p - cyp) / ary, (-x1p - cxp) / arx);
    double dt = t2 - t1;
    if (sweep && dt < 0) dt += 2 * System.Math.PI; else if (!sweep && dt > 0) dt -= 2 * System.Math.PI;
    int segs = (int)System.Math.Ceiling(System.Math.Abs(dt) / (System.Math.PI / 2) - 1e-6); if (segs < 1) segs = 1;
    double step = dt / segs, k = 4.0 / 3.0 * System.Math.Tan(step / 4);
    for (int s = 0; s < segs; s++) {
      double a = t1 + s * step, b = a + step, ca = System.Math.Cos(a), sa = System.Math.Sin(a), cb = System.Math.Cos(b), sb = System.Math.Sin(b);
      double e1x = ca - k * sa, e1y = sa + k * ca, e2x = cb + k * sb, e2y = sb - k * cb;
      System.Func<double, double, float> X = (u, v) => (float)(cx + cs * arx * u - sn * ary * v);
      System.Func<double, double, float> Y = (u, v) => (float)(cy + sn * arx * u + cs * ary * v);
      curve(X(e1x, e1y), Y(e1x, e1y), X(e2x, e2y), Y(e2x, e2y), X(cb, sb), Y(cb, sb));
    }
  }
}
'@
$ICONS = @{
  sun = 'M8 12a4 4 0 1 0 8 0a4 4 0 1 0 -8 0z M12 2.5v2M12 19.5v2M2.5 12h2M19.5 12h2M5.3 5.3l1.4 1.4M17.3 17.3l1.4 1.4M5.3 18.7l1.4-1.4M17.3 6.7l1.4-1.4'
  work = 'M5 7H19A2 2 0 0 1 21 9V18A2 2 0 0 1 19 20H5A2 2 0 0 1 3 18V9A2 2 0 0 1 5 7z M9 7V5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2M3 12.5h18'
  bulb = 'M9 18h6M10 21h4M12 3a6 6 0 0 0-3.6 10.8c.7.6 1.1 1.3 1.1 2.2h5c0-.9.4-1.6 1.1-2.2A6 6 0 0 0 12 3z'
  money = 'M3 12a9 9 0 1 0 18 0a9 9 0 1 0 -18 0z M14.5 8.3a2.4 2.4 0 0 0-4.3 1.5c0 1.3.6 2.5.6 3.7 0 1-.5 1.8-1.3 2.5h5.8M9 12.3h4.3'
  home = 'M3.5 11 12 4l8.5 7M5.5 9.5V20h13V9.5M10 20v-5h4v5'
  ball = 'M3 12a9 9 0 1 0 18 0a9 9 0 1 0 -18 0z M12 3v18M3 12h18M6 5.2c2.6 2 3.8 4.3 3.8 6.8s-1.2 4.8-3.8 6.8M18 5.2c-2.6 2-3.8 4.3-3.8 6.8s1.2 4.8 3.8 6.8'
  drafts = 'M5 5.5H19A2 2 0 0 1 21 7.5V16.5A2 2 0 0 1 19 18.5H5A2 2 0 0 1 3 16.5V7.5A2 2 0 0 1 5 5.5z M3.5 7 l8.5 6 8.5-6'
  dash = 'M5.5 4H9.5A1.5 1.5 0 0 1 11 5.5V9.5A1.5 1.5 0 0 1 9.5 11H5.5A1.5 1.5 0 0 1 4 9.5V5.5A1.5 1.5 0 0 1 5.5 4z M14.5 4H18.5A1.5 1.5 0 0 1 20 5.5V9.5A1.5 1.5 0 0 1 18.5 11H14.5A1.5 1.5 0 0 1 13 9.5V5.5A1.5 1.5 0 0 1 14.5 4z M5.5 13H9.5A1.5 1.5 0 0 1 11 14.5V18.5A1.5 1.5 0 0 1 9.5 20H5.5A1.5 1.5 0 0 1 4 18.5V14.5A1.5 1.5 0 0 1 5.5 13z M14.5 13H18.5A1.5 1.5 0 0 1 20 14.5V18.5A1.5 1.5 0 0 1 18.5 20H14.5A1.5 1.5 0 0 1 13 18.5V14.5A1.5 1.5 0 0 1 14.5 13z'
  family = 'M6 6.5a2.5 2.5 0 1 0 5 0a2.5 2.5 0 1 0 -5 0z M14.5 9a2 2 0 1 0 4 0a2 2 0 1 0 -4 0z M4 20v-5.5a4.5 4.5 0 0 1 9 0V20M13.5 20v-3.5a3 3 0 0 1 6 0V20'
  travel = 'M10.5 13.5 3 11l1.5-1.5 7.5 1L16.5 6a2 2 0 0 1 3 3L15 13.5l1 7.5-1.5 1.5-2.5-7.5-3.5 3.5V21l-1.5 1-1-3-3-1 1-1.5h2.5z'
  health = 'M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.3 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10z'
  study = 'M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5zM4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5'
  contacts = 'M6.5 4H17.5A3 3 0 0 1 20.5 7V17A3 3 0 0 1 17.5 20H6.5A3 3 0 0 1 3.5 17V7A3 3 0 0 1 6.5 4z M7.7 10.5a2.3 2.3 0 1 0 4.6 0a2.3 2.3 0 1 0 -4.6 0z M6.5 16.5c.6-1.9 1.9-2.9 3.5-2.9s2.9 1 3.5 2.9M15.5 9.5h2.5M15.5 13h2.5'
  star = 'M12 3 l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1-4.4-4.3 6.1-.9z'
  leaf = 'M5 19c0-8 5-13 15-14-1 10-6 15-14 15M5 19l7-7'
}
$script:IconCache = @{}
# The icon as a GraphicsPath, sized to $size px and placed at ($x, $y).
function Icon-Path([string]$name, [float]$x, [float]$y, [float]$size) {
  $d = $ICONS[$name]; if (-not $d) { $d = $ICONS.star }
  if (-not $script:IconCache.ContainsKey($d)) { $script:IconCache[$d] = [HyperTaskSvg]::Parse($d) }
  $k = $size / 24.0; $p = New-Object System.Drawing.Drawing2D.GraphicsPath
  foreach ($f in $script:IconCache[$d]) {
    $p.StartFigure(); $px = $x + $f[1] * $k; $py = $y + $f[2] * $k
    for ($i = 3; $i + 5 -lt $f.Length + 1; $i += 6) {
      $ex = $x + $f[$i + 4] * $k; $ey = $y + $f[$i + 5] * $k
      $p.AddBezier([float]$px, [float]$py, [float]($x + $f[$i] * $k), [float]($y + $f[$i + 1] * $k), [float]($x + $f[$i + 2] * $k), [float]($y + $f[$i + 3] * $k), [float]$ex, [float]$ey)
      $px = $ex; $py = $ey }
    if ($f[0] -eq 1) { $p.CloseFigure() } }
  return $p
}
function Draw-Icon($g, [string]$name, [System.Drawing.Rectangle]$r, [System.Drawing.Color]$col) {
  $s = Px 20; $x = $r.X + ($r.Width - $s) / 2.0; $y = $r.Y + ($r.Height - $s) / 2.0
  $pen = New-Object System.Drawing.Pen $col, ([float](1.7 * $s / 24.0))
  $pen.StartCap = 'Round'; $pen.EndCap = 'Round'; $pen.LineJoin = 'Round'
  $path = Icon-Path $name $x $y $s; $g.DrawPath($pen, $path); $path.Dispose(); $pen.Dispose()
}

# The Tuitiv mark (64 px PNG), drawn on a dark tile at the top of every rail.
$MarkB64 = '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'
$script:MarkStream = New-Object System.IO.MemoryStream (, [Convert]::FromBase64String($MarkB64))
$script:MarkImg = [System.Drawing.Image]::FromStream($script:MarkStream)
$script:RailBg = $C.rail; $script:Glyph = $C.glyph
$script:RailItems = @(); $script:RailRects = @(); $script:HoverKey = ''; $script:OpenKey = ''
$script:FlyClosedAt = [datetime]::MinValue; $script:FlyClosedKey = ''; $script:Undo = $null

function Currency-Symbol { $m = Read-Json 'money.json'; $c = 'GBP'; if ($m -and $m.currency) { $c = [string]$m.currency }
  $s = @{ GBP = '£'; USD = '$'; EUR = '€'; AUD = '$'; CAD = '$'; NZD = '$' }[$c]; if ($s) { return $s } return '£' }

function Layout-Rail {
  $themeChanged = Update-Theme
  $ctx = Get-RailContext; $script:RailItems = Get-RailItems $ctx; $script:RailAccent = $C.ink
  $script:RailBg = $C.rail; $script:Glyph = $C.glyph
  if ($script:Rail.BackColor -ne $script:RailBg) { $script:Rail.BackColor = $script:RailBg }
  if ($themeChanged -and $script:Fly) { $script:Fly.BackColor = $C.surf; if ($script:Fly.Visible) { Build-Flyout } }
  $y = Px 10; $rects = @(); $tile = Px 42; $tx = [int](($script:RailW - $tile) / 2)
  foreach ($it in $script:RailItems) {
    if ($it.key -eq '-') { $rects += @{ key = '-'; r = (New-Object System.Drawing.Rectangle (Px 16), ($y), ($script:RailW - (Px 32)), 1) }; $y += Px 9; continue }
    $rects += @{ key = $it.key; item = $it; r = (New-Object System.Drawing.Rectangle $tx, $y, $tile, $tile) }; $y += $tile + (Px 7)
  }
  $script:RailRects = $rects
  $h = $y - (Px 7) + (Px 10)
  if ($script:Rail.Height -ne $h -or $themeChanged) {
    $script:Rail.Height = $h
    Place-Rail
    $script:Rail.Region = New-Object System.Drawing.Region (Round-Path (New-Object System.Drawing.Rectangle 0, 0, $script:RailW, $h) (Px 26))
  }
  $script:Rail.Invalidate()
}

# ---------------- which screen, and where on it ----------------
# The rail sits on one screen: the one picked with "Move rail to next screen" (saved in app\.railscreen),
# or the main display when none was picked or that screen isn't connected. Its height on the screen is kept
# as a share of the screen (app\.railpos), so it lands in the same place on a screen with another resolution.
# Plugging in or removing a monitor, docking, or changing a resolution moves Windows' screens around, so the
# rail checks the screen layout every tick and re-pins itself to the right edge when it changes.
$script:ScreensSig = ''
function Screens-Sig { return ((@([System.Windows.Forms.Screen]::AllScreens) | ForEach-Object { $_.DeviceName + '=' + $_.Bounds.ToString() + '/' + $_.WorkingArea.ToString() + '/' + $_.Primary }) -join ';') }
function Screens-Sorted { return @([System.Windows.Forms.Screen]::AllScreens | Sort-Object { $_.Bounds.X }, { $_.Bounds.Y }) }
function Rail-Screen {
  $want = ''; try { $want = ([string](Read-Text (Join-Path $AppDir '.railscreen'))).Trim() } catch {}
  if ($want) { foreach ($sc in [System.Windows.Forms.Screen]::AllScreens) { if ($sc.DeviceName -eq $want) { return $sc } } }
  return [System.Windows.Forms.Screen]::PrimaryScreen
}
function Place-Rail {
  if (-not $script:Rail) { return }
  $h = $script:Rail.Height; $wa = (Rail-Screen).WorkingArea
  $top = $wa.Top + [int](($wa.Height - $h) / 2)
  $rp = Join-Path $AppDir '.railpos'
  if (Test-Path -LiteralPath $rp) {
    $t = ([string](Read-Text $rp)).Trim(); $fv = 0.0; $iv = 0
    if ($t.StartsWith('f') -and [double]::TryParse($t.Substring(1), [Globalization.NumberStyles]::Float, [Globalization.CultureInfo]::InvariantCulture, [ref]$fv)) {
      $top = $wa.Top + [int](($wa.Height - $h) * [Math]::Max(0.0, [Math]::Min(1.0, $fv))) }
    elseif ([int]::TryParse($t, [ref]$iv)) { $top = $iv }                    # older versions saved pixels
  }
  $top = [Math]::Max($wa.Top, [Math]::Min($top, $wa.Bottom - $h))
  # A capsule rounded at every corner, flush against the screen edge.
  $script:Rail.Location = New-Object System.Drawing.Point ($wa.Right - $script:RailW), $top
  $script:ScreensSig = Screens-Sig
  if ($script:Fly -and $script:Fly.Visible) { Place-Flyout }
}
function Save-RailPos {
  $wa = (Rail-Screen).WorkingArea; $span = [Math]::Max(1, $wa.Height - $script:Rail.Height)
  $f = [Math]::Max(0.0, [Math]::Min(1.0, ($script:Rail.Top - $wa.Top) / [double]$span))
  Write-TextAtomic (Join-Path $AppDir '.railpos') ('f' + $f.ToString('0.0000', [Globalization.CultureInfo]::InvariantCulture))
}
function Check-Screens { if ($script:Rail -and (Screens-Sig) -ne $script:ScreensSig) { Log 'screens changed: pinning the rail again'; Place-Rail } }
function Move-RailToNextScreen {
  $all = Screens-Sorted
  if ($all.Count -lt 2) { Notify 'Rail' 'Only one screen is connected.'; return }
  $cur = (Rail-Screen).DeviceName; $i = 0
  for ($j = 0; $j -lt $all.Count; $j++) { if ($all[$j].DeviceName -eq $cur) { $i = $j } }
  $next = $all[($i + 1) % $all.Count]
  Write-TextAtomic (Join-Path $AppDir '.railscreen') $next.DeviceName
  Hide-Flyout; Place-Rail; if (-not $script:Rail.Visible) { $script:Rail.Show() }
}
function Use-MainScreen { Write-TextAtomic (Join-Path $AppDir '.railscreen') ''; Hide-Flyout; Place-Rail; if (-not $script:Rail.Visible) { $script:Rail.Show() } }

function Paint-Rail($g) {
  $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
  $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
  $tf = New-Object System.Drawing.Font 'Segoe UI Semibold', 11.5, ([System.Drawing.FontStyle]::Regular), ([System.Drawing.GraphicsUnit]::Point)
  $bf = New-Object System.Drawing.Font 'Segoe UI Semibold', 7, ([System.Drawing.FontStyle]::Regular), ([System.Drawing.GraphicsUnit]::Point)
  $tff = [System.Windows.Forms.TextFormatFlags]'HorizontalCenter,VerticalCenter,SingleLine,NoPadding'
  foreach ($x in $script:RailRects) { try {
    $r = $x.r
    if ($x.key -eq '-') { $g.FillRectangle((New-Object System.Drawing.SolidBrush $C.sep), $r); continue }
    $it = $x.item; $bg = $null
    if ($it.key -eq 'brand') {
      $p = Round-Path $r (Px 15)                                  # same rounding as the Mac tile (15 px on 42)
      $tile = '#0B132B'; if ($script:HoverKey -eq 'brand') { $tile = '#121A33' }
      $g.FillPath((New-Object System.Drawing.SolidBrush (Col $tile)), $p)
      $g.DrawPath((New-Object System.Drawing.Pen ([System.Drawing.Color]::FromArgb(30, 255, 255, 255))), $p)
      $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
      $m = Px 24; $g.DrawImage($script:MarkImg, ($r.X + [int](($r.Width - $m) / 2)), ($r.Y + [int](($r.Height - $m) / 2)), $m, $m)
      continue }
    if ($it.off) {
      Draw-Icon $g ([string]$it.icon) $r ([System.Drawing.Color]::FromArgb(90, $script:Glyph))
      continue }
    $onTile = $false
    if ($it.level -eq 'red') { $bg = $C.urg; if ($script:BlinkOn) { $bg = $C.urgLite } } elseif ($it.level -eq 'amber') { $bg = $C.orange }
    elseif ($script:OpenKey -eq $it.key) { $bg = $C.lens; $onTile = $true }
    elseif ($script:HoverKey -eq $it.key) { $bg = $C.hover }
    if ($bg) { $g.FillPath((New-Object System.Drawing.SolidBrush $bg), (Round-Path $r (Px 15)))
      if ($onTile) { $g.DrawPath((New-Object System.Drawing.Pen $C.line), (Round-Path $r (Px 15))) } }
    $fg = $script:Glyph; if ($bg -and $bg -ne $C.hover -and -not $onTile) { $fg = [System.Drawing.Color]::White }
    if (-not $bg -or $onTile -or $bg -eq $C.hover) { $fg = [System.Drawing.Color]::FromArgb(209, $fg) }   # 82% like the Mac
    $cur = ''; if ($it.icon -eq 'money') { $cur = Currency-Symbol }
    if ($cur -and $cur -ne [string][char]0x00A3) { [System.Windows.Forms.TextRenderer]::DrawText($g, $cur, $tf, $r, $fg, $tff) }   # $ or EUR: the symbol itself
    else { Draw-Icon $g ([string]$it.icon) $r $fg }
    if ($it.count -gt 0) {
      $d = Px 16; $br = New-Object System.Drawing.Rectangle ($r.Right - $d + (Px 4)), ($r.Y - (Px 4)), $d, $d
      $bb = $C.badge; $bt = $C.badgeFg; if ($it.level -eq 'red' -or $it.level -eq 'amber') { $bb = [System.Drawing.Color]::White; $bt = $C.urg }
      $g.FillEllipse((New-Object System.Drawing.SolidBrush $bb), $br)
      [System.Windows.Forms.TextRenderer]::DrawText($g, [string]$it.count, $bf, $br, $bt, $tff)
    }
  } catch { if (-not $script:PaintWarned) { $script:PaintWarned = $true; Log ('rail paint: ' + $_.Exception.Message) } } }
}
function Rail-HitKey($pt) { foreach ($x in $script:RailRects) { if ($x.key -ne '-' -and $x.r.Contains($pt)) { return $x.key } } return '' }

function New-Rail {
  $f = New-Object System.Windows.Forms.Form
  $f.FormBorderStyle = 'None'; $f.ShowInTaskbar = $false; $f.TopMost = $true; $f.StartPosition = 'Manual'
  $f.ControlBox = $false; $f.MinimizeBox = $false; $f.MaximizeBox = $false; $f.MinimumSize = New-Object System.Drawing.Size 1, 1
  # Windows can refuse a window narrower than its minimum (about 130px, more at high DPI) and widen it,
  # so the rail's shape and position use the intended width, never the form's actual width.
  $script:RailW = Px 60
  $f.BackColor = $C.rail; $f.Width = $script:RailW; $f.Height = 10; $f.Text = 'Hyper Task rail'
  $dbl = [System.Windows.Forms.Control].GetProperty('DoubleBuffered', [System.Reflection.BindingFlags]'NonPublic,Instance'); $dbl.SetValue($f, $true, $null)
  $script:Tip = New-Object System.Windows.Forms.ToolTip
  $f.add_Paint({ param($s, $e) Paint-Rail $e.Graphics })
  $f.add_MouseMove({ param($s, $e)
    if ($script:Drag) {
      $dy = [System.Windows.Forms.Cursor]::Position.Y - $script:Drag.y0
      if ([Math]::Abs($dy) -gt (Px 4)) { $script:Drag.moved = $true }
      if ($script:Drag.moved) { $wa = (Rail-Screen).WorkingArea
        $script:Rail.Top = [Math]::Max($wa.Top, [Math]::Min($script:Drag.top0 + $dy, $wa.Bottom - $script:Rail.Height)) }
      return }
    $k = Rail-HitKey $e.Location
    if ($k -ne $script:HoverKey) { $script:HoverKey = $k; $script:Rail.Invalidate()
      $it = $script:RailItems | Where-Object { $_.key -eq $k } | Select-Object -First 1
      if ($it) { $t = [string]$it.label; if ($it.count) { $t += (' · ' + $it.count) }; $script:Tip.SetToolTip($script:Rail, $t) } else { $script:Tip.SetToolTip($script:Rail, '') } } })
  $f.add_MouseLeave({ $script:HoverKey = ''; $script:Rail.Invalidate() })
  $f.add_MouseDown({ param($s, $e) if ($e.Button -eq 'Left') { $script:Drag = @{ y0 = [System.Windows.Forms.Cursor]::Position.Y; top0 = $script:Rail.Top; moved = $false; key = (Rail-HitKey $e.Location) } } })
  $f.add_MouseUp({ param($s, $e)
    if ($e.Button -eq 'Right') { $script:Tray.ContextMenuStrip.Show([System.Windows.Forms.Cursor]::Position); return }
    $d = $script:Drag; $script:Drag = $null; if (-not $d) { return }
    if ($d.moved) { Save-RailPos; if ($script:Fly.Visible) { Place-Flyout }; return }
    Rail-Click $d.key })
  $script:Rail = $f
  $null = $f.Handle; [HyperTaskWin]::ToolWin($f.Handle, $true)   # no Alt+Tab entry, doesn't steal focus
  Layout-Rail
}
function Rail-Click([string]$k) {
  if (-not $k) { return }
  if ($k -eq 'brand' -or $k -eq 'dash') { Hide-Flyout; Open-Dashboard 'tasks'; return }
  if ($k -eq 'crm') { $it = $script:RailItems | Where-Object { $_.key -eq 'crm' } | Select-Object -First 1
    if (-not $it -or $it.off) { Notify 'People' 'Say "set up people context" to Claude to switch on People.'; return } }
  if ($script:Fly.Visible -and $script:OpenKey -eq $k) { Hide-Flyout; return }
  if ($script:FlyClosedKey -eq $k -and ((Get-Date) - $script:FlyClosedAt).TotalMilliseconds -lt 350) { return }
  $script:OpenKey = $k; Build-Flyout; Place-Flyout; $script:Fly.Show(); $script:Fly.Activate(); $script:Rail.Invalidate()
}

# ---------------- the pop-out panel ----------------
function New-Label([string]$text, [System.Drawing.Font]$font, $color, [int]$x, [int]$y, [int]$w) {
  $l = New-Object System.Windows.Forms.Label
  $l.Text = $text; $l.Font = $font; $l.ForeColor = $color; $l.BackColor = [System.Drawing.Color]::Transparent
  $l.AutoSize = $false; $l.UseMnemonic = $false
  $sz = [System.Windows.Forms.TextRenderer]::MeasureText($text, $font, (New-Object System.Drawing.Size $w, 10000), [System.Windows.Forms.TextFormatFlags]'WordBreak')
  $l.SetBounds($x, $y, $w, $sz.Height + 2)
  return $l
}
function New-Fly {
  $f = New-Object System.Windows.Forms.Form
  $f.FormBorderStyle = 'None'; $f.ShowInTaskbar = $false; $f.TopMost = $true; $f.StartPosition = 'Manual'
  $f.BackColor = $C.surf; $f.Width = Px 310; $f.Height = Px 200; $f.KeyPreview = $true
  $f.add_Deactivate({ if ($script:Fly.Visible) { Hide-Flyout } })
  $f.add_KeyDown({ param($s, $e) if ($e.KeyCode -eq 'Escape') { Hide-Flyout } })
  $script:Fly = $f
  $null = $f.Handle; [HyperTaskWin]::ToolWin($f.Handle, $false); [HyperTaskWin]::Round($f.Handle)
  $script:UndoTimer = New-Object System.Windows.Forms.Timer; $script:UndoTimer.Interval = 6000
  $script:UndoTimer.add_Tick({ $script:UndoTimer.Stop(); $script:Undo = $null; if ($script:Fly.Visible) { Build-Flyout } })
}
function Hide-Flyout { if ($script:Fly -and $script:Fly.Visible) { $script:Fly.Hide(); $script:FlyClosedAt = Get-Date; $script:FlyClosedKey = $script:OpenKey }; $script:OpenKey = ''; if ($script:Rail) { $script:Rail.Invalidate() } }
function Place-Flyout {
  $wa = [System.Windows.Forms.Screen]::FromControl($script:Rail).WorkingArea      # the screen the rail is on
  $x = $script:Rail.Left - $script:Fly.Width - (Px 10)
  $y = $script:Rail.Top + [int](($script:Rail.Height - $script:Fly.Height) / 2)
  $y = [Math]::Max($wa.Top + (Px 6), [Math]::Min($y, $wa.Bottom - $script:Fly.Height - (Px 6)))
  $script:Fly.Location = New-Object System.Drawing.Point $x, $y
}
function Act($m) { Handle-Message ([pscustomobject]$m); $script:LastSig = ''; Check-Files; if ($script:Fly.Visible) { Build-Flyout } }
function Build-Flyout {
  $f = $script:Fly; $f.SuspendLayout(); $f.Controls.Clear()
  $pane = Get-Pane (Get-RailContext) $script:OpenKey
  # Opening a panel marks its urgent tasks as seen: the rail stops flashing and turns orange until they are placed.
  $new = @(); foreach ($sec in $pane.sections) { foreach ($row in $sec.rows) { if ($row.type -eq 'task' -and $row.unseen) { $new += $row.id } } }
  if ($new.Count) { foreach ($id in $new) { $script:SeenLocal[$id] = $true; Handle-Message ([pscustomobject]@{ t = 'patch'; id = $id; set = [pscustomobject]@{ seen = $true } }) }
    Layout-Rail }
  $W = $f.Width; $pad = Px 14; $inner = $W - 2 * $pad
  $fTitle = New-Object System.Drawing.Font 'Segoe UI Semibold', 11, ([System.Drawing.FontStyle]::Bold)
  $fBody = New-Object System.Drawing.Font 'Segoe UI', 9.5; $fBold = New-Object System.Drawing.Font 'Segoe UI Semibold', 9.5
  $fSmall = New-Object System.Drawing.Font 'Segoe UI', 8.5; $fSec = New-Object System.Drawing.Font 'Segoe UI', 7.5, ([System.Drawing.FontStyle]::Bold)
  $fHead = New-Object System.Drawing.Font 'Georgia', 11, ([System.Drawing.FontStyle]::Italic)
  $f.BackColor = $C.surf
  $hdr = New-Label $pane.title $fTitle $C.ink $pad (Px 12) (Px 170); $f.Controls.Add($hdr)
  $cnt = New-Label $pane.count $fSmall $C.mut ($pad + (Px 172)) (Px 16) (Px 80); $f.Controls.Add($cnt)
  $x = New-Label ([string][char]0x00D7) (New-Object System.Drawing.Font 'Segoe UI', 13) $C.mut ($W - (Px 34)) (Px 6) (Px 24)
  $x.Cursor = [System.Windows.Forms.Cursors]::Hand; $x.add_Click({ Hide-Flyout }); $f.Controls.Add($x)
  $body = New-Object System.Windows.Forms.Panel; $body.AutoScroll = $true; $body.BackColor = $C.surf
  $y = 0
  foreach ($sec in $pane.sections) {
    if ($sec.head) { $l = New-Label ($sec.head.ToUpper()) $fSec $C.mut 0 ($y + (Px 6)) $inner; $body.Controls.Add($l); $y = $l.Bottom + (Px 4) }
    foreach ($row in $sec.rows) {
      switch ($row.type) {
        'headline' { $l = New-Label $row.text $fHead $C.ink 0 $y $inner; $body.Controls.Add($l); $y = $l.Bottom + (Px 8) }
        'empty' { $l = New-Label $row.text $fSmall $C.mut 0 $y $inner; $body.Controls.Add($l); $y = $l.Bottom + (Px 6) }
        'line' { $l = New-Label $row.text $fSmall $C.mut 0 $y $inner; $body.Controls.Add($l); $y = $l.Bottom + (Px 3) }
        'event' { $t = New-Label $row.time $fBold $C.ink 0 $y (Px 52); $l = New-Label $row.text $fBody $C.ink (Px 54) $y ($inner - (Px 54))
                  $body.Controls.Add($t); $body.Controls.Add($l); $y = [Math]::Max($t.Bottom, $l.Bottom) + (Px 4) }
        'person' {
          $nm = New-Label $row.name $fBold $C.ink 0 $y ($inner - (Px 90)); $nm.Cursor = [System.Windows.Forms.Cursors]::Hand
          $nm.add_Click({ Hide-Flyout; Open-Dashboard 'people' }); $body.Controls.Add($nm)
          if ($row.status) { $sc = $C.orange; if ($row.level -eq 'red') { $sc = $C.urg }
            $st = New-Label $row.status $fSmall $sc ($inner - (Px 86)) $y (Px 84); $st.TextAlign = 'TopRight'; $body.Controls.Add($st) }
          $wl = New-Label $row.why $fSmall $C.mut 0 $nm.Bottom $inner; $body.Controls.Add($wl); $y = $wl.Bottom + (Px 8) }
        'money' { $a = New-Label $row.amount $fBold $C.ink ($inner - (Px 84)) $y (Px 84); $a.TextAlign = 'TopRight'
                  $l = New-Label $row.text $fSmall $C.ink 0 $y ($inner - (Px 88)); $body.Controls.Add($a); $body.Controls.Add($l); $y = [Math]::Max($a.Bottom, $l.Bottom) + (Px 4) }
        'task' {
          $cb = New-Label ([string][char]0x25CB) (New-Object System.Drawing.Font 'Segoe UI', 12) $C.mut 0 ($y - (Px 3)) (Px 22)
          $cb.Cursor = [System.Windows.Forms.Cursors]::Hand; $cb.Tag = @{ id = $row.id; title = $row.title; prev = $row.status }
          $cb.add_Click({ param($s, $e) $t = $s.Tag; $script:Undo = @{ kind = 'task'; id = $t.id; prev = $t.prev; text = ('Done: ' + $t.title) }; $script:UndoTimer.Stop(); $script:UndoTimer.Start()
                          Act @{ t = 'task'; id = $t.id; status = 'done' } })
          $dotCol = $C.sage; if ($row.level -eq 'red') { $dotCol = $C.urg } elseif ($row.level -eq 'amber') { $dotCol = $C.amb }
          $dot = New-Label ([string][char]0x25CF) $fSmall $dotCol (Px 22) ($y + (Px 1)) (Px 12)
          $tl = New-Label $row.title $fBold $C.ink (Px 34) $y ($inner - (Px 58))
          if ($row.link) { $tl.Cursor = [System.Windows.Forms.Cursors]::Hand; $tl.Tag = $row.link; $tl.add_Click({ param($s, $e) Handle-Message ([pscustomobject]@{ t = 'open'; url = $s.Tag }) }) }
          # Dismiss: no longer matters. Kept in the file and never counted as done (same as the dashboard's x).
          $dx = New-Label ([string][char]0x00D7) (New-Object System.Drawing.Font 'Segoe UI', 11) $C.mut ($inner - (Px 20)) ($y - (Px 3)) (Px 20)
          $dx.TextAlign = 'TopCenter'; $dx.Cursor = [System.Windows.Forms.Cursors]::Hand; $dx.Tag = @{ id = $row.id; title = $row.title; prev = $row.status }
          $script:Tip.SetToolTip($dx, 'Dismiss: no longer matters (kept in the file, never counted as done)')
          $dx.add_MouseEnter({ param($s, $e) $s.ForeColor = $C.ink }); $dx.add_MouseLeave({ param($s, $e) $s.ForeColor = $C.mut })
          $dx.add_Click({ param($s, $e) $t = $s.Tag; $script:Undo = @{ kind = 'task'; id = $t.id; prev = $t.prev; text = ('Dismissed: ' + $t.title) }; $script:UndoTimer.Stop(); $script:UndoTimer.Start()
                          Act @{ t = 'task'; id = $t.id; status = 'dismissed' } })
          $body.Controls.Add($cb); $body.Controls.Add($dot); $body.Controls.Add($tl); $body.Controls.Add($dx); $yy = $tl.Bottom
          if ($row.meta) { $ml = New-Label $row.meta $fSmall $C.mut (Px 34) $yy ($inner - (Px 34)); $body.Controls.Add($ml); $yy = $ml.Bottom }
          # Put it on the board: Today / This week / Later (same dates as the dashboard board); the task then leaves this list
          $bx = Px 34; $by = $yy + (Px 3)
          $places = @(@('Today', 'today', 0), @('This week', 'week', 1), @('Later', 'later', 8)); if (-not $row.canPlace) { $places = @(); $by = $yy - (Px 22) }
          foreach ($b in $places) {
            $btn = New-Object System.Windows.Forms.Button; $btn.Text = $b[0]; $btn.FlatStyle = 'Flat'; $btn.Font = $fSmall; $btn.AutoSize = $true
            $btn.AutoSizeMode = 'GrowAndShrink'; $btn.Padding = New-Object System.Windows.Forms.Padding (Px 4), 0, (Px 4), 0
            $on = ($row.bucket -eq $b[1]); $btn.FlatAppearance.BorderColor = $(if ($row.need) { $C.orange } else { $C.line })
            if ($on) { $btn.BackColor = $C.ink; $btn.ForeColor = $C.surf } else { $btn.BackColor = $C.chip; $btn.ForeColor = $C.mut }
            $btn.Location = New-Object System.Drawing.Point $bx, $by
            $btn.Tag = @{ id = $row.id; day = (Get-Date).Date.AddDays([int]$b[2]).ToString('yyyy-MM-dd'); label = $b[0]; prev = $row.workOn; title = $row.title }
            $btn.add_Click({ param($s, $e) $t = $s.Tag
              $script:Undo = @{ kind = 'place'; id = $t.id; prev = $t.prev; text = ('Moved to ' + $t.label + ': ' + $t.title) }; $script:UndoTimer.Stop(); $script:UndoTimer.Start()
              Act @{ t = 'patch'; id = $t.id; set = [pscustomobject]@{ work_on = $t.day } } })
            $body.Controls.Add($btn); $bx += $btn.PreferredSize.Width + (Px 4)
          }
          $y = $by + (Px 30)
        }
        'draft' {
          $tl = New-Label $row.subject $fBold $C.ink 0 $y $inner
          if ($row.link) { $tl.Cursor = [System.Windows.Forms.Cursors]::Hand; $tl.Tag = $row.link; $tl.add_Click({ param($s, $e) Handle-Message ([pscustomobject]@{ t = 'open'; url = $s.Tag }) }) }
          $to = New-Label ('To ' + $row.to) $fSmall $C.mut 0 $tl.Bottom $inner
          $body.Controls.Add($tl); $body.Controls.Add($to); $bx = 0; $by = $to.Bottom + (Px 4)
          foreach ($b in @(@('Copy', 'copy'), @('I sent it', 'sent'), @('Dismiss', 'dismissed'))) {
            $btn = New-Object System.Windows.Forms.Button; $btn.Text = $b[0]; $btn.FlatStyle = 'Flat'; $btn.Font = $fSmall
            $btn.FlatAppearance.BorderColor = $C.line; $btn.BackColor = $C.chip; $btn.ForeColor = $C.ink; $btn.AutoSize = $true
            $btn.Location = New-Object System.Drawing.Point $bx, $by; $btn.Tag = @{ id = $row.id; act = $b[1]; body = $row.body; subject = $row.subject }
            $btn.add_Click({ param($s, $e) $t = $s.Tag
              if ($t.act -eq 'copy') { [System.Windows.Forms.Clipboard]::SetText([string]$t.body); return }
              $script:Undo = @{ kind = 'draft'; id = $t.id; prev = 'waiting'; text = ($(if ($t.act -eq 'sent') { 'Marked as sent' } else { 'Dismissed' }) + ': ' + $t.subject) }
              $script:UndoTimer.Stop(); $script:UndoTimer.Start(); Act @{ t = 'draft'; id = $t.id; status = $t.act } })
            $body.Controls.Add($btn); $bx += $btn.PreferredSize.Width + (Px 6)
          }
          $y = $by + (Px 34)
        }
      }
    }
  }
  $top = Px 44; $foot = Px 46
  $maxBody = (Px 560) - $top - $foot; $bh = [Math]::Min([Math]::Max($y, (Px 30)), $maxBody)
  $body.SetBounds($pad, $top, $inner + (Px 6), $bh); $f.Controls.Add($body)
  $f.Height = $top + $bh + $foot
  $fy = $f.Height - $foot + (Px 10)
  if ($script:Undo) {
    $u = New-Label $script:Undo.text $fSmall $C.mut $pad ($fy + (Px 4)) (Px 150); $f.Controls.Add($u)
    $ul = New-Label 'Undo' $fBold $script:RailAccent ($pad + (Px 154)) ($fy + (Px 4)) (Px 40); $ul.Cursor = [System.Windows.Forms.Cursors]::Hand
    $ul.add_Click({ $u = $script:Undo; $script:Undo = $null; $script:UndoTimer.Stop()
      if ($u -and $u.kind -eq 'place') { Act @{ t = 'patch'; id = $u.id; set = [pscustomobject]@{ work_on = $u.prev } } }
      elseif ($u) { Act @{ t = $u.kind; id = $u.id; status = $u.prev } } })
    $f.Controls.Add($ul)
  }
  $fd = New-Object System.Windows.Forms.Button; $fd.Text = 'Open dashboard'; $fd.FlatStyle = 'Flat'; $fd.Font = $fBold
  $fd.BackColor = $C.ink; $fd.ForeColor = $C.surf; $fd.FlatAppearance.BorderSize = 0; $fd.AutoSize = $true
  $fd.Padding = New-Object System.Windows.Forms.Padding (Px 10), (Px 2), (Px 10), (Px 2)
  $fd.Location = New-Object System.Drawing.Point ($W - $pad - $fd.PreferredSize.Width), $fy
  $fd.add_Click({ $tab = 'tasks'; if ($script:OpenKey -eq 'crm') { $tab = 'people' }; Hide-Flyout; Open-Dashboard $tab }); $f.Controls.Add($fd)
  $f.ResumeLayout(); $f.Invalidate()
  if ($f.Visible) { Place-Flyout }
}
# Flash red items (unseen urgent tasks) by toggling their shade.
$script:BlinkOn = $false
$script:BlinkTimer = New-Object System.Windows.Forms.Timer; $script:BlinkTimer.Interval = 650
$script:BlinkTimer.add_Tick({ if (@($script:RailItems | Where-Object { $_.level -eq 'red' }).Count) { $script:BlinkOn = -not $script:BlinkOn; if ($script:Rail) { $script:Rail.Invalidate() } } elseif ($script:BlinkOn) { $script:BlinkOn = $false; if ($script:Rail) { $script:Rail.Invalidate() } } })
$script:BlinkTimer.Start()
function Refresh-Rail { if ($script:Rail) { Layout-Rail }; if ($script:Fly -and $script:Fly.Visible) { Build-Flyout } }
function Toggle-Rail { if ($script:Rail.Visible) { Hide-Flyout; $script:Rail.Hide() } else { $script:Rail.Show(); Layout-Rail; Place-Rail } }
