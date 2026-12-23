@echo off
setlocal
cd /d "%SystemRoot%\System32" || exit /b 1
where python.exe >nul 2>&1
if errorlevel 1 (
  py.exe -3 -I -B -X utf8 "%~dp0setup.py" uninstall
) else (
  python.exe -I -B -X utf8 "%~dp0setup.py" uninstall
)
set "rc=%errorlevel%"
if not "%rc%"=="0" echo See the message above. For missing Python install Python 3.10+ with Tcl/Tk and PATH: https://www.python.org/downloads/windows/
pause
exit /b %rc%