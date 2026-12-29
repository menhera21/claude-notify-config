@echo off
cd /d "%~dp0"
where pyw >nul 2>nul
if %errorlevel%==0 (
    start "" pyw -3 "%~dp0notify_desktop.py" --config
) else (
    start "" pythonw "%~dp0notify_desktop.py" --config
)
