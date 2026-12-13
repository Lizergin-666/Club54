@echo off
setlocal
cd /d "%~dp0"
title Club54 - GitHub sync
set "repo=https://github.com/Lizergin-666/Club54.git"
set "target="
for /f "delims=" %%r in ('git remote get-url --push origin') do set "target=%%r"
if /i not "%target%"=="%repo%" goto fail
echo Uploading Club54. Keep this window open until SUCCESS.
echo If prompted, sign in to GitHub in the browser.
echo Club54 sync %date% %time% > ".git\club54-sync.log"
git -c http.version=HTTP/1.1 -c http.postBuffer=157286400 -c http.lowSpeedLimit=512 -c http.lowSpeedTime=120 push --atomic -u origin main refs/tags/v0.17.0 refs/tags/v0.18.0 >> ".git\club54-sync.log" 2>&1
if errorlevel 1 goto fail
git ls-remote origin refs/heads/main refs/tags/v0.17.0 refs/tags/v0.18.0 > ".git\club54-refs.txt" 2>> ".git\club54-sync.log"
if errorlevel 1 goto fail
for %%r in (refs/heads/main refs/tags/v0.17.0 refs/tags/v0.18.0) do (
  call :verify %%r
  if errorlevel 1 goto fail
)
echo SUCCESS - GitHub main and both tags verified. >> ".git\club54-sync.log"
type ".git\club54-sync.log"
pause
exit /b 0
:verify
set "localsha="
set "remotesha="
for /f %%h in ('git rev-parse %1') do set "localsha=%%h"
for /f "tokens=1,2" %%h in (.git\club54-refs.txt) do if "%%i"=="%1" set "remotesha=%%h"
if not defined localsha exit /b 1
if not "%localsha%"=="%remotesha%" exit /b 1
exit /b 0
:fail
if exist ".git\club54-sync.log" type ".git\club54-sync.log"
echo Publication not verified. No force push was used.
pause
exit /b 1
