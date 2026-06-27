"""
快速启动Chrome，等待用户登录后检测
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

STEALTH = """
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
        print("  启动Chrome (防检测)")
        print("="*60)
        
        # 启动Chrome
        context = await p.chromium.launch(
            headless=False,
            args=['--disable-blink-features=AutomationControlled', '--disable-dev-shm-usage', '--no-sandbox']
        )
        page = await context.new_page()
        await page.add_init_script(STEALTH)
        
        print("\n[1] Chrome已启动")
        print("[2] 打开知到...")
        await page.goto("https://www.zhihuishu.com/")
        
        print("\n" + "="*60)
        print("  请登录并进入视频页面")
        print("  账号: 17718801089")
        print("  密码: Lhy20051013")
        print("="*60)
        
        # 等待视频页面
        while True:
            await asyncio.sleep(2)
            url = page.url
            
            if 'studyvideoh5' in url:
                print("\n[检测] 进入视频页面!")
                break
            
            print(f"\r[等待] {url[:50]}...", end="", flush=True)
        
        # 检测
        await asyncio.sleep(2)
        await page.add_init_script(STEALTH)
        
        result = await page.evaluate("""
            () => ({
                webdriver: navigator.webdriver,
                cdc: typeof cdc_adoQpoasnfa76pfcZLmcfl_Array !== 'undefined',
                hasVideo: !!document.querySelector('video')
            })
        """)
        
        print("\n" + "="*60)
        print("  检测结果")
        print("="*60)
        print(f"  webdriver: {result['webdriver']}")
        print(f"  cdc变量: {result['cdc']}")
        print(f"  有视频: {result['hasVideo']}")
        
        if not result['webdriver'] and not result['cdc']:
            print("\n🎉 防检测成功!")
        else:
            print("\n⚠️ 仍被检测到")
        
        await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\check.png")
        print("\n[截图] check.png")
        
        await asyncio.sleep(3600)

asyncio.run(main())
