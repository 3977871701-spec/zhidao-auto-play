"""
查找右侧视频播放列表 - 更全面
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
                    
                    # 获取页面结构
                    page_info = await page.evaluate("""
                        () => {
                            // 获取视频信息
                            const video = document.querySelector('video');
                            const videoInfo = video ? {
                                width: video.videoWidth,
                                height: video.videoHeight
                            } : null;
                            
                            // 获取视口信息
                            const vw = window.innerWidth;
                            const vh = window.innerHeight;
                            
                            // 查找右侧区域 (右侧40%的元素)
                            const rightElements = [];
                            document.querySelectorAll('*').forEach(el => {
                                const rect = el.getBoundingClientRect();
                                // 只看右侧区域
                                if (rect.left > vw * 0.6 && rect.width > 50 && rect.height > 20) {
                                    const text = el.innerText.trim();
                                    if (text && text.length < 200) {
                                        rightElements.push({
                                            tag: el.tagName,
                                            class: el.className.substring(0, 40),
                                            text: text.substring(0, 100),
                                            rect: {left: Math.round(rect.left), top: Math.round(rect.top), w: Math.round(rect.width), h: Math.round(rect.height)}
                                        });
                                    }
                                }
                            });
                            
                            // 按top排序
                            rightElements.sort((a, b) => a.rect.top - b.rect.top);
                            
                            return JSON.stringify({
                                viewport: {w: vw, h: vh},
                                video: videoInfo,
                                rightElements: rightElements.slice(0, 30)
                            });
                        }
                    """)
                    
                    import json
                    data = json.loads(page_info)
                    
                    print(f"\n视口: {data['viewport']['w']} x {data['viewport']['h']}")
                    print(f"\n=== 右侧区域元素 (左侧 > 60%) ===")
                    
                    for el in data.get('rightElements', [])[:20]:
                        print(f"\n{el['tag']}.{el['class']}")
                        print(f"  位置: ({el['rect']['left']}, {el['rect']['top']}) {el['rect']['w']}x{el['rect']['h']}")
                        print(f"  内容: {el['text'][:80]}")
                    
                    # 截图
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\right_side.png", full_page=False)
                    print("\n截图已保存: right_side.png")
        
        await browser.close()

asyncio.run(main())
