@echo off
cd /d "%~dp0"
call .venv\Scripts\activate.bat
python classify_participants.py
pause
