@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>&1
if errorlevel 1 (
  py -3 -I -B shvila.py %*
) else (
  python -I -B shvila.py %*
)
exit /b %errorlevel%
