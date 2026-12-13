@echo off
setlocal EnableExtensions
chcp 65001 >nul
cd /d "%~dp0" || exit /b 1
title Club54 - GitHub sync
rem Trust this project only for Git commands invoked inside this script.
set "project=%CD:\=/%"
set "log=%~dp0Club54-result.txt"
echo Club54 / %date% %time% > "%log%"
if exist "%ProgramFiles%\Git\cmd\git.exe" set "PATH=%ProgramFiles%\Git\cmd;%PATH%"
git --version >> "%log%" 2>&1
if errorlevel 1 goto fail
git -c safe.directory="%project%" remote get-url --push origin > ".git\club54-target.txt" 2>> "%log%"
if errorlevel 1 goto fail
set "target="
set /p target=<".git\club54-target.txt"
if /i not "%target%"=="https://github.com/Lizergin-666/Club54.git" goto wrong
echo Репозиторий Club54 найден. >> "%log%"
echo Отправляю проект на GitHub. Оставьте окно открытым до появления результата.
echo Если откроется GitHub, подтвердите вход в браузере.
git -c safe.directory="%project%" -c http.version=HTTP/1.1 -c http.postBuffer=157286400 -c http.lowSpeedLimit=512 -c http.lowSpeedTime=120 push --atomic origin main refs/tags/v0.18.0 refs/tags/v0.19.0 >> "%log%" 2>&1
if errorlevel 1 goto fail
git -c safe.directory="%project%" ls-remote origin refs/heads/main refs/tags/v0.18.0 refs/tags/v0.19.0 > ".git\club54-refs.txt" 2>> "%log%"
if errorlevel 1 goto fail
for %%r in (refs/heads/main refs/tags/v0.18.0 refs/tags/v0.19.0) do (
  call :verify %%r
  if errorlevel 1 goto fail
)

echo ГОТОВО. GitHub подтвердил main и оба тега версий. >> "%log%"
echo https://github.com/Lizergin-666/Club54 >> "%log%"
type ".git\club54-refs.txt" >> "%log%"
set "rc=0"
goto finish
:verify
set "localsha="
set "remotesha="
git -c safe.directory="%project%" rev-parse %1 > ".git\club54-local.txt" 2>> "%log%"
if errorlevel 1 exit /b 1
set /p localsha=<".git\club54-local.txt"
for /f "tokens=1,2" %%h in (.git\club54-refs.txt) do if "%%i"=="%1" set "remotesha=%%h"
if not defined localsha exit /b 1
if not "%localsha%"=="%remotesha%" exit /b 1
exit /b 0

:wrong
echo Адрес origin отличается от ожидаемого. Отправка отменена. >> "%log%"
:fail
echo Публикация не подтверждена. Проект сохранён на компьютере. >> "%log%"
set "rc=1"
:finish
type "%log%"
if /i not "%~1"=="--no-window" start "" "%SystemRoot%\System32\notepad.exe" "%log%"
exit /b %rc%
