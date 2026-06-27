"""
ZhiDao Auto Player - Final Version
With proper output flushing
"""
import asyncio
import sys
from playwright.async_api import async_playwright

COURSE_ID = "495f5f58475d4859454a5858594d5b445f"

def log(msg):
    print(msg, flush=True)
    sys.stdout.flush()

async def main():
    log("=" * 50)
    log("ZhiDao Auto Player Starting...")
    log("=" * 50)
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page(viewport={'width': 1920, 'height': 1080})
        
        # Login
        log("\n[1] Please login manually in the browser...")
        await page.goto("https://passport.zhihuishu.com/login?service=https%3A%2F%2Fonlineservice-api.zhihuishu.com%2Fgateway%2Ff%2Fv1%2Flogin%2Fgologin%3Ffromurl%3Dhttps%253A%252F%252Fonlineweb.zhihuishu.com%252F")
        
        login_timeout = 600
        waited = 0
        while 'login' in page.url.lower() and waited < login_timeout:
            await asyncio.sleep(5)
            waited += 5
            log(f"  Waiting for login... ({waited}s)")
        
        if 'login' in page.url.lower():
            log("[ERROR] Login timeout!")
            return
        
        log("[OK] Logged in!")
        
        # Go to course study page
        log("\n[2] Going to study page...")
        await page.goto(f"https://studyvideoh5.zhihuishu.com/stuStudy?recruitAndCourseId={COURSE_ID}")
        await page.wait_for_load_state('networkidle', timeout=30000)
        await asyncio.sleep(10)
        log(f"[OK] Page: {page.url}")
        
        # Take screenshot
        await page.screenshot(path='D:\\zhidao-auto-play\\zhidao\\start.png')
        log("[OK] Screenshot: start.png")
        
        # Monitor videos
        log("\n[3] Monitoring for videos... (Ctrl+C to stop)")
        video_count = 0
        
        for i in range(120):  # 2 hours max
            try:
                # Check video
                video = await page.query_selector('video')
                if video:
                    info = await page.evaluate('''
                        () => {
                            const v = document.querySelector('video');
                            if (!v) return null;
                            return {
                                current: v.currentTime,
                                duration: v.duration,
                                paused: v.paused
                            };
                        }
                    ''')
                    if info and info['duration'] > 0:
                        pct = (info['current'] / info['duration']) * 100
                        log(f"  [{i+1}] Video: {pct:.1f}% - Paused: {info['paused']}")
                        
                        # Auto-play and set speed
                        if info['paused']:
                            await page.evaluate('document.querySelector("video").play()')
                        
                        # Check if completed
                        if pct >= 85:
                            log(f"  [OK] Video {video_count+1} completed!")
                            video_count += 1
                
                # Check for quiz popup
                try:
                    dialogs = await page.query_selector_all('.el-dialog')
                    for d in dialogs:
                        if await d.is_visible():
                            text = await d.text_content()
                            if any(kw in text for kw in ['题', '答', '选择', 'quiz', 'question']):
                                log(f"  [!] Quiz detected!")
                                # Click first option of each question
                                for _ in range(3):
                                    opts = await page.query_selector_all('.el-radio, .el-checkbox')
                                    for opt in opts[:4]:
                                        try:
                                            await opt.click()
                                            await asyncio.sleep(0.2)
                                        except:
                                            pass
                                    await asyncio.sleep(1)
                                
                                # Submit
                                btns = await page.query_selector_all('button')
                                for btn in btns:
                                    btn_text = await btn.text_content()
                                    if any(t in btn_text for t in ['提交', '确定', 'submit', 'confirm']):
                                        try:
                                            await btn.click()
                                            log("  [OK] Submitted!")
                                            break
                                        except:
                                            pass
                                break
                except:
                    pass
                    
            except Exception as e:
                log(f"  Error: {e}")
            
            await asyncio.sleep(60)  # Check every minute
        
        log(f"\n[Done] Completed {video_count} videos!")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
