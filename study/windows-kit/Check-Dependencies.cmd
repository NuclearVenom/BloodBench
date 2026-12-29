@echo off
setlocal EnableExtensions DisableDelayedExpansion
pushd "%~dp0" || exit /b 1
call runtime\start.cmd check
set "RC=%ERRORLEVEL%"
popd
echo.
if /i not "%~1"=="--no-pause" pause
exit /b %RC%
