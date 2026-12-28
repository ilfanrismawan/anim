@echo off
title Pause render Pasukan Gajah
cd /d "%~dp0"
type nul > "renders\PAUSE"
powershell -NoProfile -Command "Get-CimInstance Win32_Process -Filter \"name='blender.exe'\" | Where-Object { $_.CommandLine -like '*shots.py*pasukan-gajah*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }"
echo Render dijeda. Frame yang sudah jadi tetap aman.
echo Untuk melanjutkan, klik dua kali LANJUT_RENDER.bat
timeout /t 5 >nul
