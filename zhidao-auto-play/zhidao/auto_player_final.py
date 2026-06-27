"""
知到视频自动播放器 - 自动播放+答题处理
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

print("="*60)
print("ZhiDao Auto Player v2")
print("="*60)

async def main():
    async with async_playwright() as p:
        print("\n[1] Connecting to Chrome...")
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        print("[OK] Connected!")
        
        # 找到视频页面
        target_page = None
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    target_page = page
                    break
        
        if not target_page:
            print("[ERROR] Video page not found!")
            await browser.close()
            return
        
        print(f"[OK] Page: {target_page.url[:50]}...")
        
        # 设置1.5倍速
        print("\n[2] Setting playback speed to 1.5x...")
        await target_page.evaluate('document.querySelector("video").playbackRate = 1.5')
        print("[OK] Speed set!")
        
        # 开始播放
        print("\n[3] Starting video...")
        await target_page.evaluate('document.querySelector("video").play()')
        print("[OK] Playing!")
        
        # 监控循环
        print("\n[4] Starting monitoring (Ctrl+C to stop)...")
        print("-"*60)
        
        quiz_count = 0
        last_check = 0
        
        while True:
            await asyncio.sleep(3)
            
            try:
                # 获取视频状态
                info = await target_page.evaluate('''
                    () => {
                        const v = document.querySelector("video");
                        if (!v) return null;
                        return {
                            paused: v.paused,
                            time: v.currentTime,
                            duration: v.duration,
                            speed: v.playbackRate
                        };
                    }
                ''')
                
                if info:
                    progress = info['time']/info['duration']*100 if info['duration'] > 0 else 0
                    status = ">" if not info['paused'] else "||"
                    print(f"{status} {info['time']:.0f}s/{info['duration']:.0f}s ({progress:.0f}%) | {info['speed']}x", end="\r")
                
                # 检查答题弹窗 (每5秒检查一次)
                last_check += 1
                if last_check >= 2:
                    last_check = 0
                    
                    dialog = await target_page.evaluate('''
                        () => {
                            // 查找所有可能的弹窗
                            const selectors = [
                                '.el-dialog__wrapper', 
                                '.el-dialog', 
                                '[role="dialog"]',
                                '.dialog-wrapper',
                                '.quiz-dialog'
                            ];
                            
                            for (const sel of selectors) {
                                const d = document.querySelector(sel);
                                if (d && window.getComputedStyle(d).display !== 'none') {
                                    return d.innerText;
                                }
                            }
                            return null;
                        }
                    ''')
                    
                    if dialog and len(dialog) > 20:
                        print(f"\n{'='*60}")
                        print("[!] QUIZ DETECTED!")
                        print(f"{'='*60}")
                        print(dialog[:300])
                        print("="*60)
                        
                        quiz_count += 1
                        
                        # 尝试自动答题
                        print("\n[Trying auto-answer...]")
                        
                        # 查找并点击选项
                        clicked = await target_page.evaluate('''
                            () => {
                                // 尝试点击第一个可见的选项
                                const options = document.querySelectorAll(
                                    '.el-radio__input, .el-checkbox__input, .option-item, [class*="option"]'
                                );
                                for (const opt of options) {
                                    if (opt.offsetParent !== null) {
                                        opt.click();
                                        return opt.innerText || 'clicked';
                                    }
                                }
                                return null;
                            }
                        ''')
                        
                        if clicked:
                            print(f"[OK] Clicked option: {clicked}")
                            await asyncio.sleep(0.5)
                            
                            # 尝试提交
                            submitted = await target_page.evaluate('''
                                () => {
                                    const btns = document.querySelectorAll('button');
                                    for (const btn of btns) {
                                        const text = btn.innerText;
                                        if (text.includes('提交') || text.includes('确定') || text.includes('确认')) {
                                            btn.click();
                                            return text;
                                        }
                                    }
                                    return null;
                                }
                            ''')
                            
                            if submitted:
                                print(f"[OK] Submitted: {submitted}")
                            else:
                                print("[!] Submit button not found - try manually")
                        else:
                            print("[!] No clickable option found")
                        
                        print(f"\n[Info] Quiz #{quiz_count} detected at {info['time']:.0f}s")
                        print("-"*60)
                
            except Exception as e:
                print(f"\n[Error] {e}")
            
            # 如果视频播放完成，尝试跳到下一个
            if info and info['time'] >= info['duration'] * 0.85:
                print(f"\n[OK] Video 85% complete!")
                await asyncio.sleep(2)

        print(f"\n\n[Summary] Total quizzes handled: {quiz_count}")
        await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n[Stopped]")
