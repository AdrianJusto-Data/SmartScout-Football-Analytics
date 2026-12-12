@echo off
setlocal DisableDelayedExpansion
cd /d "%~dp0"
if not exist "requirements-windows-py313.lock" goto missing
if not exist "smartscout_launcher.py" goto missing
if not exist ".venv" goto create
if not exist ".venv\Scripts\python.exe" goto recover
".venv\Scripts\python.exe" smartscout_launcher.py check-python >nul 2>&1
if errorlevel 1 goto recover
".venv\Scripts\python.exe" -m pip --version >nul 2>&1
if errorlevel 1 goto recover
goto install
:recover
if exist ".venv.recovery" (
 echo Ya existe .venv.recovery. Renombre esa copia conservandola y reintente.
 goto fail
)
call :find_python
if errorlevel 1 goto pythonfail
ren ".venv" ".venv.recovery" || goto fail
echo Entorno anterior conservado en .venv.recovery.
goto create_with_python
:create
call :find_python
if errorlevel 1 goto pythonfail
:create_with_python
%PYTHON_CMD% -m venv .venv || goto fail
:install
".venv\Scripts\python.exe" smartscout_launcher.py check-python || goto pythonfail
echo Instalando dependencias verificadas. No cierre esta ventana.
".venv\Scripts\python.exe" -m pip --isolated install --index-url https://pypi.org/simple --only-binary=:all: --require-hashes -r requirements-windows-py313.lock || goto fail
".venv\Scripts\python.exe" smartscout_launcher.py check-deps || goto fail
echo Instalacion completa. Abra Abrir-SmartScout.bat.
if /i not "%~1"=="--no-pause" pause
exit /b 0
:find_python
py -3.13 smartscout_launcher.py check-python >nul 2>&1
if not errorlevel 1 (
 set "PYTHON_CMD=py -3.13"
 exit /b 0
)
python smartscout_launcher.py check-python >nul 2>&1
if not errorlevel 1 (
 set "PYTHON_CMD=python"
 exit /b 0
)
exit /b 1
:missing
echo Faltan archivos. Extraiga nuevamente el ZIP completo.
goto fail
:pythonfail
echo Se requiere CPython 3.13 de 64 bits para Windows x64, cualquier revision 3.13.x.
echo Instale Python desde https://www.python.org/downloads/windows/ y habilite py o PATH.
:fail
echo Instalacion incompleta. Revise el mensaje anterior y reintente.
if /i not "%~1"=="--no-pause" pause
exit /b 1
