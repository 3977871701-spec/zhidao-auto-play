import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        for ctx in browser.contexts:
            for page in ctx.pages:
                if "studyvideoh5" in page.url:
                    await page.evaluate('document.querySelectorAll("video")[0].playbackRate = 1.5')
                    await page.evaluate('document.querySelectorAll("video")[0].play()')
                    info = await page.evaluate('document.querySelectorAll("video")[0]')
                    print(f"Video: {info}")
        await browser.close()

asyncio.run(main())
