"""
检查视频完成打勾状态
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

async def check_video_completed(page):
    """检查当前视频是否有打勾"""
    result = await page.evaluate("""
        () => {
            // 查找所有视频项
            const videos = [];
            const items = document.querySelectorAll('li');
            
            items.forEach((item, index) => {
                const text = item.innerText || '';
                const className = item.className || '';
                
                // 检查是否有视频章节号
                if (text.match(/^\\d+\\.\\d+/)) {
                    // 检查是否有完成打勾
                    const hasCheck = className.includes('check') || 
                                   className.includes('complete') ||
                                   className.includes('finished') ||
                                   className.includes('done') ||
                                   item.querySelector('[class*="check"]') !== null ||
                                   item.querySelector('[class*="complete"]') !== null ||
                                   item.querySelector('[class*="finished"]') !== null;
                    
                    // 检查是否当前播放
                    const isPlaying = className.includes('current') ||
                                   className.includes('active');
                    
                    videos.push({
                        index: index,
                        text: text.substring(0, 50),
                        hasCheck: hasCheck,
                        isPlaying: isPlaying,
                        className: className.substring(0, 30)
                    });
                }
            });
            
            return JSON.stringify(videos);
        }
    """)
    return result

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    print(f"URL: {page.url}")
                    
                    # 获取视频状态
                    info = await page.evaluate("""
                        () => {
                            const vs = document.querySelectorAll('video');
                            if (vs.length > 0) {
                                const v = vs[0];
                                return {
                                    time: v.currentTime,
                                    duration: v.duration,
                                    speed: v.playbackRate,
                                    paused: v.paused
                                };
                            }
                            return null;
                        }
                    """)
                    
                    if info:
                        print(f"\nVideo: {info['time']:.0f}s / {info['duration']:.0f}s ({info['time']/info['duration']*100:.1f}%)")
                        print(f"Speed: {info['speed']}x, Status: {'Playing' if not info['paused'] else 'Paused'}")
                    
                    # 检查打勾状态
                    import json
                    videos = json.loads(await check_video_completed(page))
                    
                    print("\n=== 视频列表 ===")
                    current_video = None
                    for v in videos:
                        status = ""
                        if v['isPlaying']:
                            status = ">>> [PLAYING]"
                        if v['hasCheck']:
                            status += " [V]"
                        print(f"  {v['index']}. {status} {v['text'][:35]}")
                        
                        if v['isPlaying']:
                            current_video = v
                    
                    if current_video:
                        print(f"\n当前播放: {current_video['text'][:40]}")
                        print(f"是否打勾: {'YES ✓' if current_video['hasCheck'] else 'NO - 继续等待'}")
                        
                        if not current_video['hasCheck']:
                            print("\n>>> 视频还没打勾，需要继续播放!")
                    
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\check_status.png")
                    print("\n截图已保存: check_status.png")
        
        await browser.close()

asyncio.run(main())
