"""
视频页面自动化检测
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
        print("  视频页面自动化检测")
        print("="*60)
        
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    print(f"\n[页面] {page.url[:60]}...")
                    
                    # 注入防检测脚本
                    await page.add_init_script(STEALTH_SCRIPT)
                    print("[注入] 防检测脚本")
                    
                    await asyncio.sleep(1)
                    
                    # 检测
                    print("\n[检测结果]")
                    result = await page.evaluate("""
                        () => {
                            return {
                                webdriver: navigator.webdriver,
                                cdcArray: typeof cdc_adoQpoasnfa76pfcZLmcfl_Array !== 'undefined',
                                cdcPromise: typeof cdc_adoQpoasnfa76pfcZLmcfl_Promise !== 'undefined',
                                hasVideo: !!document.querySelector('video'),
                                hasDialog: !!document.querySelector('.el-dialog__wrapper, [role="dialog"]'),
                                title: document.title
                            };
                        }
                    """)
                    
                    print(f"  页面标题: {result['title']}")
                    print(f"  webdriver: {result['webdriver']}")
                    print(f"  cdc_Array: {result['cdcArray']}")
                    print(f"  cdc_Promise: {result['cdcPromise']}")
                    print(f"  有视频: {result['hasVideo']}")
                    print(f"  有弹窗: {result['hasDialog']}")
                    
                    # 截图
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\video_page_final.png")
                    print("\n[截图] 已保存")
                    
                    # 总结
                    print("\n" + "="*60)
                    print("  检测总结")
                    print("="*60)
                    
                    passed = True
                    
                    if result['webdriver']:
                        print("❌ webdriver属性存在!")
                        passed = False
                    else:
                        print("✅ webdriver属性已隐藏")
                    
                    if result['cdcArray'] or result['cdcPromise']:
                        print("❌ cdc_自动化变量存在!")
                        passed = False
                    else:
                        print("✅ 无自动化变量")
                    
                    if passed:
                        print("\n🎉 防检测措施生效!")
                    else:
                        print("\n⚠️ 仍可能被检测到")
                    
                    print("="*60)
                    break
        
        await browser.close()

asyncio.run(main())
