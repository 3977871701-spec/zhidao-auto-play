"""
智到播放器 - 完整防检测版
使用全新启动的Chrome浏览器，带完整反检测措施
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os
import subprocess
import time
import random

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# 完整的防检测脚本
STEALTH_SCRIPT = """
// ==================== 核心防检测 ====================
Object.defineProperty(navigator, 'webdriver', {
    get: () => undefined,
    set: () => {},
    configurable: true
});

// 移除所有自动化特征
const script = document.currentScript;
if (script) {
    Object.defineProperty(script, 'src', {
        get: () => '',
        set: () => {},
        configurable: true
    });
}

// ==================== Chrome属性模拟 ====================
window.navigator = {
    ...window.navigator,
    chrome: {
        runtime: {},
        loadTimes: () => ({}),
        csi: () => ({}),
        app: {}
    },
    plugins: {
        length: 3,
        item: (i) => ['Chrome PDF Plugin', 'Chrome PDF Viewer', 'Native Client'][i],
        namedItem: (name) => ({'Chrome PDF Plugin': {name, filename: 'internal-pdf-viewer'}})[name],
        0: {name: 'Chrome PDF Plugin', filename: 'internal-pdf-viewer', description: 'Portable Document Format'},
        1: {name: 'Chrome PDF Viewer', filename: 'mhjfbmdgcfjbbpaeojofohoefgiehjai', description: ''},
        2: {name: 'Native Client', filename: 'internal-nacl-plugin', description: ''}
    },
    languages: ['zh-CN', 'zh', 'en-US', 'en', 'ja'],
    language: 'zh-CN',
    languages: ['zh-CN', 'zh'],
    mimeTypes: {
        length: 2,
        item: (i) => [{type: 'application/pdf', suffixes: 'pdf'}, {type: 'text/pdf', suffixes: 'pdf'}][i]
    },
    webkitPersistentStorage: {
        requestQuota: (size, cb) => cb(1024*1024*1024)
    }
};

// ==================== 移除自动化变量 ====================
try {
    delete window.cdc_adoQpoasnfa76pfcZLmcfl_Array;
    delete window.cdc_adoQpoasnfa76pfcZLmcfl_Promise;
    delete window.cdc_adoQpoasnfa76pfcZLmcfl_Symbol;
    delete window.cdc_adoQpoasnfa76pfcZLmcfl_JSON;
    delete window.cdc_adoQpoasnfa76pfcZLmcfl_String;
} catch(e) {}

// ==================== Canvas指纹随机化 ====================
const originalToDataURL = HTMLCanvasElement.prototype.toDataURL;
HTMLCanvasElement.prototype.toDataURL = function(...args) {
    const ctx = this.getContext('2d');
    if (ctx) {
        const imageData = ctx.getImageData(0, 0, this.width, this.height);
        for (let i = 0; i < imageData.data.length; i += 4) {
            imageData.data[i] = (imageData.data[i] + Math.floor(Math.random() * 2)) % 256;
        }
        ctx.putImageData(imageData, 0, 0);
    }
    return originalToDataURL.apply(this, args);
};

// ==================== WebGL指纹 spoofing ====================
const getParameterBackup = WebGLRenderingContext.prototype.getParameter;
WebGLRenderingContext.prototype.getParameter = function(param) {
    // 随机化一些参数
    if (param === 37445) return 'Intel Open Source Technology Center'; // UNMASKED_VENDOR
    if (param === 37446) return 'Mesa DRI Intel(R) HD Graphics'; // UNMASKED_RENDERER
    return getParameterBackup.apply(this, arguments);
};

// ==================== AudioContext ====================
try {
    const originalCreateAnalyser = AudioContext.prototype.createAnalyser;
    AudioContext.prototype.createAnalyser = function() {
        const analyser = originalCreateAnalyser.apply(this, arguments);
        analyser.getFloatFrequencyData = () => new Float32Array(analyser.frequencyBinCount);
        return analyser;
    };
} catch(e) {}

// ==================== 阻止检测脚本 ====================
window.onerror = function(msg, url, line, col, error) {
    if (msg.toString().includes('fraud') || msg.toString().includes('automation')) {
        return true;
    }
    return false;
};
"""

def get_chrome_path():
    """获取Chrome路径"""
    paths = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        os.path.expanduser(r"~\AppData\Local\Google\Chrome\Application\chrome.exe"),
    ]
    for p in paths:
        if os.path.exists(p):
            return p
    return "chrome.exe"

async def main():
    print("="*60)
    print("  智到播放器 - 完整防检测版")
    print("="*60)
    
    # 检查Chrome是否在运行
    print("\n[检查] Chrome状态...")
    result = subprocess.run('tasklist /FI "IMAGENAME eq chrome.exe" /NH', 
                          capture_output=True, text=True)
    if "chrome.exe" in result.stdout:
        print("[提示] Chrome正在运行")
        print("[提示] 建议关闭所有Chrome窗口后重试")
        print("[提示] 或者手动启动带参数的Chrome")
    
    chrome_path = get_chrome_path()
    print(f"[路径] {chrome_path}")
    
    # 启动参数 - 完整反检测
    launch_args = [
        '--disable-blink-features=AutomationControlled',
        '--disable-dev-shm-usage',
        '--no-sandbox',
        '--disable-setuid-sandbox',
        '--disable-accelerated-2d-canvas',
        '--disable-gpu',
        '--window-size=1920,1080',
        '--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        '--disable-bundled-ppapi-flash',
        '--disable-peer-connects',
        '--load-extension=',
        '--disable-extensions',
        '--disable-background-timer-throttling',
        '--disable-backgrounding-occluded-windows',
        '--disable-renderer-backgrounding',
    ]
    
    async with async_playwright() as p:
        print("\n[启动] 启动Chrome浏览器...")
        
        try:
            # 尝试连接现有浏览器
            print("[尝试] 连接现有Chrome...")
            browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
            print("[OK] 已连接")
        except:
            print("[启动] 启动新Chrome...")
            
            # 使用Playwright启动（带参数）
            context = await p.chromium.launch(
                headless=False,
                args=launch_args,
                downloads_path=os.path.expanduser("~/Downloads")
            )
            
            page = await context.new_page()
            
            # 注入防检测脚本
            await page.add_init_script(STEALTH_SCRIPT)
            
            # 导航到登录页
            print("[导航] 打开登录页...")
            await page.goto("https://passport.zhihuishu.com/login?service=https%3A%2F%2Fonlineservice-api.zhihuishu.com%2Fgateway%2Ff%2Fv1%2Flogin%2Fgologin%3Ffromurl%3Dhttps%253A%252F%252Fonlineweb.zhihuishu.com%252F")
            
            print("\n" + "="*60)
            print("  请手动登录...")
            print("="*60)
            print("  账号: 17718801089")
            print("  密码: Lhy20051013")
            print("="*60)
            
            # 等待登录完成
            while True:
                await asyncio.sleep(2)
                url = page.url
                print(f"\r[等待] {url[:60]}...", end="", flush=True)
                
                if 'studyvideoh5' in url or 'onlineservice' in url:
                    print("\n[OK] 登录成功!")
                    break
                
                if 'login' not in url and 'passport' not in url:
                    print(f"\n[检测] 当前URL: {url}")
                    break
            
            # 导航到视频页面
            print("\n[导航] 进入视频页面...")
            course_id = "495f5f58475d4859454a5858594d5b445f"
            await page.goto(f"https://studyvideoh5.zhihuishu.com/stuStudy?recruitAndCourseId={course_id}")
            await asyncio.sleep(3)
            
            # 注入防检测脚本
            await page.add_init_script(STEALTH_SCRIPT)
            
            print("\n[OK] 开始监控...")
            print("-"*60)
            
            videos_completed = 0
            quiz_count = 0
            
            while True:
                await asyncio.sleep(2)
                
                try:
                    # 获取状态
                    status = await page.evaluate("""
                        () => {
                            const v = document.querySelector("video");
                            if (!v) return null;
                            
                            let current = null;
                            document.querySelectorAll("li").forEach(li => {
                                const cn = li.className || "";
                                if (cn.includes("current") || cn.includes("active")) {
                                    const text = li.innerText || "";
                                    if (/^\\d+\\.\\d+/.test(text)) {
                                        current = {
                                            text: text.substring(0, 35),
                                            done: li.innerHTML.includes("check")
                                        };
                                    }
                                }
                            });
                            
                            return {
                                time: v.currentTime,
                                duration: v.duration,
                                current
                            };
                        }
                    """)
                    
                    if not status:
                        continue
                    
                    current = status.get('current', {})
                    progress = status['time'] / status['duration'] * 100 if status['duration'] > 0 else 0
                    
                    print(f"\r{current.get('text', 'N/A'):<25} {status['time']:.0f}s/{status['duration']:.0f}s ({progress:.0f}%)", end="", flush=True)
                    
                    # 检测答题
                    has_quiz = await page.evaluate("""
                        () => {
                            const d = document.querySelector('.el-dialog__wrapper, [role="dialog"]');
                            if (!d) return false;
                            const style = window.getComputedStyle(d);
                            return style.display !== 'none' && d.innerText.includes('题');
                        }
                    """)
                    
                    if has_quiz:
                        print(f"\n[!] 答题弹窗!")
                        quiz_count += 1
                        
                        await page.evaluate("""
                            () => {
                                const d = document.querySelector('.el-dialog__wrapper, [role="dialog"]');
                                const opts = d?.querySelectorAll('.el-radio, [class*="option"], li');
                                opts?.[0]?.click();
                            }
                        """)
                        await asyncio.sleep(0.3)
                        
                        await page.evaluate("""
                            () => {
                                const d = document.querySelector('.el-dialog__wrapper, [role="dialog"]');
                                d?.querySelectorAll('button').forEach(b => {
                                    if (/提交|确定/.test(b.innerText)) b.click();
                                });
                            }
                        """)
                        print("[OK] 已答题")
                    
                    # 检查完成
                    if current.get('done'):
                        print(f"\n[✓] 视频 {videos_completed + 1} 完成")
                        videos_completed += 1
                        
                        await page.evaluate("""
                            () => {
                                const items = document.querySelectorAll("li");
                                let found = false;
                                for (const li of items) {
                                    const text = li.innerText || "";
                                    if (/^\\d+\\.\\d+/.test(text)) {
                                        if (found) { li.click(); return; }
                                        if (li.className.includes("current") || li.className.includes("active")) found = true;
                                    }
                                }
                            }
                        """)
                        await asyncio.sleep(2)
                        await page.evaluate('document.querySelector("video").playbackRate = 1.5')
                
                except Exception as e:
                    print(f"\n[错误] {e}")
                    await asyncio.sleep(1)
            
            await context.close()
            print(f"\n完成: {videos_completed}视频, {quiz_count}答题")
            return
        
        except Exception as e:
            print(f"\n[错误] {e}")
            
            # 如果连接失败，提示用户启动Chrome
            print("\n" + "="*60)
            print("  请手动启动Chrome带以下参数:")
            print("="*60)
            print(f'  "{chrome_path}"')
            print("  --remote-debugging-port=9222")
            print("  --disable-blink-features=AutomationControlled")
            print("="*60)
            print("\n然后重新运行此脚本")

if __name__ == "__main__":
    asyncio.run(main())
