@echo off
rem Double-click to stop Hyper Task and stop it starting at sign-in. Files are not touched.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0app\stop.ps1"
echo.
pause
