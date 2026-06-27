"""
点击右侧播放列表中的下一个视频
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
                    
                    # 获取视频列表状态
                    video_list = await page.evaluate("""
                        () => {
                            // 查找所有视频项
                            const videos = [];
                            const items = document.querySelectorAll('li.clearfix.video, li.video, [class*="video"]');
                            
                            items.forEach((item, index) => {
                                const rect = item.getBoundingClientRect();
                                const text = item.innerText || '';
                                const className = item.className || '';
                                
                                // 检查是否包含勾选/完成标记
                                const hasCheck = className.includes('check') || 
                                               className.includes('complete') ||
                                               className.includes('finished') ||
                                               className.includes('done') ||
                                               item.querySelector('[class*="check"]') !== null ||
                                               item.querySelector('[class*="complete"]') !== null;
                                
                                // 检查是否有播放中标记
                                const isPlaying = className.includes('playing') ||
                                                className.includes('active') ||
                                                className.includes('current');
                                
                                // 查找视频链接
                                const link = item.querySelector('a');
                                
                                videos.push({
                                    index: index,
                                    text: text.substring(0, 80),
                                    class: className.substring(0, 50),
                                    hasCheck: hasCheck,
                                    isPlaying: isPlaying,
                                    rect: {top: Math.round(rect.top), left: Math.round(rect.left)}
                                });
                            });
                            
                            return JSON.stringify(videos);
                        }
                    """)
                    
                    import json
                    videos = json.loads(video_list)
                    
                    print("\n=== 视频列表 ===")
                    for i, v in enumerate(videos):
                        status = ""
                        if v['hasCheck']:
                            status = "[V已完成的勾]"
                        elif v['isPlaying']:
                            status = "[当前播放]"
                        print(f"{i+1}. {status} {v['text'][:40]}")
                    
                    # 找到当前播放的视频，然后点击下一个
                    current_index = -1
                    for i, v in enumerate(videos):
                        if v['isPlaying']:
                            current_index = i
                            break
                    
                    if current_index >= 0 and current_index + 1 < len(videos):
                        next_video = videos[current_index + 1]
                        print(f"\n当前: {videos[current_index]['text'][:30]}")
                        print(f"下一个: {next_video['text'][:30]}")
                        
                        # 点击下一个视频
                        print("\n点击下一个视频...")
                        
                        # 方法1: 直接执行JS点击
                        clicked = await page.evaluate(f"""
                            () => {{
                                const items = document.querySelectorAll('li.clearfix.video, li.video, [class*="video"]');
                                if (items[{current_index + 1}]) {{
                                    items[{current_index + 1}].click();
                                    return 'clicked by index {current_index + 1}';
                                }}
                                return 'not found';
                            }}
                        """)
                        print(f"点击结果: {clicked}")
                        
                        await asyncio.sleep(2)
                        
                        # 检查新视频
                        info = await page.evaluate("""
                            () => {
                                const v = document.querySelector('video');
                                return v ? {
                                    time: v.currentTime,
                                    duration: v.duration,
                                    speed: v.playbackRate
                                } : null;
                            }
                        """)
                        
                        if info:
                            print(f"\n新视频: {info['time']:.0f}s / {info['duration']:.0f}s")
                            print(f"速度: {info['speed']}x")
                            
                            # 设置1.5倍速
                            await page.evaluate('document.querySelector("video").playbackRate = 1.5')
                            await page.evaluate('document.querySelector("video").play()')
                            print("已设置1.5x并播放")
                    
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\after_click.png")
                    print("\n截图已保存")
        
        await browser.close()

asyncio.run(main())
