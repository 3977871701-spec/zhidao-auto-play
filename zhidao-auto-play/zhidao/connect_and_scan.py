"""
连接到已启动的 Chrome 并扫描页面
"""
import asyncio
import json
from playwright.async_api import async_playwright

async def main():
    print("连接到 Chrome 调试端口...")
    
    async with async_playwright() as p:
        try:
            # 连接到 Chrome
            browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
            print("成功连接到 Chrome!")
            
            # 获取所有上下文和页面
            print(f"\n浏览器上下文数: {len(browser.contexts)}")
            
            for i, ctx in enumerate(browser.contexts):
                print(f"\n上下文 {i+1}:")
                pages = ctx.pages
                print(f"  页面数: {len(pages)}")
                for j, page in enumerate(pages):
                    print(f"  页面 {j+1}: {page.url}")
            
            # 获取第一个页面
            if browser.contexts:
                ctx = browser.contexts[0]
                if ctx.pages:
                    page = ctx.pages[0]
                    
                    print(f"\n当前页面信息:")
                    print(f"  URL: {page.url}")
                    print(f"  标题: {await page.title()}")
                    
                    # 检查是否有视频
                    video = await page.query_selector('video')
                    if video:
                        print(f"  视频元素: 已找到")
                        # 获取视频状态
                        video_state = await page.evaluate('''
                            () => {
                                const v = document.querySelector('video');
                                if (v) {
                                    return {
                                        paused: v.paused,
                                        currentTime: v.currentTime,
                                        duration: v.duration,
                                        playbackRate: v.playbackRate
                                    };
                                }
                                return null;
                            }
                        ''')
                        if video_state:
                            print(f"  播放状态: {'播放中' if not video_state['paused'] else '已暂停'}")
                            print(f"  当前时间: {video_state['currentTime']:.1f}s / {video_state['duration']:.1f}s")
                            print(f"  播放速度: {video_state['playbackRate']}x")
                    else:
                        print(f"  视频元素: 未找到")
                    
                    # 截图
                    await page.screenshot(path='D:\\zhidao-auto-play\\zhidao\\browser_current.png')
                    print(f"\n截图已保存: browser_current.png")
                else:
                    print("没有打开的页面")
            else:
                print("没有浏览器上下文")
            
            print("\n浏览器连接成功，你可以继续操作！")
            
        except Exception as e:
            print(f"连接失败: {e}")

if __name__ == "__main__":
    asyncio.run(main())
