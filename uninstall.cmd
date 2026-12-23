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
if not "%rc%"=="0" echo Check Python 3.10+ and the README if setup failed.
pause
exit /b %rc%