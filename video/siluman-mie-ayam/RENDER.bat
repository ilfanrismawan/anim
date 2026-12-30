@echo off
title Render Siluman Mie Ayam
cd /d "%~dp0"
set PYTHONUTF8=1
python scripts\render_penuh.py %*
echo.
pause
