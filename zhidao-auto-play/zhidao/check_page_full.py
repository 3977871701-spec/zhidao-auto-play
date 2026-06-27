import asyncio
from playwright.async_api import async_playwright

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                print(f"URL: {page.url}")
                
                # 获取页面内容
                content = await page.content()
                print(f"Page length: {len(content)} chars")
                
                # 检查video
                has_video = await page.evaluate("""
                    () => {
                        const v = document.querySelector("video");
                        return v !== null;
                    }
                """)
                print(f"Has video: {has_video}")
                
                # 检查body内容
                body_text = await page.evaluate("() => document.body.innerText.substring(0, 500)")
                print(f"Body text: {body_text[:200]}")
                
                await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\page_check.png")
                print("Screenshot saved")
        
        await browser.close()

asyncio.run(main())
