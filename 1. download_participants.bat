@echo off
cd /d "%~dp0"
call .venv\Scripts\activate.bat
python download_licensnumber.py
pause
