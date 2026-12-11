@echo off
setlocal
cd /d "%~dp0"
if not exist requirements-windows-py313.lock (
 echo Falta el lock Windows verificado. Obtenga el paquete completo.
 goto fail
)
py -3.13 -c "import sys,struct; assert sys.version_info[:3]==(3,13,5) and struct.calcsize('P')==8" || goto pythonfail
if exist .venv (
 if not exist .venv\Scripts\python.exe goto recover
 ".venv\Scripts\python.exe" -c "import sys,struct; assert sys.version_info[:3]==(3,13,5) and struct.calcsize('P')==8" || goto recover
 ".venv\Scripts\python.exe" -m pip --version >nul 2>&1 || goto recover
 goto install
)
goto create
:recover
if exist .venv.recovery (
 echo Ya existe .venv.recovery. Conserve o renombre esa copia antes de reintentar.
 goto fail
)
ren .venv .venv.recovery || goto fail
echo Entorno anterior conservado en .venv.recovery.
:create
py -3.13 -m venv .venv || goto fail
:install
".venv\Scripts\python.exe" -c "import sys,struct; assert sys.version_info[:3]==(3,13,5) and struct.calcsize('P')==8" || goto fail
".venv\Scripts\python.exe" -m pip --isolated install --index-url https://pypi.org/simple --only-binary=:all: --require-hashes -r requirements-windows-py313.lock || goto fail
".venv\Scripts\python.exe" -m pip check || goto fail
".venv\Scripts\python.exe" -c "import dash" || goto fail
echo Instalacion completa. Abra start-m1-demo.bat.
pause
exit /b 0
:pythonfail
echo Se requiere Python 3.13.5 x64 con lanzador py.
goto fail
:fail
echo Instalacion incompleta. Reintente install.bat; si el entorno esta danado, renombre solo la carpeta .venv y reintente.
pause
exit /b 1
