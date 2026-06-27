import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        print("All pages:")
        for ctx in browser.contexts:
            for page in ctx.pages:
                print(f"  - {page.url}")
                await page.screenshot(path='D:\\zhidao-auto-play\\zhidao\\current_page.png')
                print("    Screenshot saved")
        
        await browser.close()

asyncio.run(main())
