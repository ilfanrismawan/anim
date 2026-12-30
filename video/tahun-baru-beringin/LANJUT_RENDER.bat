@echo off
title Render Tahun Baru Beringin
cd /d "%~dp0"
set PYTHONUTF8=1
python scripts\render_penuh.py %*
echo.
pause
