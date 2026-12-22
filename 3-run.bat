@echo off
cd /d "%~dp0"
echo To stop: close this black window, or click the camera window and press q.
venv\Scripts\python.exe -u main.py > run-log.txt 2>&1
type run-log.txt
pause
