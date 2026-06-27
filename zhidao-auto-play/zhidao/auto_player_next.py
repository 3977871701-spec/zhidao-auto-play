"""
知到视频自动播放器 - 自动播放+切换下一个视频
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')
sys.stderr.reconfigure(encoding='utf-8', errors='replace')

print("="*60)
print("ZhiDao Auto Player - Auto Next Video")
print("="*60)

async def find_and_click_next_video(page):
    """查找并点击下一个视频"""
    try:
        # 等待目录加载
        await asyncio.sleep(1)
        
        # 查找已完成的视频（通常有完成标记）
        video_list = await page.query_selector_all('li, .chapter-item, .video-item')
        
        print(f"  Found {len(video_list)} items in list")
        
        # 尝试点击列表中的下一个视频
        # 通常视频列表会有 class 包含 "active" 或 "playing" 标记当前播放
        next_clicked = False
        
        # 方法1: 查找带 "next" 或 "continue" 文字的按钮
        next_btns = await page.query_selector_all('button:has-text("下一"), a:has-text("下一")')
        for btn in next_btns:
            try:
                if await btn.is_visible():
                    await btn.click()
                    print("  [Click] Clicked '下一节' button")
                    next_clicked = True
                    await asyncio.sleep(3)
                    break
            except:
                pass
        
        # 方法2: 查找下一个未完成的视频
        if not next_clicked:
            # 查找所有视频元素
            video_items = await page.evaluate('''
                () => {
                    // 查找视频列表中的未完成视频
                    const items = document.querySelectorAll('li a, .video-list a, [class*="video"] a');
                    const results = [];
                    items.forEach(a => {
                        const text = a.innerText;
                        const href = a.href;
                        // 检查是否是视频链接
                        if (href && (href.includes('video') || href.includes('study'))) {
                            results.push({text: text.substring(0, 50), href: href});
                        }
                    });
                    return results;
                }
            ''')
            
            if video_items:
                print(f"  Found {len(video_items)} video links")
                # 点击第一个
                for item in video_items[:1]:
                    print(f"  Next video: {item['text']}")
        
        return next_clicked
        
    except Exception as e:
        print(f"  [Error] {e}")
        return False

async def handle_quiz_popup(page):
    """处理答题弹窗"""
    try:
        dialog = await page.evaluate('''
            () => {
                const selectors = [
                    '.el-dialog__wrapper', 
                    '.el-dialog', 
                    '[role="dialog"]',
                    '.dialog-wrapper'
                ];
                
                for (const sel of selectors) {
                    const d = document.querySelector(sel);
                    if (d && window.getComputedStyle(d).display !== 'none') {
                        return d.innerText;
                    }
                }
                return null;
            }
        ''')
        
        if dialog and len(dialog) > 20:
            print(f"\n{'='*50}")
            print("[!] QUIZ DETECTED!")
            print(f"{'='*50}")
            print(dialog[:400])
            print("="*50)
            
            # 尝试自动答题 - 选择第一个选项
            await page.evaluate('''
                () => {
                    // 点击第一个选项
                    const opt = document.querySelector('.el-radio__input, .el-checkbox__input, [class*="option"]');
                    if (opt) opt.click();
                }
            ''')
            await asyncio.sleep(0.3)
            
            # 点击提交
            await page.evaluate('''
                () => {
                    const btns = document.querySelectorAll('button');
                    for (const btn of btns) {
                        if (btn.innerText.includes('提交') || btn.innerText.includes('确定')) {
                            btn.click();
                            break;
                        }
                    }
                }
            ''')
            
            print("[OK] Auto-answered quiz")
            return True
            
    except Exception as e:
        print(f"  [Quiz Error] {e}")
    
    return False

async def main():
    async with async_playwright() as p:
        print("\n[1] Connecting to Chrome...")
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        print("[OK] Connected!")
        
        # 找到视频页面
        target_page = None
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    target_page = page
                    break
        
        if not target_page:
            print("[ERROR] Video page not found!")
            await browser.close()
            return
        
        print(f"[OK] Page: {target_page.url[:60]}...")
        
        # 设置1.5倍速并开始播放
        print("\n[2] Setting 1.5x speed...")
        await target_page.evaluate('document.querySelector("video").playbackRate = 1.5')
        await target_page.evaluate('document.querySelector("video").play()')
        print("[OK] Playing at 1.5x!")
        
        print("\n[3] Monitoring video (auto-switch when complete)...")
        print("-"*60)
        
        videos_completed = 0
        quiz_count = 0
        last_video_url = target_page.url
        
        while True:
            await asyncio.sleep(3)
            
            try:
                # 获取视频状态
                info = await target_page.evaluate('''
                    () => {
                        const v = document.querySelector("video");
                        if (!v) return null;
                        return {
                            paused: v.paused,
                            time: v.currentTime,
                            duration: v.duration,
                            speed: v.playbackRate
                        };
                    }
                ''')
                
                if not info:
                    continue
                
                progress = info['time']/info['duration']*100 if info['duration'] > 0 else 0
                status = ">" if not info['paused'] else "||"
                
                print(f"{status} Video+{videos_completed+1} | {info['time']:.0f}s/{info['duration']:.0f}s ({progress:.0f}%) | {info['speed']}x", end="\r")
                
                # 如果视频暂停，尝试播放
                if info['paused'] and info['time'] < info['duration'] * 0.95:
                    await target_page.evaluate('document.querySelector("video").play()')
                
                # 处理答题弹窗
                if await handle_quiz_popup(target_page):
                    quiz_count += 1
                
                # 检查视频是否完成 (85%以上)
                if info['time'] >= info['duration'] * 0.85:
                    print(f"\n\n[OK] Video {videos_completed+1} completed (85%+)!")
                    videos_completed += 1
                    
                    # 等待一下
                    await asyncio.sleep(2)
                    
                    # 尝试切换到下一个视频
                    print("\n[Next] Looking for next video...")
                    
                    # 方法1: 点击"下一节"按钮
                    next_found = False
                    try:
                        # 查找可能的"下一节"或"下一个"按钮
                        buttons = await target_page.query_selector_all('button, a')
                        for btn in buttons:
                            try:
                                text = await btn.inner_text()
                                if '下一' in text or '下一个' in text or 'continue' in text.lower():
                                    if await btn.is_visible():
                                        await btn.click()
                                        print(f"  [Click] Clicked: {text}")
                                        next_found = True
                                        await asyncio.sleep(3)
                                        break
                            except:
                                pass
                    except:
                        pass
                    
                    # 方法2: 在视频列表中查找
                    if not next_found:
                        try:
                            # 查找视频列表中的下一个链接
                            next_link = await page.evaluate('''
                                () => {
                                    // 查找当前播放视频的下一个
                                    const items = document.querySelectorAll('[class*="chapter"], [class*="video"], li');
                                    for (let i = 0; i < items.length; i++) {
                                        const item = items[i];
                                        // 检查是否有"完成"标记
                                        const completed = item.querySelector('[class*="complete"], [class*="done"], .finished');
                                        const playIcon = item.querySelector('[class*="playing"], .active');
                                        if (playIcon || item.className.includes('active')) {
                                            // 找下一个
                                            if (i + 1 < items.length) {
                                                const next = items[i + 1];
                                                const link = next.querySelector('a');
                                                if (link) return link.href;
                                            }
                                        }
                                    }
                                    return null;
                                }
                            ''')
                            
                            if next_link:
                                print(f"  [Next] Navigating to: {next_link[:50]}...")
                                await target_page.goto(next_link)
                                next_found = True
                                await asyncio.sleep(3)
                        except Exception as e:
                            print(f"  [Error] {e}")
                    
                    if not next_found:
                        print("  [!] No more videos found (course complete?)")
                        print(f"\n{'='*60}")
                        print(f"[DONE] Total videos completed: {videos_completed}")
                        print(f"[DONE] Total quizzes handled: {quiz_count}")
                        print("="*60)
                        break
                    
                    # 检查URL是否变化
                    if target_page.url != last_video_url:
                        print(f"  [OK] Moved to next video!")
                        last_video_url = target_page.url
                        # 设置新视频的速度和播放
                        await asyncio.sleep(2)
                        await target_page.evaluate('document.querySelector("video").playbackRate = 1.5')
                        await target_page.evaluate('document.querySelector("video").play()')
                        print("  [OK] Started playing new video at 1.5x")
                    
                    print("-"*60)
                    
            except Exception as e:
                print(f"\n[Error] {e}")
            
            # 安全退出：如果运行超过2小时
            # 暂时不限制
        
        await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n[Stopped by user]")
