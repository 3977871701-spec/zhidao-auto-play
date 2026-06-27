"""
智到播放器 - 一键启动完整防检测版
自动启动带参数的Chrome + 完整防检测脚本
"""
import asyncio
from playwright.async_api import async_playwright
import subprocess
import os
import sys
import time
import random

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# 完整防检测JavaScript
STEALTH_JS = """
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

// Canvas指纹随机化
const origToDataURL = HTMLCanvasElement.prototype.toDataURL;
HTMLCanvasElement.prototype.toDataURL = function() {
    try {
        const ctx = this.getContext('2d');
        if (ctx) {
            const id = ctx.getImageData(0, 0, this.width, this.height);
            for(let i=0; i<id.data.length; i+=4) id.data[i]=(id.data[i]+1)%256;
            ctx.putImageData(id, 0, 0);
        }
    } catch(e) {}
    return origToDataURL.apply(this, arguments);
};

// WebGL
WebGLRenderingContext.prototype.getParameter = function(p) {
    if(p===37445) return 'Intel Open Source';
    if(p===37446) return 'Mesa Intel HD';
    return this._origGetParameter?this._origGetParameter(p):null;
};
"""

def get_chrome_path():
    for p in [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"]:
        if os.path.exists(p): return p
    return "chrome.exe"

async def main():
    print("="*60)
    print("  智到播放器 - 一键防检测版")
    print("="*60)
    
    async with async_playwright() as p:
        # 检查是否有可用的Chrome
        chrome_port = 9222
        browser = None
        
        try:
            # 尝试连接
            print("\n[1/4] 尝试连接Chrome...")
            browser = await p.chromium.connect_over_cdp(f"http://127.0.0.1:{chrome_port}")
            print("[OK] 已连接现有Chrome")
        except:
            print("[2/4] 启动新的Chrome...")
            
            chrome_path = get_chrome_path()
            user_data_dir = os.path.expanduser("~/.config/google-chrome-stealth")
            
            # 启动参数
            args = [
                f"--remote-debugging-port={chrome_port}",
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                f"--user-data-dir={user_data_dir}",
                "--window-size=1920,1080"
            ]
            
            try:
                subprocess.Popen([chrome_path] + args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                print(f"[启动] Chrome正在启动...")
                await asyncio.sleep(3)
                browser = await p.chromium.connect_over_cdp(f"http://127.0.0.1:{chrome_port}")
                print("[OK] Chrome已启动并连接")
            except Exception as e:
                print(f"[错误] 无法启动Chrome: {e}")
                print("\n请手动启动Chrome:")
                print(f'  "{chrome_path}" --remote-debugging-port=9222 --disable-blink-features=AutomationControlled')
                return
        
        # 找视频页面
        print("\n[3/4] 查找视频页面...")
        video_page = None
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    video_page = page
                    break
        
        if not video_page:
            for ctx in browser.contexts:
                for page in ctx.pages:
                    print(f"  - {page.url[:70]}")
                    if 'login' in page.url or 'passport' in page.url:
                        video_page = page
                        break
        
        if not video_page:
            print("[错误] 未找到视频页面")
            await browser.close()
            return
        
        print(f"[OK] 使用页面: {video_page.url[:60]}")
        
        # 注入防检测
        print("\n[4/4] 注入防检测脚本...")
        await video_page.add_init_script(STEALTH_JS)
        
        # 如果不在视频页面，导航
        if 'studyvideoh5' not in video_page.url:
            print("[导航] 进入视频页面...")
            await video_page.goto("https://studyvideoh5.zhihuishu.com/stuStudy?recruitAndCourseId=495f5f58475d4859454a5858594d5b445f")
            await asyncio.sleep(3)
            await video_page.add_init_script(STEALTH_JS)
        
        # 设置速度
        await video_page.evaluate('document.querySelector("video").playbackRate = 1.5')
        await video_page.evaluate('document.querySelector("video").play()')
        
        print("\n" + "="*60)
        print("  监控中... (Ctrl+C停止)")
        print("="*60)
        
        completed = 0
        quizzes = 0
        
        try:
            while True:
                await asyncio.sleep(2 + random.random())
                
                try:
                    # 状态
                    info = await video_page.evaluate("""
                        () => {
                            const v = document.querySelector("video");
                            if (!v) return null;
                            
                            let cur = null;
                            document.querySelectorAll("li").forEach(li => {
                                const cn = li.className || "";
                                if (cn.includes("current") || cn.includes("active")) {
                                    const t = li.innerText || "";
                                    if (/^\\d+\\.\\d+/.test(t)) {
                                        cur = {text: t.substring(0,30), done: li.innerHTML.includes("check")};
                                    }
                                }
                            });
                            
                            return {time: v.currentTime, dur: v.duration, cur};
                        }
                    """)
                    
                    if info:
                        p = info['time']/info['dur']*100 if info['dur'] else 0
                        cur_text = info['cur']['text'] if info.get('cur') else 'N/A'
                        print(f"\r{cur_text:<20} {info['time']:.0f}s/{info['dur']:.0f}s ({p:.0f}%)", end="", flush=True)
                    
                    # 答题
                    has_q = await video_page.evaluate("""
                        () => {
                            const d = document.querySelector('.el-dialog__wrapper');
                            if (!d) return false;
                            const s = window.getComputedStyle(d);
                            return s.display!='none' && d.innerText.includes('题');
                        }
                    """)
                    
                    if has_q:
                        print(f"\n[!] 答题#{quizzes+1}")
                        quizzes += 1
                        await video_page.evaluate("() => { const o=$('.el-radio,.option,li')[0]; o&&o.click(); }")
                        await asyncio.sleep(.3)
                        await video_page.evaluate("() => { const b=$('button'); b.filter((i,e)=>/提交|确定/.test(e.textContent))[0]?.click(); }")
                    
                    # 完成
                    if info and info.get('cur') and info['cur'].get('done'):
                        print(f"\n[✓] 完成#{completed+1}")
                        completed += 1
                        await video_page.evaluate("""
                            () => {
                                const items = document.querySelectorAll("li");
                                let f = false;
                                for (const li of items) {
                                    if (/^\\d+\\.\\d+/.test(li.innerText)) {
                                        if (f) { li.click(); return; }
                                        if (li.className.includes("current") || li.className.includes("active")) f = true;
                                    }
                                }
                            }
                        """)
                        await asyncio.sleep(2)
                        await video_page.evaluate('document.querySelector("video").playbackRate = 1.5')
                
                except Exception as e:
                    print(f"\n[错] {e}")
        
        except KeyboardInterrupt:
            print("\n[停止]")
        
        print(f"\n完成: {completed}视频, {quizzes}答题")
        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
