@echo off
rem Writes a snapshot of Hyper Task (security check, what the rail would show) to app\diagnose.txt. Changes nothing.
(echo Hyper Task diagnose %date% %time% & powershell -NoProfile -Command "$PSVersionTable.PSVersion.ToString()" & powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0app\hypertask.ps1" "%~dp0." -SelfTest) > "%~dp0app\diagnose.txt" 2>&1
type "%~dp0app\diagnose.txt"
echo.
pause
