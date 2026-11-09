@echo off
rem Double-click to start Hyper Task. It also starts by itself whenever you sign in.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0app\start.ps1"
echo.
pause
