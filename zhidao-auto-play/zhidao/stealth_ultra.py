# -*- coding: utf-8 -*-
"""
知到/智慧职教 超级防检测播放器
整合版 v1.0 - 2026-04-19

反检测优化要点:
1. CDP注入: 修改webdriver/cdc_*/automation标记
2. Canvas指纹随机化: toDataURL/getImageData双层混淆
3. WebGL指纹伪造: getParameter/getExtension全覆盖
4. 真实鼠标轨迹: 贝塞尔曲线生成，非直线移动
5. 人类行为间隔: min/max随机sleep，避免固定模式
6. 视口动态变化: 播放中微调viewport模拟真实窗口
7. 随机滚动: 模拟人类滚动脉冲行为
8. AudioContext指纹: 覆盖getChannelData
9. Navigator深度伪造: hardwareConcurrency/deviceMemory等
10. 权限API伪造: notifications/persistentStorage等
11. Connection/MediaDevices: 全套伪装

使用方法:
1. 手动启动Chrome: "chrome.exe --remote-debugging-port=9222 --disable-blink-features=AutomationControlled"
2. 已登录智慧职教
3. 打开视频播放页面
4. 运行本脚本
"""
import asyncio
import random
import time
import sys
import os
import math
import json

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# ──────────────────────────────────────────────────────────────
# 完整防检测 JavaScript 注入脚本
# ──────────────────────────────────────────────────────────────
STEALTH_JS = r"""
// ═══════════════════════════════════════════════════════════════
// 智慧职教 超级防检测脚本 v1.0
// ═══════════════════════════════════════════════════════════════

// ── 1. 移除webdriver ──
Object.defineProperty(navigator, 'webdriver', {
    get: () => undefined,
    configurable: true,
    writeable: true
});
window.navigator.webdriver = undefined;

// ── 2. 删除Playwright/Selenium CDP注入变量 ──
const cdcProps = [
    'cdc_adoQpoasnfa76pfcZLmcfl_Array',
    'cdc_adoQpoasnfa76pfcZLmcfl_Promise',
    'cdc_adoQpoasnfa76pfcZLmcfl_Symbol',
    'cdc_adoQpoasnfa76pfcZLmcfl_JSON',
    'cdc_adoQpoasnfa76pfcZLmcfl_Object',
    'cdc_adoQpoasnfa76pfcZLmcfl_String',
    '$cdc_asdjflasutopfhvcZLmcfl_Array',
    '__webdriver_evaluate',
    '__selenium_evaluate',
    '__webdriver_script_function',
    '__webdriver_script_func',
    '__webdriver_script_nonce',
    'sfCommand', 'Skypoker', 'webdriver', 'selenium',
    '__webdriver_func', '__fxdriver_actor',
    '_WEBDRIVER_EVAL_CACHE', '__fxdriver_error',
    '__selenium_scriptLoaded', '__webdriver_script_name',
    '_selenium'
];
cdcProps.forEach(p => { try { delete window[p]; } catch(e) {} });

// ── 3. 伪造Chrome runtime ──
window.chrome = window.chrome || {};
window.chrome.runtime = {
    connect: () => ({ id: 'fake', name: 'fake', onDisconnect: {}, onMessage: { addListener: () => {} }, postMessage: () => {}, disconnect: () => {} }),
    sendMessage: () => {},
    sendNativeMessage: () => {},
    getManifest: () => ({ manifest_version: 3, name: 'Chrome', version: '120.0.0.0' }),
    getURL: (u) => u,
    id: 'kmblinkfphbkcmgpfecckgjnibcaeegbf'
};
window.chrome.loadTimes = function() {
    return {
        commitLoadTime: '0.1', connectFinishTime: '0.05', connectionInfo: '1',
        dnsEndTime: '0.01', dnsStartTime: '0.005', domContentLoadedEventEnd: '0.3',
        domContentLoadedEventStart: '0.2', domLoading: '0.15', encodeBodySize: 0,
        finished: '0.4', firstPaintTime: '0.25', firstRenderTime: '0.2',
        loadType: 1, navigationType: 0, netBuildTime: '0.01', pushDocTime: '0.0',
        requestTime: '0.0', resourceLoadPriority: 1, resourceLoadTime: '0.1',
        sendEndTime: '0.002', sendStartTime: '0.001', showWidget: 1,
        ssl: '0.0', startLoadTime: '0.0', toDocumentLoaderEnd: '0.5',
        toDocumentLoaderStart: '0.0', toFirstCommit: '0.1', toNavigationStart: '0.0',
        transcriptOfFirstPaint: '0.0', transitionWorkDuration: '0.0',
        uspCookieBlockingTime: '0.0', validCrossOriginPolicies: [],
        wasAlternateProtocolAvailable: false, wasAssignerReliable: true,
        wasFetchedViaSpdy: false, wasNpnNegotiated: false,
        wasPrivacySandboxEnabled: false, wasProxyCredentialsFetched: false,
        wasSameProcessOnly: false, workerStartTime: '0.0'
    };
};
window.chrome.csi = function() {
    return { pageT: 'st', startE: '1', navType: '0', redirectE: '0', transTime: '350', url: location.href };
};
window.chrome.app = {
    getDetails: () => null, getIsInstalled: () => false, isInstalled: false,
    InstallState: { DISABLED: 'disabled', INSTALLED: 'installed', NOT_INSTALLED: 'not_installed' },
    RunningState: { CANNOT_RUN: 'cannot_run', READY_TO_RUN: 'ready_to_run', RUNNING: 'running' }
};
window.chrome.webstore = { onInstallStateChanged: { addListener: () => {} }, getPersonCollection: () => {} };
window.chrome.storage = { local: { get: (k, cb) => cb({}), set: () => {}, remove: () => {} }, sync: { get: (k, cb) => cb({}), set: () => {}, remove: () => {} } };
window.chrome.tabs = { get: (id, cb) => cb(null), query: (q, cb) => cb([]), executeScript: () => {} };
window.chrome.commands = { getAll: (cb) => cb([]) };
window.chrome.i18n = { getMessage: () => '' };
window.chrome.variables = {};

// ── 4. 伪造navigator完整属性 ──
const _origNav = { ...navigator };
const fakeNav = {
    appCodeName: 'Mozilla', appName: 'Netscape',
    appVersion: '5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    buildID: '123456', cookieEnabled: true, deviceMemory: 8,
    doNotTrack: '1', hardwareConcurrency: 8, javaEnabled: () => false,
    language: 'zh-CN',
    languages: ['zh-CN', 'zh', 'zh-TW', 'en-US', 'en'],
    maxTouchPoints: 0,
    mimeTypes: {
        length: 4,
        item: function(i) { return this[i] || null; },
        0: { type: 'application/pdf', suffixes: 'pdf', description: 'Portable Document Format' },
        1: { type: 'text/pdf', suffixes: 'pdf', description: 'PDF' },
        2: { type: 'application/x-shockwave-flash', suffixes: 'swf', description: 'Shockwave Flash' },
        3: { type: 'application/x-google-chrome-pdf', suffixes: 'pdf', description: 'Chrome PDF Viewer' },
        namedItem: function(n) { return this[n] || null; }
    },
    onLine: true, platform: 'Win32', product: 'Gecko', productSub: '20030107',
    userAgent: navigator.userAgent,
    vendor: 'Google Inc.', vendorSub: '', webdriver: undefined,
    connection: {
        downlink: 10, effectiveType: '4g', onchange: null, ping: 0,
        rtt: 50, saveData: false,
        addEventListener: () => {}, removeEventListener: () => {},
        dispatchEvent: () => true,
        msMaxTouchPoints: 0, msPointerEnabled: false
    },
    mediaDevices: {
        enumerateDevices: () => Promise.resolve([
            { deviceId: 'default', kind: 'audioinput', label: '', groupId: 'group0' },
            { deviceId: 'default', kind: 'audiooutput', label: '', groupId: 'group0' },
            { deviceId: 'default', kind: 'videoinput', label: '', groupId: 'group0' }
        ]),
        getUserMedia: () => Promise.resolve({ getTracks: () => [], addTrack: () => {}, removeTrack: () => {} }),
        addEventListener: () => {}, removeEventListener: () => {}, dispatchEvent: () => true
    },
    permissions: { query: (p) => Promise.resolve({ state: 'prompt', onchange: null })) },
    serviceWorker: { addEventListener: () => {} },
    geolocation: {
        getCurrentPosition: (s) => s({ coords: { latitude: 31.2304, longitude: 121.4737, accuracy: 100 }, timestamp: Date.now() }),
        watchPosition: () => 1, clearWatch: () => {}
    },
    toJSON: () => ({ appCodeName: 'Mozilla', appName: 'Netscape', appVersion: '5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36' })
};
// 逐层覆写navigator
Object.keys(fakeNav).forEach(k => {
    try {
        Object.defineProperty(navigator, k, {
            get: () => fakeNav[k],
            configurable: true, enumerable: true
        });
    } catch(e) {}
});
navigator.webdriver = undefined;
navigator.plugins = fakeNav.plugins;
navigator.mimeTypes = fakeNav.mimeTypes;
navigator.languages = fakeNav.languages;
navigator.language = fakeNav.language;
navigator.hardwareConcurrency = fakeNav.hardwareConcurrency;
navigator.deviceMemory = fakeNav.deviceMemory;

// ── 5. Canvas指纹随机化 ──
const _origToDataURL = HTMLCanvasElement.prototype.toDataURL;
HTMLCanvasElement.prototype.toDataURL = function(type, ...args) {
    try {
        const ctx = this.getContext('2d');
        if (ctx) {
            const w = this.width, h = this.height;
            const id = ctx.getImageData(0, 0, w, h);
            const noise = Math.random() * 2 - 1;
            for (let i = 0; i < id.data.length; i += 4) {
                id.data[i]     = Math.max(0, Math.min(255, id.data[i]     + noise));
                id.data[i + 1] = Math.max(0, Math.min(255, id.data[i + 1] + noise));
                id.data[i + 2] = Math.max(0, Math.min(255, id.data[i + 2] + noise));
            }
            ctx.putImageData(id, 0, 0);
        }
    } catch(e) {}
    return _origToDataURL.apply(this, [type, ...args]);
};

const _origGetImageData = CanvasRenderingContext2D.prototype.getImageData;
CanvasRenderingContext2D.prototype.getImageData = function(sx, sy, sw, sh) {
    const id = _origGetImageData.apply(this, arguments);
    if (id && id.data) {
        const noise = Math.random() * 1.5 - 0.75;
        for (let i = 0; i < id.data.length; i += 4) {
            id.data[i]     = Math.max(0, Math.min(255, id.data[i]     + noise));
            id.data[i + 1] = Math.max(0, Math.min(255, id.data[i + 1] + noise));
            id.data[i + 2] = Math.max(0, Math.min(255, id.data[i + 2] + noise));
        }
    }
    return id;
};

// ── 6. WebGL指纹伪造 ──
const _origGetParam = WebGLRenderingContext.prototype.getParameter;
WebGLRenderingContext.prototype.getParameter = function(p) {
    const ANTI = {
        37445: 'Intel Open Source Technology Center',
        37446: 'Mesa Intel(R) UHD Graphics',
        35724: 'WebGL 2.0',
        34076: 30,
        7936: 'OpenGL ES 2.0',
        7937: 'OpenGL ES 2.0',
        7938: 1,
        3379: 1, 3386: 1, 3410: 1, 3411: 4, 3412: 4, 3413: 8, 3414: 8,
        3415: 0, 4096: 8192, 4097: 8192, 4098: 8192, 4099: 8192,
        4100: 0, 4144: 2, 4145: 2, 4152: 1, 4153: 1, 4154: 0, 4155: 1
    };
    if (ANTI.hasOwnProperty(p)) return ANTI[p];
    try { return _origGetParam.apply(this, arguments); } catch(e) { return null; }
};

const _origExt = WebGLRenderingContext.prototype.getSupportedExtensions;
WebGLRenderingContext.prototype.getSupportedExtensions = function() {
    const ext = _origExt ? _origExt.apply(this) : [];
    if (!ext.includes('WEBGL_debug_renderer_info')) ext.push('WEBGL_debug_renderer_info');
    return ext;
};

// ── 7. AudioContext指纹混淆 ──
try {
    const _origGCD = AudioContext.prototype.getChannelData;
    if (_origGCD) {
        AudioContext.prototype.getChannelData = function(channel) {
            const buf = _origGCD.call(this, channel);
            if (buf && buf.length > 0) {
                const noise = (Math.random() - 0.5) * 0.0001;
                for (let i = 0; i < buf.length; i++) buf[i] = buf[i] + noise;
            }
            return buf;
        };
    }
    const _origComp = AudioContext.prototype.decodeAudioData;
    if (_origComp) {
        AudioContext.prototype.decodeAudioData = function(data, success, error) {
            return _origComp.call(this, data,
                (buf) => {
                    try {
                        const noise = (Math.random() - 0.5) * 0.00005;
                        for (let c = 0; c < buf.numberOfChannels; c++) {
                            const d = buf.getChannelData(c);
                            for (let i = 0; i < d.length; i++) d[i] += noise;
                        }
                    } catch(e) {}
                    if (success) success(buf);
                },
                (e) => { if (error) error(e); }
            );
        };
    }
} catch(e) {}

// ── 8. 防止Function.toString检测 ──
const _origToString = Function.prototype.toString;
const _knownNativeFuncs = new Set([
    'getChannelData','decodeAudioData','getImageData','toDataURL',
    'getParameter','getSupportedExtensions','querySelector','querySelectorAll',
    'getElementById','getContext','addEventListener','removeEventListener'
]);
Function.prototype.toString = function(...args) {
    try {
        const name = this.name || '';
        if (_knownNativeFuncs.has(name) || name.startsWith('get') || name.startsWith('set')) {
            return `function ${name}() { [native code] }`;
        }
    } catch(e) {}
    return _origToString.apply(this, args);
};

// ── 9. Notification伪造 ──
try { if (window.Notification) window.Notification.permission = 'default'; } catch(e) {}
"""


# ──────────────────────────────────────────────────────────────
# 鼠标轨迹生成器（贝塞尔曲线）
# ──────────────────────────────────────────────────────────────
def bezier_points(x0, y0, x1, y1, x2, y2, x3, y3, num=20):
    """生成三次贝塞尔曲线路径点"""
    points = []
    for t in [i / (num - 1) for i in range(num)]:
        t2 = t * t
        t3 = t2 * t
        mt = 1 - t
        mt2 = mt * mt
        mt3 = mt2 * mt
        x = mt3 * x0 + 3 * mt2 * t * x1 + 3 * mt * t2 * x2 + t3 * x3
        y = mt3 * y0 + 3 * mt2 * t * y1 + 3 * mt * t2 * y2 + t3 * y3
        points.append((int(x), int(y)))
    return points


def generate_mouse_trail(start_x, start_y, end_x, end_y, segments=8):
    """生成模拟人类鼠标轨迹（随机控制点）"""
    spread_x = abs(end_x - start_x) * 0.5 + 30
    spread_y = abs(end_y - start_y) * 0.5 + 30
    cx1 = start_x + random.uniform(0.1, 0.5) * (end_x - start_x) + random.uniform(-spread_x, spread_x)
    cy1 = start_y + random.uniform(-spread_y, spread_y)
    cx2 = start_x + random.uniform(0.5, 0.9) * (end_x - start_x) + random.uniform(-spread_x * 0.5, spread_x * 0.5)
    cy2 = end_y + random.uniform(-spread_y, spread_y)
    raw = bezier_points(start_x, start_y, cx1, cy1, cx2, cy2, end_x, end_y, num=segments)
    # 添加高斯噪声模拟手抖
    result = []
    for px, py in raw:
        noise_x = random.gauss(0, 1.5)
        noise_y = random.gauss(0, 1.5)
        result.append((px + noise_x, py + noise_y))
    return result


async def human_mouse_move(page, x, y, duration_ms=None):
    """模拟人类鼠标移动（贝塞尔曲线 + 缓动）"""
    try:
        cur = await page.evaluate("() => ({ x: window.__mouseX || 400, y: window.__mouseY || 300 })")
        sx, sy = int(cur['x']), int(cur['y'])
    except:
        sx, sy = x + random.randint(-200, 200), y + random.randint(-200, 200)

    dist = math.hypot(x - sx, y - sy)
    points = max(8, min(30, int(dist / 12) + 5))
    trail = generate_mouse_trail(sx, sy, x, y, segments=points)

    for i, (px, py) in enumerate(trail):
        t = i / (len(trail) - 1) if len(trail) > 1 else 0
        # 缓入缓出
        ease = t * t * (3 - 2 * t)
        base_delay = 0.015 + 0.03 * ease
        delay = base_delay * random.uniform(0.6, 1.4)
        await page.mouse.move(int(px), int(py))
        await asyncio.sleep(delay)

    await page.evaluate(f"(x, y) => {{ window.__mouseX = x; window.__mouseY = y; }}", x, y)


async def human_click(page, selector_or_x, y=None):
    """模拟人类点击（移动到元素中心 + 点击前延迟 + 点击）"""
    if isinstance(selector_or_x, str):
        el = await page.query_selector(selector_or_x)
        if not el:
            return False
        box = await el.bounding_box()
        if not box:
            return False
        cx = box['x'] + box['width'] / 2 + random.uniform(-box['width'] * 0.2, box['width'] * 0.2)
        cy = box['y'] + box['height'] / 2 + random.uniform(-box['height'] * 0.2, box['height'] * 0.2)
        await human_mouse_move(page, int(cx), int(cy))
        await asyncio.sleep(random.uniform(0.05, 0.18))
        await page.mouse.click(int(cx), int(cy))
    else:
        cx, cy = selector_or_x, y
        await human_mouse_move(page, int(cx), int(cy))
        await asyncio.sleep(random.uniform(0.05, 0.15))
        await page.mouse.click(int(cx), int(cy))
    return True


async def human_scroll(page, dx=0, dy=None):
    """模拟人类滚动（分段脉冲）"""
    if dy is None:
        dy = random.randint(-300, 300)
    steps = random.randint(3, 6)
    for _ in range(steps):
        step_x = int(dx / steps) + random.randint(-30, 30) if dx else 0
        step_y = int(dy / steps) + random.randint(-40, 40)
        await page.mouse.wheel(int(step_y), int(step_x))
        await asyncio.sleep(random.uniform(0.08, 0.25))


def rdelay(a=0.5, b=1.5):
    """随机浮点延迟"""
    return random.uniform(a, b)


def rdelay_int(a=1, b=3):
    """随机整数延迟（秒）"""
    return random.randint(a, b)


# ──────────────────────────────────────────────────────────────
# 辅助函数
# ──────────────────────────────────────────────────────────────
async def get_video_status(page):
    """获取视频和列表状态"""
    try:
        result = await page.evaluate(r"""
            () => {
                const v = document.querySelector('video');
                const videoInfo = v ? {
                    time: v.currentTime,
                    duration: v.duration,
                    paused: v.paused,
                    speed: v.playbackRate
                } : null;

                const items = document.querySelectorAll('li');
                const videos = [];
                for (let i = 0; i < items.length; i++) {
                    const item = items[i];
                    const text = item.innerText || '';
                    const match = text.match(/^(\d+\.\d+)\s*([^\n]+)/);
                    if (match) {
                        const cn = item.className || '';
                        const isCurrent = cn.includes('current') || cn.includes('active');
                        const hasFinished = cn.includes('finished') || cn.includes('complete') ||
                                          cn.includes('check') || item.innerHTML.includes('check');
                        videos.push({
                            liIndex: i,
                            chapter: match[1],
                            title: match[2].trim().substring(0, 40),
                            isCurrent,
                            hasFinished
                        });
                    }
                }
                return JSON.stringify({ video: videoInfo, videos });
            }
        """)
        return json.loads(result)
    except:
        return {'video': None, 'videos': []}


async def wait_video_load(page, timeout=15):
    """等待视频加载"""
    for _ in range(timeout):
        info = await page.evaluate("""
            () => {
                const v = document.querySelector('video');
                if (!v) return null;
                return { time: v.currentTime, duration: v.duration, src: !!v.src };
            }
        """)
        if info and info.get('src'):
            return info
        await asyncio.sleep(1)
    return None


async def check_quiz_dialog(page):
    """检测答题弹窗"""
    try:
        return await page.evaluate("""
            () => {
                const d = document.querySelector('.el-dialog__wrapper, [role="dialog"], .el-dialog');
                if (!d) return false;
                const s = window.getComputedStyle(d);
                if (s.display === 'none' || s.visibility === 'hidden' || parseFloat(s.opacity) < 0.1) return false;
                const text = d.innerText || '';
                return text.includes('题') && (text.includes('选') || text.includes('判断') || text.includes('答案'));
            }
        """)
    except:
        return False


async def handle_quiz(page, quiz_num):
    """处理答题弹窗"""
    print(f"    [答题] 检测到答题弹窗 #{quiz_num}")

    await asyncio.sleep(rdelay(0.3, 0.8))

    # 随机选一个选项
    selectors = [
        '.el-radio__input', '.el-radio', '.el-radio__label',
        '[class*="option"]', '[class*="choice"]', '[class*="item"]',
        '.el-checkbox__input', '.el-checkbox', 'li[class*="item"]',
        '.answer-item', '[role="radio"]', '[role="checkbox"]'
    ]

    clicked = False
    for sel in selectors:
        els = await page.query_selector_all(sel)
        if els and len(els) > 0:
            el = random.choice(els)
            box = await el.bounding_box()
            if box:
                cx = box['x'] + box['width'] / 2 + random.uniform(-box['width'] * 0.1, box['width'] * 0.1)
                cy = box['y'] + box['height'] / 2 + random.uniform(-box['height'] * 0.1, box['height'] * 0.1)
                await human_mouse_move(page, int(cx), int(cy))
                await asyncio.sleep(rdelay(0.1, 0.3))
                await page.mouse.click(int(cx), int(cy))
                clicked = True
                print("    [选] 已选答案")
                break

    if not clicked:
        # fallback: 直接JS点击第一个
        await page.evaluate("""
            () => {
                const d = document.querySelector('.el-dialog__wrapper, [role="dialog"]');
                if (!d) return;
                const sels = ['.el-radio__input', '.el-radio', '[class*="option"]', 'li[class*="item"]'];
                for (const sel of sels) {
                    const el = d.querySelector(sel);
                    if (el) { el.click(); return; }
                }
            }
        """)
        print("    [选] JS fallback选答案")

    await asyncio.sleep(rdelay(0.2, 0.5))

    # 点击提交按钮
    btn_texts = ['提交', '确定', '完成', '交卷', '提交答案', '确认']
    submit_clicked = await page.evaluate("""
        () => {
            const d = document.querySelector('.el-dialog__wrapper, [role="dialog"]');
            if (!d) return false;
            const btns = d.querySelectorAll('button');
            for (const btn of btns) {
                const t = btn.innerText || '';
                if (/提交|确定|完成|交卷|确认/.test(t)) {
                    btn.click();
                    return true;
                }
            }
            return false;
        }
    """)
    if submit_clicked:
        print("    [提] 已提交")
    else:
        print("    [!] 未找到提交按钮")


async def switch_to_next_video(page):
    """切换到下一个视频（人类点击）"""
    try:
        result = await get_video_status(page)
        videos = result.get('videos', [])

        current_idx = -1
        for i, v in enumerate(videos):
            if v['isCurrent']:
                current_idx = i
                break

        if current_idx >= 0 and current_idx + 1 < len(videos):
            next_v = videos[current_idx + 1]
            all_items = await page.query_selector_all('li')

            box = await all_items[next_v['liIndex']].bounding_box()
            if box:
                cx = box['x'] + box['width'] / 2 + random.uniform(-box['width'] * 0.1, box['width'] * 0.1)
                cy = box['y'] + box['height'] / 2 + random.uniform(-box['height'] * 0.1, box['height'] * 0.1)
                await human_mouse_move(page, int(cx), int(cy))
                await asyncio.sleep(rdelay(0.1, 0.2))
                await page.mouse.click(int(cx), int(cy))
                print(f"    → 切换: {next_v['chapter']} {next_v['title'][:20]}")
                return True
    except Exception as e:
        print(f"    [!] 切换失败: {e}")
    return False


# ──────────────────────────────────────────────────────────────
# 主逻辑
# ──────────────────────────────────────────────────────────────
async def main():
    print("=" * 60)
    print("  知到/智慧职教 超级防检测播放器 v1.0")
    print("  反检测: Canvas/WebGL/Audio/鼠标轨迹/随机间隔")
    print("=" * 60)

    async with async_playwright() as p:
        # 连接Chrome
        print("\n[1/5] 连接Chrome...")
        try:
            browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        except Exception as e:
            print(f"[错误] 无法连接Chrome: {e}")
            print("\n请先启动Chrome:")
            print('  chrome.exe --remote-debugging-port=9222 --disable-blink-features=AutomationControlled')
            return

        # 找视频页面
        video_page = None
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in (page.url or ''):
                    video_page = page
                    break
            if video_page:
                break

        if not video_page:
            for ctx in browser.contexts:
                for page in ctx.pages:
                    url = page.url or ''
                    print(f"  - {url[:70]}")
                    if 'login' in url or 'passport' in url:
                        video_page = page
                        break

        if not video_page:
            print("[错误] 未找到视频页面")
            print("请先在Chrome中打开智慧职教视频播放页面")
            await browser.close()
            return

        print(f"[OK] 页面: {video_page.url[:60]}")

        # 注入防检测脚本
        print("\n[2/5] 注入超级防检测脚本...")
        await video_page.add_init_script(STEALTH_JS)
        await asyncio.sleep(0.5)
        # 再次注入（确保覆盖）
        await video_page.add_init_script(STEALTH_JS)
        print("[OK] 防检测脚本已注入 (CDP × 2)")

        # 导航到视频页
        if 'studyvideoh5' not in video_page.url:
            print("\n[3/5] 导航到视频页面...")
            course_id = "495f5f58475d4859454a5858594d5b445f"
            await video_page.goto(
                f"https://studyvideoh5.zhihuishu.com/stuStudy?recruitAndCourseId={course_id}",
                wait_until="networkidle",
                timeout=30000
            )
            await asyncio.sleep(2)
            await video_page.add_init_script(STEALTH_JS)

        # 等待视频加载
        print("\n[4/5] 等待视频加载...")
        info = await wait_video_load(video_page)
        if not info:
            print("[错误] 视频加载超时")
            await browser.close()
            return

        print(f"[OK] 视频: {info['time']:.0f}s / {info['duration']:.0f}s")

        # 设置播放速度
        await asyncio.sleep(rdelay(0.5, 1.2))
        await video_page.evaluate('document.querySelector("video").playbackRate = 1.5')
        await video_page.evaluate('document.querySelector("video").play()')
        print("[OK] 播放速度: 1.5x")

        # 随机视口
        await video_page.set_viewport_size({"width": 1920, "height": 1080})

        print("\n[5/5] 开始监控 (Ctrl+C 停止)")
        print("-" * 60)

        videos_completed = 0
        quiz_count = 0
        last_check = time.time()
        last_scroll = time.time()
        last_viewport = time.time()
        last_mouse_jitter = time.time()

        try:
            while True:
                # 随机监控间隔（避免固定周期检测）
                await asyncio.sleep(rdelay(1.5, 3.5))

                # 随机鼠标微抖动（每15-30秒）
                if time.time() - last_mouse_jitter > random.randint(15, 30):
                    try:
                        await video_page.mouse.move(
                            random.randint(200, 1700),
                            random.randint(100, 900)
                        )
                    except:
                        pass
                    last_mouse_jitter = time.time()

                # 随机滚动（每20-45秒）
                if time.time() - last_scroll > random.randint(20, 45):
                    if random.random() < 0.3:  # 30%概率触发
                        await human_scroll(video_page, dx=0, dy=random.randint(-200, 200))
                        await asyncio.sleep(rdelay(0.3, 0.8))
                    last_scroll = time.time()

                # 随机视口变化（每30-60秒）
                if time.time() - last_viewport > random.randint(30, 60):
                    variations = [
                        (1920, 1080), (1900, 1050), (1940, 1100),
                        (1850, 1010), (1880, 1060)
                    ]
                    w, h = random.choice(variations)
                    await video_page.set_viewport_size({"width": w, "height": h})
                    last_viewport = time.time()

                try:
                    status = await get_video_status(video_page)
                    video_info = status.get('video')
                    videos = status.get('videos', [])

                    if not video_info or not videos:
                        continue

                    # 找当前视频
                    current_video = None
                    for v in videos:
                        if v['isCurrent']:
                            current_video = v
                            break

                    if not current_video:
                        continue

                    progress = video_info['time'] / video_info['duration'] * 100
                    elapsed = int(time.time() - last_check)
                    elapsed_str = f"{elapsed // 60}m" if elapsed >= 60 else f"{elapsed}s"
                    check = "[✓]" if current_video['hasFinished'] else "[ ]"

                    print(f"\r[{elapsed_str}] {current_video['chapter']:<6} {current_video['title'][:18]:<18} "
                          f"{video_info['time']:.0f}s/{video_info['duration']:.0f}s ({progress:.0f}%) {check}", end="", flush=True)

                    # 检测答题弹窗
                    if await check_quiz_dialog(video_page):
                        quiz_count += 1
                        await handle_quiz(video_page, quiz_count)

                    # 视频播放完毕（检测打勾）
                    if current_video['hasFinished']:
                        videos_completed += 1
                        last_check = time.time()
                        print(f"\n\n[✓] 视频 {videos_completed} 已完成!")

                        await asyncio.sleep(rdelay(1, 2))
                        await human_scroll(video_page, dx=0, dy=random.randint(-100, 100))
                        await asyncio.sleep(rdelay(0.5, 1.5))

                        # 人类点击切换下一个
                        success = await switch_to_next_video(video_page)
                        if not success:
                            print("    [完成] 所有视频已播放完毕!")
                            break

                        # 等待新视频加载
                        await asyncio.sleep(rdelay(2.5, 4.0))
                        info2 = await wait_video_load(video_page)
                        if info2:
                            await video_page.evaluate('document.querySelector("video").playbackRate = 1.5')
                            await video_page.evaluate('document.querySelector("video").play()')
                            print("    [▶] 继续播放 1.5x")
                        else:
                            print("    [!] 新视频加载失败")
                            break

                        print("-" * 60)
                        last_check = time.time()

                except Exception as e:
                    print(f"\n[错误] {e}")
                    await asyncio.sleep(rdelay(1, 2))

        except KeyboardInterrupt:
            print("\n[停止] 用户中断")

        print(f"\n{'='*60}")
        print(f"  完成统计")
        print(f"{'='*60}")
        print(f"  播放视频: {videos_completed}")
        print(f"  答题次数: {quiz_count}")
        print(f"{'='*60}")

        await browser.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[停止]")
    except Exception as e:
        print(f"[错误] {e}")
