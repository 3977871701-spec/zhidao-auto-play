"""
检测网站是否能发现自动化特征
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
window.navigator = {
    ...window.navigator,
    chrome: {runtime: {}, loadTimes: ()=>({}), csi: ()=>({}), app: {}},
    plugins: {length: 3, 0: {name: 'Chrome PDF Plugin'}, 1: {name: 'Chrome PDF Viewer'}, 2: {name: 'Native Client'}},
    languages: ['zh-CN', 'zh', 'en-US', 'en']
};
"""

async def main():
    async with async_playwright() as p:
        # 连接Chrome
        print("[1] 连接Chrome...")
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if page.url == "about:blank":
                    continue
                    
                print(f"    页面: {page.url[:60]}")
                
                # 注入防检测脚本
                await page.add_init_script(STEALTH_SCRIPT)
                
                # 检测webdriver
                print("\n[2] 检测自动化特征...")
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
                
                print(f"    webdriver属性: {result['webdriver']}")
                print(f"    cdc_adoQpoasnfa76pfcZLmcfl_Array: {result['cdcArray']}")
                print(f"    cdc_adoQpoasnfa76pfcZLmcfl_Promise: {result['cdcPromise']}")
                print(f"    hasChrome: {result['hasChrome']}")
                print(f"    plugins: {result['plugins']}")
                print(f"    languages: {result['languages']}")
                
                # 检查页面内容
                print("\n[3] 页面状态...")
                page_info = await page.evaluate("""
                    () => {
                        return {
                            title: document.title,
                            bodyLength: document.body.innerHTML.length,
                            hasVideo: !!document.querySelector('video'),
                            hasDialog: !!document.querySelector('.el-dialog__wrapper, [role="dialog"]')
                        };
                    }
                """)
                
                print(f"    标题: {page_info['title']}")
                print(f"    内容长度: {page_info['bodyLength']}")
                print(f"    有视频: {page_info['hasVideo']}")
                print(f"    有弹窗: {page_info['hasDialog']}")
                
                # 截图
                await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\detection_check.png")
                print("\n[截图] 已保存到 detection_check.png")
                
                break
        
        await browser.close()
        print("\n[完成]")

asyncio.run(main())
