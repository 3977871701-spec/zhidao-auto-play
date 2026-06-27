@echo off
chcp 65001 >nul
echo ====================================
echo 关闭Chrome并启动防检测版本...
echo ====================================

REM 关闭Chrome
taskkill /F /IM chrome.exe 2>nul
timeout /t 2 /nobreak >nul

REM 启动Chrome带参数
echo 启动Chrome...
start "" "C:\Program Files\Google\Chrome\Application\chrome.exe" --remote-debugging-port=9222 --disable-blink-features=AutomationControlled --disable-dev-shm-usage --no-sandbox --user-agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"

timeout /t 3 /nobreak >nul
echo Chrome已启动，端口9222
echo.
echo 现在可以运行 Python 脚本了
pause
