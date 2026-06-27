"""
完整检测流程 - 打开智到并检测自动化特征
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
        print("  自动化检测测试")
        print("="*60)
        
        # 连接Chrome
        print("\n[1] 连接Chrome...")
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        # 创建新标签页
        print("[2] 打开智到网站...")
        page = await browser.new_page()
        await page.add_init_script(STEALTH_SCRIPT)
        
        # 打开智到
        await page.goto("https://www.zhihuishu.com/")
        await asyncio.sleep(3)
        print(f"    当前: {page.url}")
        
        # 截图
        await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\zhidao_home.png")
        print("[截图] 知到首页")
        
        # 检测首页自动化特征
        print("\n[3] 首页检测...")
        result1 = await page.evaluate("""
            () => {
                return {
                    webdriver: navigator.webdriver,
                    cdcArray: typeof cdc_adoQpoasnfa76pfcZLmcfl_Array !== 'undefined',
                    windowKeys: Object.keys(window).filter(k => k.includes('cdc_')).length
                };
            }
        """)
        
        print(f"    webdriver: {result1['webdriver']} (应为undefined/false)")
        print(f"    cdc_变量: {result1['cdcArray']} (应为false)")
        print(f"    cdc_变量数量: {result1['windowKeys']} (应为0)")
        
        # 导航到视频页面
        print("\n[4] 进入视频页面...")
        course_id = "495f5f58475d4859454a5858594d5b445f"
        await page.goto(f"https://studyvideoh5.zhihuishu.com/stuStudy?recruitAndCourseId={course_id}")
        await asyncio.sleep(5)
        print(f"    当前: {page.url}")
        
        # 再次注入
        await page.add_init_script(STEALTH_SCRIPT)
        
        # 截图
        await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\video_page.png")
        print("[截图] 视频页面")
        
        # 检测视频页面自动化特征
        print("\n[5] 视频页面检测...")
        result2 = await page.evaluate("""
            () => {
                return {
                    webdriver: navigator.webdriver,
                    cdcArray: typeof cdc_adoQpoasnfa76pfcZLmcfl_Array !== 'undefined',
                    windowKeys: Object.keys(window).filter(k => k.includes('cdc_')).length,
                    hasVideo: !!document.querySelector('video'),
                    hasDialog: !!document.querySelector('.el-dialog__wrapper, [role="dialog"]'),
                    dialogText: ''
                };
            }
        """)
        
        print(f"    webdriver: {result2['webdriver']}")
        print(f"    cdc_变量: {result2['cdcArray']}")
        print(f"    cdc_变量数量: {result2['windowKeys']}")
        print(f"    有视频元素: {result2['hasVideo']}")
        print(f"    有弹窗: {result2['hasDialog']}")
        
        # 检查弹窗内容
        if result2['hasDialog']:
            dialog_text = await page.evaluate("""
                () => {
                    const d = document.querySelector('.el-dialog__wrapper, [role="dialog"]');
                    return d ? d.innerText.substring(0, 200) : '';
                }
            """)
            print(f"    弹窗内容: {dialog_text[:100]}...")
        
        # 总结
        print("\n" + "="*60)
        print("  检测结果总结")
        print("="*60)
        
        all_pass = True
        
        if result2['webdriver'] != False and result2['webdriver'] != undefined:
            print("❌ webdriver属性被检测到!")
            all_pass = False
        else:
            print("✅ webdriver属性已隐藏")
        
        if result2['cdcArray']:
            print("❌ cdc_自动化变量被检测到!")
            all_pass = False
        else:
            print("✅ cdc_自动化变量已清除")
        
        if result2['windowKeys'] > 0:
            print("❌ 存在cdc_变量!")
            all_pass = False
        else:
            print("✅ 无cdc_变量")
        
        if all_pass:
            print("\n🎉 所有防检测措施生效!")
        else:
            print("\n⚠️ 部分检测措施被绕过，网站可能检测到自动化")
        
        await browser.close()

asyncio.run(main())
