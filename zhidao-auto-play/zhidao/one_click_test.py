"""
一站式测试 - 登录、进入视频页面、检测自动化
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
window.navigator = {
    ...window.navigator,
    chrome: {runtime: {}, loadTimes: ()=>({}), csi: ()=>({}), app: {}},
    plugins: {length: 3, 0: {name: 'Chrome PDF Plugin'}, 1: {name: 'Chrome PDF Viewer'}, 2: {name: 'Native Client'}},
    languages: ['zh-CN', 'zh', 'en-US', 'en']
};
"""

async def main():
    async with async_playwright() as p:
        print("="*60)
        print("  智到自动化检测测试")
        print("="*60)
        
        # 启动Chrome
        print("\n[1] 启动Chrome...")
        args = [
            '--disable-blink-features=AutomationControlled',
            '--disable-dev-shm-usage',
            '--no-sandbox',
            '--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        ]
        
        context = await p.chromium.launch(headless=False, args=args)
        page = await context.new_page()
        await page.add_init_script(STEALTH_SCRIPT)
        print("[OK] Chrome已启动")
        
        # 打开知到
        print("\n[2] 打开知到...")
        await page.goto("https://www.zhihuishu.com/")
        await asyncio.sleep(2)
        
        print("\n" + "="*60)
        print("  请手动登录")
        print("  账号: 17718801089")
        print("  密码: Lhy20051013")
        print("="*60)
        
        # 等待用户登录到视频页面
        while True:
            await asyncio.sleep(2)
            url = page.url
            print(f"\r[等待] {url[:60]}...", end="", flush=True)
            
            if 'studyvideoh5' in url:
                print("\n\n[OK] 进入视频页面!")
                break
            
            # 超时检查
            if 'login' not in url and 'passport' not in url and 'zhihuishu' not in url:
                print(f"\n[URL] {url}")
        
        # 再次注入防检测
        await page.add_init_script(STEALTH_SCRIPT)
        await asyncio.sleep(1)
        
        # 截图
        await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\logged_in_video.png")
        
        # 检测自动化特征
        print("\n[3] 检测自动化特征...")
        result = await page.evaluate("""
            () => {
                return {
                    webdriver: navigator.webdriver,
                    cdcArray: typeof cdc_adoQpoasnfa76pfcZLmcfl_Array !== 'undefined',
                    cdcPromise: typeof cdc_adoQpoasnfa76pfcZLmcfl_Promise !== 'undefined',
                    hasChrome: !!navigator.chrome,
                    hasVideo: !!document.querySelector('video'),
                    title: document.title
                };
            }
        """)
        
        print(f"  页面标题: {result['title']}")
        print(f"  webdriver: {result['webdriver']}")
        print(f"  cdc_Array: {result['cdcArray']}")
        print(f"  cdc_Promise: {result['cdcPromise']}")
        print(f"  hasChrome: {result['hasChrome']}")
        print(f"  有视频: {result['hasVideo']}")
        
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
            print("   网站暂时无法检测到自动化特征")
        else:
            print("⚠️ 部分特征被检测到")
        print("="*60)
        
        # 保持打开
        print("\n[保持] 浏览器保持打开...")
        await asyncio.sleep(3600)

asyncio.run(main())
