@echo off
cd /d D:\zhidao-auto-play
title 知到自动刷视频 - 模拟测试模式
echo ====================================
echo 知到自动刷视频程序
echo ====================================
echo.
echo 1. 运行模拟测试模式（不实际播放）
echo 2. 运行真实模式
echo.
choice /c 12 /m "请选择运行模式: "
if errorlevel 2 goto real
if errorlevel 1 goto sim

:sim
echo.
echo 启动模拟测试模式...
python ykt_simulator.py --accounts 1 --max-videos 5 --speed 50
pause
exit

:real
echo.
echo 启动真实模式（将会打开浏览器）...
python ykt_multi_player.py
pause
exit
