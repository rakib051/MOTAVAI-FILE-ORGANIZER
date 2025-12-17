@echo off
REM AI Duplicate Finder - Setup & Launcher
REM This will install AI libraries and launch the enhanced version

echo.
echo ========================================
echo  AI Duplicate Finder Pro - Setup
echo ========================================
echo.

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed
    echo Install from: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [1/2] Installing AI libraries...
echo This may take a few minutes...
echo.

pip install -r requirements_ai.txt

echo.
echo [2/2] Launching AI Duplicate Finder...
echo.

python duplicate_finder_ai.py

pause
