"""
连接到已打开的浏览器并检查知到视频状态
"""
import asyncio
from playwright.async_api import async_playwright

async def check_existing_browser():
    """尝试连接到已打开的浏览器"""
    print("尝试连接已打开的浏览器...")
    
    async with async_playwright() as p:
        # 尝试连接到 Edge 或 Chrome
        browsers_tried = []
        
        # 尝试 Edge
        try:
            print("尝试连接 Microsoft Edge...")
            browser = await p.edge.connect_over_cdp("http://localhost:9222")
            if browser:
                print("成功连接到 Edge!")
                return browser
        except Exception as e:
            browsers_tried.append(f"Edge: {e}")
        
        # 尝试 Chrome
        try:
            print("尝试连接 Chrome...")
            browser = await p.chromium.connect_over_cdp("http://localhost:9222")
            if browser:
                print("成功连接到 Chrome!")
                return browser
        except Exception as e:
            browsers_tried.append(f"Chrome: {e}")
        
        print("\n无法连接到已打开的浏览器:")
        for msg in browsers_tried:
            print(f"  - {msg}")
        
        print("\n请确保浏览器已启用远程调试模式:")
        print("  Edge: msedge --remote-debugging-port=9222")
        print("  Chrome: chrome --remote-debugging-port=9222")
        
        return None

async def main():
    browser = await check_existing_browser()
    
    if browser:
        # 列出所有页面
        print(f"\n找到 {len(browser.contexts)} 个浏览器上下文")
        for ctx in browser.contexts:
            print(f"上下文: {ctx}")
            for page in ctx.pages:
                print(f"  页面: {page.url}")

if __name__ == "__main__":
    asyncio.run(main())
