@echo off
title Render Trio Nyemil Bel Sekolah
cd /d "%~dp0"
echo Tekan P untuk jeda atau lanjut, Q untuk keluar. Jendela boleh ditutup kapan saja.
echo.
python scripts\render_penuh.py %*
echo.
pause
