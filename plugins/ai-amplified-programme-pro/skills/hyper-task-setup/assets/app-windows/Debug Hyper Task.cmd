@echo off
rem Runs Hyper Task in a visible window so any start-up error shows on screen. Installed by Hyper Task setup.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0app\stop.ps1" >nul
echo Running Hyper Task in this window. Close it to stop, then double-click Start Hyper Task.
powershell -NoProfile -ExecutionPolicy Bypass -NoExit -File "%~dp0app\hypertask.ps1" "%~dp0."
