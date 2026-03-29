@echo off
echo Starting YouTube Data Weaver Portable...
echo This will set up a local Python environment on the first run.
powershell -ExecutionPolicy Bypass -File "%~dp0start_portable.ps1"
pause
