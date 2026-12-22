@echo off
cd /d "%~dp0"
if not exist venv\Scripts\python.exe echo Run 1-setup.bat first. & pause & exit /b 1
echo A camera window will open. Follow the text in that window.
echo Press SPACE for each step, or q to cancel.
venv\Scripts\python.exe -u main.py --calibrate > calibrate-log.txt 2>&1
type calibrate-log.txt
pause
