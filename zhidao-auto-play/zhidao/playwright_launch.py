"""
使用Playwright启动带防检测的Chrome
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
delete window.cdc_adoQpoasnfa76pfcZLmcfl_JSON;
delete window.cdc_adoQpoasnfa76pfcZLmcfl_String;
window.navigator = {
    ...window.navigator,
    chrome: {runtime: {}, loadTimes: ()=>({}), csi: ()=>({}), app: {}},
    plugins: {length: 3, 0: {name: 'Chrome PDF Plugin'}, 1: {name: 'Chrome PDF Viewer'}, 2: {name: 'Native Client'}},
    languages: ['zh-CN', 'zh', 'en-US', 'en']
};
"""

async def main():
    print("="*60)
    print("  使用Playwright启动防检测Chrome")
    print("="*60)
    
    async with async_playwright() as p:
        print("\n[1] 启动Chrome...")
        
        # 启动参数
        args = [
            '--disable-blink-features=AutomationControlled',
            '--disable-dev-shm-usage',
            '--no-sandbox',
            '--disable-setuid-sandbox',
            '--disable-accelerated-2d-canvas',
            '--disable-gpu',
            '--window-size=1920,1080',
            '--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        ]
        
        try:
            # 使用Playwright启动
            context = await p.chromium.launch(
                headless=False,
                args=args
            )
            print("[OK] Chrome已启动")
            
            # 创建新页面
            page = await context.new_page()
            
            # 注入防检测脚本
            await page.add_init_script(STEALTH_SCRIPT)
            print("[OK] 防检测脚本已注入")
            
            # 导航到智到
            print("\n[2] 打开智到网站...")
            await page.goto("https://www.zhihuishu.com/")
            await asyncio.sleep(2)
            
            print(f"[OK] 当前页面: {page.url}")
            
            # 截图
            await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\stealth_check.png")
            print("[截图] 已保存")
            
            # 检查webdriver属性
            print("\n[3] 检查自动化检测...")
            result = await page.evaluate("""
                () => {
                    return {
                        webdriver: navigator.webdriver,
                        hasChrome: !!navigator.chrome,
                        hasPlugins: navigator.plugins.length,
                        hasLanguages: navigator.languages.length,
                        userAgent: navigator.userAgent.substring(0, 80)
                    };
                }
            """)
            
            print(f"  webdriver: {result['webdriver']}")
            print(f"  hasChrome: {result['hasChrome']}")
            print(f"  plugins: {result['plugins']}")
            print(f"  languages: {result['languages']}")
            print(f"  userAgent: {result['userAgent']}...")
            
            print("\n" + "="*60)
            print("  请手动登录并进入视频学习页面")
            print("  账号: 17718801089")
            print("  密码: Lhy20051013")  
            print("="*60)
            print("\n登录后按 Ctrl+C 停止，我会检测网站是否还能发现自动化特征")
            
            # 等待用户登录
            while True:
                await asyncio.sleep(3)
                print(f"\r[等待] {page.url[:70]}...", end="", flush=True)
                
                if 'studyvideoh5' in page.url:
                    print("\n[OK] 进入视频页面!")
                    
                    # 再次检测
                    print("\n[4] 视频页面检测结果...")
                    detection = await page.evaluate("""
                        () => {
                            // 检查网站是否能检测到自动化
                            const checks = [];
                            
                            // 1. webdriver
                            checks.push({name: 'webdriver', value: String(navigator.webdriver)});
                            
                            // 2. 自动化变量
                            checks.push({name: 'cdc_var', value: String(window.cdc_adoQpoasnfa76pfcZLmcfl_Array !== undefined)});
                            
                            // 3. Chrome对象
                            checks.push({name: 'hasChrome', value: String(!!navigator.chrome)});
                            
                            // 4. permissions
                            checks.push({name: 'permissions', value: String(navigator.permissions)});
                            
                            return checks;
                        }
                    """)
                    
                    for check in detection:
                        status = "❌" if check['value'] == 'true' else "✅"
                        print(f"  {status} {check['name']}: {check['value']}")
                    
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\video_page_check.png")
                    print("\n[截图] 已保存")
                    break
        
        except Exception as e:
            print(f"\n[错误] {e}")
        
        # 保持浏览器打开
        print("\n[保持] 浏览器保持打开状态...")
        await asyncio.sleep(3600)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[停止]")
