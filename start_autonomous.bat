@echo off
echo 🤖 Starting ANDY-Agent in Autonomous Mode...
echo ===============================================
echo This will run continuously and create videos at:
echo - 3:00 PM daily
echo - 6:00 PM daily  
echo - 8:00 PM daily
echo.
echo Press Ctrl+C to stop the autonomous agent.
echo.
call run_python.bat main.py --autonomous
