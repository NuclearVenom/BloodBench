@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0engine" || exit /b 1
set "BBNOPAUSE=0"
if /i "%~1"=="--no-pause" set "BBNOPAUSE=1"
call runtime\start.cmd full
set "RC=%ERRORLEVEL%"
popd
echo.
if "%BBNOPAUSE%"=="0" pause
exit /b %RC%
