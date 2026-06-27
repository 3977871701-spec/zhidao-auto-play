"""
查找当前视频和下一个视频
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
                    # 获取视频列表
                    video_list = await page.evaluate('''
                        () => {
                            // 查找所有视频链接
                            const results = [];
                            const links = document.querySelectorAll("a[href*='video'], a[href*='study']");
                            links.forEach(a => {
                                const text = a.innerText.trim();
                                const href = a.href;
                                const rect = a.getBoundingClientRect();
                                if (text && href && rect.width > 0) {
                                    // 检查是否是视频项
                                    const isVideo = text.match(/^\\d+\\.\\d+/);
                                    results.push({
                                        text: text.substring(0, 50),
                                        href: href,
                                        visible: rect.top > 0 && rect.top < 600
                                    });
                                }
                            });
                            return JSON.stringify(results);
                        }
                    ''')
                    
                    print("Video list:")
                    videos = eval(video_list) if video_list else []
                    for i, v in enumerate(videos[:10]):
                        print(f"  {i+1}. {v['text']} ({'可见' if v['visible'] else '不可见'})")
                        print(f"     {v['href'][:80]}")
                    
                    # 检查当前播放的视频
                    current = await page.evaluate('''
                        () => {
                            // 查找当前高亮的视频项
                            const active = document.querySelector(".active, .current, [class*='active'], [class*='playing']");
                            if (active) {
                                return active.innerText.substring(0, 100);
                            }
                            
                            // 查找视频标题
                            const title = document.querySelector("[class*='title'], [class*='name']");
                            if (title) {
                                return title.innerText.substring(0, 100);
                            }
                            
                            return "Not found";
                        }
                    ''')
                    
                    print(f"\\nCurrent video: {current}")
                    
        await browser.close()

asyncio.run(main())
