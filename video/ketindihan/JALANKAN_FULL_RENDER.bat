@echo off
title Ketindihan Full Batch Renderer (S01 - S20)
cd /d "D:\Anim\video\ketindihan"
powershell.exe -NoProfile -ExecutionPolicy Bypass -File "D:\Anim\video\ketindihan\render_all_shots.ps1" -Threads 4
echo.
echo Proses selesai atau terhenti. Cek log di D:\Anim\video\ketindihan\renders\final\batch_render_log.txt
pause
