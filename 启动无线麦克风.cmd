@echo off
setlocal
cd /d "%~dp0"
title Smart Numpad - Live Wi-Fi Mic
echo Stay quiet for 2 seconds after connecting. Wait for Ready to speak.
echo LIVE MICROPHONE - Close this window or press Ctrl+C to stop.
echo Select CABLE Output in your voice app. No recording is saved.
python -X utf8 -u 04_Firmware\wifi-mic\live.py
if errorlevel 1 pause

