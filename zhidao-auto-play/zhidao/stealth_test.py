"""
防检测测试 - 检测视频页面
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
        print("  防检测测试 v2")
        print("="*60)
        
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        # 使用已打开的页面
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'zhihuishu.com' in page.url:
                    print(f"\n[页面] {page.url[:70]}")
                    
                    # 注入防检测脚本
                    await page.add_init_script(STEALTH_SCRIPT)
                    
                    # 检测
                    print("\n[检测结果]")
                    result = await page.evaluate("""
                        () => {
                            return {
                                webdriver: navigator.webdriver,
                                cdcArray: typeof cdc_adoQpoasnfa76pfcZLmcfl_Array !== 'undefined',
                                cdcPromise: typeof cdc_adoQpoasnfa76pfcZLmcfl_Promise !== 'undefined',
                                hasChrome: !!navigator.chrome,
                                plugins: navigator.plugins.length,
                                languages: navigator.languages.join(',')
                            };
                        }
                    """)
                    
                    print(f"  webdriver: {result['webdriver']}")
                    print(f"  cdc_Array: {result['cdcArray']}")
                    print(f"  cdc_Promise: {result['cdcPromise']}")
                    print(f"  hasChrome: {result['hasChrome']}")
                    print(f"  plugins: {result['plugins']}")
                    print(f"  languages: {result['languages']}")
                    
                    # 截图
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\final_detection.png")
                    print("\n[截图] 已保存")
                    
                    print("\n" + "="*60)
                    if result['webdriver'] and result['webdriver'] != False and result['webdriver'] != 'undefined':
                        print("❌ webdriver被检测!")
                    elif result['cdcArray'] or result['cdcPromise']:
                        print("❌ cdc_变量存在!")
                    else:
                        print("✅ 防检测措施生效!")
                    print("="*60)
                    
                    break
        
        await browser.close()

asyncio.run(main())
