"""
使用Playwright直接启动带防检测的Chrome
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
        print("  Playwright启动防检测Chrome")
        print("="*60)
        
        # 启动参数
        args = [
            '--disable-blink-features=AutomationControlled',
            '--disable-dev-shm-usage',
            '--no-sandbox',
            '--disable-setuid-sandbox',
            '--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        ]
        
        print("\n[1] 启动Chrome...")
        context = await p.chromium.launch(headless=False, args=args)
        print("[OK] Chrome已启动")
        
        # 创建页面
        page = await context.new_page()
        await page.add_init_script(STEALTH_SCRIPT)
        
        print("[2] 打开知到...")
        await page.goto("https://www.zhihuishu.com/")
        await asyncio.sleep(2)
        
        print(f"    当前: {page.url}")
        
        # 截图
        await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\pw_home.png")
        
        print("\n" + "="*60)
        print("  请手动登录并进入视频页面")
        print("  账号: 17718801089")
        print("  密码: Lhy20051013")
        print("="*60)
        
        # 等待用户登录到视频页面
        while True:
            await asyncio.sleep(3)
            url = page.url
            print(f"\r[等待] {url[:60]}...", end="", flush=True)
            
            if 'studyvideoh5' in url:
                print("\n\n[OK] 进入视频页面!")
                
                # 再次注入
                await page.add_init_script(STEALTH_SCRIPT)
                await asyncio.sleep(1)
                
                # 检测
                result = await page.evaluate("""
                    () => {
                        return {
                            webdriver: navigator.webdriver,
                            cdcArray: typeof cdc_adoQpoasnfa76pfcZLmcfl_Array !== 'undefined',
                            hasVideo: !!document.querySelector('video')
                        };
                    }
                """)
                
                print("\n[检测结果]")
                print(f"  webdriver: {result['webdriver']}")
                print(f"  cdc_Array: {result['cdcArray']}")
                print(f"  有视频: {result['hasVideo']}")
                
                # 总结
                print("\n" + "="*60)
                if not result['webdriver'] and not result['cdcArray']:
                    print("🎉 防检测措施生效!")
                else:
                    print("⚠️ 仍可能被检测到")
                print("="*60)
                
                await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\pw_video.png")
                break
        
        # 保持浏览器打开
        print("\n[保持] 浏览器保持打开...")
        await asyncio.sleep(3600)

asyncio.run(main())
