"""
正确切换到下一个视频
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os
import json

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    print(f"URL: {page.url}")
                    
                    # 获取视频列表 - 带正确索引
                    video_list = await page.evaluate("""
                        () => {
                            const videos = [];
                            const items = document.querySelectorAll('li');
                            
                            for (let i = 0; i < items.length; i++) {
                                const item = items[i];
                                const text = item.innerText || '';
                                // 匹配视频格式
                                const match = text.match(/^(\\d+\\.\\d+)\\s*([^\\n]+)/);
                                if (match) {
                                    const className = item.className || '';
                                    const isCurrent = className.includes('current') || 
                                                   className.includes('active');
                                    
                                    videos.push({
                                        liIndex: i,  // li元素在页面中的索引
                                        chapter: match[1],
                                        title: match[2].trim().substring(0, 40),
                                        isCurrent: isCurrent
                                    });
                                }
                            }
                            
                            return JSON.stringify(videos);
                        }
                    """)
                    
                    videos = json.loads(video_list)
                    
                    print("\n=== 视频列表 ===")
                    for v in videos:
                        status = ">>> [PLAYING]" if v['isCurrent'] else ""
                        print(f"li[{v['liIndex']}] {status} {v['chapter']} {v['title']}")
                    
                    # 找到当前播放和下一个
                    current_video = None
                    next_video = None
                    
                    for i, v in enumerate(videos):
                        if v['isCurrent']:
                            current_video = v
                            if i + 1 < len(videos):
                                next_video = videos[i + 1]
                            break
                    
                    if current_video:
                        print(f"\n当前: li[{current_video['liIndex']}] {current_video['chapter']} {current_video['title']}")
                    
                    if next_video:
                        print(f"下一个: li[{next_video['liIndex']}] {next_video['chapter']} {next_video['title']}")
                        
                        # 获取所有li元素
                        all_items = await page.query_selector_all('li')
                        
                        # 点击下一个
                        print(f"\n点击 li[{next_video['liIndex']}]...")
                        await all_items[next_video['liIndex']].click()
                        print("点击成功!")
                        
                        await asyncio.sleep(3)
                        
                        # 验证是否切换成功
                        verify = await page.evaluate("""
                            () => {
                                const items = document.querySelectorAll('li');
                                for (const item of items) {
                                    const className = item.className || '';
                                    if (className.includes('current') || className.includes('active')) {
                                        const text = item.innerText || '';
                                        const match = text.match(/^(\\d+\\.\\d+)\\s*([^\\n]+)/);
                                        if (match) {
                                            return match[1] + ' ' + match[2].trim().substring(0, 40);
                                        }
                                    }
                                }
                                return null;
                            }
                        """)
                        
                        print(f"\n验证: 当前播放变为 {verify}")
                        
                        # 设置速度
                        await page.evaluate('document.querySelectorAll("video")[0].playbackRate = 1.5')
                        await page.evaluate('document.querySelectorAll("video")[0].play()')
                        print("已设置1.5x并播放")
                    else:
                        print("\n没有找到下一个视频（可能已完成全部）")
                    
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\correct_switch.png")
                    print("\n截图已保存")
        
        await browser.close()

asyncio.run(main())
