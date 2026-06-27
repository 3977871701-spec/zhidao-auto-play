"""
智慧职教 - 简化版自动播放器
直接跳转到视频学习页面
"""

import asyncio
import sys
from playwright.async_api import async_playwright

COURSE_ID = "495f5f58475d4859454a5858594d5b445f"
PLAYBACK_SPEED = 1.0

async def main():
    print("=" * 60)
    print("ZhiDao Auto Player - Simple Version")
    print("=" * 60)
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page(viewport={'width': 1920, 'height': 1080})
        
        # Login first
        print("\n[1] Login required - please complete manually...")
        await page.goto("https://passport.zhihuishu.com/login?service=https%3A%2F%2Fonlineservice-api.zhihuishu.com%2Fgateway%2Ff%2Fv1%2Flogin%2Fgologin%3Ffromurl%3Dhttps%253A%252F%252Fonlineweb.zhihuishu.com%252F")
        
        # Wait for login
        login_timeout = 300  # 5 minutes max
        waited = 0
        while 'login' in page.url.lower() and waited < login_timeout:
            await asyncio.sleep(5)
            waited += 5
            print(f"  Waiting for login... ({waited}s)")
        
        if 'login' in page.url.lower():
            print("[ERROR] Login timeout!")
            return
        
        print("[OK] Logged in!")
        
        # Direct to study page (this is where videos actually are)
        print("\n[2] Going to study page...")
        study_url = f"https://studyvideoh5.zhihuishu.com/stuStudy?recruitAndCourseId={COURSE_ID}"
        await page.goto(study_url)
        await page.wait_for_load_state('networkidle', timeout=30000)
        await asyncio.sleep(10)
        
        print(f"[OK] Page loaded: {page.url}")
        
        # Take screenshot to see what we have
        await page.screenshot(path='D:\\zhidao-auto-play\\zhidao\\study_page.png')
        print("[OK] Screenshot saved: study_page.png")
        
        # Look for clickable elements
        print("\n[3] Looking for video elements...")
        
        # Get all clickable elements
        try:
            # Find all elements that might be videos
            all_elements = await page.query_selector_all('div, li, a, span')
            print(f"   Total elements found: {len(all_elements)}")
            
            # Try to find elements with video-related text
            keywords = ['视频', '课时', '播放', 'lesson', 'video', 'chapter']
            for kw in keywords:
                count = await page.evaluate(f'''
                    () => {{
                        const els = document.querySelectorAll('*');
                        let count = 0;
                        for (let el of els) {{
                            if (el.textContent && el.textContent.includes('{kw}') && el.textContent.length < 100) {{
                                count++;
                            }}
                        }}
                        return count;
                    }}
                ''')
                if count > 0:
                    print(f"   Elements with '{kw}': {count}")
        except Exception as e:
            print(f"   Analysis error: {e}")
        
        # Try clicking on the page to see if we can start a video
        print("\n[4] Attempting to find video...")
        
        # Check for video element
        video = await page.query_selector('video')
        if video:
            print("[OK] Video element found!")
            await page.evaluate('document.querySelector("video").playbackRate = 1.5')
            await page.evaluate('document.querySelector("video").play()')
        else:
            print("[INFO] No video element visible yet")
        
        # Wait and monitor
        print("\n[5] Monitoring page - press Ctrl+C to stop...")
        for minute in range(60):  # Monitor for 60 iterations
            try:
                # Check for video
                video = await page.query_selector('video')
                if video:
                    progress = await page.evaluate('''
                        () => {
                            const v = document.querySelector('video');
                            return v ? {current: v.currentTime, duration: v.duration, paused: v.paused} : null;
                        }
                    ''')
                    if progress and progress['duration'] > 0:
                        pct = (progress['current'] / progress['duration']) * 100
                        print(f"   Minute {minute+1}: Video {pct:.1f}% - Paused: {progress['paused']}")
                
                # Check for popup quiz
                try:
                    popup = await page.query_selector('.el-dialog[style*="display: none"], .el-dialog:not([style*="display: none"])')
                    if popup and await popup.is_visible():
                        print(f"   Minute {minute+1}: Quiz popup detected!")
                        # Try to answer
                        for _ in range(3):
                            opts = await page.query_selector_all('.el-radio, .el-checkbox, input')
                            if opts:
                                for opt in opts[:4]:
                                    try:
                                        await opt.click()
                                        await asyncio.sleep(0.2)
                                    except:
                                        pass
                except:
                    pass
                    
            except Exception as e:
                print(f"   Error: {e}")
            
            await asyncio.sleep(60)  # Check every minute
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
