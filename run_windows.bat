@echo off
REM Start the BEACON website on Windows. First run sets up a virtual environment.
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Setting up the Python environment, this takes a minute the first time...
  py -m venv .venv || python -m venv .venv
  ".venv\Scripts\python.exe" -m pip install --upgrade pip >nul
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto :error
)
".venv\Scripts\python.exe" run.py %*
goto :eof
:error
echo Installation failed. Check your internet connection, pause OneDrive syncing, and try again.
pause
