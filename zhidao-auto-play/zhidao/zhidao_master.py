# -*- coding: utf-8 -*-
"""
知到/智慧职教 播放器 - 统一优化版 v2.0
功能: 视频自动播放 + 智能答题 + 题库学习 + 防检测

使用方法:
1. 手动启动Chrome: chrome.exe --remote-debugging-port=9222 --disable-blink-features=AutomationControlled
2. 已登录智慧职教账号
3. 打开视频播放页面
4. 运行: python zhidao_master.py

题库文件: question_bank.json (自动创建在脚本同目录)
"""
import asyncio
import random
import time
import sys
import os
import json
import math
from pathlib import Path

# ──────────────────────────────────────────────────────────────
# 全局配置
# ──────────────────────────────────────────────────────────────
# 共享数据目录（与 answer_input.py 共用）
DATA_DIR = Path.home() / "zhidao-data"
DATA_DIR.mkdir(exist_ok=True)
QB_FILE = DATA_DIR / "question_bank.json"
COURSE_ID = "495f5f58475d4859454a5858594d5b445f"  # 可在下方修改
PLAYBACK_SPEED = 1.5
MIN_WATCH_PERCENT = 0.85

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')


# ──────────────────────────────────────────────────────────────
# 题库管理
# ──────────────────────────────────────────────────────────────
def load_question_bank():
    try:
        with open(QB_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return {}


def save_question_bank(bank):
    with open(QB_FILE, 'w', encoding='utf-8') as f:
        json.dump(bank, f, ensure_ascii=False, indent=2)


def q_hash(question):
    """生成题目指纹"""
    import hashlib
    return hashlib.md5(question.encode('utf-8')).hexdigest()[:20]


def learn_answer(question, answer):
    """学习正确答案"""
    bank = load_question_bank()
    key = q_hash(question)
    bank[key] = {'question': question, 'answer': answer, 'count': bank.get(key, {}).get('count', 0) + 1}
    save_question_bank(bank)
    return key


def find_answer(question):
    """查找题库中是否有答案"""
    bank = load_question_bank()
    key = q_hash(question)
    entry = bank.get(key)
    if entry:
        return entry['answer']
    return None


def normalize_text(text):
    """规范化文本用于匹配"""
    return ''.join(text.split()).lower()


def match_answer(answer_text, options):
    """将题库答案匹配到选项列表"""
    if not answer_text or not options:
        return None
    norm_ans = normalize_text(answer_text)
    for i, opt in enumerate(options):
        if normalize_text(opt) == norm_ans:
            return i
        if norm_ans in normalize_text(opt) or normalize_text(opt) in norm_ans:
            return i
    return None


# ──────────────────────────────────────────────────────────────
# 防检测 JavaScript (修正版)
# ──────────────────────────────────────────────────────────────
STEALTH_JS = r"""
// ═══════════════════════════════════════════════════════════════
// 智慧职教 超级防检测脚本 v2.0
// ═══════════════════════════════════════════════════════════════

// 1. 移除webdriver
Object.defineProperty(navigator, 'webdriver', {
    get: () => undefined,
    configurable: true,
    writeable: true
});
window.navigator.webdriver = undefined;

// 2. 删除Playwright/Selenium CDP注入变量
const cdcProps = [
    'cdc_adoQpoasnfa76pfcZLmcfl_Array','cdc_adoQpoasnfa76pfcZLmcfl_Promise',
    'cdc_adoQpoasnfa76pfcZLmcfl_Symbol','cdc_adoQpoasnfa76pfcZLmcfl_JSON',
    'cdc_adoQpoasnfa76pfcZLmcfl_Object','cdc_adoQpoasnfa76pfcZLmcfl_String',
    '$cdc_asdjflasutopfhvcZLmcfl_Array','__webdriver_evaluate',
    '__selenium_evaluate','__webdriver_script_function',
    '__webdriver_script_func','__webdriver_script_nonce',
    'sfCommand','Skypoker','webdriver','selenium',
    '__webdriver_func','__fxdriver_actor',
    '_WEBDRIVER_EVAL_CACHE','__fxdriver_error',
    '__selenium_scriptLoaded','__webdriver_script_name','_selenium'
];
cdcProps.forEach(p => { try { delete window[p]; } catch(e) {} });

// 3. 伪造Chrome runtime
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
    return { commitLoadTime: '0.1', connectFinishTime: '0.05', connectionInfo: '1',
        dnsEndTime: '0.01', dnsStartTime: '0.005', domContentLoadedEventEnd: '0.3',
        domContentLoadedEventStart: '0.2', domLoading: '0.15', encodeBodySize: 0,
        finished: '0.4', firstPaintTime: '0.25', firstRenderTime: '0.2',
        loadType: 1, navigationType: 0, netBuildTime: '0.01', pushDocTime: '0.0',
        requestTime: '0.0', resourceLoadPriority: 1, resourceLoadTime: '0.1',
        sendEndTime: '0.002', sendStartTime: '0.001', showWidget: 1,
        ssl: '0.0', startLoadTime: '0.0', toDocumentLoaderEnd: '0.5',
        toDocumentLoaderStart: '0.0', toFirstCommit: '0.1', toNavigationStart: '0.0',
        transcriptOfFirstPaint: '0.0', transitionWorkDuration: '0.0',
        uspCookieBlockingTime: '0.0', wasAlternateProtocolAvailable: false,
        wasAssignerReliable: true, wasFetchedViaSpdy: false,
        wasNpnNegotiated: false, wasPrivacySandboxEnabled: false,
        wasProxyCredentialsFetched: false, wasSameProcessOnly: false,
        workerStartTime: '0.0' };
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

// 4. 伪造navigator属性
const fakeNav = {
    appCodeName: 'Mozilla', appName: 'Netscape',
    appVersion: '5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    buildID: '123456', cookieEnabled: true, deviceMemory: 8,
    doNotTrack: '1', hardwareConcurrency: 8, javaEnabled: () => false,
    language: 'zh-CN',
    languages: ['zh-CN', 'zh', 'zh-TW', 'en-US', 'en'],
    maxTouchPoints: 0,
    onLine: true, platform: 'Win32', product: 'Gecko', productSub: '20030107',
    userAgent: navigator.userAgent,
    vendor: 'Google Inc.', vendorSub: '', webdriver: undefined,
    connection: {
        downlink: 10, effectiveType: '4g', onchange: null, ping: 0,
        rtt: 50, saveData: false,
        addEventListener: () => {}, removeEventListener: () => {},
        dispatchEvent: () => true, msMaxTouchPoints: 0, msPointerEnabled: false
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
    permissions: { query: (p) => Promise.resolve({ state: 'prompt', onchange: null }) },
    serviceWorker: { addEventListener: () => {} },
    geolocation: {
        getCurrentPosition: (s) => s({ coords: { latitude: 31.2304, longitude: 121.4737, accuracy: 100 }, timestamp: Date.now() }),
        watchPosition: () => 1, clearWatch: () => {}
    }
};
Object.keys(fakeNav).forEach(k => {
    try {
        Object.defineProperty(navigator, k, { get: () => fakeNav[k], configurable: true, enumerable: true });
    } catch(e) {}
});
navigator.webdriver = undefined;
navigator.plugins = { length: 4, item: function(i) { return this[i]||null; },
    0: { type: 'application/pdf', suffixes: 'pdf', description: 'Portable Document Format' },
    1: { type: 'text/pdf', suffixes: 'pdf', description: 'PDF' },
    2: { type: 'application/x-shockwave-flash', suffixes: 'swf', description: 'Shockwave Flash' },
    3: { type: 'application/x-google-chrome-pdf', suffixes: 'pdf', description: 'Chrome PDF Viewer' },
    namedItem: function(n) { return this[n]||null; }
};
navigator.mimeTypes = navigator.plugins;
navigator.languages = fakeNav.languages;
navigator.language = fakeNav.language;
navigator.hardwareConcurrency = fakeNav.hardwareConcurrency;
navigator.deviceMemory = fakeNav.deviceMemory;

// 5. Canvas指纹随机化
const _origToDataURL = HTMLCanvasElement.prototype.toDataURL;
HTMLCanvasElement.prototype.toDataURL = function(type, ...args) {
    try {
        const ctx = this.getContext('2d');
        if (ctx) {
            const w = this.width, h = this.height;
            const id = ctx.getImageData(0, 0, w, h);
            const noise = Math.random() * 2 - 1;
            for (let i = 0; i < id.data.length; i += 4) {
                id.data[i] = Math.max(0, Math.min(255, id.data[i] + noise));
                id.data[i+1] = Math.max(0, Math.min(255, id.data[i+1] + noise));
                id.data[i+2] = Math.max(0, Math.min(255, id.data[i+2] + noise));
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
            id.data[i] = Math.max(0, Math.min(255, id.data[i] + noise));
            id.data[i+1] = Math.max(0, Math.min(255, id.data[i+1] + noise));
            id.data[i+2] = Math.max(0, Math.min(255, id.data[i+2] + noise));
        }
    }
    return id;
};

// 6. WebGL指纹伪造
const _origGetParam = WebGLRenderingContext.prototype.getParameter;
WebGLRenderingContext.prototype.getParameter = function(p) {
    const ANTI = {
        37445: 'Intel Open Source Technology Center',
        37446: 'Mesa Intel(R) UHD Graphics',
        35724: 'WebGL 2.0',
        34076: 30, 7936: 'OpenGL ES 2.0', 7937: 'OpenGL ES 2.0', 7938: 1,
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

// 7. AudioContext指纹混淆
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
} catch(e) {}

// 8. Function.toString检测防护
const _knownNativeFuncs = new Set([
    'getChannelData','decodeAudioData','getImageData','toDataURL',
    'getParameter','getSupportedExtensions','querySelector','querySelectorAll',
    'getElementById','getContext','addEventListener','removeEventListener'
]);
const _origToString = Function.prototype.toString;
Function.prototype.toString = function(...args) {
    try {
        const name = this.name || '';
        if (_knownNativeFuncs.has(name) || name.startsWith('get') || name.startsWith('set')) {
            return `function ${name}() { [native code] }`;
        }
    } catch(e) {}
    return _origToString.apply(this, args);
};
"""


# ──────────────────────────────────────────────────────────────
# 鼠标轨迹生成器
# ──────────────────────────────────────────────────────────────
def bezier_points(x0, y0, x1, y1, x2, y2, x3, y3, num=20):
    pts = []
    for t in [i / (num - 1) for i in range(num)]:
        t2, t3, mt, mt2, mt3 = t*t, t2*t, 1-t, mt*mt, mt2*mt
        x = mt3*x0 + 3*mt2*t*x1 + 3*mt*t2*x2 + t3*x3
        y = mt3*y0 + 3*mt2*t*y1 + 3*mt*t2*y2 + t3*y3
        pts.append((int(x), int(y)))
    return pts


def mouse_trail(sx, sy, ex, ey, segs=8):
    spread_x = abs(ex - sx) * 0.5 + 30
    spread_y = abs(ey - sy) * 0.5 + 30
    cx1 = sx + random.uniform(0.1, 0.5)*(ex-sx) + random.uniform(-spread_x, spread_x)
    cy1 = sy + random.uniform(-spread_y, spread_y)
    cx2 = sx + random.uniform(0.5, 0.9)*(ex-sx) + random.uniform(-spread_x*0.5, spread_x*0.5)
    cy2 = ey + random.uniform(-spread_y, spread_y)
    raw = bezier_points(sx, sy, cx1, cy1, cx2, cy2, ex, ey, num=segs)
    return [(px + random.gauss(0, 1.5), py + random.gauss(0, 1.5)) for px, py in raw]


async def human_move(page, x, y):
    try:
        cur = await page.evaluate("() => ({ x: window.__mouseX||400, y: window.__mouseY||300 })")
        sx, sy = int(cur['x']), int(cur['y'])
    except:
        sx, sy = x + random.randint(-200, 200), y + random.randint(-200, 200)
    dist = math.hypot(x - sx, y - sy)
    pts = max(8, min(30, int(dist / 12) + 5))
    trail = mouse_trail(sx, sy, x, y, segs=pts)
    for i, (px, py) in enumerate(trail):
        t = i / max(len(trail)-1, 1)
        ease = t * t * (3 - 2 * t)
        delay = (0.015 + 0.03 * ease) * random.uniform(0.6, 1.4)
        await page.mouse.move(int(px), int(py))
        await asyncio.sleep(delay)
    await page.evaluate(f"(x, y) => {{ window.__mouseX=x; window.__mouseY=y; }}", x, y)


async def human_click(page, selector):
    el = await page.query_selector(selector)
    if not el:
        return False
    box = await el.bounding_box()
    if not box:
        return False
    cx = box['x'] + box['width']/2 + random.uniform(-box['width']*0.15, box['width']*0.15)
    cy = box['y'] + box['height']/2 + random.uniform(-box['height']*0.15, box['height']*0.15)
    await human_move(page, int(cx), int(cy))
    await asyncio.sleep(random.uniform(0.08, 0.2))
    await page.mouse.click(int(cx), int(cy))
    return True


def rslp(a=0.5, b=1.5):
    return random.uniform(a, b)


def rint(a=1, b=3):
    return random.randint(a, b)


# ──────────────────────────────────────────────────────────────
# 答题核心
# ──────────────────────────────────────────────────────────────
async def capture_quiz(page):
    """捕获答题内容"""
    try:
        result = await page.evaluate("""
            () => {
                const d = document.querySelector('.el-dialog__wrapper, [role="dialog"]');
                if (!d) return null;
                const st = window.getComputedStyle(d);
                if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity) < 0.1) return null;

                const text = d.innerText || '';
                // 提取题目（到选项A/B/C/D之前的内容）
                const lines = text.split(/\\n/).filter(l => l.trim());
                let question = '';
                for (const line of lines) {
                    if (/[题?]/.test(line) && !question) {
                        question = line.trim();
                        break;
                    }
                }
                if (!question) question = text.substring(0, 200).trim();

                // 提取选项
                const options = [];
                // 格式1: A. xxx / A、xxx
                const m1 = text.match(/[A-D][.、:：]\s*.+/g);
                if (m1) {
                    for (const opt of m1) options.push(opt.trim().substring(2).trim());
                }
                // 格式2: 单行li元素
                if (options.length === 0) {
                    const items = d.querySelectorAll('li, .option, [class*="item"]');
                    for (const item of items) {
                        const t = (item.innerText || '').trim();
                        if (t && t.length > 1 && t.length < 300) options.push(t);
                    }
                }

                // 判断题型
                const isMulti = /多选|多选题/.test(text);
                const isJudge = /判断|对错|正确|错误/.test(text);

                // 找提交按钮
                const btns = Array.from(d.querySelectorAll('button'));
                const submitBtn = btns.find(b => /提交|确定|完成|交卷/.test(b.innerText));
                const submitText = submitBtn ? submitBtn.innerText.trim() : '';

                return JSON.stringify({
                    question: question,
                    options: options.slice(0, 6),
                    isMulti,
                    isJudge,
                    submitText,
                    fullText: text.substring(0, 800)
                });
            }
        """)
        return json.loads(result) if result else None
    except:
        return None


async def do_answer(page, quiz_data, quiz_num):
    """执行答题逻辑"""
    question = quiz_data.get('question', '')
    options = quiz_data.get('options', [])
    is_multi = quiz_data.get('isMulti', False)
    is_judge = quiz_data.get('isJudge', False)

    print(f"\n  [{quiz_num}] 捕获题目: {question[:60]}")
    print(f"  题型: {'多选' if is_multi else '判断' if is_judge else '单选'}, 选项数: {len(options)}")

    # 1. 先查题库
    saved_answer = find_answer(question)
    if saved_answer:
        print(f"  [题库命中] 已知答案: {saved_answer}")
        idx = match_answer(saved_answer, options)
        if idx is not None:
            print(f"  [选择] 匹配选项 {idx+1}: {options[idx][:40]}")
            await click_option_by_index(page, idx)
            await asyncio.sleep(rslp(0.2, 0.5))
            await submit_quiz(page)
            return True
        else:
            print(f"  [警告] 答案无法匹配选项，将随机选择")
    else:
        print(f"  [新题] 题库未收录 ({len(load_question_bank())}题收录)")

    # 2. 题库无答案 → 智能策略
    if is_judge:
        idx = random.randint(0, min(len(options)-1, 1))
    elif len(options) <= 2:
        idx = 0
    else:
        idx = random.randint(0, len(options)-1)

    print(f"  [随机] 选选项 {idx+1}: {options[idx][:40]}")
    await click_option_by_index(page, idx)
    await asyncio.sleep(rslp(0.2, 0.5))

    if is_multi:
        await submit_quiz(page)
        await asyncio.sleep(0.5)
        # 多选可能需要再次提交确认
        has_again = await page.evaluate("""
            () => {
                const d = document.querySelector('.el-dialog__wrapper');
                if (!d) return false;
                return Array.from(d.querySelectorAll('button'))
                    .some(b => /提交|确定/.test(b.innerText));
            }
        """)
        if has_again:
            await submit_quiz(page)
    else:
        await submit_quiz(page)

    # 3. 询问用户正确答案
    print(f"\n  [请输入正确答案]")
    print(f"  选项: {' / '.join(f'{i+1}.{o[:25]}' for i, o in enumerate(options))}")
    return False


async def click_option_by_index(page, idx):
    """按索引点击选项"""
    try:
        await page.evaluate(f"""
            () => {{
                const d = document.querySelector('.el-dialog__wrapper, [role="dialog"]');
                if (!d) return;
                // 方式1: 找所有选项li
                const items = d.querySelectorAll('li, .option, [class*="item"]');
                if (items[{idx}]) {{
                    items[{idx}].click();
                    return;
                }}
                // 方式2: radio/checkbox
                const radios = d.querySelectorAll('input[type="radio"], input[type="checkbox"]');
                if (radios[{idx}]) {{
                    radios[{idx}].click();
                    return;
                }}
                // 方式3: el-radio
                const rds = d.querySelectorAll('.el-radio, .el-checkbox');
                if (rds[{idx}]) {{
                    rds[{idx}].click();
                    return;
                }}
            }}
        """)
    except:
        pass


async def submit_quiz(page):
    """提交答题"""
    try:
        done = await page.evaluate("""
            () => {
                const d = document.querySelector('.el-dialog__wrapper, [role="dialog"]');
                if (!d) return false;
                const btns = Array.from(d.querySelectorAll('button'));
                for (const btn of btns) {
                    const t = btn.innerText.trim();
                    if (/提交|确定|完成|交卷|确认/.test(t)) {
                        btn.click();
                        return true;
                    }
                }
                return false;
            }
        """)
        if done:
            print(f"  [提交] 答案已提交")
        return done
    except:
        return False


# ──────────────────────────────────────────────────────────────
# 视频监控
# ──────────────────────────────────────────────────────────────
async def get_video_status(page):
    try:
        result = await page.evaluate("""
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
                    const match = text.match(/^(\\d+\\.\\d+)\\s*([^\\n]+)/);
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


async def check_quiz_visible(page):
    try:
        return await page.evaluate("""
            () => {
                const d = document.querySelector('.el-dialog__wrapper, [role="dialog"]');
                if (!d) return false;
                const st = window.getComputedStyle(d);
                if (st.display === 'none' || st.visibility === 'hidden' || parseFloat(st.opacity) < 0.1) return false;
                const text = d.innerText || '';
                return text.includes('题') && (text.includes('选') || text.includes('判断') || text.includes('答案'));
            }
        """)
    except:
        return False


async def switch_next_video(page):
    """切换到下一个视频"""
    try:
        status = await get_video_status(page)
        videos = status.get('videos', [])
        current_idx = -1
        for i, v in enumerate(videos):
            if v['isCurrent']:
                current_idx = i
                break
        if current_idx >= 0 and current_idx + 1 < len(videos):
            next_v = videos[current_idx + 1]
            all_items = await page.query_selector_all('li')
            if next_v['liIndex'] < len(all_items):
                box = await all_items[next_v['liIndex']].bounding_box()
                if box:
                    cx = box['x'] + box['width']/2 + random.uniform(-box['width']*0.1, box['width']*0.1)
                    cy = box['y'] + box['height']/2 + random.uniform(-box['height']*0.1, box['height']*0.1)
                    await human_move(page, int(cx), int(cy))
                    await asyncio.sleep(rslp(0.1, 0.2))
                    await page.mouse.click(int(cx), int(cy))
                    print(f"  → 切换: {next_v['chapter']} {next_v['title'][:20]}")
                    return True
    except Exception as e:
        print(f"  [!] 切换失败: {e}")
    return False


# ──────────────────────────────────────────────────────────────
# 主逻辑
# ──────────────────────────────────────────────────────────────
async def main():
    print("=" * 60)
    print("  知到/智慧职教 播放器 v2.0")
    print("  功能: 视频播放 + 智能答题 + 题库学习")
    print("=" * 60)

    # 启动前检查
    qb_count = len(load_question_bank())
    print(f"\n[题库] 已收录 {qb_count} 道题目")

    async with async_playwright() as p:
        # 连接Chrome
        print("\n[连接] 连接Chrome CDP...")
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
            print("请在Chrome中打开智慧职教视频播放页面")
            await browser.close()
            return

        print(f"[OK] 页面: {video_page.url[:60]}")

        # 注入防检测
        print("\n[注入] 超级防检测脚本...")
        await video_page.add_init_script(STEALTH_JS)
        await asyncio.sleep(0.3)
        await video_page.add_init_script(STEALTH_JS)
        print("[OK] 防检测注入完成")

        # 导航到视频页
        if 'studyvideoh5' not in video_page.url:
            print(f"\n[导航] 进入课程页面...")
            await video_page.goto(
                f"https://studyvideoh5.zhihuishu.com/stuStudy?recruitAndCourseId={COURSE_ID}",
                wait_until="networkidle", timeout=30000
            )
            await asyncio.sleep(2)
            await video_page.add_init_script(STEALTH_JS)

        # 等待视频
        print("\n[加载] 等待视频加载...")
        info = await wait_video_load(video_page)
        if not info:
            print("[错误] 视频加载超时")
            await browser.close()
            return

        # 设置倍速
        await asyncio.sleep(rslp(0.5, 1.2))
        await video_page.evaluate('document.querySelector("video").playbackRate = {}'.format(PLAYBACK_SPEED))
        await video_page.evaluate('document.querySelector("video").play()')
        print(f"[OK] 播放速度: {PLAYBACK_SPEED}x")

        await video_page.set_viewport_size({"width": 1920, "height": 1080})

        print(f"\n[开始] Ctrl+C 停止")
        print("-" * 60)

        videos_completed = 0
        quiz_count = 0
        quiz_learned = 0
        last_check = time.time()
        last_scroll = time.time()
        last_viewport = time.time()
        last_mouse_jitter = time.time()
        quiz_active = False  # 防止重复触发
        last_q_text = ""

        try:
            while True:
                await asyncio.sleep(rslp(1.5, 3.5))

                # 随机鼠标微抖动
                if time.time() - last_mouse_jitter > random.randint(15, 30):
                    try:
                        await video_page.mouse.move(random.randint(200, 1700), random.randint(100, 900))
                    except:
                        pass
                    last_mouse_jitter = time.time()

                # 随机滚动
                if time.time() - last_scroll > random.randint(20, 45):
                    if random.random() < 0.3:
                        dy = random.randint(-200, 200)
                        steps = random.randint(3, 6)
                        for _ in range(steps):
                            await video_page.mouse.wheel(int(dy/steps + random.randint(-30, 30)), 0)
                            await asyncio.sleep(rslp(0.08, 0.25))
                        await asyncio.sleep(rslp(0.3, 0.8))
                    last_scroll = time.time()

                # 随机视口
                if time.time() - last_viewport > random.randint(30, 60):
                    variations = [(1920,1080),(1900,1050),(1940,1100),(1850,1010),(1880,1060)]
                    w, h = random.choice(variations)
                    await video_page.set_viewport_size({"width": w, "height": h})
                    last_viewport = time.time()

                try:
                    status = await get_video_status(video_page)
                    video_info = status.get('video')
                    videos = status.get('videos', [])

                    if not video_info or not videos:
                        continue

                    current_video = None
                    for v in videos:
                        if v['isCurrent']:
                            current_video = v
                            break

                    if not current_video:
                        continue

                    progress = video_info['time'] / video_info['duration'] * 100
                    elapsed = int(time.time() - last_check)
                    elapsed_str = f"{elapsed//60}m" if elapsed >= 60 else f"{elapsed}s"
                    check = "[✓]" if current_video['hasFinished'] else "[ ]"

                    print(f"\r[{elapsed_str}] {current_video['chapter']:<6} {current_video['title'][:18]:<18} "
                          f"{video_info['time']:.0f}s/{video_info['duration']:.0f}s ({progress:.0f}%) {check}", end="", flush=True)

                    # 检测答题弹窗
                    if await check_quiz_visible(video_page):
                        # 防重复触发
                        q_text = await page.evaluate("() => { const d = document.querySelector('.el-dialog__wrapper'); return d ? d.innerText.substring(0,100) : ''; }")
                        if q_text != last_q_text:
                            last_q_text = q_text
                            quiz_active = True
                            quiz_count += 1
                            print(f"\n\n[答题] 检测到答题 #{quiz_count}")

                            quiz_data = await capture_quiz(video_page)
                            if quiz_data:
                                answered = await do_answer(video_page, quiz_data, quiz_count)
                                if not answered:
                                    # 新题，用户将输入答案
                                    pass
                            quiz_active = False
                            await asyncio.sleep(rslp(0.5, 1.0))

                    # 检测视频完成
                    if current_video['hasFinished']:
                        videos_completed += 1
                        last_check = time.time()
                        print(f"\n\n[✓] 视频 {videos_completed} 完成!")

                        await asyncio.sleep(rslp(1.0, 2.0))
                        dy = random.randint(-100, 100)
                        for _ in range(3):
                            await video_page.mouse.wheel(dy/3 + random.randint(-20, 20), 0)
                            await asyncio.sleep(rslp(0.08, 0.2))

                        success = await switch_next_video(video_page)
                        if not success:
                            print("  [完成] 所有视频播放完毕!")
                            break

                        await asyncio.sleep(rslp(2.5, 4.0))
                        info2 = await wait_video_load(video_page)
                        if info2:
                            await video_page.evaluate(f'document.querySelector("video").playbackRate = {PLAYBACK_SPEED}')
                            await video_page.evaluate('document.querySelector("video").play()')
                            print(f"  [▶] 继续播放 {PLAYBACK_SPEED}x")
                        else:
                            print("  [!] 新视频加载失败")
                            break

                        print("-" * 60)
                        last_check = time.time()

                    # 检查用户是否通过文件输入了答案
                    answer_file = DATA_DIR / "answer_input.txt"
                    try:
                        text = answer_file.read_text(encoding='utf-8').strip()
                        if text:
                            answer_file.write_text('', encoding='utf-8')
                            # 找最新题目
                            curr_file = DATA_DIR / "current_quiz.json"
                            try:
                                curr = json.loads(curr_file.read_text(encoding='utf-8'))
                                key = learn_answer(curr['question'], text)
                                print(f"\n[记忆] 已记住: {curr['question'][:30]}... → {text} (key:{key[:8]})")
                                quiz_learned += 1
                            except:
                                pass
                    except:
                        pass

                except Exception as e:
                    print(f"\n[错误] {e}")
                    await asyncio.sleep(rslp(1, 2))

        except KeyboardInterrupt:
            print("\n[停止] 用户中断")

    print(f"\n{'='*60}")
    print(f"  播放视频: {videos_completed}")
    print(f"  答题次数: {quiz_count}")
    print(f"  题库收录: {quiz_learned} 新题")
    print(f"  题库总计: {len(load_question_bank())} 题")
    print(f"{'='*60}")
    await browser.close()


if __name__ == "__main__":
    # 外部告诉答案接口: 创建 answer_input.txt 文件，内容为正确答案
    # 格式: 直接写选项文本即可，程序会自动匹配
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[停止]")
    except Exception as e:
        print(f"[错误] {e}")
