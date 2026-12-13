@echo off
setlocal
cd /d "%~dp0"
title Club54 - Publish to GitHub
set "repo=https://github.com/Lizergin-666/Club54.git"
for /f "delims=" %%r in ('git remote get-url --push origin') do set "target=%%r"
if /i not "%target%"=="%repo%" goto fail
echo Publishing committed files and game version tags to %repo%
echo Complete GitHub sign-in in your browser if asked.
git push --atomic -u origin main refs/tags/v0.17.0 refs/tags/v0.18.0
if errorlevel 1 goto fail
for /f %%h in ('git rev-parse main') do set "localsha=%%h"
for /f %%h in ('git ls-remote origin refs/heads/main') do set "remotesha=%%h"
if not defined localsha goto fail
if not "%localsha%"=="%remotesha%" goto fail
echo SUCCESS - GitHub main verified: %remotesha%
pause
exit /b 0
:fail
echo Publication not verified. No force push was used.
pause
exit /b 1
