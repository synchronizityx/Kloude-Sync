@echo off
setlocal
title Kloudray Studio
cd /d "%~dp0"

if exist .venv\ready.txt goto run

echo.
echo   First start: setting Kloudray Studio up in this folder. This downloads a few
echo   hundred MB once and can take several minutes. Nothing else on this PC changes.
echo.

call :find
if not defined PY if not defined CI where winget >nul 2>nul && (
  echo   Kloudray Studio needs Python, a free program from python.org. It is not on this PC.
  choice /c YN /m "  Install Python 3.12 now"
  if errorlevel 2 goto nopython
  winget install --id Python.Python.3.12 -e --source winget
  call :find
)
if not defined PY goto nopython

%PY% -m venv .venv || goto failed
.venv\Scripts\python -m pip install --disable-pip-version-check -r requirements.txt || goto failed
echo ok> .venv\ready.txt

:run
.venv\Scripts\python app\server.py %*
if errorlevel 1 goto failed
exit /b 0

:find
set "PY="
for %%V in (3.13 3.12 3.11 3.10) do if not defined PY py -%%V -c "pass" >nul 2>nul && set "PY=py -%%V"
if not defined PY python -c "import sys; sys.exit(not (3,10) <= sys.version_info[:2] <= (3,13))" >nul 2>nul && set "PY=python"
if not defined PY if exist "%LocalAppData%\Programs\Python\Python312\python.exe" set PY="%LocalAppData%\Programs\Python\Python312\python.exe"
exit /b 0

:nopython
echo.
echo   Python 3.10 to 3.13 is needed. Get Python 3.12 from
echo   https://www.python.org/downloads/windows/
echo   then double-click this file again.
echo.
if not defined CI pause
exit /b 1

:failed
echo.
echo   Kloudray Studio could not start. The lines above say why.
echo.
if not defined CI pause
exit /b 1
