@echo off
title Pause render Tahun Baru Beringin
cd /d "%~dp0"
type nul > "renders\PAUSE"
echo Render dijeda dalam beberapa detik. Frame yang sudah jadi tetap aman.
echo Untuk melanjutkan, klik dua kali LANJUT_RENDER.bat
ping -n 6 127.0.0.1 >nul
