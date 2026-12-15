@echo off
setlocal
cd /d "%~dp0"
title Smart Numpad - Classic Wi-Fi Mic
echo LIVE MICROPHONE - Close this window or press Ctrl+C to stop.
echo Select CABLE Output in your voice app. No recording is saved.
python -X utf8 -u 04_Firmware\wifi-mic\live.py --classic
if errorlevel 1 pause

