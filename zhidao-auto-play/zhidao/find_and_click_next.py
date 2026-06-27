"""
点击当前播放视频的下一个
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
                    print(f"URL: {page.url}")
                    
                    # 查找包含"当前播放"元素
                    result = await page.evaluate("""
                        () => {
                            // 遍历所有元素找"当前播放"
                            let currentEl = null;
                            const allEls = document.querySelectorAll('*');
                            for (const el of allEls) {
                                const text = el.innerText || '';
                                if (text === '当前播放') {
                                    currentEl = el;
                                    break;
                                }
                            }
                            
                            if (!currentEl) {
                                return {found: false};
                            }
                            
                            // 找到父元素 (视频项)
                            let parent = currentEl.parentElement;
                            while (parent && !parent.className.includes('video') && !parent.className.includes('item')) {
                                parent = parent.parentElement;
                            }
                            
                            if (!parent) {
                                return {found: false, reason: 'no parent'};
                            }
                            
                            // 获取下一个兄弟元素
                            let nextSibling = parent.nextElementSibling;
                            
                            // 如果下一个兄弟不是视频项，继续往下找
                            while (nextSibling) {
                                const text = nextSibling.innerText || '';
                                // 检查是否是视频项
                                if (text.match(/^\\d+\\.\\d+/)) {
                                    break;
                                }
                                nextSibling = nextSibling.nextElementSibling;
                            }
                            
                            if (!nextSibling) {
                                return {
                                    found: true,
                                    current: parent.innerText.substring(0, 50),
                                    next: null
                                };
                            }
                            
                            return {
                                found: true,
                                current: parent.innerText.substring(0, 50),
                                next: nextSibling.innerText.substring(0, 50),
                                nextIndex: Array.from(parent.parentElement.children).indexOf(nextSibling)
                            };
                        }
                    """)
                    
                    print(f"\n查找结果: {result}")
                    
                    if result.get('found') and result.get('next'):
                        print(f"\n当前播放: {result['current']}")
                        print(f"下一个视频: {result['next']}")
                        
                        # 点击下一个
                        print("\n点击下一个视频...")
                        
                        clicked = await page.evaluate("""
                            () => {
                                // 再次查找并点击
                                let currentEl = null;
                                const allEls = document.querySelectorAll('*');
                                for (const el of allEls) {
                                    if (el.innerText === '当前播放') {
                                        currentEl = el;
                                        break;
                                    }
                                }
                                
                                if (!currentEl) return 'current not found';
                                
                                let parent = currentEl.parentElement;
                                while (parent && !parent.className.includes('video') && !parent.className.includes('item')) {
                                    parent = parent.parentElement;
                                }
                                
                                if (!parent) return 'parent not found';
                                
                                let nextSibling = parent.nextElementSibling;
                                while (nextSibling) {
                                    const text = nextSibling.innerText || '';
                                    if (text.match(/^\\d+\\.\\d+/)) {
                                        nextSibling.click();
                                        return 'clicked: ' + nextSibling.innerText.substring(0, 30);
                                    }
                                    nextSibling = nextSibling.nextElementSibling;
                                }
                                
                                return 'next not found';
                            }
                        """)
                        
                        print(f"点击结果: {clicked}")
                        
                        await asyncio.sleep(3)
                        
                        # 检查视频状态
                        info = await page.evaluate("""
                            () => {
                                const v = document.querySelector('video');
                                return v ? {
                                    time: v.currentTime,
                                    duration: v.duration,
                                    speed: v.playbackRate
                                } : null;
                            }
                        """)
                        
                        if info:
                            print(f"\n新视频: {info['time']:.0f}s / {info['duration']:.0f}s ({info['duration']/60:.1f}min)")
                            await page.evaluate('document.querySelector("video").playbackRate = 1.5')
                            await page.evaluate('document.querySelector("video").play()')
                            print("已设置1.5x并播放")
                    else:
                        print("\n没有找到当前播放位置或没有下一个视频")
                    
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\click_result.png")
                    print("\n截图已保存")
        
        await browser.close()

asyncio.run(main())
