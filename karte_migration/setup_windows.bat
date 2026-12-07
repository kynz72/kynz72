@echo off
REM Setup for Windows PCs (dev PC, PC-A, PC-B). Run once by double-click.
echo [1/3] Checking Python...
python --version >nul 2>&1
if errorlevel 1 (
  echo Python not found. Installing with winget...
  winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
  echo.
  echo Python was installed. Close this window and run this file AGAIN.
  pause
  exit /b
)
echo [2/3] Installing libraries...
python -m pip install --upgrade pip
python -m pip install pyautogui pyperclip
echo [3/3] Running Notepad test (do not touch mouse/keyboard)...
python "%~dp0notepad_test.py"
echo.
echo Done. If Notepad showed Japanese text, setup is OK.
pause
