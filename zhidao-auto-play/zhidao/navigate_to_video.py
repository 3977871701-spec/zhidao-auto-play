"""
导航到视频页面并添加防检测
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

STEALTH_SCRIPT = """
Object.defineProperty(navigator, 'webdriver', {
    get: () => undefined
});
window.navigator.chrome = { runtime: {} };
Object.defineProperty(navigator, 'plugins', {
    get: () => [1, 2, 3, 4, 5]
});
Object.defineProperty(navigator, 'languages', {
    get: () => ['zh-CN', 'zh', 'en']
});
"""

async def main():
    async with async_playwright() as p:
        try:
            browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
            print("[OK] Connected to Chrome")
            
            for ctx in browser.contexts:
                for page in ctx.pages:
                    print(f"Page: {page.url}")
                    
                    if 'zhihuishu.com' in page.url:
                        # 添加防检测脚本
                        await page.add_init_script(STEALTH_SCRIPT)
                        print("[OK] Added stealth script")
                        
                        # 导航到视频页面
                        if 'studyvideoh5' not in page.url:
                            print("[导航] Going to video page...")
                            course_id = "495f5f58475d4859454a5858594d5b445f"
                            await page.goto(f"https://studyvideoh5.zhihuishu.com/stuStudy?recruitAndCourseId={course_id}")
                            await asyncio.sleep(3)
                            print(f"[OK] Now at: {page.url}")
                        
                        # 截图
                        await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\video_page.png")
                        print("[截图] Saved")
            
        except Exception as e:
            print(f"[错误] {e}")

asyncio.run(main())
