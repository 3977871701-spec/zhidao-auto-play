"""
关闭提示弹窗并切换视频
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
                    
                    # 关闭提示弹窗
                    print("\n[1] Closing hint dialog...")
                    await page.evaluate("""
                        () => {
                            // 方法1: 点击确定/我知道了
                            const btns = document.querySelectorAll('button');
                            for (const btn of btns) {
                                const text = btn.innerText.trim();
                                if (text.includes('确定') || text.includes('我知道了') || text.includes('同意')) {
                                    btn.click();
                                    console.log('Clicked:', text);
                                    return;
                                }
                            }
                            
                            // 方法2: 关闭按钮
                            const closeBtn = document.querySelector('.el-message-box__headerbtn, .el-dialog__headerbtn, [aria-label="关闭"]');
                            if (closeBtn) {
                                closeBtn.click();
                                console.log('Clicked close button');
                            }
                        }
                    """)
                    await asyncio.sleep(1)
                    
                    # 再次检查并关闭
                    await page.evaluate("""
                        () => {
                            const dialogs = document.querySelectorAll('[role="dialog"], .el-dialog, .el-message-box');
                            dialogs.forEach(d => {
                                const style = window.getComputedStyle(d);
                                if (style.display !== 'none') {
                                    // 尝试点击任何可见按钮
                                    const btns = d.querySelectorAll('button');
                                    btns.forEach(btn => btn.click());
                                }
                            });
                        }
                    """)
                    await asyncio.sleep(0.5)
                    
                    # 检查视频状态
                    info = await page.evaluate("""
                        () => {
                            const v = document.querySelector("video");
                            return v ? {
                                time: v.currentTime,
                                duration: v.duration,
                                speed: v.playbackRate
                            } : null;
                        }
                    """)
                    
                    if info:
                        print(f"\n[2] Video: {info['time']:.0f}s / {info['duration']:.0f}s, {info['speed']}x")
                        
                        # 设置速度
                        await page.evaluate('document.querySelector("video").playbackRate = 1.5')
                        await page.evaluate('document.querySelector("video").play()')
                        print("[3] Set to 1.5x and playing")
                    else:
                        print("\n[Error] No video found!")
                    
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\after_hint_close.png")
                    print("\n[Screenshot] Saved")
        
        await browser.close()

asyncio.run(main())
