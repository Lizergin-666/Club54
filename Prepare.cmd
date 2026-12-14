@echo off
setlocal
cd /d "%~dp0"
if exist "club.dat" powershell.exe -NoProfile -Command "if ([BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash([IO.File]::ReadAllBytes((Resolve-Path 'club.dat')))).Replace('-','') -eq '94CA9FE4C929FCAE8EE0308C51D5DD351EB8B9ED46A6CB614E5F4662AECE7A42') { exit 0 } else { exit 1 }" && exit /b 0
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; Add-Type -AssemblyName System.IO.Compression.FileSystem; $z=[IO.Compression.ZipFile]::OpenRead((Resolve-Path 'assets\club.zip')); try { [IO.Compression.ZipFileExtensions]::ExtractToFile($z.GetEntry('club.dat'),(Join-Path (Get-Location) 'club.dat.tmp'),$true) } finally { $z.Dispose() }; if ([BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash([IO.File]::ReadAllBytes((Join-Path (Get-Location) 'club.dat.tmp')))).Replace('-','') -ne '94ca9fe4c929fcae8ee0308c51d5dd351eb8b9ed46a6cb614e5f4662aece7a42') { throw 'Invalid club.dat' }; Rename-Item -LiteralPath 'club.dat.tmp' -NewName 'club.dat'"
exit /b %errorlevel%

