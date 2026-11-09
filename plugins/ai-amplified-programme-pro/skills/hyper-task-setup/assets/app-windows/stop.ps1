# Stops Hyper Task and stops it starting at login. Your files are not touched.
Get-CimInstance Win32_Process -Filter "Name='powershell.exe'" |
  Where-Object { $_.CommandLine -and $_.CommandLine -like '*\app\hypertask.ps1*' } |
  ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue }
# Let the Update step replace the scripts (the app makes them read-only while it runs).
$Dir = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Get-ChildItem -LiteralPath $Dir -Recurse -File -Include *.ps1, *.cmd, *.html, MANIFEST.json -ErrorAction SilentlyContinue |
  Where-Object { $_.FullName -notlike '*\_backup*' } | ForEach-Object { try { $_.IsReadOnly = $false } catch { } }
$lnk = Join-Path ([Environment]::GetFolderPath('Startup')) 'Hyper Task.lnk'
if (Test-Path -LiteralPath $lnk) { Remove-Item -LiteralPath $lnk -Force }
Write-Host ''
Write-Host '  Hyper Task has stopped and will no longer start at sign-in.'
Write-Host '  Double-click "Start Hyper Task.cmd" to bring it back.'
Write-Host ''
