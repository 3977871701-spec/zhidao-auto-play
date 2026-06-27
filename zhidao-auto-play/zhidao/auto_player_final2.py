"""
知到视频播放器 最终版 - 正确切换视频
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os
import json

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

async def get_video_status(page):
    """获取视频状态"""
    result = await page.evaluate("""
        () => {
            const vs = document.querySelectorAll('video');
            const videoInfo = vs.length > 0 ? {
                time: vs[0].currentTime,
                duration: vs[0].duration,
                speed: vs[0].playbackRate
            } : null;
            
            // 找到当前播放和下一个视频
            const items = document.querySelectorAll('li');
            let currentLi = -1;
            const videos = [];
            
            for (let i = 0; i < items.length; i++) {
                const item = items[i];
                const text = item.innerText || '';
                const match = text.match(/^(\\d+\\.\\d+)\\s*([^\\n]+)/);
                
                if (match) {
                    const className = item.className || '';
                    const isCurrent = className.includes('current') || className.includes('active');
                    const hasFinished = className.includes('finished') || className.includes('complete');
                    
                    videos.push({
                        liIndex: i,
                        chapter: match[1],
                        title: match[2].trim().substring(0, 40),
                        isCurrent: isCurrent,
                        hasFinished: hasFinished
                    });
                    
                    if (isCurrent) {
                        currentLi = i;
                    }
                }
            }
            
            return JSON.stringify({
                video: videoInfo,
                videos: videos,
                currentLi: currentLi
            });
        }
    """)
    return json.loads(result)

async def switch_to_next(page):
    """切换到下一个视频"""
    status = await get_video_status(page)
    
    videos = status.get('videos', [])
    currentLi = status.get('currentLi', -1)
    
    # 找到当前视频和下一个
    current_idx = -1
    for i, v in enumerate(videos):
        if v['isCurrent']:
            current_idx = i
            break
    
    if current_idx >= 0 and current_idx + 1 < len(videos):
        next_video = videos[current_idx + 1]
        
        # 获取所有li元素
        all_items = await page.query_selector_all('li')
        
        # 点击下一个
        await all_items[next_video['liIndex']].click()
        print(f"  [OK] 切换到: {next_video['chapter']} {next_video['title']}")
        
        await asyncio.sleep(3)
        
        # 设置速度
        await page.evaluate('document.querySelectorAll("video")[0].playbackRate = 1.5')
        await page.evaluate('document.querySelectorAll("video")[0].play()')
        
        return True
    
    return False

async def main():
    print("="*60)
    print("ZhiDao Auto Player - 最终版")
    print("规则: 有打勾才切换下一个视频")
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
        await target_page.evaluate('document.querySelectorAll("video")[0].playbackRate = 1.5')
        await target_page.evaluate('document.querySelectorAll("video")[0].play()')
        print("[OK] Playing at 1.5x")
        
        print("\n[Monitor] 监控中 (Ctrl+C停止)...")
        print("-"*60)
        
        videos_completed = 0
        quiz_count = 0
        
        while True:
            await asyncio.sleep(2)
            
            try:
                status = await get_video_status(target_page)
                video = status.get('video')
                videos = status.get('videos', [])
                
                if not video or not videos:
                    continue
                
                # 找到当前视频
                current_video = None
                for v in videos:
                    if v['isCurrent']:
                        current_video = v
                        break
                
                if not current_video:
                    continue
                
                progress = video['time'] / video['duration'] * 100
                check_mark = "[V]" if current_video['hasFinished'] else "[ ]"
                
                print(f"> {current_video['chapter']:<6} {current_video['title'][:20]:<20} {video['time']:.0f}s/{video['duration']:.0f}s ({progress:.0f}%) {check_mark}", end="\r")
                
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
                    
                    # 自动答题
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
                
                # 检查打勾状态
                if current_video['hasFinished']:
                    videos_completed += 1
                    print(f"\n\n[OK] Video {videos_completed} completed!")
                    
                    await asyncio.sleep(1)
                    
                    # 切换下一个
                    success = await switch_to_next(target_page)
                    
                    if not success:
                        print("[DONE] No more videos!")
                        break
                    
                    print("-"*60)
                
            except Exception as e:
                print(f"\n[Error] {e}")
        
        print(f"\n\n[Summary] Videos: {videos_completed}, Quizzes: {quiz_count}")
        await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[Stopped]")
