@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3.12 -m venv .venv
    if errorlevel 1 goto :pythonerror
)
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :error
".venv\Scripts\python.exe" run.py --open
if errorlevel 1 goto :error
exit /b 0
:pythonerror
echo Install 64-bit Python 3.12 for Windows, including the Python launcher.
:error
pause
exit /b 1
