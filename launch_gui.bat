@echo off
REM Duplicate Finder GUI - Easy Launcher
REM Double-click this file to launch the GUI

echo.
echo ========================================
echo  Duplicate Finder - GUI Launcher
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python from https://www.python.org/downloads/
    pause
    exit /b 1
)

REM Launch the GUI
echo Launching GUI...
echo.
python duplicate_finder_gui.py

pause
