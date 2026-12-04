@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Preparando a Tikky...
where py >nul 2>nul
if %errorlevel%==0 (set PY=py) else (set PY=python)
%PY% -m pip install -q -r requirements.txt
%PY% server.py
pause