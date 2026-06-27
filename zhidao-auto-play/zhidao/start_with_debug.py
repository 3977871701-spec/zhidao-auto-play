"""
启动带调试功能的Chrome，让用户登录后扫描页面
"""
import asyncio
from playwright.async_api import async_playwright
import subprocess
import sys
import os

# 设置UTF-8编码
os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

async def main():
    print("="*60)
    print("ZhiDao Video Auto Player - Starting")
    print("="*60)
    
    # 先启动带调试端口的Chrome
    print("\n[1/4] Starting Chrome browser...")
    chrome_path = "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe"
    
    try:
        # 启动Chrome带调试端口
        proc = subprocess.Popen(
            [chrome_path, "--remote-debugging-port=9222", "--user-data-dir=C:\\Users\\Administrator\\AppData\\Local\\Google\\Chrome\\User Data\\Default"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        print(f"Chrome started (PID: {proc.pid})")
    except Exception as e:
        print(f"Chrome start failed: {e}")
        print("Please manually start Chrome with: --remote-debugging-port=9222")
        return
    
    # 等待Chrome启动
    await asyncio.sleep(3)
    
    async with async_playwright() as p:
        print("\n[2/4] Connecting to Chrome debug port...")
        try:
            browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
            print("Connection success!")
        except Exception as e:
            print(f"Connection failed: {e}")
            return
        
        # 打开知到登录页面
        print("\n[3/4] Opening ZhiDao login page...")
        page = await browser.new_page()
        await page.goto("https://passport.zhihuishu.com/login?service=https%3A%2F%2Fonlineservice-api.zhihuishu.com%2Fgateway%2Ff%2Fv1%2Flogin%2Fgologin%3Ffromurl%3Dhttps%253A%252F%252Fonlineweb.zhihuishu.com%252F")
        
        print("\n" + "="*60)
        print("[OK] Chrome started!")
        print("[OK] ZhiDao login page opened")
        print("="*60)
        print("\nPlease login to ZhiDao in the browser...")
        print("Tell me when login is complete, I will scan the page!")
        print("="*60)
        
        # 等待用户登录
        print("\nWaiting for login (max 5 minutes)...")
        login_success = False
        
        for i in range(300):  # 5 minutes
            await asyncio.sleep(1)
            current_url = page.url
            if 'login' not in current_url.lower():
                print(f"\n[OK] Login detected!")
                print(f"Current page: {current_url}")
                login_success = True
                break
            if i % 30 == 0 and i > 0:
                print(f"Waiting... {i}s")
        
        if not login_success:
            print("\nLogin timeout, please tell me after manual login.")
            await asyncio.sleep(3600)
            await browser.close()
            return
        
        # 导航到课程页面
        print("\n[4/4] Navigating to course page...")
        course_id = "495f5f58475d4859454a5858594d5b445f"
        await page.goto(f"https://onlineweb.zhihuishu.com/onlinestuh5?courseId={course_id}")
        await page.wait_for_load_state('networkidle', timeout=60000)
        await asyncio.sleep(5)
        
        print("\n" + "="*60)
        print("[OK] Course page loaded!")
        print("="*60)
        
        # 截图
        await page.screenshot(path='D:\\zhidao-auto-play\\zhidao\\course_page.png')
        print("Screenshot saved: course_page.png")
        
        # 获取页面信息
        print(f"\nPage title: {await page.title()}")
        print(f"Page URL: {page.url}")
        
        # 查找视频
        video_info = await page.evaluate('''
            () => {
                const v = document.querySelector('video');
                if (!v) return null;
                return {
                    found: true,
                    paused: v.paused,
                    currentTime: v.currentTime,
                    duration: v.duration,
                    playbackRate: v.playbackRate
                };
            }
        ''')
        
        if video_info:
            print(f"\n[VIDEO] Info:")
            print(f"   Duration: {video_info['duration']:.0f}s")
            print(f"   Status: {'Playing' if not video_info['paused'] else 'Paused'}")
            print(f"   Speed: {video_info['playbackRate']}x")
        else:
            print("\n[ERROR] Video element not found")
        
        print("\n" + "="*60)
        print("[OK] Scan complete!")
        print("="*60)
        print("\nNow you can:")
        print("1. Click play in browser to start video")
        print("2. Tell me when quiz popup appears during playback")
        print("3. I will try to help analyze the questions")
        print("\nProgram running, awaiting commands...")
        
        # 保持运行
        await asyncio.sleep(7200)
        
        await browser.close()
        print("\nBrowser closed")

if __name__ == "__main__":
    asyncio.run(main())
