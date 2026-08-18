@echo off
setlocal

set "ROOT=C:\Users\Bilgisayarım\.copilot\repos\copilot-worktrees\yunusyapayzeka\yunus280-jubilant-adventure"
set "APP=%ROOT%\YunusAI"
set "VENV=%APP%\.venv"

if not exist "%VENV%\Scripts\activate.bat" (
    echo .venv yok. Python 3.12 ile olusturuluyor...
    py -3.12 -m venv "%VENV%"
)

start "Ollama" powershell -NoExit -Command "ollama serve"
timeout /t 3 >nul

call "%VENV%\Scripts\activate.bat"
cd /d "%APP%"
python -m pip install --upgrade pip
python -m pip install -r "%ROOT%\requirements.txt"
python main.py
