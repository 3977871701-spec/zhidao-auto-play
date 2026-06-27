import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        print("所有页面:")
        for ctx in browser.contexts:
            for i, page in enumerate(ctx.pages):
                print(f"  [{i}] {page.url}")

asyncio.run(main())
