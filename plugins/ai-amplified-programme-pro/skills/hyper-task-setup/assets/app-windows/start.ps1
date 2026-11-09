# Starts Hyper Task and makes it start at login. Run by "Start Hyper Task.cmd".
$ErrorActionPreference = 'Stop'
$Dir = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
# Files downloaded from the internet are marked as such; clear the mark so Windows lets them run.
Get-ChildItem -LiteralPath $Dir -Recurse -File -Include *.ps1, *.cmd, *.html | Unblock-File -ErrorAction SilentlyContinue
# Stop a copy that is already running.
Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" |
  Where-Object { $_.CommandLine -and $_.CommandLine -like '*\app\hypertask.ps1*' } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
Start-Sleep -Milliseconds 600
$ps = Join-Path $env:WINDIR 'System32\WindowsPowerShell\v1.0\powershell.exe'
$app = Join-Path $Dir 'app\hypertask.ps1'
$argLine = '-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "' + $app + '" "' + $Dir + '"'
$ws = New-Object -ComObject WScript.Shell
$lnk = $ws.CreateShortcut((Join-Path ([Environment]::GetFolderPath('Startup')) 'Hyper Task.lnk'))
$lnk.TargetPath = $ps; $lnk.Arguments = $argLine; $lnk.WorkingDirectory = $Dir
$lnk.WindowStyle = 7; $lnk.Description = 'Hyper Task'; $lnk.Save()
Start-Process -FilePath $ps -ArgumentList $argLine -WindowStyle Hidden
Write-Host ''
Write-Host '  Hyper Task is starting. Its icon appears in the system tray (bottom right),'
Write-Host '  and the rail opens on the right of your screen.'
Write-Host '  It will also start by itself whenever you sign in.'
Write-Host ''
