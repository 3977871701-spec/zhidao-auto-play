"""
检查视频页面按钮
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    print(f"URL: {page.url}")
                    
                    # 视频状态
                    info = await page.evaluate('''
                        () => {
                            const v = document.querySelector("video");
                            if (!v) return null;
                            return {
                                time: v.currentTime,
                                duration: v.duration,
                                paused: v.paused
                            };
                        }
                    ''')
                    print(f"Video: {info['time']:.0f}s / {info['duration']:.0f}s")
                    
                    # 查找所有按钮
                    print("\nButtons found:")
                    buttons = await page.query_selector_all("button, a")
                    for btn in buttons:
                        try:
                            txt = await btn.inner_text()
                            if txt and len(txt.strip()) > 0:
                                visible = await btn.is_visible()
                                print(f"  [{visible}] {txt.strip()[:50]}")
                        except:
                            pass
                    
                    # 截图
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\video_page.png")
                    print("\nScreenshot saved: video_page.png")
        
        await browser.close()

asyncio.run(main())
