"""
连接到播放器浏览器并检查视频/答题状态
"""
import asyncio
from playwright.async_api import async_playwright

async def try_connect(port):
    """尝试连接指定端口"""
    async with async_playwright() as p:
        try:
            browser = await p.chromium.connect_over_cdp(f"http://127.0.0.1:{port}")
            print(f"成功连接到端口 {port}!")
            return browser
        except Exception as e:
            return None

async def main():
    print("尝试连接到播放器浏览器...")
    
    # 尝试多个端口
    ports = [9222, 9223, 9224, 9225, 9226, 9227]
    
    browser = None
    for port in ports:
        print(f"尝试端口 {port}...", end=" ")
        browser = await try_connect(port)
        if browser:
            break
        print("失败")
    
    if not browser:
        print("\n无法连接到播放器浏览器。")
        print("请确保播放器程序正在运行。")
        return
    
    # 获取所有页面
    print(f"\n浏览器上下文数: {len(browser.contexts)}")
    
    for i, ctx in enumerate(browser.contexts):
        print(f"\n=== 上下文 {i+1} ===")
        for j, page in enumerate(ctx.pages):
            url = page.url
            print(f"页面 {j+1}: {url}")
            
            # 检查视频状态
            try:
                video_info = await page.evaluate('''
                    () => {
                        const v = document.querySelector('video');
                        if (!v) return null;
                        return {
                            found: true,
                            paused: v.paused,
                            currentTime: v.currentTime,
                            duration: v.duration,
                            playbackRate: v.playbackRate
                        };
                    }
                ''')
                
                if video_info:
                    print(f"  视频: 已找到")
                    print(f"  状态: {'播放中' if not video_info['paused'] else '已暂停'}")
                    print(f"  时间: {video_info['currentTime']:.0f}s / {video_info['duration']:.0f}s")
                    print(f"  速度: {video_info['playbackRate']}x")
                
                # 查找弹窗
                dialog = await page.query_selector('.el-dialog, .dialog, [role="dialog"]')
                if dialog and await dialog.is_visible():
                    print(f"  答题弹窗: 已发现!")
                    text = await dialog.inner_text()
                    print(f"  内容预览: {text[:200]}...")
                    
            except Exception as e:
                print(f"  错误: {e}")
    
    await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
