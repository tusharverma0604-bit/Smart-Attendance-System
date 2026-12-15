@echo off
cd /d "%~dp0"
py -m pip install -r requirements.txt
set ARDUINO_PORT=
REM If auto-detection does not find Arduino, uncomment and set your COM port:
REM set ARDUINO_PORT=COM5
py app.py
pause
