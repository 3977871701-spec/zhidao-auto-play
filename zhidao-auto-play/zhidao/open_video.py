import asyncio
from playwright.async_api import async_playwright

STEALTH = """
Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
"""

async def main():
    async with async_playwright() as p:
        try:
            browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
            
            for ctx in browser.contexts:
                for page in ctx.pages:
                    if page.url == "https://www.zhihuishu.com/":
                        print(f"Opening video page from: {page.url}")
                        course_id = "495f5f58475d4859454a5858594d5b445f"
                        await page.goto(f"https://studyvideoh5.zhihuishu.com/stuStudy?recruitAndCourseId={course_id}")
                        await asyncio.sleep(5)
                        print(f"Now at: {page.url}")
                        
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
                            print(f"Video: {info['time']:.0f}s / {info['duration']:.0f}s, {info['speed']}x")
                        break
            
            await browser.close()
        except Exception as e:
            print(f"Error: {e}")

asyncio.run(main())
