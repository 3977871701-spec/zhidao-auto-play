"""
关闭弹窗并切换视频
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    print(f"URL: {page.url}")
                    
                    # 关闭所有弹窗
                    print("\n[1] Closing dialogs...")
                    await page.evaluate("""
                        () => {
                            // 关闭提示弹窗
                            const hints = document.querySelectorAll('.el-message-box, .el-dialog, [role="dialog"]');
                            hints.forEach(h => {
                                const closeBtn = h.querySelector('.el-message-box__headerbtn, .el-dialog__headerbtn, [aria-label="关闭"]');
                                if (closeBtn) closeBtn.click();
                            });
                            
                            // 点击确定按钮
                            const okBtns = document.querySelectorAll('button');
                            okBtns.forEach(btn => {
                                if (btn.innerText.includes('确定') || btn.innerText.includes('我知道了') || btn.innerText.includes('同意')) {
                                    btn.click();
                                }
                            });
                        }
                    """)
                    await asyncio.sleep(1)
                    
                    # 获取视频状态
                    info = await page.evaluate("""
                        () => {
                            const vs = document.querySelectorAll('video');
                            if (vs.length > 0) {
                                return {
                                    time: vs[0].currentTime,
                                    duration: vs[0].duration,
                                    speed: vs[0].playbackRate
                                };
                            }
                            return null;
                        }
                    """)
                    print(f"\n[2] Video: {info['time']:.0f}s / {info['duration']:.0f}s, {info['speed']}x")
                    
                    # 查找当前播放的视频
                    print("\n[3] Finding current video...")
                    result = await page.evaluate("""
                        () => {
                            const items = document.querySelectorAll('li');
                            let current = null;
                            
                            for (const item of items) {
                                const text = item.innerText || '';
                                if (text.match(/^\\d+\\.\\d+/)) {
                                    const cn = item.className || '';
                                    if (cn.includes('current') || cn.includes('active')) {
                                        current = {
                                            text: text.substring(0, 60),
                                            hasCheck: cn.includes('finished')
                                        };
                                        break;
                                    }
                                }
                            }
                            
                            return JSON.stringify(current);
                        }
                    """)
                    
                    import json
                    current = json.loads(result) if result else None
                    
                    if current:
                        print(f"Current: {current['text']}")
                        print(f"Has check: {current['hasCheck']}")
                    
                    # 如果视频快播完且有打勾，切换下一个
                    if info and current:
                        progress = info['time'] / info['duration'] * 100
                        
                        if current['hasCheck'] or progress > 99:
                            print("\n[4] Switching to next video...")
                            
                            await page.evaluate("""
                                () => {
                                    const items = document.querySelectorAll('li');
                                    let found = false;
                                    
                                    for (const item of items) {
                                        const text = item.innerText || '';
                                        if (text.match(/^\\d+\\.\\d+/)) {
                                            const cn = item.className || '';
                                            if (found) {
                                                item.click();
                                                return;
                                            }
                                            if (cn.includes('current') || cn.includes('active')) {
                                                found = true;
                                            }
                                        }
                                    }
                                }
                            """)
                            
                            await asyncio.sleep(3)
                            await page.evaluate('document.querySelectorAll("video")[0].playbackRate = 1.5')
                            await page.evaluate('document.querySelectorAll("video")[0].play()')
                            print("[OK] Switched and playing at 1.5x")
                        else:
                            print(f"\n[OK] Video still playing ({progress:.1f}%), continuing...")
                            await page.evaluate('document.querySelectorAll("video")[0].play()')
                    else:
                        # 确保视频在播放
                        await page.evaluate('document.querySelectorAll("video")[0].play()')
                    
                    # 最终检查
                    final_info = await page.evaluate("""
                        () => {
                            const vs = document.querySelectorAll('video');
                            if (vs.length > 0) {
                                return {
                                    time: vs[0].currentTime,
                                    duration: vs[0].duration,
                                    speed: vs[0].playbackRate,
                                    paused: vs[0].paused
                                };
                            }
                            return null;
                        }
                    """)
                    
                    print(f"\n[5] Final: {final_info['time']:.0f}s / {final_info['duration']:.0f}s, {final_info['speed']}x, paused={final_info['paused']}")
                    
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\after_fix.png")
                    print("\n[Screenshot] saved")
        
        await browser.close()

asyncio.run(main())
