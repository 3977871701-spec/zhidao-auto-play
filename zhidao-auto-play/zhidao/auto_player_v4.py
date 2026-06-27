"""
知到视频播放器 v4 - 自动切换下一个视频
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

async def find_current_and_next(page):
    """找到当前播放的视频和下一个视频"""
    videos = await page.query_selector_all('li')
    
    current_idx = -1
    video_items = []
    
    for i, li in enumerate(videos):
        try:
            text = await li.inner_text()
            if text and len(text) > 5 and text[0].isdigit():
                class_name = await li.get_attribute('class') or ''
                is_active = 'current' in class_name or 'active' in class_name
                
                video_items.append({
                    'index': i,
                    'text': text[:60],
                    'is_active': is_active
                })
                
                if is_active:
                    current_idx = i
        except:
            pass
    
    # 找到下一个视频
    if current_idx >= 0 and current_idx + 1 < len(videos):
        return {
            'current': video_items[[v['index'] for v in video_items].index(current_idx)] if current_idx in [v['index'] for v in video_items] else None,
            'current_idx': current_idx,
            'next_idx': current_idx + 1,
            'videos': video_items
        }
    
    return {'current': None, 'current_idx': -1, 'next_idx': -1, 'videos': video_items}

async def click_next_video(page, next_idx):
    """点击下一个视频"""
    videos = await page.query_selector_all('li')
    if next_idx < len(videos):
        await videos[next_idx].click()
        return True
    return False

async def main():
    print("="*60)
    print("ZhiDao Player v4 - Auto Switch Next Video")
    print("="*60)
    
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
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
        
        print("[OK] Connected to video page")
        
        # 设置初始速度
        await target_page.evaluate('document.querySelector("video").playbackRate = 1.5')
        await target_page.evaluate('document.querySelector("video").play()')
        print("[OK] Playing at 1.5x")
        
        print("\n[Monitor] Monitoring (Ctrl+C to stop)...")
        print("-"*60)
        
        videos_completed = 0
        quiz_count = 0
        last_duration = 0
        
        while True:
            await asyncio.sleep(2)
            
            try:
                # 获取视频状态
                info = await target_page.evaluate("""
                    () => {
                        const vs = document.querySelectorAll('video');
                        if (vs.length > 0) {
                            const v = vs[0];
                            return {
                                time: v.currentTime,
                                duration: v.duration,
                                speed: v.playbackRate,
                                paused: v.paused
                            };
                        }
                        return null;
                    }
                """)
                
                if not info or info['duration'] == 0:
                    continue
                
                progress = info['time'] / info['duration'] * 100
                status = ">" if not info['paused'] else "||"
                
                print(f"{status} Video{videos_completed+1} | {info['time']:.0f}s/{info['duration']:.0f}s ({progress:.0f}%) | {info['speed']}x", end="\r")
                
                # 检测答题弹窗
                has_quiz = await target_page.evaluate("""
                    () => {
                        const d = document.querySelector('.el-dialog__wrapper');
                        if (!d) return false;
                        const style = window.getComputedStyle(d);
                        if (style.display === 'none') return false;
                        const text = d.innerText || '';
                        return text.includes('题') && (text.includes('选') || text.includes('判断'));
                    }
                """)
                
                if has_quiz:
                    print(f"\n[!] Quiz #{quiz_count+1} detected!")
                    quiz_count += 1
                    
                    # 自动答题 - 选择第一个
                    await target_page.evaluate("""
                        () => {
                            const d = document.querySelector('.el-dialog__wrapper');
                            if (!d) return;
                            const opt = d.querySelector('.el-radio__input, .el-radio, [class*="option"]');
                            if (opt) opt.click();
                        }
                    """)
                    await asyncio.sleep(0.3)
                    
                    await target_page.evaluate("""
                        () => {
                            const d = document.querySelector('.el-dialog__wrapper');
                            if (!d) return;
                            const btns = d.querySelectorAll('button');
                            for (const btn of btns) {
                                if (btn.innerText.includes('提交') || btn.innerText.includes('确定')) {
                                    btn.click();
                                    break;
                                }
                            }
                        }
                    """)
                    print("    [OK] Auto-answered")
                
                # 检测视频是否完成 (90%以上)
                if info['time'] >= info['duration'] * 0.9 and info['duration'] != last_duration:
                    videos_completed += 1
                    last_duration = info['duration']
                    print(f"\n\n[OK] Video {videos_completed} completed!")
                    
                    await asyncio.sleep(2)
                    
                    # 找到当前和下一个视频
                    print("[Next] Finding next video...")
                    result = await find_current_and_next(target_page)
                    
                    if result['next_idx'] >= 0:
                        print(f"    Current: {result['current']['text'][:30] if result['current'] else 'N/A'}")
                        
                        # 点击下一个
                        clicked = await click_next_video(target_page, result['next_idx'])
                        if clicked:
                            print(f"    Clicked next video (index {result['next_idx']})")
                            await asyncio.sleep(3)
                            
                            # 设置新视频速度
                            await target_page.evaluate('document.querySelectorAll("video")[0].playbackRate = 1.5')
                            await target_page.evaluate('document.querySelectorAll("video")[0].play()')
                            last_duration = 0  # 重置
                            print("    [OK] Playing new video at 1.5x")
                        else:
                            print("    [!] Failed to click next video")
                    else:
                        print("    [!] No more videos")
                        print(f"\n[DONE] All videos completed: {videos_completed}")
                        break
                    
                    print("-"*60)
                    
            except Exception as e:
                print(f"\n[Error] {e}")
        
        await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[Stopped]")
