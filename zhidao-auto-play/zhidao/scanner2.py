"""
分析知到课程页面视频列表结构
"""

import asyncio
from playwright.async_api import async_playwright

async def analyze():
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
        await asyncio.sleep(10)
        
        print("\n=== 截图已保存 ===", flush=True)
        await page.screenshot(path='D:\\zhidao-auto-play\\zhidao\\screenshot2.png')
        
        print(f"页面URL: {page.url}", flush=True)
        
        # 获取页面文本
        body_text = await page.inner_text('body')
        print(f"\n页面文本内容 (前1000字符):\n{body_text[:1000]}", flush=True)
        
        # 查找所有li元素
        print("\n=== 查找li元素 ===", flush=True)
        li_elements = await page.query_selector_all('li')
        print(f"总共 {len(li_elements)} 个 li 元素", flush=True)
        
        # 查找含有特定文本的li
        for text in ['视频', '课时', '章节', 'lesson', 'chapter', 'video']:
            try:
                # 使用evaluate来搜索
                count = await page.evaluate(f'''
                    () => {{
                        const lis = document.querySelectorAll('li');
                        let count = 0;
                        lis.forEach(li => {{
                            if (li.textContent.includes('{text}')) count++;
                        }});
                        return count;
                    }}
                ''')
                if count > 0:
                    print(f"包含'{text}'的li: {count} 个", flush=True)
            except:
                pass
        
        # 查找所有class
        print("\n=== 分析class模式 ===", flush=True)
        classes = await page.evaluate('''
            () => {
                const classes = new Set();
                document.querySelectorAll('[class]').forEach(el => {
                    el.className.split(' ').forEach(c => {
                        if (c && c.length > 2 && c.length < 50) classes.add(c);
                    });
                });
                return Array.from(classes).slice(0, 50);
            }
        ''')
        print("常见class:", flush=True)
        for c in classes[:30]:
            print(f"  {c}", flush=True)
        
        print("\n=== 完成 ===", flush=True)
        print("截图: screenshot2.png", flush=True)
        
        await asyncio.sleep(60)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(analyze())
