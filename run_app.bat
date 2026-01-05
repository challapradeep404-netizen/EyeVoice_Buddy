@echo off
echo Starting EyeVoice Buddy (Isolated Environment)...
if not exist .venv (
    echo Virtual environment not found. Please wait, setting up...
    python -m venv .venv
    .\.venv\Scripts\python -m pip install -r requirements.txt
)

REM Always force update if requirements changed (optional, but good for now)
REM .\.venv\Scripts\python -m pip install -r requirements.txt

.\.venv\Scripts\python.exe src\main.py
pause
