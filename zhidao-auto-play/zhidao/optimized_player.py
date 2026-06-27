"""
智慧职教 - 优化版自动播放器
专门处理知到页面的视频列表和答题
"""

import asyncio
import json
from playwright.async_api import async_playwright

async def analyze_and_play():
    """分析页面结构并播放视频"""
    
    print("启动浏览器...", flush=True)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page(viewport={'width': 1920, 'height': 1080})
        
        # 登录
        print("请手动登录...", flush=True)
        await page.goto("https://passport.zhihuishu.com/login?service=https%3A%2F%2Fonlineservice-api.zhihuishu.com%2Fgateway%2Ff%2Fv1%2Flogin%2Fgologin%3Ffromurl%3Dhttps%253A%252F%252Fonlineweb.zhihuishu.com%252F")
        
        while 'login' in page.url.lower():
            await asyncio.sleep(2)
        
        print("登录成功!", flush=True)
        
        # 导航到课程
        course_id = "495f5f58475d4859454a5858594d5b445f"
        print("导航到课程...", flush=True)
        await page.goto(f"https://onlineweb.zhihuishu.com/onlinestuh5?courseId={course_id}")
        await page.wait_for_load_state('networkidle', timeout=30000)
        await asyncio.sleep(5)
        
        print(f"当前URL: {page.url}", flush=True)
        
        # 截图
        await page.screenshot(path='D:\\zhidao-auto-play\\zhidao\\course_page.png')
        print("截图已保存: course_page.png", flush=True)
        
        # 查找"课程目录"按钮并点击
        print("\n=== 查找课程目录 ===", flush=True)
        try:
            # 尝试多种方式找到课程目录
            catalog_selectors = [
                'text=课程目录',
                'text=目录',
                '.tab-item:has-text("目录")',
                '[class*="catalog"]',
                '.course-catalog',
                '#catalog',
            ]
            
            for sel in catalog_selectors:
                try:
                    elem = await page.query_selector(sel)
                    if elem:
                        print(f"找到目录元素: {sel}", flush=True)
                        await elem.click()
                        await asyncio.sleep(3)
                        break
                except:
                    pass
        except Exception as e:
            print(f"点击目录失败: {e}", flush=True)
        
        # 截图看变化
        await page.screenshot(path='D:\\zhidao-auto-play\\zhidao\\after_catalog_click.png')
        
        # 分析页面内容
        print("\n=== 页面分析 ===", flush=True)
        
        # 获取所有文本内容
        body_text = await page.inner_text('body')
        print(f"页面文本 (前500字符):\n{body_text[:500]}", flush=True)
        
        # 查找视频项
        print("\n=== 查找视频项 ===", flush=True)
        
        # 方法1: 查找所有可能包含视频的元素
        video_patterns = [
            '.video-item',
            '.lesson-item', 
            '.catalog-item',
            '.chapter-item',
            '[class*="video"]',
            '[class*="lesson"]',
            '[class*="catalog"]',
            'li[class*="item"]',
        ]
        
        for pattern in video_patterns:
            try:
                elements = await page.query_selector_all(pattern)
                if elements and len(elements) > 0:
                    print(f"选择器 '{pattern}': 找到 {len(elements)} 个", flush=True)
                    for i, el in enumerate(elements[:5]):
                        text = (await el.text_content() or '').strip()[:60]
                        print(f"  {i+1}. {text}", flush=True)
            except:
                pass
        
        # 方法2: 滚动并查找视频链接
        print("\n=== 滚动页面查找视频 ===", flush=True)
        await page.evaluate('window.scrollTo(0, 0)')
        await asyncio.sleep(1)
        
        for _ in range(5):
            await page.evaluate('window.scrollBy(0, 300)')
            await asyncio.sleep(0.5)
        
        # 查找所有链接
        links = await page.query_selector_all('a[href*="video"], a[href*="lesson"], a[href*="chapter"]')
        print(f"找到视频相关链接: {len(links)} 个", flush=True)
        
        # 方法3: 截图并让用户确认
        await page.screenshot(path='D:\\zhidao-auto-play\\zhidao\\final_state.png')
        print("\n截图已保存: final_state.png", flush=True)
        
        # 等待用户干预
        print("\n=== 请在浏览器中手动查看 ===", flush=True)
        print("按 Ctrl+C 停止...", flush=True)
        
        await asyncio.sleep(120)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(analyze_and_play())
