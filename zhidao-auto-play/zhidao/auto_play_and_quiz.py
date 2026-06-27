"""
自动播放视频并处理答题弹窗
"""
import asyncio
from playwright.async_api import async_playwright

async def try_play_video(page):
    """尝试播放视频"""
    # 方法1: 点击视频元素
    try:
        video = await page.query_selector('video')
        if video:
            await video.click()
            print("  [Click] Clicked video element")
            await asyncio.sleep(1)
    except Exception as e:
        print(f"  [Click] Failed: {e}")
    
    # 方法2: JS play()
    try:
        await page.evaluate('document.querySelector("video")?.play()')
        print("  [JS] Called play()")
        await asyncio.sleep(1)
    except Exception as e:
        print(f"  [JS] Failed: {e}")

async def set_playback_speed(page, speed=1.5):
    """设置播放速度"""
    try:
        await page.evaluate(f'document.querySelector("video").playbackRate = {speed}')
        print(f"  [Speed] Set to {speed}x")
    except Exception as e:
        print(f"  [Speed] Failed: {e}")

async def handle_quiz_popup(page):
    """处理答题弹窗"""
    print("\n" + "="*50)
    print("[!] QUIZ POPUP DETECTED!")
    print("="*50)
    
    # 查找所有弹窗
    selectors = [
        '.el-dialog', '.dialog', '[role="dialog"]', 
        '.popup', '.modal', '.tip-dialog'
    ]
    
    dialog = None
    for sel in selectors:
        try:
            elements = await page.query_selector_all(sel)
            for el in elements:
                if await el.is_visible():
                    dialog = el
                    break
        except:
            pass
    
    if not dialog:
        print("[!] No visible dialog found")
        return False
    
    # 获取弹窗内容
    try:
        text = await dialog.inner_text()
        print(f"\n[Quiz Content]:\n{text[:500]}")
    except:
        text = ""
    
    # 查找选项按钮
    options = []
    optionSelectors = [
        'button', '.option', '.answer', '[class*="option"]',
        '.el-radio', '.el-checkbox', '.choice'
    ]
    
    for sel in optionSelectors:
        try:
            elements = await dialog.query_selector_all(sel)
            for el in elements:
                if await el.is_visible():
                    opt_text = await el.inner_text()
                    if opt_text and len(opt_text.strip()) > 0:
                        options.append((sel, el, opt_text.strip()))
        except:
            pass
    
    print(f"\n[Found {len(options)} options]")
    for i, (sel, el, text) in enumerate(options[:5]):
        print(f"  {i+1}. {text[:50]}")
    
    # 点击第一个选项（或者随机）
    if options:
        try:
            _, el, _ = options[0]
            await el.click()
            print(f"\n[Click] Selected option 1")
            await asyncio.sleep(0.5)
        except Exception as e:
            print(f"[Click] Failed: {e}")
    
    # 查找提交按钮
    submit_selectors = [
        'button:has-text("提交"), button:has-text("确定"), button:has-text("回答")',
        '.submit', '.confirm', '[class*="submit"]'
    ]
    
    submitted = False
    for sel in submit_selectors:
        try:
            buttons = await dialog.query_selector_all('button')
            for btn in buttons:
                btn_text = await btn.inner_text()
                if '提交' in btn_text or '确定' in btn_text or '确认' in btn_text:
                    if await btn.is_enabled():
                        await btn.click()
                        print(f"[Submit] Clicked: {btn_text}")
                        submitted = True
                        await asyncio.sleep(1)
                        break
        except:
            pass
    
    if not submitted:
        # 尝试关闭弹窗（可能有跳过按钮）
        try:
            close_btn = await dialog.query_selector('.el-dialog__headerbtn, .close, .cancel')
            if close_btn and await close_btn.is_visible():
                await close_btn.click()
                print("[Close] Closed popup")
        except:
            pass
    
    print("="*50 + "\n")
    return True

async def main():
    print("="*60)
    print("ZhiDao Auto Player - Starting")
    print("="*60)
    
    async with async_playwright() as p:
        try:
            browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
            print("[OK] Connected to Chrome")
            
            # 找到视频页面
            target_page = None
            for ctx in browser.contexts:
                for page in ctx.pages:
                    if 'studyvideoh5' in page.url:
                        target_page = page
                        break
            
            if not target_page:
                print("[ERROR] Video page not found")
                await browser.close()
                return
            
            print(f"[OK] Page: {target_page.url}")
            
            # 设置播放速度
            print("\n[Setup] Setting playback speed...")
            await set_playback_speed(target_page, 1.5)
            
            # 尝试播放
            print("\n[Play] Starting video...")
            await try_play_video(target_page)
            
            # 监控循环
            print("\n[Monitor] Starting video monitoring...")
            print("Press Ctrl+C to stop\n")
            
            quiz_count = 0
            last_url = target_page.url
            
            while True:
                await asyncio.sleep(3)
                
                # 检查页面状态
                try:
                    current_url = target_page.url
                    if current_url != last_url:
                        print(f"[URL] Changed to: {current_url}")
                        last_url = current_url
                    
                    # 获取视频状态
                    video_info = await target_page.evaluate('''
                        () => {
                            const v = document.querySelector('video');
                            if (!v) return null;
                            return {
                                paused: v.paused,
                                currentTime: v.currentTime,
                                duration: v.duration,
                                playbackRate: v.playbackRate
                            };
                        }
                    ''')
                    
                    if video_info:
                        progress = video_info['currentTime']/video_info['duration']*100 if video_info['duration'] > 0 else 0
                        status = "Playing" if not video_info['paused'] else "Paused"
                        print(f"[{status}] {video_info['currentTime']:.0f}s / {video_info['duration']:.0f}s ({progress:.1f}%) | Speed: {video_info['playbackRate']}x")
                        
                        # 如果暂停则尝试播放
                        if video_info['paused']:
                            await try_play_video(target_page)
                    
                    # 检查答题弹窗
                    quiz_handled = await handle_quiz_popup(target_page)
                    if quiz_handled:
                        quiz_count += 1
                        print(f"[Info] Quiz #{quiz_count} handled")
                    
                except Exception as e:
                    print(f"[Error] Monitoring error: {e}")
                
        except KeyboardInterrupt:
            print("\n\n[Stopped] User interrupted")
        except Exception as e:
            print(f"[Error] {e}")
        finally:
            print(f"\n[Summary] Total quizzes handled: {quiz_count}")
            await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
