@echo off
setlocal DisableDelayedExpansion
cd /d "%~dp0"
set "MODE=v2"
if /i "%~1"=="m1" set "MODE=m1"
if not exist ".venv\Scripts\python.exe" goto install
".venv\Scripts\python.exe" smartscout_launcher.py check-deps >nul 2>&1
if not errorlevel 1 goto start_app
:install
call "%~dp0install.bat" --no-pause
if errorlevel 1 goto failure
:start_app
".venv\Scripts\python.exe" smartscout_launcher.py %MODE%
if errorlevel 1 goto failure
exit /b 0
:failure
echo No se pudo iniciar SmartScout. Revise los mensajes anteriores.
echo Si el puerto esta ocupado, cierre primero la instancia anterior.
pause
exit /b 1
