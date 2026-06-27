"""
防检测播放器
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

async def main():
    print("="*50)
    print("ZhiDao Player - Anti-Detection")
    print("="*50)
    
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    print("[OK] Connected to video page")
                    
                    await page.evaluate('document.querySelectorAll("video")[0].playbackRate = 1.5')
                    print("[OK] Speed 1.5x")
                    
                    print("\n[Monitor] Press Ctrl+C to stop")
                    print("-"*50)
                    
                    videos_completed = 0
                    quiz_count = 0
                    
                    while True:
                        await asyncio.sleep(2)
                        
                        try:
                            status = await page.evaluate("""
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
                                                    text: text.substring(0, 45),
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
                            
                            if not status:
                                continue
                            
                            current = status.get('current', {})
                            video = status
                            
                            progress = video['time'] / video['duration'] * 100 if video['duration'] > 0 else 0
                            check = "[V]" if current.get('hasCheck') else "[ ]"
                            
                            print(f"> {current.get('text', 'N/A'):<30} {video['time']:.0f}s/{video['duration']:.0f}s ({progress:.0f}%) {check}", end="\r")
                            
                            # Quiz detection
                            has_quiz = await page.evaluate("""
                                () => {
                                    const d = document.querySelector('.el-dialog__wrapper');
                                    if (!d) return false;
                                    const style = window.getComputedStyle(d);
                                    if (style.display === 'none') return false;
                                    return d.innerText.includes('题') && d.innerText.includes('选');
                                }
                            """)
                            
                            if has_quiz:
                                print(f"\n[!] Quiz #{quiz_count + 1}!")
                                quiz_count += 1
                                
                                await page.evaluate("""
                                    () => {
                                        const d = document.querySelector('.el-dialog__wrapper');
                                        if (!d) return;
                                        const opt = d.querySelector('.el-radio, [class*="option"]');
                                        if (opt) opt.click();
                                    }
                                """)
                                await asyncio.sleep(0.3)
                                
                                await page.evaluate("""
                                    () => {
                                        const d = document.querySelector('.el-dialog__wrapper');
                                        const btns = d?.querySelectorAll('button');
                                        btns?.forEach(btn => {
                                            if (btn.innerText.includes('提交') || btn.innerText.includes('确定')) {
                                                btn.click();
                                            }
                                        });
                                    }
                                """)
                                print("    [OK] Answered")
                            
                            # Check for completion
                            if current.get('hasCheck'):
                                videos_completed += 1
                                print(f"\n[OK] Video {videos_completed} completed!")
                                
                                await asyncio.sleep(1)
                                
                                next_video = await page.evaluate("""
                                    () => {
                                        const items = document.querySelectorAll('li');
                                        let found = false;
                                        for (const item of items) {
                                            const text = item.innerText || '';
                                            if (text.match(/^\\d+\\.\\d+/)) {
                                                const cn = item.className || '';
                                                if (found) {
                                                    item.click();
                                                    return text.substring(0, 40);
                                                }
                                                if (cn.includes('current') || cn.includes('active')) {
                                                    found = true;
                                                }
                                            }
                                        }
                                        return null;
                                    }
                                """)
                                
                                if next_video:
                                    print(f"    -> Next: {next_video}")
                                    await asyncio.sleep(3)
                                    await page.evaluate('document.querySelectorAll("video")[0].playbackRate = 1.5')
                                else:
                                    print("    [DONE] No more videos")
                                    break
                                
                                print("-"*50)
                        
                        except Exception as e:
                            print(f"\n[Error] {e}")
                    
                    await browser.close()
                    print(f"\n[Summary] Videos: {videos_completed}, Quizzes: {quiz_count}")
                    return
        
        print("[Error] Video page not found")
        await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[Stopped]")
