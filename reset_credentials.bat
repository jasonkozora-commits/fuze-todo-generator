@echo off
title Reset FUZE Credentials
cd /d "%~dp0"
echo This will remove your saved FUZE credentials from Windows Credential Manager.
echo The next time you run run_todo.bat you will be prompted to re-enter them.
echo.
set /p confirm=Are you sure? (y/n):
if /i "%confirm%" NEQ "y" ( echo Cancelled. & pause & exit /b 0 )
python -c "from fuze_todo import clear_credentials; clear_credentials()"
echo.
echo Done. Run run_todo.bat to set new credentials.
pause
