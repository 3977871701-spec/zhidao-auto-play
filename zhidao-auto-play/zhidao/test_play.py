import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

print("Test: Starting...")

async def main():
    print("Connecting to Chrome...")
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        print("Connected!")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    print(f"Found video page: {page.url}")
                    
                    # Set speed
                    await page.evaluate('document.querySelector("video").playbackRate = 1.5')
                    print("Set speed to 1.5x")
                    
                    # Try play
                    await page.evaluate('document.querySelector("video").play()')
                    print("Called play()")
                    
                    # Check status
                    await asyncio.sleep(2)
                    info = await page.evaluate('''
                        () => {
                            const v = document.querySelector("video");
                            return v ? {paused: v.paused, speed: v.playbackRate, time: v.currentTime} : null;
                        }
                    ''')
                    print(f"Video info: {info}")
        
        await browser.close()
        print("Done!")

asyncio.run(main())
