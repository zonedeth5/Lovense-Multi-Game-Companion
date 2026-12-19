@echo off
setlocal
title Lovense Companion - Local Diagnostics
echo Lovense Multi-Game Companion - local diagnostics POC
echo This runs locally and does not upload a report.
echo It does not request administrator privileges.
echo.
where powershell.exe >nul 2>nul
if errorlevel 1 (
  echo Windows PowerShell was not found.
  pause
  exit /b 1
)
powershell.exe -NoLogo -NoProfile -ExecutionPolicy Bypass -File "%~dp0Collect-Diagnostics.ps1"
set "RESULT=%ERRORLEVEL%"
echo.
if not "%RESULT%"=="0" echo Diagnostics exited with code %RESULT%.
pause
exit /b %RESULT%
