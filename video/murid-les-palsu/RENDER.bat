@echo off
title Render Murid Les Palsu
cd /d "%~dp0"
set PYTHONUTF8=1
mode con cols=100 lines=34
python scripts\render_penuh.py %*
echo.
pause
