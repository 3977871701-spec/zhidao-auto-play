"""
关闭异常页面，保持视频页面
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
        
        pages = []
        for ctx in browser.contexts:
            for page in ctx.pages:
                pages.append(page)
                print(f"Page: {page.url}")
        
        # 关闭异常页面
        for page in pages:
            if 'exceptionRecord' in page.url or 'onlineh5' in page.url:
                print(f"Closing: {page.url}")
                await page.close()
        
        # 找视频页面
        for page in pages:
            if 'studyvideoh5' in page.url and not page.is_closed():
                print(f"\nUsing: {page.url}")
                
                # 检查视频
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
                    print(f"Video: {info['time']:.0f}s / {info['duration']:.0f}s")
                    
                    # 设置速度
                    await page.evaluate('document.querySelector("video").playbackRate = 1.5')
                    await page.evaluate('document.querySelector("video").play()')
                    print("Playing at 1.5x")
                else:
                    print("No video element")
                
                await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\video_status.png")
                print("Screenshot saved")
                break
        
        await browser.close()

asyncio.run(main())
