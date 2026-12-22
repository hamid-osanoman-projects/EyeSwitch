@echo off
cd /d "%~dp0"
set LOG=setup-log.txt
echo Setup started %DATE% %TIME% > %LOG%

set PY=
py -3.12 --version >nul 2>&1 && set PY=py -3.12
if not defined PY py -3.11 --version >nul 2>&1 && set PY=py -3.11
if defined PY goto venv
if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" goto localpy

echo Installing Python 3.12. Read and accept any prompts.
winget install --id Python.Python.3.12 -e
if not exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" py -3.12 --version >nul 2>&1 && set PY=py -3.12
if defined PY goto venv
if not exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" goto nopython

:localpy
set PY="%LOCALAPPDATA%\Programs\Python\Python312\python.exe"

:venv
echo Creating environment...
%PY% --version >> %LOG% 2>&1
%PY% -m venv venv >> %LOG% 2>&1
if errorlevel 1 goto failed
echo Installing packages. This can take several minutes...
venv\Scripts\python.exe -m pip install -r requirements.txt >> %LOG% 2>&1
if errorlevel 1 goto failed
echo Testing...
venv\Scripts\python.exe -c "import cv2, mediapipe, pyautogui" >> %LOG% 2>&1
if errorlevel 1 goto failed
venv\Scripts\python.exe -m unittest discover -s tests -t . >> %LOG% 2>&1
if errorlevel 1 goto failed
echo SETUP OK >> %LOG%
echo.
echo SETUP OK. Now double-click 2-calibrate.bat
pause
exit /b 0

:nopython
echo Python was not found or installed >> %LOG%
:failed
echo SETUP FAILED >> %LOG%
echo.
echo SETUP FAILED. Tell Claude "done" so it can read the log.
pause
exit /b 1
