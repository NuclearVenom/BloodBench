@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0.." || exit /b 1
set "BBPY=%TEMP%\BloodBench-Py-%RANDOM%-%RANDOM%"
echo Checking the Windows x64 Python runtime...
if /I "%PROCESSOR_ARCHITECTURE%"=="AMD64" goto :x64
if /I "%PROCESSOR_ARCHITEW6432%"=="AMD64" goto :x64
echo This benchmark requires x64 Windows on Intel or AMD.
popd
exit /b 1
:x64
mkdir "%BBPY%" || exit /b 1
powershell.exe -NoLogo -NoProfile -NonInteractive -Command "$ErrorActionPreference='Stop'; $file=Join-Path (Get-Location) 'runtime\python-3.12.10-embed-amd64.zip'; if ((Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash -ne '4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3') { throw 'Embedded Python checksum mismatch' }; Add-Type -AssemblyName System.IO.Compression.FileSystem; [IO.Compression.ZipFile]::ExtractToDirectory($file,$env:BBPY)"
if errorlevel 1 goto :bad
"%BBPY%\python.exe" -B -X utf8 -u runner.py %1
set "BBRC=%ERRORLEVEL%"
goto :finish
:bad
echo The bundled Python runtime could not be verified or unpacked.
set "BBRC=1"
:finish
rmdir /s /q "%BBPY%"
popd
exit /b %BBRC%
