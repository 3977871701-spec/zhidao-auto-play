"""
检查当前页面状态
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
                print(f"Page: {page.url}")
                
                # 获取页面内容
                info = await page.evaluate("""
                    () => {
                        const video = document.querySelector('video');
                        return {
                            url: window.location.href,
                            hasVideo: video !== null,
                            title: document.title,
                            bodyText: document.body.innerText.substring(0, 500)
                        };
                    }
                """)
                
                print(f"URL: {info['url']}")
                print(f"Has Video: {info['hasVideo']}")
                print(f"Title: {info['title']}")
                print(f"Body text: {info['bodyText'][:200]}...")
                
                await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\current_state.png")
                print("\n截图已保存: current_state.png")
        
        await browser.close()

asyncio.run(main())
