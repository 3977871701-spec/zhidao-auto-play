"""
扫描并处理视频答题弹窗
"""
import asyncio
from playwright.async_api import async_playwright

async def main():
    print("连接到 Chrome 并扫描答题弹窗...")
    
    async with async_playwright() as p:
        try:
            browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
            
            if not browser.contexts:
                print("没有浏览器上下文")
                return
            
            ctx = browser.contexts[0]
            if not ctx.pages:
                print("没有打开的页面")
                return
            
            page = ctx.pages[0]
            print(f"当前页面: {page.url}")
            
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
                print(f"\n视频状态:")
                print(f"  播放状态: {'播放中' if not video_state['paused'] else '已暂停'}")
                print(f"  当前时间: {video_state['currentTime']:.1f}s / {video_state['duration']:.1f}s")
                print(f"  播放速度: {video_state['playbackRate']}x")
                print(f"  进度: {video_state['currentTime']/video_state['duration']*100:.1f}%")
            
            # 截图
            await page.screenshot(path='D:\\zhidao-auto-play\\zhidao\\quiz_screen.png')
            print(f"\n截图已保存: quiz_screen.png")
            
            # 查找答题弹窗
            print("\n=== 查找答题弹窗 ===")
            
            # 尝试多种方式查找弹窗
            selectors = [
                '.dialog', '.modal', '.popup', '.el-dialog', 
                '[class*="dialog"]', '[class*="modal"]', 
                '[class*="popup"]', '[class*="quiz"]',
                '[class*="question"]', '[role="dialog"]'
            ]
            
            dialogs = []
            for sel in selectors:
                try:
                    elements = await page.query_selector_all(sel)
                    if elements:
                        for el in elements:
                            is_visible = await el.is_visible()
                            if is_visible:
                                dialogs.append(el)
                                print(f"找到弹窗: {sel} (可见)")
                except:
                    pass
            
            if dialogs:
                print(f"\n找到 {len(dialogs)} 个可见弹窗")
                
                # 获取弹窗内容
                for i, dlg in enumerate(dialogs[:3]):  # 只看前3个
                    text = await dlg.inner_text()
                    print(f"\n弹窗 {i+1} 内容预览:")
                    print(text[:500] if text else "(无文本)")
            else:
                print("未找到答题弹窗")
            
            # 查找问题文本
            question_text = await page.evaluate('''
                () => {
                    // 尝试找到问题文本
                    const keywords = ['问题', '题目', '答题', '选择', '填空', '判断'];
                    for (const kw of keywords) {
                        const els = document.querySelectorAll('*');
                        for (const el of els) {
                            if (el.childNodes.length === 1 && el.textContent.includes(kw)) {
                                return el.textContent.trim();
                            }
                        }
                    }
                    return null;
                }
            ''')
            
            if question_text:
                print(f"\n找到问题文本: {question_text}")
            
            # 保存页面HTML用于分析
            html = await page.content()
            with open('D:\\zhidao-auto-play\\zhidao\\page.html', 'w', encoding='utf-8') as f:
                f.write(html)
            print("\n页面HTML已保存: page.html")
            
            print("\n请查看截图 quiz_screen.png 告诉我题目内容")
            
        except Exception as e:
            print(f"错误: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
