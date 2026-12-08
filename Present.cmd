@echo off
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (
  python present.py
) else (
  py -3 present.py
)
if errorlevel 1 pause
