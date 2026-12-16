@echo off
rem Build SP404_Bridge_Setup_2.0.0.exe with Inno Setup (7 or 6)
cd /d "%~dp0"

if not exist "dist\SP404_Bridge\SP404_Bridge.exe" (
    echo [ERROR] dist\SP404_Bridge\SP404_Bridge.exe was not found.
    echo Please run build_exe.bat first.
    pause
    exit /b 1
)

set "ISCC="
if exist "%ProgramFiles%\Inno Setup 7\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 7\ISCC.exe"
if not defined ISCC if exist "%ProgramFiles(x86)%\Inno Setup 7\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 7\ISCC.exe"
if not defined ISCC if exist "%LOCALAPPDATA%\Programs\Inno Setup 7\ISCC.exe" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 7\ISCC.exe"
if not defined ISCC if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not defined ISCC if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if not defined ISCC if exist "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if not defined ISCC (
    for /f "delims=" %%I in ('where ISCC.exe 2^>nul') do if not defined ISCC set "ISCC=%%I"
)

if not defined ISCC goto :no_iscc

echo Using: "%ISCC%"
echo Building installer...
"%ISCC%" "SP404_Bridge_Setup.iss"
if errorlevel 1 (
    echo Build failed.
    pause
    exit /b 1
)

echo.
echo Done! Installer created in: installer_output\
pause
exit /b 0

:no_iscc
echo [ERROR] Inno Setup 7 or 6 - ISCC.exe was not found.
echo Please install Inno Setup from https://jrsoftware.org/isinfo.php
pause
exit /b 1
