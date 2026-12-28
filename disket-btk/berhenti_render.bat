@echo off
cd /d "%~dp0"
python scripts\render_malam.py --stop
timeout /t 6 >nul
python scripts\render_malam.py --status
pause
