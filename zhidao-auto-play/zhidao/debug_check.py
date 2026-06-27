"""
详细检查视频打勾状态
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    # 获取视频状态
                    info = await page.evaluate("""
                        () => {
                            const vs = document.querySelectorAll('video');
                            if (vs.length > 0) {
                                return {
                                    time: vs[0].currentTime,
                                    duration: vs[0].duration,
                                    progress: (vs[0].currentTime / vs[0].duration * 100).toFixed(1)
                                };
                            }
                            return null;
                        }
                    """)
                    
                    print(f"视频进度: {info['time']:.0f}s / {info['duration']:.0f}s ({info['progress']}%)")
                    
                    # 详细检查3.1的视频项
                    result = await page.evaluate("""
                        () => {
                            const items = document.querySelectorAll('li');
                            
                            // 找3.1的视频项
                            for (const item of items) {
                                const text = item.innerText || '';
                                if (text.includes('3.1') && text.includes('没有完美的')) {
                                    const className = item.className || '';
                                    
                                    // 查找所有可能的打勾标记
                                    const checkmarks = item.querySelectorAll('[class*="check"], [class*="complete"], [class*="finish"], [class*="done"], .icon, .status');
                                    
                                    const checks = [];
                                    checkmarks.forEach(cm => {
                                        checks.push({
                                            class: cm.className.substring(0, 30),
                                            innerHTML: cm.innerHTML.substring(0, 50),
                                            text: cm.innerText
                                        });
                                    });
                                    
                                    return {
                                        className: className,
                                        hasCurrent: className.includes('current') || className.includes('active'),
                                        // 检查CSS样式是否有完成标记
                                        styleCheck: window.getComputedStyle(item).backgroundColor,
                                        checks: checks,
                                        fullHTML: item.outerHTML.substring(0, 500)
                                    };
                                }
                            }
                            return null;
                        }
                    """)
                    
                    print(f"\n3.1 视频项状态:")
                    print(f"  className: {result['className']}")
                    print(f"  是否当前播放: {result['hasCurrent']}")
                    print(f"  背景色: {result['styleCheck']}")
                    print(f"  打勾元素数: {len(result['checks'])}")
                    for c in result['checks']:
                        print(f"    - class: {c['class']}, text: {c['text']}, html: {c['innerHTML'][:30]}")
                    
                    print(f"\n完整HTML片段:\n{result['fullHTML']}")
                    
                    # 也检查3.2
                    result2 = await page.evaluate("""
                        () => {
                            const items = document.querySelectorAll('li');
                            for (const item of items) {
                                const text = item.innerText || '';
                                if (text.includes('3.2') && text.includes('创业伙伴')) {
                                    const className = item.className || '';
                                    return {
                                        className: className,
                                        isCurrent: className.includes('current') || className.includes('active')
                                    };
                                }
                            }
                            return null;
                        }
                    """)
                    
                    print(f"\n3.2 视频项状态:")
                    print(f"  className: {result2['className']}")
                    print(f"  是否当前播放: {result2['isCurrent']}")
        
        await browser.close()

asyncio.run(main())
