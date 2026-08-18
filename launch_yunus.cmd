@echo off
setlocal

set "ROOT=C:\Users\Bilgisayarım\.copilot\repos\copilot-worktrees\yunusyapayzeka\yunus280-jubilant-adventure"
set "APP=%ROOT%\YunusAI"
set "VENV=%APP%\.venv"

if not exist "%VENV%\Scripts\activate.bat" (
    echo .venv bulunamadi. Python 3.12 ile olusturuluyor...
    py -3.12 -m venv "%VENV%"
)

call "%VENV%\Scripts\activate.bat"
cd /d "%APP%"
python -m pip install --upgrade pip
python -m pip install -r "%ROOT%\requirements.txt"
start "Ollama" powershell -NoExit -Command "ollama serve"
start "Yunus AI" powershell -NoExit -Command "cd /d \"%APP%\"; python main.py"
exit /b 0
