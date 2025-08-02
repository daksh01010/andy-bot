@echo off
echo 🚀 ANDY-Agent TTS Enhancement Setup
echo ==================================================

echo 📦 Installing enhanced TTS libraries...
echo.

rem Try to find Python executable
set PYTHON_EXE=
if exist "Scripts\python.exe" (
    set PYTHON_EXE=Scripts\python.exe
) else if exist "python.exe" (
    set PYTHON_EXE=python.exe
) else (
    echo 🔍 Searching for Python installation...
    for %%i in (python.exe) do if exist "%%~$PATH:i" set PYTHON_EXE=%%~$PATH:i
)

if "%PYTHON_EXE%"=="" (
    echo ❌ Python not found. Please install Python or add it to PATH.
    echo 💡 You can download Python from: https://python.org
    pause
    exit /b 1
)

echo ✅ Found Python: %PYTHON_EXE%
echo.

echo 📦 Installing edge-tts (Microsoft Edge TTS - High Quality)...
"%PYTHON_EXE%" -m pip install edge-tts
if errorlevel 1 (
    echo ❌ Failed to install edge-tts
) else (
    echo ✅ edge-tts installed successfully!
)

echo.
echo 📦 Installing pyttsx3 (Local System TTS - Offline)...
"%PYTHON_EXE%" -m pip install pyttsx3
if errorlevel 1 (
    echo ❌ Failed to install pyttsx3
) else (
    echo ✅ pyttsx3 installed successfully!
)

echo.
echo 📦 Installing pydub (Audio Processing)...
"%PYTHON_EXE%" -m pip install pydub
if errorlevel 1 (
    echo ❌ Failed to install pydub
) else (
    echo ✅ pydub installed successfully!
)

echo.
echo ==================================================
echo 🎉 TTS Enhancement Setup Complete!
echo.
echo 🎤 Your videos will now have MUCH better voice quality!
echo.
echo 🔄 TTS Priority Order:
echo    1. Edge-TTS (Microsoft, professional quality)
echo    2. pyttsx3 (Local system, offline)
echo    3. gTTS (Google, fallback)
echo.
echo 🚀 Ready to create videos with enhanced voices!
echo.
pause
