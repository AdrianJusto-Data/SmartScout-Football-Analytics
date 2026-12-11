@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" goto failure
set SMARTSCOUT_SYNTHETIC_DEMO=1
set SMARTSCOUT_INDEPENDENT_MVP=1
set SMARTSCOUT_DASH_NEXT=0
set SMARTSCOUT_EXPANSION_PREVIEW=0
".venv\Scripts\python.exe" -m pip check
if errorlevel 1 goto failure
".venv\Scripts\python.exe" -c "import sys,threading,webbrowser,urllib.request,time; sys.path.insert(0,'app_dash'); from app import app; from werkzeug.serving import make_server; server=make_server('127.0.0.1',8051,app.server); threading.Timer(1,lambda:webbrowser.open('http://127.0.0.1:8051/similitud')).start(); server.serve_forever()"
if errorlevel 1 goto failure
exit /b 0
:failure
echo No se pudo iniciar M1 sintetico. Revise la instalacion.
pause
exit /b 1
