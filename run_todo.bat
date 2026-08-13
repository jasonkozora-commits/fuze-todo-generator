@echo off
title FUZE To-Do Generator
cd /d "%~dp0"
echo.
echo ================================================
echo   FUZE To-Do Generator
echo ================================================
echo.

:: Verify Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found. Install Python and add it to PATH.
    pause
    exit /b 1
)

:: Install requests if missing
python -c "import requests" >nul 2>&1
if errorlevel 1 (
    echo Installing requests...
    pip install requests
    if errorlevel 1 ( echo Install failed. & pause & exit /b 1 )
)

echo Running...
echo.
python fuze_todo.py
set EXIT_CODE=%errorlevel%

if %EXIT_CODE% neq 0 (
    echo.
    echo Script finished with errors. See output above.
    pause
)
