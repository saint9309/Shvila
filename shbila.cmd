@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>&1
if errorlevel 1 (
  py -3 -I -B shbila.py %*
) else (
  python -I -B shbila.py %*
)
exit /b %errorlevel%
