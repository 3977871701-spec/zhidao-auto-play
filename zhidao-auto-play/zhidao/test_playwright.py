"""Test if Playwright works"""
import asyncio
from playwright.async_api import async_playwright

async def test():
    print("Testing Playwright...")
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        await page.goto("https://www.baidu.com")
        print("Page loaded!")
        await asyncio.sleep(3)
        await browser.close()
    print("Test complete!")

asyncio.run(test())
