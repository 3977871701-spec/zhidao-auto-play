"""
查找视频列表和切换按钮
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
                    
                    # 查找视频列表
                    video_list = await page.evaluate('''
                        () => {
                            // 查找视频章节/列表
                            const results = [];
                            
                            // 查找目录/章节
                            const catalogs = document.querySelectorAll("[class*='catalog'], [class*='chapter'], [class*='section'], [class*='video-list']");
                            catalogs.forEach(c => {
                                const rect = c.getBoundingClientRect();
                                results.push({
                                    class: c.className.substring(0, 50),
                                    rect: {w: rect.width, h: rect.height, top: rect.top},
                                    text: c.innerText.substring(0, 200)
                                });
                            });
                            
                            // 查找当前播放信息
                            const current = document.querySelector("[class*='current'], [class*='active'], [class*='playing']");
                            if (current) {
                                results.push({
                                    class: "CURRENT",
                                    text: current.innerText.substring(0, 100)
                                });
                            }
                            
                            return JSON.stringify(results);
                        }
                    ''')
                    
                    print("\nVideo list/catalog info:")
                    print(video_list[:500] if video_list else "None")
                    
                    # 查找"下一节"文字
                    print("\n\nSearching for '下一节' or similar...")
                    next_buttons = await page.evaluate('''
                        () => {
                            const results = [];
                            const allText = [];
                            
                            // 遍历所有元素找文字
                            const elements = document.querySelectorAll("*");
                            elements.forEach(el => {
                                const text = el.innerText || "";
                                if (text.includes("下一") || text.includes("下一章") || text.includes("下节")) {
                                    const rect = el.getBoundingClientRect();
                                    if (rect.width > 0 && rect.height > 0) {
                                        results.push({
                                            tag: el.tagName,
                                            class: el.className.substring(0, 30),
                                            text: text.substring(0, 50),
                                            visible: rect.top < window.innerHeight
                                        });
                                    }
                                }
                            });
                            
                            return JSON.stringify(results);
                        }
                    ''')
                    
                    print(next_buttons[:500] if next_buttons else "None")
                    
                    # 截图并保存HTML
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\full_page.png")
                    print("\nScreenshot saved: full_page.png")
        
        await browser.close()

asyncio.run(main())
