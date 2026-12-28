@echo off
cd /d "%~dp0"
set /p JAM=Berhenti jam berapa? (contoh 06:00, kosongkan = terus) 
if "%JAM%"=="" (python scripts\render_malam.py) else (python scripts\render_malam.py --sampai %JAM%)
pause
