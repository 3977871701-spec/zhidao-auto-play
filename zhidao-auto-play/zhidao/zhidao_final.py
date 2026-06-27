"""
智慧职教自动播放器 - 最终版
支持视频自动播放和答题处理
"""

import asyncio
import sys
from playwright.async_api import async_playwright

# Course config
COURSE_ID = "495f5f58475d4859454a5858594d5b445f"
PLAYBACK_SPEED = 1.0
MIN_WATCH_PERCENT = 0.85

async def main():
    print("=" * 50)
    print("ZhiDao Auto Player Starting...")
    print("=" * 50)
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page(viewport={'width': 1920, 'height': 1080})
        
        # Step 1: Login
        print("\n[Step 1] Please login manually...")
        await page.goto("https://passport.zhihuishu.com/login?service=https%3A%2F%2Fonlineservice-api.zhihuishu.com%2Fgateway%2Ff%2Fv1%2Flogin%2Fgologin%3Ffromurl%3Dhttps%253A%252F%252Fonlineweb.zhihuishu.com%252F")
        
        while 'login' in page.url.lower():
            await asyncio.sleep(2)
        
        print("[OK] Login successful!")
        
        # Step 2: Go to course
        print(f"\n[Step 2] Going to course: {COURSE_ID}")
        await page.goto(f"https://onlineweb.zhihuishu.com/onlinestuh5?courseId={COURSE_ID}")
        await page.wait_for_load_state('networkidle', timeout=30000)
        await asyncio.sleep(10)
        
        print(f"[OK] Course page loaded: {page.url}")
        
        # Step 3: Find and click course catalog/目录
        print("\n[Step 3] Looking for course catalog...")
        
        # Try to find and click the catalog tab
        try:
            # Method 1: Click by text
            try:
                tab = await page.wait_for_selector('text=目录', timeout=5000)
                if tab:
                    await tab.click()
                    print("[OK] Clicked '目录' tab")
                    await asyncio.sleep(3)
            except:
                pass
            
            # Method 2: Try common selectors
            selectors = ['.tab-item', '[class*="catalog"]', '.course-catalog', '#catalog']
            for sel in selectors:
                try:
                    elem = await page.query_selector(sel)
                    if elem:
                        await elem.click()
                        print(f"[OK] Clicked element: {sel}")
                        await asyncio.sleep(2)
                        break
                except:
                    pass
        except Exception as e:
            print(f"[Warning] Tab click issue: {e}")
        
        # Step 4: Find video list
        print("\n[Step 4] Looking for video list...")
        await asyncio.sleep(5)
        
        # Scroll to load all content
        for _ in range(10):
            await page.evaluate('window.scrollBy(0, 300)')
            await asyncio.sleep(0.5)
        
        # Try to find clickable video items
        video_found = False
        try:
            # Look for elements that might be video/chapter items
            selectors = [
                'li[class*="item"]',
                '.video-item',
                '.lesson-item',
                '.chapter-item',
                '[class*="video-item"]',
                '[class*="lesson-item"]',
            ]
            
            for sel in selectors:
                items = await page.query_selector_all(sel)
                if items and len(items) > 0:
                    print(f"[OK] Found {len(items)} items with selector: {sel}")
                    video_found = True
                    
                    # Try to click the first video
                    if items:
                        print(f"Clicking first item: {items[0]}")
                        await items[0].click()
                        await asyncio.sleep(5)
                        break
        except Exception as e:
            print(f"[Warning] Video finding issue: {e}")
        
        if not video_found:
            print("[Warning] No video items found with standard selectors")
            print("The page structure may be different. Please check the screenshots.")
        
        # Step 5: Wait and monitor video playback
        print("\n[Step 5] Starting video playback monitoring...")
        
        for video_num in range(1, 100):  # Monitor up to 100 videos
            try:
                # Check for video element
                video_exists = await page.query_selector('video')
                if video_exists:
                    # Get current time and duration
                    try:
                        progress = await page.evaluate('''
                            () => {
                                const v = document.querySelector('video');
                                if (v) {
                                    return {
                                        current: v.currentTime,
                                        duration: v.duration,
                                        paused: v.paused
                                    };
                                }
                                return null;
                            }
                        ''')
                        
                        if progress and progress['duration'] > 0:
                            percent = (progress['current'] / progress['duration']) * 100
                            print(f"Video {video_num}: {percent:.1f}% ({progress['current']:.0f}s / {progress['duration']:.0f}s) - Paused: {progress['paused']}")
                            
                            # Set playback speed
                            await page.evaluate(f'document.querySelector("video").playbackRate = {PLAYBACK_SPEED}')
                            
                            # Check if completed
                            if percent >= MIN_WATCH_PERCENT * 100:
                                print(f"[OK] Video {video_num} completed!")
                                
                    except Exception as e:
                        print(f"Progress check error: {e}")
                
                # Check for quiz/popup
                try:
                    dialog = await page.query_selector('.el-dialog')
                    if dialog and await dialog.is_visible():
                        print("[Quiz] Detected quiz popup, attempting to answer...")
                        # Try to find and click an answer option
                        options = await page.query_selector_all('.el-radio, .el-checkbox, input[type="radio"], input[type="checkbox"]')
                        if options:
                            for opt in options[:4]:  # Click first few options
                                try:
                                    await opt.click()
                                    await asyncio.sleep(0.3)
                                except:
                                    pass
                            print("[Quiz] Clicked some options")
                        
                        # Try to submit
                        submit_btn = await page.query_selector('button:has-text("提交"), button:has-text("确定"), .confirm-btn, .submit-btn')
                        if submit_btn:
                            await submit_btn.click()
                            print("[Quiz] Submitted answer")
                except:
                    pass
                
                await asyncio.sleep(5)
                
            except Exception as e:
                print(f"Monitoring error: {e}")
                await asyncio.sleep(5)
        
        print("\n[Done] Monitoring complete!")
        await asyncio.sleep(60)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
