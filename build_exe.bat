@echo off
echo Building Internet Tracker executable...
echo.

REM Check if PyInstaller is installed
python -m pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo PyInstaller not found. Installing...
    python -m pip install pyinstaller
)

echo.
echo Creating standalone executable...
pyinstaller --onefile --windowed --name InternetTracker --icon=NONE main.py

echo.
echo Build complete! Executable is in the 'dist' folder.
echo Copy InternetTracker.exe to your D drive or desired location.
pause


