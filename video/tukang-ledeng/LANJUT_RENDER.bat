@echo off
title Render Tukang Ledeng
cd /d "%~dp0"
set PYTHONUTF8=1
python scripts\render_penuh.py %*
echo.
pause
