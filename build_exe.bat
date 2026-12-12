@echo off
rem Build SP404_Bridge.exe (folder type, tray app) with PyInstaller
cd /d "%~dp0"
py -m pip install --upgrade pyinstaller mido python-rtmidi python-osc pystray pillow
if errorlevel 1 goto :err
py -m PyInstaller --noconfirm --clean --onedir --noconsole --name SP404_Bridge --hidden-import mido.backends.rtmidi --hidden-import rtmidi --collect-binaries rtmidi --hidden-import pystray._win32 sp404_bridge_app.py
if errorlevel 1 goto :err
echo.
echo Done: dist\SP404_Bridge\SP404_Bridge.exe
pause
exit /b 0
:err
echo Build failed.
pause
exit /b 1
