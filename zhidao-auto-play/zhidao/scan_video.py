"""
扫描视频页面状态
"""
import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        try:
            browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
            
            for ctx in browser.contexts:
                for page in ctx.pages:
                    if 'studyvideoh5' in page.url:
                        print(f"Page: {page.url}")
                        print(f"Title: {await page.title()}")
                        
                        # 获取视频状态
                        video_info = await page.evaluate('''
                            () => {
                                const v = document.querySelector('video');
                                if (!v) return null;
                                return {
                                    found: true,
                                    paused: v.paused,
                                    currentTime: v.currentTime,
                                    duration: v.duration,
                                    playbackRate: v.playbackRate
                                };
                            }
                        ''')
                        
                        if video_info:
                            print(f"\n[VIDEO]")
                            print(f"  Duration: {video_info['duration']:.0f}s ({video_info['duration']/60:.1f}min)")
                            print(f"  Current: {video_info['currentTime']:.0f}s ({video_info['currentTime']/60:.1f}min)")
                            print(f"  Progress: {video_info['currentTime']/video_info['duration']*100:.1f}%")
                            print(f"  Status: {'Playing' if not video_info['paused'] else 'Paused'}")
                            print(f"  Speed: {video_info['playbackRate']}x")
                        
                        # 查找答题弹窗
                        print("\n[QUIZ CHECK]")
                        quiz_found = False
                        
                        dialogs = await page.query_selector_all('.el-dialog, .dialog, [role="dialog"], .popup, .modal')
                        for dlg in dialogs:
                            try:
                                if await dlg.is_visible():
                                    text = await dlg.inner_text()
                                    if text and len(text) > 10:
                                        print(f"  Found popup: {text[:300]}...")
                                        quiz_found = True
                            except:
                                pass
                        
                        if not quiz_found:
                            print("  No quiz popup found")
                        
                        # 截图
                        await page.screenshot(path='D:\\zhidao-auto-play\\zhidao\\video_status.png')
                        print("\nScreenshot saved: video_status.png")
            
            await browser.close()
            
        except Exception as e:
            print(f"Error: {e}")

asyncio.run(main())
