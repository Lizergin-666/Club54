@echo off
setlocal
cd /d "%~dp0"
if exist "club.dat" exit /b 0
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; Add-Type -AssemblyName System.IO.Compression.FileSystem; $z=[IO.Compression.ZipFile]::OpenRead((Resolve-Path 'assets\club.zip')); try { [IO.Compression.ZipFileExtensions]::ExtractToFile($z.GetEntry('club.dat'),(Join-Path (Get-Location) 'club.dat.tmp'),$true) } finally { $z.Dispose() }; if ([BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash([IO.File]::ReadAllBytes((Join-Path (Get-Location) 'club.dat.tmp')))).Replace('-','') -ne 'a35dd4d6f6b36ad787cab08e4fb5bd6f5ba4441f1836cd718f259616400504cf') { throw 'Invalid club.dat' }; Rename-Item -LiteralPath 'club.dat.tmp' -NewName 'club.dat'"
exit /b %errorlevel%

