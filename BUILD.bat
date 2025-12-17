@echo off
echo.
echo =============================================
echo   MotaVai File Organizer - Build Script
echo =============================================
echo.
echo   Made by MotaVai in Bangladesh
echo.
echo =============================================
echo.

echo [Step 1/4] Checking Python...
python --version
if errorlevel 1 (
    echo ERROR: Python not found!
    pause
    exit /b 1
)

echo.
echo [Step 2/4] Installing/Upgrading PyInstaller...
pip install --upgrade pyinstaller

echo.
echo [Step 3/4] Building Windows EXE...
echo This may take a few minutes...
echo.

pyinstaller --onefile --windowed --icon=motavai_icon.ico --name="MotaVai File Organizer" motavai_file_organizer.py

echo.
echo [Step 4/4] Build Complete!
echo.
echo =============================================
echo   BUILD SUCCESSFUL!
echo =============================================
echo.
echo Your installable EXE is ready:
echo.
echo   Location: dist\MotaVai File Organizer.exe
echo.
echo You can now:
echo   1. Test the EXE by running it
echo   2. Share it with others
echo   3. No installation needed - just double-click!
echo.
echo =============================================
echo.

pause

echo.
echo Would you like to test the EXE now? (Y/N)
set /p test="Enter choice: "

if /i "%test%"=="Y" (
    echo.
    echo Launching MotaVai File Organizer...
    start "" "dist\MotaVai File Organizer.exe"
)

echo.
echo Done! Thank you for using MotaVai File Organizer!
echo.
pause
