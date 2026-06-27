import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        for ctx in browser.contexts:
            for page in ctx.pages:
                if "studyvideoh5" in page.url:
                    print(f"URL: {page.url}")
                    
                    # 设置速度并播放
                    await page.evaluate('document.querySelector("video").playbackRate = 1.5')
                    await page.evaluate('document.querySelector("video").play()')
                    await asyncio.sleep(2)
                    
                    info = await page.evaluate('''
                        () => {
                            const v = document.querySelector("video");
                            return v ? {
                                time: v.currentTime, 
                                duration: v.duration, 
                                speed: v.playbackRate, 
                                paused: v.paused
                            } : null;
                        }
                    ''')
                    
                    if info:
                        print(f"Video: {info['time']:.0f}s / {info['duration']:.0f}s")
                        print(f"Speed: {info['speed']}x")
                        print(f"Status: {'Paused' if info['paused'] else 'Playing'}")
                        
                        if info['time'] >= info['duration'] and info['duration'] > 0:
                            print("\nVideo completed! Looking for next...")
                            
                            # 尝试点击下一个视频
                            next_clicked = await page.evaluate('''
                                () => {
                                    // 查找当前播放视频的下一个
                                    const items = document.querySelectorAll("li");
                                    for (let i = 0; i < items.length; i++) {
                                        const item = items[i];
                                        // 检查是否有播放中标记
                                        const playing = item.querySelector("[class*='playing'], .active, [class*='current']");
                                        if (playing) {
                                            // 点击下一个
                                            const next = items[i + 1];
                                            if (next) {
                                                next.click();
                                                return "clicked next item";
                                            }
                                        }
                                    }
                                    return "not found";
                                }
                            ''')
                            print(f"Next: {next_clicked}")
                            
                            await asyncio.sleep(2)
                            
                            # 检查新视频
                            info2 = await page.evaluate('''
                                () => {
                                    const v = document.querySelector("video");
                                    return v ? {
                                        time: v.currentTime, 
                                        duration: v.duration, 
                                        speed: v.playbackRate
                                    } : null;
                                }
                            ''')
                            if info2:
                                print(f"New video: {info2['time']:.0f}s / {info2['duration']:.0f}s, {info2['speed']}x")
                    
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\resumed.png")
                    print("\nScreenshot saved")
        
        await browser.close()

asyncio.run(main())
