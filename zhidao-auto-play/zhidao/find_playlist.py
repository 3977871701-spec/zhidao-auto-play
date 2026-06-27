"""
查找右侧视频播放列表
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
                    
                    # 查找右侧播放列表
                    playlist_info = await page.evaluate("""
                        () => {
                            const results = [];
                            
                            // 查找播放列表相关元素
                            const containers = document.querySelectorAll('[class*="playlist"], [class*="video-list"], [class*="play-list"]');
                            containers.forEach(c => {
                                const rect = c.getBoundingClientRect();
                                results.push({
                                    class: c.className.substring(0, 50),
                                    rect: {w: rect.width, h: rect.height, left: rect.left, right: rect.right},
                                    text: c.innerText.substring(0, 200)
                                });
                            });
                            
                            // 查找复选框
                            const checkboxes = [];
                            document.querySelectorAll('input[type="checkbox"], [class*="check"]').forEach(cb => {
                                const rect = cb.getBoundingClientRect();
                                if (rect.width > 0) {
                                    const parent = cb.closest('li, [class*="item"]');
                                    checkboxes.push({
                                        tag: cb.tagName,
                                        class: cb.className.substring(0, 30),
                                        checked: cb.checked || cb.getAttribute('aria-checked') === 'true',
                                        parentText: parent ? parent.innerText.substring(0, 50) : '',
                                        rect: {top: rect.top, left: rect.left}
                                    });
                                }
                            });
                            
                            return JSON.stringify({
                                containers: results,
                                checkboxes: checkboxes.slice(0, 15)
                            });
                        }
                    """)
                    
                    print("\n=== 播放列表区域 ===")
                    import json
                    data = json.loads(playlist_info)
                    
                    for c in data.get('containers', []):
                        print(f"\n{c['class']}")
                        print(f"  位置: left={c['rect']['left']}, w={c['rect']['w']}")
                        print(f"  内容: {c['text'][:150]}...")
                    
                    print("\n=== 复选框 ===")
                    for cb in data.get('checkboxes', [])[:15]:
                        status = "[V]" if cb['checked'] else "[ ]"
                        print(f"  {status} {cb['parentText'][:40]}")
                    
                    # 截图
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\playlist.png")
                    print("\n截图已保存: playlist.png")
        
        await browser.close()

asyncio.run(main())
