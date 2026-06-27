"""
获取视频列表并点击下一个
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
                    # 获取所有 li.video 或类似元素
                    videos = await page.query_selector_all('li')
                    
                    print(f"Found {len(videos)} li elements")
                    
                    # 查找包含章节号的视频项
                    video_items = []
                    for i, li in enumerate(videos):
                        try:
                            text = await li.inner_text()
                            # 匹配格式: "1.1 xxx" 或 "2.3 xxx"
                            if text and len(text) > 5:
                                # 查找当前播放项
                                class_name = await li.get_attribute('class') or ''
                                
                                is_active = 'current' in class_name or 'active' in class_name or 'playing' in class_name
                                
                                video_items.append({
                                    'index': i,
                                    'text': text[:60],
                                    'class': class_name[:50],
                                    'is_active': is_active
                                })
                                
                                if is_active:
                                    print(f"\n>>> 当前播放 [{i}]: {text[:40]}")
                        except:
                            pass
                    
                    # 显示所有视频项
                    print("\n=== 视频列表 ===")
                    for v in video_items[:20]:
                        marker = ">>> " if v['is_active'] else "    "
                        print(f"{marker}[{v['index']}] {v['text'][:40]}")
                    
                    # 找到当前播放的索引
                    current_idx = -1
                    for v in video_items:
                        if v['is_active']:
                            current_idx = v['index']
                            break
                    
                    if current_idx >= 0 and current_idx + 1 < len(videos):
                        print(f"\n点击索引 {current_idx + 1} 的视频...")
                        try:
                            await videos[current_idx + 1].click()
                            print("点击成功!")
                            await asyncio.sleep(2)
                            
                            # 检查视频
                            for ctx2 in browser.contexts:
                                for page2 in ctx2.pages:
                                    if 'studyvideoh5' in page2.url:
                                        info = await page2.evaluate("""
                                            () => {
                                                const vs = document.querySelectorAll('video');
                                                if (vs.length > 0) {
                                                    const v = vs[0];
                                                    return {
                                                        count: vs.length,
                                                        time: v.currentTime,
                                                        duration: v.duration,
                                                        speed: v.playbackRate
                                                    };
                                                }
                                                return null;
                                            }
                                        """)
                                        print(f"Video: {info}")
                                        if info:
                                            await page2.evaluate('document.querySelectorAll("video")[0].playbackRate = 1.5')
                                            await page2.evaluate('document.querySelectorAll("video")[0].play()')
                                            print("已设置1.5x并播放")
                        except Exception as e:
                            print(f"点击失败: {e}")
                    
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\video_list.png")
                    print("\n截图已保存")
        
        await browser.close()

asyncio.run(main())
