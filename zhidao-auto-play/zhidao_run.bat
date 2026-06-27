@echo off
cd /d D:\zhidao-auto-play
title ZhiDao Auto Play
echo ====================================
echo ZhiDao Auto Play - Test Mode
echo ====================================
echo.
echo 1. Run Simulation Test (no real playback)
echo 2. Run Real Mode
echo.
choice /c 12 /m "Select mode: "
if errorlevel 2 goto real
if errorlevel 1 goto sim

:sim
echo.
echo Starting simulation mode...
python ykt_simulator.py --accounts 1 --max-videos 5 --speed 50
pause
exit

:real
echo.
echo Starting real mode (will open browser)...
python ykt_multi_player.py
pause
exit
