"""
智慧职教 - 优化版自动播放器 v3
"""

import asyncio
import json
import sys
from playwright.async_api import async_playwright

async def main():
    print("Starting browser...")
    sys.stdout.flush()
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page(viewport={'width': 1920, 'height': 1080})
        
        # Login
        print("Please login manually...")
        sys.stdout.flush()
        await page.goto("https://passport.zhihuishu.com/login?service=https%3A%2F%2Fonlineservice-api.zhihuishu.com%2Fgateway%2Ff%2Fv1%2Flogin%2Fgologin%3Ffromurl%3Dhttps%253A%252F%252Fonlineweb.zhihuishu.com%252F")
        
        while 'login' in page.url.lower():
            await asyncio.sleep(2)
        
        print("Login successful!")
        sys.stdout.flush()
        
        # Go to course
        course_id = "495f5f58475d4859454a5858594d5b445f"
        print("Going to course...")
        sys.stdout.flush()
        await page.goto(f"https://onlineweb.zhihuishu.com/onlinestuh5?courseId={course_id}")
        await page.wait_for_load_state('networkidle', timeout=30000)
        await asyncio.sleep(8)
        
        print(f"Current URL: {page.url}")
        sys.stdout.flush()
        
        # Take screenshot
        await page.screenshot(path='D:\\zhidao-auto-play\\zhidao\\course_page.png')
        print("Screenshot saved: course_page.png")
        sys.stdout.flush()
        
        # Find and click course catalog tab
        print("Looking for course catalog tab...")
        sys.stdout.flush()
        
        # Try different selectors
        catalog_selectors = [
            "text=Course Catalog",
            "text=课程目录", 
            "text=目录",
            ".tab-item",
            "[class*='tab']",
            "[class*='catalog']",
        ]
        
        for sel in catalog_selectors:
            try:
                elem = await page.query_selector(sel)
                if elem:
                    print(f"Found element: {sel}")
                    sys.stdout.flush()
                    await elem.click()
                    await asyncio.sleep(3)
                    break
            except:
                pass
        
        # Take another screenshot
        await page.screenshot(path='D:\\zhidao-auto-play\\zhidao\\after_click.png')
        
        # Get page text
        try:
            body_text = await page.inner_text('body')
            print(f"Page text (first 300 chars): {body_text[:300]}")
            sys.stdout.flush()
        except:
            pass
        
        # Find video items
        print("Looking for video items...")
        sys.stdout.flush()
        
        # Scroll the page
        await page.evaluate('window.scrollTo(0, 0)')
        await asyncio.sleep(1)
        
        for _ in range(10):
            await page.evaluate('window.scrollBy(0, 200)')
            await asyncio.sleep(0.3)
        
        # Get all elements with specific patterns
        selectors_to_try = [
            'li',
            'a',
            '[class*="item"]',
            '[class*="video"]',
            '[class*="lesson"]',
            '[class*="chapter"]',
        ]
        
        for sel in selectors_to_try:
            try:
                elements = await page.query_selector_all(sel)
                count = len(elements)
                if count > 0:
                    print(f"Selector '{sel}': {count} elements")
                    sys.stdout.flush()
            except:
                pass
        
        # Final screenshot
        await page.screenshot(path='D:\\zhidao-auto-play\\zhidao\\final.png')
        print("Final screenshot saved")
        sys.stdout.flush()
        
        print("Done. Check the screenshots.")
        await asyncio.sleep(60)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
