@echo off
chcp 650/null
title 智慧职教自动播放器 v2.0
cd /d "%~dp0"

echo.
echo ================================
echo   智慧职教自动播放器 v2.0
echo   自动刷视频 + 自动答题
echo ================================
echo.

REM 检查Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [错误] 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

REM 检查依赖
python -c "import playwright" >nul 2>&1
if errorlevel 1 (
    echo [提示] 正在安装依赖...
    pip install playwright -q
    playwright install chromium
)

REM 运行
echo [启动] 开始运行...
echo.
python zhidao_player_v2.py

pause
