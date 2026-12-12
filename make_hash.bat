@echo off
rem Generate SHA256SUMS.txt for installers in installer_output\
cd /d "%~dp0"

if not exist "installer_output\*.exe" (
    echo [ERROR] No .exe file found in installer_output\
    pause
    exit /b 1
)

powershell -NoProfile -Command "Get-ChildItem 'installer_output\*.exe' | ForEach-Object { (Get-FileHash $_.FullName -Algorithm SHA256).Hash + '  ' + $_.Name } | Set-Content -Encoding ascii 'SHA256SUMS.txt'"
if errorlevel 1 (
    echo Failed to generate SHA-256 hash.
    pause
    exit /b 1
)

echo.
echo Generated SHA256SUMS.txt:
type SHA256SUMS.txt
echo.
pause
exit /b 0
