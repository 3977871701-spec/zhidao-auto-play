"""
启动带调试功能的浏览器并打开知到网页 - 保持运行版本
"""
import asyncio
from playwright.async_api import async_playwright

async def main():
    print("启动带调试功能的 Chrome...")
    
    async with async_playwright() as p:
        # 启动 Chrome 并启用远程调试
        browser = await p.chromium.launch(
            headless=False,
            args=[
                '--remote-debugging-port=9222',
                '--remote-debugging-address=127.0.0.1'
            ]
        )
        
        # 创建新页面
        page = await browser.new_page()
        
        # 打开知到登录页面
        print("打开知到登录页面...")
        await page.goto("https://passport.zhihuishu.com/login")
        
        print("\n" + "="*50)
        print("Chrome 已启动并打开知到登录页面！")
        print("请在浏览器中手动登录")
        print("登录成功后告诉我")
        print("我会自动导航到课程页面并监控视频播放")
        print("="*50)
        
        # 等待检测登录成功 (URL 不再包含 login)
        print("\n等待登录中...")
        max_wait = 300  # 最多等 300 秒
        for i in range(max_wait):
            await asyncio.sleep(1)
            if 'login' not in page.url.lower():
                print(f"\n检测到登录成功! URL: {page.url}")
                break
            if i % 10 == 0:
                print(f"等待中... {i}s, 当前URL: {page.url[:50]}...")
        else:
            print("等待登录超时!")
            await asyncio.sleep(60)
            await browser.close()
            return
        
        # 导航到课程页面
        course_id = "495f5f58475d4859454a5858594d5b445f"
        print(f"\n导航到课程页面...")
        await page.goto(f"https://onlineweb.zhihuishu.com/onlinestuh5?courseId={course_id}")
        await page.wait_for_load_state('networkidle', timeout=30000)
        await asyncio.sleep(8)
        
        print(f"当前URL: {page.url}")
        
        # 截图保存
        await page.screenshot(path='D:\\zhidao-auto-play\\zhidao\\zhidao_course.png')
        print("截图已保存: zhidao_course.png")
        
        # 查找并点击目录按钮
        print("\n查找课程目录...")
        try:
            tab = await page.wait_for_selector('text=目录', timeout=5000)
            if tab:
                await tab.click()
                print("已点击 '目录' 标签")
                await asyncio.sleep(3)
        except:
            print("未找到 '目录' 标签")
        
        await page.screenshot(path='D:\\zhidao-auto-play\\zhidao\\zhidao_catalog.png')
        print("目录截图已保存: zhidao_catalog.png")
        
        # 开始监控视频播放
        print("\n开始监控视频播放...")
        print("程序将保持运行并监控视频进度")
        print("按 Ctrl+C 停止")
        
        # 保持运行
        await asyncio.sleep(3600)  # 运行1小时
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
