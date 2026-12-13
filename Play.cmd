@echo off
cd /d "%~dp0"
call Prepare.cmd
if errorlevel 1 (
  echo Asset preparation failed.
  pause
  exit /b 1
)
start "" "DiscoMortis.exe"
