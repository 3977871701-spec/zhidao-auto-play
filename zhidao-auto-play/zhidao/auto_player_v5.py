"""
知到视频播放器 v5 - 等待打勾完成才切换
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os
import json

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

async def get_current_video_status(page):
    """获取当前视频状态和打勾状态"""
    result = await page.evaluate("""
        () => {
            // 获取视频状态
            const vs = document.querySelectorAll('video');
            const videoInfo = vs.length > 0 ? {
                time: vs[0].currentTime,
                duration: vs[0].duration,
                speed: vs[0].playbackRate,
                paused: vs[0].paused
            } : null;
            
            // 查找当前播放的视频项
            let currentVideo = null;
            const items = document.querySelectorAll('li');
            
            items.forEach((item, index) => {
                const text = item.innerText || '';
                const className = item.className || '';
                
                if (text.match(/^\\d+\\.\\d+/)) {
                    const isPlaying = className.includes('current') ||
                                   className.includes('active');
                    
                    if (isPlaying) {
                        // 检查打勾
                        const hasCheck = className.includes('check') || 
                                       className.includes('complete') ||
                                       className.includes('finished') ||
                                       className.includes('done') ||
                                       item.querySelector('[class*="check"]') !== null ||
                                       item.querySelector('[class*="complete"]') !== null;
                        
                        currentVideo = {
                            index: index,
                            text: text.substring(0, 60),
                            hasCheck: hasCheck,
                            className: className
                        };
                    }
                }
            });
            
            // 找到下一个视频索引
            let nextIndex = -1;
            if (currentVideo) {
                nextIndex = currentVideo.index + 1;
            }
            
            return JSON.stringify({
                video: videoInfo,
                current: currentVideo,
                nextIndex: nextIndex
            });
        }
    """)
    return json.loads(result)

async def main():
    print("="*60)
    print("ZhiDao Player v5 - 等待打勾完成切换")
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
        
        print("\n[Monitor] 监控打勾状态...")
        print("规则: 视频有打勾后才切换下一个")
        print("-"*60)
        
        videos_completed = 0
        quiz_count = 0
        waiting_for_check = False
        
        while True:
            await asyncio.sleep(2)
            
            try:
                # 获取状态
                status = await get_current_video_status(target_page)
                
                video = status.get('video')
                current = status.get('current')
                
                if not video or not current:
                    continue
                
                progress = video['time'] / video['duration'] * 100
                status_icon = ">" if not video['paused'] else "||"
                check_icon = "[V]" if current['hasCheck'] else "[ ]"
                
                print(f"{status_icon} {current['text'][:25]:<25} {video['time']:.0f}s/{video['duration']:.0f}s ({progress:.0f}%) {check_icon}", end="\r")
                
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
                    print(f"\n[!] Quiz #{quiz_count+1}!")
                    quiz_count += 1
                    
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
                
                # 检查是否有打勾
                if current['hasCheck']:
                    if not waiting_for_check:
                        waiting_for_check = True
                    
                    # 有打勾，切换下一个
                    videos_completed += 1
                    print(f"\n\n[OK] Video {videos_completed} completed! [V]")
                    
                    await asyncio.sleep(1)
                    
                    # 点击下一个视频
                    next_idx = status.get('nextIndex', -1)
                    if next_idx >= 0:
                        videos = await target_page.query_selector_all('li')
                        if next_idx < len(videos):
                            print(f"[Next] Clicking next video...")
                            await videos[next_idx].click()
                            await asyncio.sleep(3)
                            
                            # 设置新视频速度
                            await target_page.evaluate('document.querySelectorAll("video")[0].playbackRate = 1.5')
                            await target_page.evaluate('document.querySelectorAll("video")[0].play()')
                            waiting_for_check = False
                            print("[OK] Started new video at 1.5x")
                    else:
                        print("[DONE] No more videos!")
                        break
                    
                    print("-"*60)
                else:
                    # 没有打勾，继续播放
                    if video['paused']:
                        await target_page.evaluate('document.querySelector("video").play()')
                    
                    # 如果进度超过95%但还没打勾，继续等待
                    if progress > 95 and not waiting_for_check:
                        print(f"\n[Wait] Progress {progress:.0f}% but no checkmark yet, waiting...")
                        waiting_for_check = True
                    elif progress > 99 and not current['hasCheck']:
                        # 强制等待更久
                        print(f"\n[Wait] Almost done ({progress:.0f}%) but still no checkmark...")
                
            except Exception as e:
                print(f"\n[Error] {e}")
        
        print(f"\n\n[Summary] Videos completed: {videos_completed}, Quizzes: {quiz_count}")
        await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[Stopped]")
