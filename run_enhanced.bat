@echo off
echo ===============================================
echo    ANDY Enhanced - Monetization Agent
echo ===============================================
echo.
echo Choose an option:
echo 1. Run Enhanced System Once (Test)
echo 2. Start Autonomous Mode (24/7)
echo 3. Check System Status
echo 4. Validate Configuration
echo 5. Exit
echo.
set /p choice="Enter your choice (1-5): "

if "%choice%"=="1" (
    echo.
    echo Starting ANDY Enhanced - Single Run...
    D:\Python312\python.exe main_enhanced.py --once
    pause
) else if "%choice%"=="2" (
    echo.
    echo Starting ANDY Enhanced - Autonomous Mode...
    echo WARNING: This will run continuously. Press Ctrl+C to stop.
    pause
    D:\Python312\python.exe main_enhanced.py --autonomous
) else if "%choice%"=="3" (
    echo.
    echo Checking ANDY Enhanced Status...
    D:\Python312\python.exe main_enhanced.py --status
    pause
) else if "%choice%"=="4" (
    echo.
    echo Validating ANDY Enhanced Configuration...
    D:\Python312\python.exe main_enhanced.py --validate
    pause
) else if "%choice%"=="5" (
    echo.
    echo Goodbye!
    exit
) else (
    echo.
    echo Invalid choice. Please try again.
    pause
    goto :eof
)

echo.
echo Press any key to return to menu...
pause >nul
goto :eof
