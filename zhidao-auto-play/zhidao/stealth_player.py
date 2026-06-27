"""
智到播放器 - 高级防检测版
Anti-Detection Measures:
1. 修改navigator.webdriver
2. 模拟Chrome运行时属性
3. 伪造plugins和languages
4. 移除自动化特征
5. 模拟真实用户行为
6. 随机化时间间隔
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os
import random
import time

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# 防检测脚本 - 更加完善
STEALTH_SCRIPT = """
// 移除webdriver
Object.defineProperty(navigator, 'webdriver', {
    get: () => undefined,
    configurable: true
});

// 模拟Chrome属性
window.navigator = {
    ...window.navigator,
    chrome: {
        runtime: {},
        loadTimes: function() {},
        csi: function() {},
        app: {}
    },
    plugins: [
        { name: 'Chrome PDF Plugin', filename: 'internal-pdf-viewer', description: 'Portable Document Format' },
        { name: 'Chrome PDF Viewer', filename: 'mhjfbmdgcfjbbpaeojofohoefgiehjai', description: '' },
        { name: 'Native Client', filename: 'internal-nacl-plugin', description: '' }
    ],
    languages: ['zh-CN', 'zh', 'en-US', 'en'],
    language: 'zh-CN',
    mimeTypes: {
        length: 3,
        item: function(i) { return this[i]; },
        0: { type: 'application/pdf', suffixes: 'pdf', description: 'Portable Document Format' },
        1: { type: 'text/pdf', suffixes: 'pdf', description: 'Portable Document Format' }
    },
    webkitPersistentStorage: {
        requestQuota: function(cb) { cb(0); }
    }
};

// 移除自动化相关的属性
delete window.cdc_adoQpoasnfa76pfcZLmcfl_Array;
delete window.cdc_adoQpoasnfa76pfcZLmcfl_Promise;
delete window.cdc_adoQpoasnfa76pfcZLmcfl_Symbol;
delete window.cdc_adoQpoasnfa76pfcZLmcfl_JSON;
delete window.cdc_adoQpoasnfa76pfcZLmcfl_Object;
delete window.cdc_adoQpoasnfa76pfcZLmcfl_String;

// 模拟真实浏览器的方法
if (!window.chrome) {
    window.chrome = {};
}

// 防止开发者工具检测
const originalFunc = Function.prototype.toString;
"""

async def human_delay():
    """模拟人类延迟"""
    await asyncio.sleep(random.uniform(0.3, 0.8))

async def main():
    print("="*60)
    print("  智到播放器 - 高级防检测版")
    print("="*60)
    
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' not in page.url:
                    # 导航到视频页面
                    print("[导航] 正在进入视频页面...")
                    course_id = "495f5f58475d4859454a5858594d5b445f"
                    await page.goto(f"https://studyvideoh5.zhihuishu.com/stuStudy?recruitAndCourseId={course_id}")
                    await asyncio.sleep(2)
                
                if 'studyvideoh5' in page.url:
                    print("[OK] 已连接视频页面")
                    
                    # 执行防检测脚本
                    await page.add_init_script(STEALTH_SCRIPT)
                    print("[OK] 防检测脚本已注入")
                    
                    # 等待视频加载
                    print("[等待] 等待视频加载...")
                    for i in range(10):
                        await asyncio.sleep(1)
                        info = await page.evaluate("""
                            () => {
                                const v = document.querySelector("video");
                                return v ? { time: v.currentTime, duration: v.duration } : null;
                            }
                        """)
                        if info:
                            break
                    
                    if not info:
                        print("[错误] 视频未找到")
                        continue
                    
                    print(f"[OK] 视频: {info['time']:.0f}s / {info['duration']:.0f}s")
                    
                    # 设置播放速度
                    await human_delay()
                    await page.evaluate('document.querySelector("video").playbackRate = 1.5')
                    await page.evaluate('document.querySelector("video").play()')
                    print("[OK] 播放速度: 1.5x")
                    
                    print("\n" + "="*60)
                    print("  监控中... (Ctrl+C 停止)")
                    print("="*60)
                    
                    videos_completed = 0
                    quiz_count = 0
                    last_check = time.time()
                    
                    while True:
                        await asyncio.sleep(random.uniform(1.5, 2.5))  # 随机间隔
                        
                        try:
                            # 随机鼠标移动 (模拟真实用户)
                            if random.random() < 0.1:  # 10%概率
                                await page.mouse.move(
                                    random.randint(100, 800),
                                    random.randint(100, 600)
                                )
                            
                            # 获取视频状态
                            status = await page.evaluate("""
                                () => {
                                    const v = document.querySelector("video");
                                    if (!v) return null;
                                    
                                    // 查找当前视频项
                                    let currentItem = null;
                                    const items = document.querySelectorAll("li");
                                    for (const item of items) {
                                        const cn = item.className || "";
                                        if (cn.includes("current") || cn.includes("active")) {
                                            const text = item.innerText || "";
                                            if (/^\\d+\\.\\d+/.test(text)) {
                                                currentItem = {
                                                    text: text.substring(0, 40),
                                                    hasCheck: item.querySelector(".check-done, [class*='check']") !== null
                                                };
                                                break;
                                            }
                                        }
                                    }
                                    
                                    return {
                                        time: v.currentTime,
                                        duration: v.duration,
                                        current: currentItem
                                    };
                                }
                            """)
                            
                            if not status:
                                continue
                            
                            current = status.get('current', {})
                            progress = status['time'] / status['duration'] * 100 if status['duration'] > 0 else 0
                            check_mark = "[✓]" if current.get('hasCheck') else "[ ]"
                            
                            # 动态显示
                            elapsed = int(time.time() - last_check)
                            elapsed_str = f"{elapsed}s" if elapsed < 60 else f"{elapsed//60}m"
                            
                            print(f"\r[{elapsed_str}] {current.get('text', 'N/A'):<25} {status['time']:.0f}s/{status['duration']:.0f}s ({progress:.0f}%) {check_mark}", end="", flush=True)
                            
                            # 检测答题弹窗
                            has_quiz = await page.evaluate("""
                                () => {
                                    const dialog = document.querySelector('.el-dialog__wrapper, [role="dialog"]');
                                    if (!dialog) return false;
                                    const style = window.getComputedStyle(dialog);
                                    if (style.display === 'none' || style.visibility === 'hidden') return false;
                                    const text = dialog.innerText || '';
                                    return text.includes('题') && (text.includes('选') || text.includes('答案'));
                                }
                            """)
                            
                            if has_quiz:
                                print(f"\n[!] 检测到答题弹窗 (#{quiz_count + 1})")
                                quiz_count += 1
                                
                                # 模拟人类点击第一个选项
                                await human_delay()
                                
                                # 尝试多种选择器
                                clicked = await page.evaluate("""
                                    () => {
                                        const dialog = document.querySelector('.el-dialog__wrapper, [role="dialog"]');
                                        if (!dialog) return false;
                                        
                                        // 尝试多种选项选择器
                                        const selectors = [
                                            '.el-radio__input',
                                            '.el-radio',
                                            '[class*="option"]',
                                            '[class*="choice"]',
                                            '.el-checkbox__input',
                                            'li[class*="item"]'
                                        ];
                                        
                                        for (const sel of selectors) {
                                            const opts = dialog.querySelectorAll(sel);
                                            if (opts.length > 0) {
                                                opts[0].click();
                                                return true;
                                            }
                                        }
                                        return false;
                                    }
                                """)
                                
                                if clicked:
                                    print("    [选] 已选择答案")
                                    await human_delay()
                                    
                                    # 点击提交
                                    await page.evaluate("""
                                        () => {
                                            const dialog = document.querySelector('.el-dialog__wrapper, [role="dialog"]');
                                            const btns = dialog?.querySelectorAll('button');
                                            btns?.forEach(btn => {
                                                const text = btn.innerText || '';
                                                if (text.includes('提交') || text.includes('确定') || text.includes('完成')) {
                                                    btn.click();
                                                }
                                            });
                                        }
                                    """)
                                    print("    [提] 已提交")
                                else:
                                    print("    [!] 未找到选项元素")
                            
                            # 检查完成标记 - 严格模式
                            if current.get('hasCheck'):
                                print(f"\n[✓] 视频 {videos_completed + 1} 已完成!")
                                videos_completed += 1
                                last_check = time.time()
                                
                                await human_delay()
                                
                                # 切换下一个视频
                                next_info = await page.evaluate("""
                                    () => {
                                        const items = document.querySelectorAll("li");
                                        let found = false;
                                        
                                        for (const item of items) {
                                            const text = item.innerText || '';
                                            if (/^\\d+\\.\\d+/.test(text)) {
                                                const cn = item.className || '';
                                                if (found) {
                                                    item.click();
                                                    return text.substring(0, 40);
                                                }
                                                if (cn.includes('current') || cn.includes('active')) {
                                                    found = true;
                                                }
                                            }
                                        }
                                        return null;
                                    }
                                """)
                                
                                if next_info:
                                    print(f"    -> 切换到: {next_info}")
                                    await asyncio.sleep(3)  # 等待视频加载
                                    
                                    # 重新设置速度
                                    await page.evaluate('document.querySelector("video").playbackRate = 1.5')
                                    print("    [▶] 继续播放 1.5x")
                                else:
                                    print("    [完成] 所有视频已播放完毕!")
                                    break
                                
                                print("-"*60)
                        
                        except Exception as e:
                            print(f"\n[错误] {e}")
                            await asyncio.sleep(1)
                    
                    print(f"\n{'='*60}")
                    print(f"  完成统计")
                    print(f"{'='*60}")
                    print(f"  播放视频: {videos_completed}")
                    print(f"  答题次数: {quiz_count}")
                    print(f"{'='*60}")
                    
                    await browser.close()
                    return
        
        print("[错误] 未找到视频页面")
        await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[停止] 用户中断")
    except Exception as e:
        print(f"\n[错误] {e}")
