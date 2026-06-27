import asyncio
from playwright.async_api import async_playwright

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
        print("连接Chrome...")
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                print(f"页面: {page.url}")
                
                if 'zhihuishu' in page.url:
                    # 注入防检测
                    await page.add_init_script(STEALTH_SCRIPT)
                    
                    # 导航到视频页面
                    print("导航到视频页面...")
                    await page.goto("https://studyvideoh5.zhihuishu.com/stuStudy?recruitAndCourseId=495f5f58475d4859454a5858594d5b445f")
                    await asyncio.sleep(3)
                    
                    print(f"当前: {page.url}")
                    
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
                    
                    print(f"\n检测结果:")
                    print(f"  webdriver: {result['webdriver']}")
                    print(f"  cdc_Array: {result['cdcArray']}")
                    print(f"  有视频: {result['hasVideo']}")
                    
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\result.png")
                    print("\n截图已保存")
                    break
        
        await browser.close()

asyncio.run(main())
