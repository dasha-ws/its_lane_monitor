@echo off
rem Waits for tools\.shot files and saves screenshots of the "Поток" browser window to docs\img\.
cd /d "%~dp0.."
powershell -NoProfile -ExecutionPolicy Bypass -File "tools\screenshot_watcher.ps1"
