"""
知到刷课 - 最终优化版 (stealth_final.py)
优化方向:
1. Playwright 反检测配置 + 全JS指纹修正
2. 随机化鼠标轨迹(贝塞尔曲线) + 速度
3. 模拟真实用户行为间隔
4. 随机滚动 + 视口变化
5. Canvas/WebGL/AudioContext指纹随机化
6. 避免固定时间间隔
7. 渐进式等待策略
"""
import asyncio
import random
import time
import sys
import os
import math
from playwright.async_api import async_playwright

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# ============================================================
# 完整反检测 JavaScript - 覆盖所有已知检测点
# ============================================================
STEALTH_JS = """
// ============ 1. 移除 webdriver ============
Object.defineProperty(navigator, 'webdriver', {
    get: () => undefined,
    set: undefined,
    configurable: true
});

// ============ 2. 删除 Playwright/Puppeteer 特征变量 ============
const killProps = [
    'cdc_adoQpoasnfa76pfcZLmcfl_Array',
    'cdc_adoQpoasnfa76pfcZLmcfl_Promise',
    'cdc_adoQpoasnfa76pfcZLmcfl_Symbol',
    'cdc_adoQpoasnfa76pfcZLmcfl_JSON',
    'cdc_adoQpoasnfa76pfcZLmcfl_Object',
    'cdc_adoQpoasnfa76pfcZLmcfl_String',
    '__webdriver_evaluate',
    '__selenium_evaluate',
    '__webgl_scriptened_function',
    '__webgl_scriptened_data',
    '__chromium_dfp_trace_function_',
    '__driver_evaluate',
    '__selenium_evaluate',
    '__fxdriver_evaluate',
    '__driver_unwrapped',
    '__webdriver_unwrapped',
    '__fxdriver_wrapped',
    '__webdriver_command',
    '__webdriver_func',
    '__debuggerQualifier',
    '_WEBDRIVER_EVAL_CACHE',
    '_SELENIUM_EVAL_CACHE',
    '_FXDRIVER_CACHE',
    'ChromeEvents',
    '$chrome_asyncScriptInfo',
    'getNetworkThrottle',
    '_nhhrsh',
];
killProps.forEach(p => {
    try { delete window[p]; } catch(e) {}
});

// ============ 3. 伪造 navigator ============
const originalNav = Object.getOwnPropertyDescriptor(Navigator.prototype, 'appVersion');
Object.defineProperty(navigator, 'appVersion', {
    get: () => originalNav ? originalNav.get.call(navigator) : '',
    configurable: true
});

Object.defineProperty(navigator, 'platform', {
    get: () => 'Win32',
    configurable: true
});

Object.defineProperty(navigator, 'hardwareConcurrency', {
    get: () => 8,
    configurable: true
});

Object.defineProperty(navigator, 'deviceMemory', {
    get: () => 8,
    configurable: true
});

Object.defineProperty(navigator, 'maxTouchPoints', {
    get: () => 0,
    configurable: true
});

// ============ 4. 伪造 chrome 对象 ============
if (!window.chrome) window.chrome = {};
window.chrome = {
    runtime: {},
    app: {},
    loadTimes: () => ({}),
    csi: () => ({}),
    getSearchEngineInfo: () => ({})
};

// ============ 5. 伪造 plugins ============
Object.defineProperty(navigator, 'plugins', {
    get: () => {
        const arr = [
            { name: 'Chrome PDF Plugin', filename: 'internal-pdf-viewer', description: 'Portable Document Format', length: 1 },
            { name: 'Chrome PDF Viewer', filename: 'mhjfbmdgcfjbbpaeojofohoefgiehjai', description: '', length: 0 },
            { name: 'Native Client', filename: 'internal-nacl-plugin', description: '', length: 0 },
        ];
        arr.length = 3;
        return arr;
    },
    configurable: true
});

// ============ 6. 伪造 languages ============
Object.defineProperty(navigator, 'languages', {
    get: () => ['zh-CN', 'zh', 'en-US', 'en'],
    configurable: true
});
Object.defineProperty(navigator, 'language', {
    get: () => 'zh-CN',
    configurable: true
});

// ============ 7. 伪造 permissions ============
const originalQuery = window.navigator.permissions?.query;
if (originalQuery) {
    window.navigator.permissions.query = (params) => (
        params.name === 'notifications' ?
            Promise.resolve({ state: Notification.permission, onchange: null }) :
            originalQuery.call(window.navigator.permissions, params)
    );
}

// ============ 8. Canvas 指纹随机化 ============
const origToDataURL = HTMLCanvasElement.prototype.toDataURL;
HTMLCanvasElement.prototype.toDataURL = function(...args) {
    try {
        const ctx = this.getContext('2d');
        if (ctx) {
            const imgData = ctx.getImageData(0, 0, this.width, this.height);
            for (let i = 0; i < imgData.data.length; i += 4) {
                imgData.data[i]     = (imgData.data[i]     + Math.floor(Math.random() * 2)) % 256;
                imgData.data[i + 1] = (imgData.data[i + 1] + Math.floor(Math.random() * 2)) % 256;
                imgData.data[i + 2] = (imgData.data[i + 2] + Math.floor(Math.random() * 2)) % 256;
            }
            ctx.putImageData(imgData, 0, 0);
        }
    } catch(e) {}
    return origToDataURL.apply(this, args);
};

const origGetImageData = CanvasRenderingContext2D.prototype.getImageData;
CanvasRenderingContext2D.prototype.getImageData = function(...args) {
    const imgData = origGetImageData.apply(this, args);
    try {
        for (let i = 0; i < imgData.data.length; i += 4) {
            imgData.data[i]     = (imgData.data[i]     + 1) % 256;
            imgData.data[i + 1] = (imgData.data[i + 1] + 1) % 256;
            imgData.data[i + 2] = (imgData.data[i + 2] + 1) % 256;
        }
    } catch(e) {}
    return imgData;
};

// ============ 9. WebGL 指纹随机化 ============
const origGetParameter = WebGLRenderingContext.prototype.getParameter;
WebGLRenderingContext.prototype.getParameter = function(p) {
    if (p === 37445) return 'Intel Open Source Technology Center';
    if (p === 37446) return 'Mesa Intel(R) HD Graphics';
    if (p === 37447) return 'OpenGL 4.1';
    if (p === 7936) return 'Intel';
    if (p === 7937) return 'Intel Iris OpenGL Engine';
    return origGetParameter.call(this, p);
};

const origGetContext = HTMLCanvasElement.prototype.getContext;
HTMLCanvasElement.prototype.getContext = function(type, attrs) {
    const ctx = origGetContext.call(this, type, attrs);
    if (ctx && type === 'webgl') {
        try {
            const ext = ctx.getExtension('WEBGL_debug_renderer_info');
            if (ext) {
                ctx.disable(ext);
            }
        } catch(e) {}
    }
    return ctx;
};

// ============ 10. AudioContext 指纹 ============
try {
    const origGetChannelData = AudioContext.prototype.createGain;
    AudioContext.prototype.createGain = function() {
        const node = origGetChannelData.call(this);
        try { node.connect(this.destination); node.disconnect(); } catch(e) {}
        return node;
    };
} catch(e) {}

// ============ 11. 伪造 getComputedStyle ============
const origGetComputedStyle = window.getComputedStyle;
window.getComputedStyle = function(el, pseudo) {
    const style = origGetComputedStyle.call(this, el, pseudo);
    // 移除automation相关的caret-color检测
    try {
        if (style.caretColor === 'rgb(0, 0, 0)') {
            Object.defineProperty(style, 'caretColor', {
                get: () => 'auto',
                configurable: true
            });
        }
    } catch(e) {}
    return style;
};

// ============ 12. 伪造 notification ============
if (typeof Notification !== 'undefined') {
    Object.defineProperty(Notification, 'permission', {
        get: () => 'default',
        configurable: true
    });
}

// ============ 13. 伪造 iframe 的 contentWindow ============
try {
    const OrigIframe = HTMLIFrameElement;
    Object.defineProperty(HTMLIFrameElement.prototype, 'contentWindow', {
        get: function() {
            return window;
        },
        configurable: true
    });
} catch(e) {}
"""

# ============================================================
# 人类行为模拟
# ============================================================

def bezier_points(p0, p1, p2, p3, t):
    """三次贝塞尔曲线"""
    cx = 3 * (p1[0] - p0[0])
    bx = 3 * (p2[0] - p1[0]) - cx
    ax = p3[0] - p0[0] - cx - bx

    cy = 3 * (p1[1] - p0[1])
    by = 3 * (p2[1] - p1[1]) - cy
    ay = p3[1] - p0[1] - cy - by

    x = ax*t*t*t + bx*t*t + cx*t + p0[0]
    y = ay*t*t*t + by*t*t + cy*t + p0[1]
    return x, y

def generate_human_curve(start_x, start_y, end_x, end_y):
    """生成自然鼠标轨迹"""
    dx = end_x - start_x
    dy = end_y - start_y
    dist = math.sqrt(dx*dx + dy*dy)

    # 控制点偏移随机化
    cp1x = start_x + dx * (0.25 + random.uniform(-0.1, 0.1))
    cp1y = start_y + dy * (0.00 + random.uniform(-0.15, 0.15))
    cp2x = start_x + dx * (0.75 + random.uniform(-0.1, 0.1))
    cp2y = start_y + dy * (1.00 + random.uniform(-0.15, 0.15))

    points = []
    steps = max(int(dist / 8), 12)
    for i in range(steps + 1):
        t = i / steps
        x, y = bezier_points(
            (start_x, start_y),
            (cp1x, cp1y),
            (cp2x, cp2y),
            (end_x, end_y),
            t
        )
        points.append((int(x), int(y)))
    return points

async def human_scroll(page, direction='down', amount=None):
    """模拟人类滚动行为"""
    if amount is None:
        amount = random.randint(200, 600) if direction == 'down' else random.randint(200, 600)

    await asyncio.sleep(random.uniform(0.1, 0.3))

    if direction == 'down':
        await page.evaluate(f'window.scrollBy(0, {amount})')
    else:
        await page.evaluate(f'window.scrollBy(0, -{amount})')

    # 偶发停顿
    if random.random() < 0.3:
        await asyncio.sleep(random.uniform(0.2, 0.5))

async def human_delay(min_sec=0.2, max_sec=1.5):
    """随机人类延迟"""
    await asyncio.sleep(random.uniform(min_sec, max_sec))

async def human_click(page, element, steps=3):
    """人类轨迹点击"""
    try:
        box = await element.bounding_box()
        if not box:
            return False

        start_x, start_y = page.viewport_size['width'] // 2, page.viewport_size['height'] - 100
        target_x = int(box['x'] + box['width'] / 2)
        target_y = int(box['y'] + box['height'] / 2)

        points = generate_human_curve(start_x, start_y, target_x, target_y)

        # 移动到目标区域
        for i, (x, y) in enumerate(points):
            # 随机跳动（正常人类偶尔手抖）
            jx = x + random.randint(-3, 3) if i > len(points) * 0.3 else x
            jy = y + random.randint(-3, 3) if i > len(points) * 0.3 else y
            await page.mouse.move(jx, jy)
            delay = random.uniform(0.005, 0.02)
            await asyncio.sleep(delay)

        # 最后悬停
        await asyncio.sleep(random.uniform(0.1, 0.25))

        # 点击
        await page.mouse.click(target_x, target_y)
        return True
    except Exception as e:
        print(f"[鼠标模拟失败] {e}")
        # fallback
        await element.click()
        return True

async def random_viewport(page):
    """随机视口尺寸变化"""
    widths  = [1920, 1536, 1440, 1366, 1280]
    heights = [969, 864, 800, 768, 720]
    w = random.choice(widths)
    h = random.choice(heights)
    await page.set_viewport_size({'width': w, 'height': h})

# ============================================================
# 核心播放器
# ============================================================

async def get_video_status(page):
    """获取视频状态"""
    try:
        result = await page.evaluate("""
            () => {
                const vs = document.querySelectorAll('video');
                const videoInfo = vs.length > 0 ? {
                    time: vs[0].currentTime,
                    duration: vs[0].duration,
                    speed: vs[0].playbackRate,
                    paused: vs[0].paused
                } : null;

                const items = document.querySelectorAll('li');
                let currentLi = -1;
                const videos = [];

                for (let i = 0; i < items.length; i++) {
                    const item = items[i];
                    const text = item.innerText || '';
                    const match = text.match(/^(\d+\.\d+)\s*([^\n]+)/);

                    if (match) {
                        const className = item.className || '';
                        const isCurrent = className.includes('current') || className.includes('active');
                        const hasFinished = className.includes('finished') ||
                                             className.includes('complete') ||
                                             item.innerHTML.includes('check') ||
                                             item.innerHTML.includes('finish');

                        videos.push({
                            liIndex: i,
                            chapter: match[1],
                            title: match[2].trim().substring(0, 40),
                            isCurrent: isCurrent,
                            hasFinished: hasFinished
                        });

                        if (isCurrent) currentLi = i;
                    }
                }

                return JSON.stringify({
                    video: videoInfo,
                    videos: videos,
                    currentLi: currentLi
                });
            }
        """)
        return __import__('json').loads(result)
    except Exception as e:
        return {'video': None, 'videos': [], 'currentLi': -1}

async def detect_quiz(page):
    """检测答题弹窗"""
    try:
        return await page.evaluate("""
            () => {
                const d = document.querySelector('.el-dialog__wrapper');
                if (!d) return false;
                const style = window.getComputedStyle(d);
                if (style.display === 'none' || style.visibility === 'hidden') return false;
                const text = d.innerText || '';
                return text.includes('题') && (text.includes('选') || text.includes('判断') || text.includes('答案'));
            }
        """)
    except:
        return False

async def auto_answer(page):
    """自动答题"""
    try:
        # 点击第一个选项
        selectors = [
            '.el-radio__input', '.el-radio', '.el-radio__original',
            '[class*="option"]', '[class*="choice"]',
            '.el-checkbox__input', '.el-checkbox',
            'li[class*="item"]', '.answer-item'
        ]
        clicked = False
        for sel in selectors:
            opts = await page.query_selector_all(sel)
            if opts:
                await human_click(page, opts[0])
                clicked = True
                break

        if not clicked:
            await page.evaluate("""
                () => {
                    const d = document.querySelector('.el-dialog__wrapper');
                    if (!d) return;
                    const allEls = d.querySelectorAll('*');
                    for (const el of allEls) {
                        const tag = el.tagName.toLowerCase();
                        if ((tag === 'span' || tag === 'div') && el.className.includes('radio')) {
                            el.click(); break;
                        }
                    }
                }
            """)

        await human_delay(0.2, 0.5)

        # 点击提交/确定
        await page.evaluate("""
            () => {
                const d = document.querySelector('.el-dialog__wrapper');
                if (!d) return;
                const btns = d.querySelectorAll('button');
                for (const btn of btns) {
                    const t = btn.innerText || '';
                    if (t.includes('提交') || t.includes('确定') || t.includes('完成') || t.includes('下一')) {
                        btn.click(); break;
                    }
                }
            }
        """)
        print("    [答题] 已完成")
    except Exception as e:
        print(f"    [答题错误] {e}")

async def switch_video(page):
    """切换到下一个视频"""
    status = await get_video_status(page)
    videos = status.get('videos', [])

    current_idx = -1
    for i, v in enumerate(videos):
        if v['isCurrent']:
            current_idx = i
            break

    if current_idx >= 0 and current_idx + 1 < len(videos):
        next_video = videos[current_idx + 1]
        all_items = await page.query_selector_all('li')
        item = all_items[next_video['liIndex']]
        await human_click(page, item)
        print(f"    [切换] → {next_video['chapter']} {next_video['title'][:20]}")
        return True
    return False

async def inject_and_setup(page):
    """注入反检测脚本 + 基础设置"""
    await page.add_init_script(STEALTH_JS)
    print("    [注入] 反检测脚本已加载")

    # 设置 User-Agent（通过 CDP 连接时需这样）
    ua = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
          "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    await page.evaluate(f'''
        Object.defineProperty(navigator, 'userAgent', {{
            get: () => "{ua}",
            configurable: true
        }});
    ''')

    # 随机视口
    await random_viewport(page)

    # 设置速度
    await human_delay(0.5, 1.2)
    speeds = [1.25, 1.5, 1.75, 2.0]
    speed = random.choice(speeds)
    await page.evaluate(f'document.querySelectorAll("video")[0].playbackRate = {speed}')
    await page.evaluate('document.querySelectorAll("video")[0].play()')
    print(f"    [播放] 速度 {speed}x")

async def monitor_loop(page, stats):
    """主监控循环"""
    last_check = time.time()
    no_progress_count = 0

    while True:
        # 随机延迟，避免固定间隔
        delays = [1.0, 1.5, 2.0, 1.8, 2.2, 1.3, 2.5]
        await asyncio.sleep(random.choice(delays))

        # 随机鼠标悬停（10%概率，模拟用户在看页面）
        if random.random() < 0.1:
            await page.mouse.move(
                random.randint(200, 800),
                random.randint(150, 600)
            )

        # 随机滚动（5%概率）
        if random.random() < 0.05:
            await human_scroll(page, random.choice(['down', 'up']))

        try:
            status = await get_video_status(page)
            video = status.get('video')
            videos = status.get('videos', [])

            if not video or not videos:
                no_progress_count += 1
                if no_progress_count > 10:
                    print("[提示] 视频状态获取异常，等待恢复...")
                    await asyncio.sleep(5)
                continue

            no_progress_count = 0

            current_video = None
            for v in videos:
                if v['isCurrent']:
                    current_video = v
                    break

            if not current_video:
                continue

            progress = video['time'] / video['duration'] * 100
            check_mark = "[✓]" if current_video['hasFinished'] else "[ ]"

            elapsed = int(time.time() - last_check)
            elapsed_str = f"{elapsed//60}m{elapsed%60}s" if elapsed >= 60 else f"{elapsed}s"

            print(f"\r  [{elapsed_str}] {current_video['chapter']} {current_video['title'][:18]:<18} "
                  f"{video['time']:.0f}s/{video['duration']:.0f}s "
                  f"({progress:.0f}%) {check_mark}  ", end="", flush=True)

            # 检测答题
            if await detect_quiz(page):
                print(f"\n  [!] 检测到答题弹窗 (#{stats['quiz'] + 1})")
                stats['quiz'] += 1
                await auto_answer(page)

            # 检测视频完成
            if current_video['hasFinished']:
                stats['video'] += 1
                print(f"\n  [✓] 视频 {stats['video']} 完成!")
                last_check = time.time()

                await human_delay(0.8, 1.5)
                success = await switch_video(page)
                if not success:
                    print("\n  [完成] 所有视频已播放完毕!")
                    break

                # 新视频设置
                await human_delay(1.0, 2.0)
                await page.evaluate('document.querySelectorAll("video")[0].playbackRate = 1.5')
                print("    [▶] 继续播放 1.5x")

                print("  " + "-" * 55)

        except Exception as e:
            print(f"\n  [监控错误] {e}")
            await asyncio.sleep(2)

async def main():
    print("=" * 60)
    print("  知到刷课 - 最终优化版")
    print("  特性: 贝塞尔轨迹 | 指纹混淆 | 随机视口 | 行为模拟")
    print("=" * 60)

    host = "http://127.0.0.1:9222"

    async with async_playwright() as p:
        # 连接已有Chrome
        print("\n[连接] 尝试连接 Chrome CDP...")
        try:
            browser = await p.chromium.connect_over_cdp(host)
            print("[OK] 已连接 Chrome")
        except Exception as e:
            print(f"[错误] 无法连接 Chrome: {e}")
            print("  请手动启动 Chrome:")
            print('  chrome.exe --remote-debugging-port=9222 --disable-blink-features=AutomationControlled')
            return

        # 找视频页面
        video_page = None
        for ctx in browser.contexts:
            for page in ctx.pages:
                print(f"    扫描: {page.url[:60]}")
                if 'studyvideoh5' in page.url:
                    video_page = page
                    break

        if not video_page:
            print("[错误] 未找到知到视频页面 (studyvideoh5.zhihuishu.com)")
            await browser.close()
            return

        print(f"\n[OK] 锁定页面: {video_page.url[:55]}")

        # 反检测设置
        print("\n[初始化] 注入反检测配置...")
        await inject_and_setup(video_page)

        stats = {'video': 0, 'quiz': 0}
        print(f"\n[监控] 开始监控 (Ctrl+C 停止)")
        print("-" * 60)

        try:
            await monitor_loop(video_page, stats)
        except KeyboardInterrupt:
            print("\n[停止] 用户中断")

        print(f"\n{'=' * 60}")
        print(f"  完成统计: {stats['video']} 视频, {stats['quiz']} 答题")
        print(f"{'=' * 60}")

        await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
