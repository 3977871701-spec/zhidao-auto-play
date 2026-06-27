"""
保持视频页面活跃，防止跳转
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

VIDEO_URL = "https://studyvideoh5.zhihuishu.com/stuStudy?recruitAndCourseId=495f5f58475d4859454a5858594d5b445f"

async def main():
    print("="*50)
    print("ZhiDao - Keep Video Page Active")
    print("="*50)
    
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        target_page = None
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                print(f"Found: {page.url[:60]}")
                
                if 'studyvideoh5' in page.url:
                    target_page = page
                elif page.url == "https://www.zhihuishu.com/":
                    # 导航回视频页面
                    print("Navigating back to video page...")
                    await page.goto(VIDEO_URL)
                    await asyncio.sleep(3)
                    target_page = page
        
        if not target_page:
            print("[Error] No video page found")
            await browser.close()
            return
        
        print(f"[OK] Using: {target_page.url}")
        
        # 防止跳转
        await target_page.route("**/*zhihuishu.com/**", lambda route: route.continue_() if "passport" not in route.request.url and "login" not in route.request.url else route.abort())
        
        # 设置速度
        await target_page.evaluate('document.querySelectorAll("video")[0].playbackRate = 1.5')
        
        print("[OK] Playing at 1.5x")
        print("[OK] Monitoring... (Ctrl+C to stop)")
        print("-"*50)
        
        videos_completed = 0
        quiz_count = 0
        last_url = target_page.url
        
        while True:
            await asyncio.sleep(2)
            
            try:
                # 检查URL
                current_url = target_page.url
                if 'studyvideoh5' not in current_url:
                    print(f"\n[Redirect] {current_url}")
                    print("[Reconnecting] Going back to video page...")
                    await target_page.goto(VIDEO_URL)
                    await asyncio.sleep(3)
                    await target_page.evaluate('document.querySelectorAll("video")[0].playbackRate = 1.5')
                
                # 获取视频状态
                info = await target_page.evaluate("""
                    () => {
                        const vs = document.querySelectorAll('video');
                        if (vs.length === 0) return null;
                        const v = vs[0];
                        
                        let current = null;
                        const items = document.querySelectorAll('li');
                        for (const item of items) {
                            const text = item.innerText || '';
                            if (text.match(/^\\d+\\.\\d+/)) {
                                const cn = item.className || '';
                                if (cn.includes('current') || cn.includes('active')) {
                                    current = {
                                        text: text.substring(0, 35),
                                        hasCheck: cn.includes('finished') || item.querySelector('[class*="check"]')
                                    };
                                    break;
                                }
                            }
                        }
                        
                        return {
                            time: v.currentTime,
                            duration: v.duration,
                            current: current
                        };
                    }
                """)
                
                if info:
                    current = info.get('current', {})
                    progress = info['time'] / info['duration'] * 100 if info['duration'] > 0 else 0
                    check = "[V]" if current.get('hasCheck') else "[ ]"
                    
                    print(f"> {current.get('text', 'N/A'):<25} {info['time']:.0f}s/{info['duration']:.0f}s ({progress:.0f}%) {check}", end="\r")
                    
                    # 答题检测
                    has_quiz = await target_page.evaluate("""
                        () => {
                            const d = document.querySelector('.el-dialog__wrapper');
                            if (!d) return false;
                            const style = window.getComputedStyle(d);
                            return style.display !== 'none' && d.innerText.includes('题') && d.innerText.includes('选');
                        }
                    """)
                    
                    if has_quiz:
                        print(f"\n[!] Quiz detected!")
                        quiz_count += 1
                        
                        await target_page.evaluate("""
                            () => {
                                const d = document.querySelector('.el-dialog__wrapper');
                                const opt = d?.querySelector('.el-radio, [class*="option"]');
                                if (opt) opt.click();
                            }
                        """)
                        await asyncio.sleep(0.3)
                        
                        await target_page.evaluate("""
                            () => {
                                const d = document.querySelector('.el-dialog__wrapper');
                                d?.querySelectorAll('button').forEach(btn => {
                                    if (btn.innerText.includes('提交') || btn.innerText.includes('确定')) btn.click();
                                });
                            }
                        """)
                        print("    [OK] Answered")
                    
                    # 打勾完成切换
                    if current.get('hasCheck'):
                        videos_completed += 1
                        print(f"\n[OK] Video {videos_completed} completed!")
                        
                        await asyncio.sleep(1)
                        
                        next_v = await target_page.evaluate("""
                            () => {
                                const items = document.querySelectorAll('li');
                                let found = false;
                                for (const item of items) {
                                    const text = item.innerText || '';
                                    if (text.match(/^\\d+\\.\\d+/)) {
                                        const cn = item.className || '';
                                        if (found) { item.click(); return text.substring(0, 40); }
                                        if (cn.includes('current') || cn.includes('active')) found = true;
                                    }
                                }
                                return null;
                            }
                        """)
                        
                        if next_v:
                            print(f"    -> {next_v}")
                            await asyncio.sleep(3)
                            await target_page.evaluate('document.querySelectorAll("video")[0].playbackRate = 1.5')
                        else:
                            print("    [DONE] Course complete!")
                            break
                        
                        print("-"*50)
            
            except Exception as e:
                print(f"\n[Error] {e}")
        
        print(f"\n[Summary] Videos: {videos_completed}, Quizzes: {quiz_count}")
        await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[Stopped]")
