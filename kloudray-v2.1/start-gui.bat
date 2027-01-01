@echo off
setlocal
title Kloudray look desk
cd /d "%~dp0"

if exist .venv\ready.txt goto run

echo.
echo   First start: setting Kloudray up in this folder. This downloads a few
echo   hundred MB once and can take several minutes. Nothing else on this PC changes.
echo.

set "PY="
for %%V in (3.13 3.12 3.11 3.10) do if not defined PY py -%%V -c "pass" >nul 2>nul && set "PY=py -%%V"
if not defined PY python -c "import sys; sys.exit(not (3,10) <= sys.version_info[:2] <= (3,13))" >nul 2>nul && set "PY=python"
if not defined PY (
  echo   Python 3.10 to 3.13 is needed and was not found.
  echo   Get Python 3.12 from https://www.python.org/downloads/windows/
  echo   then double-click this file again.
  echo.
  pause
  exit /b 1
)

%PY% -m venv .venv || goto failed
.venv\Scripts\python -m pip install --disable-pip-version-check -r requirements.txt || goto failed
echo ok> .venv\ready.txt

:run
.venv\Scripts\python gui\server.py %*
if errorlevel 1 goto failed
exit /b 0

:failed
echo.
echo   Kloudray could not start. The lines above say why.
echo.
if not defined CI pause
exit /b 1
