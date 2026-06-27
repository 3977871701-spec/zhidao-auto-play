import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    print(f"Current: {page.url}")
                    
                    # 刷新页面
                    print("Refreshing...")
                    await page.reload()
                    await asyncio.sleep(5)
                    
                    # 检查
                    has_video = await page.evaluate("""
                        () => document.querySelector("video") !== null
                    """)
                    print(f"Has video after reload: {has_video}")
                    
                    if has_video:
                        info = await page.evaluate("""
                            () => {
                                const v = document.querySelector("video");
                                return {
                                    time: v.currentTime,
                                    duration: v.duration,
                                    speed: v.playbackRate
                                };
                            }
                        """)
                        print(f"Video: {info['time']:.0f}s / {info['duration']:.0f}s, {info['speed']}x")
                        
                        # 设置速度并播放
                        await page.evaluate('document.querySelector("video").playbackRate = 1.5')
                        await page.evaluate('document.querySelector("video").play()')
                        print("Playing at 1.5x")
                    else:
                        print("No video found!")
                    
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\refreshed.png")
                    print("Screenshot saved")
        
        await browser.close()

asyncio.run(main())
