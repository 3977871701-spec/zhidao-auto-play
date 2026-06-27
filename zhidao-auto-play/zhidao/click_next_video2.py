"""
点击右侧播放列表中的下一个视频 - 修复版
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
                    
                    # 获取视频列表状态 - 更精确的查找
                    video_list = await page.evaluate("""
                        () => {
                            const videos = [];
                            
                            // 查找所有视频列表项 (包含章节号如 "1.1", "2.1" 等)
                            const allItems = document.querySelectorAll('li, [class*="item"]');
                            
                            allItems.forEach((item, index) => {
                                const text = item.innerText || '';
                                const className = item.className || '';
                                
                                // 匹配视频格式: "1.1 xxx" 或 "2.3 xxx"
                                const match = text.match(/^(\\d+\\.\\d+)\\s*([^\\n]+)/);
                                if (match) {
                                    const chapterNum = match[1];
                                    const title = match[2].trim().substring(0, 40);
                                    const duration = text.match(/(\\d{2}:\\d{2}:\\d{2}|\\d{2}:\\d{2})/);
                                    
                                    // 检查是否高亮/当前
                                    const isCurrent = className.includes('current') ||
                                                    className.includes('active') ||
                                                    className.includes('playing');
                                    
                                    // 检查是否有完成标记（勾）
                                    const hasFinished = className.includes('finished') ||
                                                       className.includes('completed') ||
                                                       item.querySelector('[class*="finish"]') !== null ||
                                                       item.querySelector('[class*="check"]') !== null;
                                    
                                    videos.push({
                                        index: index,
                                        chapter: chapterNum,
                                        title: title,
                                        duration: duration ? duration[0] : '',
                                        isCurrent: isCurrent,
                                        hasFinished: hasFinished,
                                        fullText: text.substring(0, 100)
                                    });
                                }
                            });
                            
                            return JSON.stringify(videos);
                        }
                    """)
                    
                    import json
                    videos = json.loads(video_list)
                    
                    print("\n=== 视频列表 ===")
                    for i, v in enumerate(videos):
                        status = ""
                        if v['isCurrent']:
                            status = "[当前播放]"
                        elif v['hasFinished']:
                            status = "[V完成]"
                        print(f"{i+1}. {status} {v['chapter']} {v['title']} {v['duration']}")
                    
                    # 找到当前播放的视频
                    current_idx = -1
                    for i, v in enumerate(videos):
                        if v['isCurrent']:
                            current_idx = i
                            break
                    
                    print(f"\n当前播放索引: {current_idx}")
                    
                    if current_idx >= 0 and current_idx + 1 < len(videos):
                        next_video = videos[current_idx + 1]
                        print(f"下一个: {next_video['chapter']} {next_video['title']}")
                        
                        # 点击下一个视频
                        print("\n点击下一个视频...")
                        
                        clicked = await page.evaluate(f"""
                            () => {{
                                const allItems = document.querySelectorAll('li, [class*="item"]');
                                const targetItem = allItems[{current_idx + 1}];
                                if (targetItem) {{
                                    targetItem.click();
                                    return 'clicked ' + targetItem.innerText.substring(0, 30);
                                }}
                                return 'not found';
                            }}
                        """)
                        print(f"点击结果: {clicked}")
                        
                        await asyncio.sleep(3)
                        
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
                            print(f"\n新视频: {info['time']:.0f}s / {info['duration']:.0f}s ({info['duration']/60:.1f}min)")
                            print(f"速度: {info['speed']}x")
                            
                            # 设置1.5倍速
                            await page.evaluate('document.querySelector("video").playbackRate = 1.5')
                            await page.evaluate('document.querySelector("video").play()')
                            print("已设置1.5x并播放")
                    else:
                        print("\n没有找到下一个视频或已播完")
                    
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\after_click_next.png")
                    print("\n截图已保存")
        
        await browser.close()

asyncio.run(main())
