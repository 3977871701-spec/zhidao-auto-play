"""
刷新页面并等待视频加载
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
                    print(f"Current: {page.url}")
                    
                    # 关闭其他异常页面
                    for p in ctx.pages:
                        if 'exception' in p.url or 'onlineh5' in p.url:
                            await p.close()
                            print(f"Closed: {p.url}")
                    
                    # 等待并重试
                    for attempt in range(3):
                        info = await page.evaluate("""
                            () => {
                                const v = document.querySelector("video");
                                return v ? {
                                    time: v.currentTime,
                                    duration: v.duration,
                                    speed: v.playbackRate
                                } : null;
                            }
                        """)
                        
                        if info:
                            print(f"Video found: {info['time']:.0f}s / {info['duration']:.0f}s")
                            
                            # 设置速度
                            await page.evaluate('document.querySelector("video").playbackRate = 1.5')
                            await page.evaluate('document.querySelector("video").play()')
                            print("Playing at 1.5x")
                            break
                        else:
                            print(f"Attempt {attempt + 1}: No video, reloading...")
                            await page.reload()
                            await asyncio.sleep(3)
                    
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\final_status.png")
                    print("Screenshot saved")
                    break
        
        await browser.close()

asyncio.run(main())
