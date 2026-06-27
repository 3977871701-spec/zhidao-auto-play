import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        try:
            browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
            print("Connected to Chrome!")
            
            for ctx in browser.contexts:
                for page in ctx.pages:
                    print(f"Page: {page.url}")
            
            await browser.close()
        except Exception as e:
            print(f"Failed: {e}")

asyncio.run(main())
