"""
完整测试：启动Chrome -> 登录 -> 视频页面 -> 检测
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

STEALTH_SCRIPT = """
Object.defineProperty(navigator, 'webdriver', {get: () => undefined, configurable: true});
delete window.cdc_adoQpoasnfa76pfcZLmcfl_Array;
delete window.cdc_adoQpoasnfa76pfcZLmcfl_Promise;
delete window.cdc_adoQpoasnfa76pfcZLmcfl_Symbol;
delete window.cdc_adoQpoasnfa76pfcZLmcfl_String;
delete window.cdc_adoQpoasnfa76pfcZLmcfl_JSON;
delete window.cdc_adoQpoasnfa76pfcZLmcfl_Object;
window.navigator.chrome = {runtime: {}, loadTimes: ()=>({}), csi: ()=>({}), app: {}};
window.navigator.plugins = {length: 3, 0: {name: 'Chrome PDF Plugin'}, 1: {name: 'Chrome PDF Viewer'}, 2: {name: 'Native Client'}};
window.navigator.languages = ['zh-CN', 'zh', 'en-US', 'en'];
"""

async def main():
    async with async_playwright() as p:
        print("="*60)
        print("  完整检测流程")
        print("="*60)
        
        # 启动Chrome
        print("\n[1] 启动Chrome...")
        context = await p.chromium.launch(
            headless=False,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--no-sandbox'
            ]
        )
        page = await context.new_page()
        await page.add_init_script(STEALTH_SCRIPT)
        print("[OK] Chrome已启动")
        
        # 打开知到
        print("\n[2] 打开知到...")
        await page.goto("https://www.zhihuishu.com/")
        print(f"    当前: {page.url}")
        
        # 等待登录
        print("\n" + "="*60)
        print("  请在浏览器中登录")
        print("  账号: 17718801089")
        print("  密码: Lhy20051013")
        print("  登录后手动进入视频页面:")
        print("  https://studyvideoh5.zhihuishu.com/stuStudy?recruitAndCourseId=495f5f58475d4859454a5858594d5b445f")
        print("="*60)
        
        # 等待视频页面
        while True:
            await asyncio.sleep(2)
            url = page.url
            
            if 'studyvideoh5' in url:
                print("\n\n[OK] 检测到视频页面!")
                break
            elif 'login' not in url and 'passport' not in url and url != 'https://www.zhihuishu.com/':
                print(f"\r[进度] {url[:60]}...", end="", flush=True)
            
            print(f"\r[等待] {url[:60]}...", end="", flush=True)
        
        # 注入防检测
        await page.add_init_script(STEALTH_SCRIPT)
        await asyncio.sleep(2)
        
        # 检测
        print("\n[3] 检测自动化特征...")
        result = await page.evaluate("""
            () => {
                return {
                    webdriver: navigator.webdriver,
                    cdcArray: typeof cdc_adoQpoasnfa76pfcZLmcfl_Array !== 'undefined',
                    cdcPromise: typeof cdc_adoQpoasnfa76pfcZLmcfl_Promise !== 'undefined',
                    hasVideo: !!document.querySelector('video'),
                    title: document.title
                };
            }
        """)
        
        print(f"\n  页面标题: {result['title']}")
        print(f"  webdriver: {result['webdriver']}")
        print(f"  cdc_Array: {result['cdcArray']}")
        print(f"  cdc_Promise: {result['cdcPromise']}")
        print(f"  有视频元素: {result['hasVideo']}")
        
        # 截图
        await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\final_result.png")
        print("\n[截图] 已保存到 final_result.png")
        
        # 总结
        print("\n" + "="*60)
        print("  检测结果")
        print("="*60)
        
        passed = True
        
        if result['webdriver']:
            print("❌ webdriver属性存在!")
            passed = False
        else:
            print("✅ webdriver: 未检测到")
        
        if result['cdcArray'] or result['cdcPromise']:
            print("❌ cdc_自动化变量存在!")
            passed = False
        else:
            print("✅ cdc_变量: 未检测到")
        
        print("\n" + "="*60)
        if passed:
            print("🎉 防检测措施生效!")
        else:
            print("⚠️ 仍可能被检测到")
        print("="*60)
        
        print("\n[完成] 浏览器保持打开")
        await asyncio.sleep(3600)

asyncio.run(main())
