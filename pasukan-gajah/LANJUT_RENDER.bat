@echo off
title Render Pasukan Gajah
cd /d "%~dp0"
powershell -NoProfile -Command "if (Get-CimInstance Win32_Process -Filter \"name='bash.exe' or name='blender.exe'\" | Where-Object { $_.CommandLine -like '*render_semua.sh*' -or $_.CommandLine -like '*shots.py*pasukan-gajah*' }) { exit 1 }"
if errorlevel 1 (
  echo Render sudah berjalan, tidak dijalankan dua kali.
  pause
  exit /b 1
)
if exist "renders\PAUSE" del "renders\PAUSE"
echo Render dilanjutkan dari frame terakhir. Biarkan jendela ini terbuka.
echo Untuk menjeda, klik dua kali PAUSE_RENDER.bat
echo.
"C:\Program Files\Git\bin\bash.exe" -l scripts/render_semua.sh %*
echo.
echo Render berhenti. Lihat pesan di atas: SELESAI, KURANG, atau DIJEDA.
pause
