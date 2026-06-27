"""
智慧职教 - 页面扫描工具
"""

import sys
import asyncio
from playwright.async_api import async_playwright

async def main():
    print("启动浏览器...", flush=True)
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page(viewport={'width': 1920, 'height': 1080})
        
        print("请手动登录...", flush=True)
        await page.goto("https://passport.zhihuishu.com/login?service=https%3A%2F%2Fonlineservice-api.zhihuishu.com%2Fgateway%2Ff%2Fv1%2Flogin%2Fgologin%3Ffromurl%3Dhttps%253A%252F%252Fonlineweb.zhihuishu.com%252F")
        
        while 'login' in page.url.lower():
            await asyncio.sleep(2)
        
        print("登录成功!", flush=True)
        
        course_id = "495f5f58475d4859454a5858594d5b445f"
        print("导航到课程...", flush=True)
        await page.goto(f"https://onlineweb.zhihuishu.com/onlinestuh5?courseId={course_id}")
        await page.wait_for_load_state('networkidle', timeout=30000)
        await asyncio.sleep(8)
        
        print("截图已保存", flush=True)
        await page.screenshot(path='D:\\zhidao-auto-play\\zhidao\\screenshot.png')
        
        print(f"页面URL: {page.url}", flush=True)
        
        # 保存HTML
        html = await page.content()
        with open('D:\\zhidao-auto-play\\zhidao\\page.html', 'w', encoding='utf-8') as f:
            f.write(html)
        print("HTML已保存到 page.html", flush=True)
        
        # 分析DOM
        print("\n=== DOM结构分析 ===", flush=True)
        
        # 检查主要容器
        containers = await page.query_selector_all('div, li, ul, section')
        print(f"总元素: {len(containers)}", flush=True)
        
        # 查找视频相关
        print("\n=== 查找视频相关 ===", flush=True)
        for sel in ['.video', '.chapter', '.lesson', '.catalog']:
            els = await page.query_selector_all(sel)
            if els:
                print(f"{sel}: {len(els)}个", flush=True)
        
        # 查找弹窗
        print("\n=== 查找弹窗 ===", flush=True)
        for sel in ['.modal', '.popup', '.dialog', '[role="dialog"]', '.el-dialog']:
            els = await page.query_selector_all(sel)
            if els:
                print(f"发现 {sel}: {len(els)}个", flush=True)
        
        # 查找选择题
        print("\n=== 查找答题相关 ===", flush=True)
        for sel in ['input[type="radio"]', 'input[type="checkbox"]', '.question', '.quiz']:
            els = await page.query_selector_all(sel)
            if els:
                print(f"{sel}: {len(els)}个", flush=True)
        
        print("\n=== 完成 ===", flush=True)
        print("截图: screenshot.png", flush=True)
        print("HTML: page.html", flush=True)
        
        await asyncio.sleep(60)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
