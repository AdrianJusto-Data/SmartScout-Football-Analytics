@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto failure
set SMARTSCOUT_SYNTHETIC_DEMO=1
set SMARTSCOUT_INDEPENDENT_MVP=0
set SMARTSCOUT_DASH_NEXT=1
set SMARTSCOUT_EXPANSION_PREVIEW=0
".venv\Scripts\python.exe" -m pip check
if errorlevel 1 goto failure
".venv\Scripts\python.exe" -c "import sys,threading,webbrowser; sys.path.insert(0,'app_dash'); from app import app; from werkzeug.serving import make_server; server=make_server('127.0.0.1',8050,app.server); threading.Timer(1,lambda:webbrowser.open('http://127.0.0.1:8050/scouting-v2')).start(); server.serve_forever()"
if errorlevel 1 goto failure
exit /b 0
:failure
echo No se pudo iniciar Scouting V2 sintetico. Revise la instalacion y el puerto 8050.
pause
exit /b 1
