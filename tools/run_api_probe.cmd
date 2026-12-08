@echo off
rem Starts a throwaway app instance (port 8770, fresh data-test), probes the API, stops it.
rem Results: evidence\api\
cd /d "%~dp0.."
".venv\Scripts\python.exe" "tools\api_probe.py" --spawn
echo.
echo Done. Results are in evidence\api\
pause
