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
        print("  打开知到网站")
        print("="*60)
        
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        # 创建新页面
        page = await browser.new_page()
        await page.add_init_script(STEALTH_SCRIPT)
        
        print("\n[1] 打开知到首页...")
        await page.goto("https://www.zhihuishu.com/")
        await asyncio.sleep(2)
        
        print(f"    当前: {page.url}")
        
        # 截图
        await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\home.png")
        print("[截图] 首页已保存")
        
        print("\n" + "="*60)
        print("  请手动登录...")
        print("  账号: 17718801089")
        print("  密码: Lhy20051013")
        print("="*60)
        print("\n登录后进入视频学习页面，然后告诉我")
        print("按 Ctrl+C 停止")
        
        # 等待用户登录并导航到视频页面
        while True:
            await asyncio.sleep(3)
            print(f"\r[等待] {page.url[:70]}...", end="", flush=True)
            
            if 'studyvideoh5' in page.url:
                print("\n\n[OK] 检测到视频页面!")
                
                # 再次注入
                await page.add_init_script(STEALTH_SCRIPT)
                await asyncio.sleep(1)
                
                # 检测
                result = await page.evaluate("""
                    () => {
                        return {
                            webdriver: navigator.webdriver,
                            cdcArray: typeof cdc_adoQpoasnfa76pfcZLmcfl_Array !== 'undefined',
                            hasVideo: !!document.querySelector('video'),
                            hasDialog: !!document.querySelector('.el-dialog__wrapper, [role="dialog"]')
                        };
                    }
                """)
                
                print("\n[检测结果]")
                print(f"  webdriver: {result['webdriver']}")
                print(f"  cdc_Array: {result['cdcArray']}")
                print(f"  有视频: {result['hasVideo']}")
                print(f"  有弹窗: {result['hasDialog']}")
                
                # 截图
                await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\video_detected.png")
                print("\n[截图] 视频页面已保存")
                
                break
        
        print("\n[完成]")
        await browser.close()

asyncio.run(main())
