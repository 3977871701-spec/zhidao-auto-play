"""
知到播放器 - 严格模式：必须看到打勾才切换
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

async def check_video_completed(page):
    """严格检查视频是否有打勾"""
    result = await page.evaluate("""
        () => {
            // 找所有视频项
            const items = document.querySelectorAll('li');
            let currentVideo = null;
            
            for (const item of items) {
                const text = item.innerText || '';
                // 匹配视频格式
                if (text.match(/^\\d+\\.\\d+/)) {
                    const className = item.className || '';
                    
                    // 检查是否是当前播放
                    const isCurrent = className.includes('current') || 
                                   className.includes('active') ||
                                   className.includes('playing');
                    
                    // 严格检查打勾：必须有明确的完成标记
                    // 方法1: className包含完成类
                    const hasCompleteClass = className.includes('finished') ||
                                          className.includes('completed') ||
                                          className.includes('done');
                    
                    // 方法2: 查找打勾图标元素
                    const checkIcon = item.querySelector('[class*="check"]');
                    const completeIcon = item.querySelector('[class*="complete"]');
                    const finishIcon = item.querySelector('[class*="finish"]');
                    const doneIcon = item.querySelector('[class*="done"]');
                    
                    // 方法3: 查找SVG图标（打勾通常是SVG）
                    const svgIcon = item.querySelector('svg');
                    
                    // 方法4: 检查进度条是否100%
                    const progressBar = item.querySelector('[role="progressbar"]');
                    let progress100 = false;
                    if (progressBar) {
                        const ariaValue = progressBar.getAttribute('aria-valuenow');
                        if (ariaValue && parseInt(ariaValue) >= 100) {
                            progress100 = true;
                        }
                    }
                    
                    const hasCheckmark = hasCompleteClass || checkIcon || completeIcon || 
                                       finishIcon || doneIcon || (svgIcon !== null);
                    
                    if (isCurrent) {
                        currentVideo = {
                            text: text.substring(0, 60),
                            isCurrent: true,
                            hasCheckmark: hasCheckmark,
                            progress100: progress100,
                            // 调试信息
                            className: className.substring(0, 50),
                            hasCompleteClass: hasCompleteClass,
                            hasCheckIcon: checkIcon !== null,
                            hasCompleteIcon: completeIcon !== null,
                            hasSvgIcon: svgIcon !== null
                        };
                        break;
                    }
                }
            }
            
            return JSON.stringify(currentVideo);
        }
    """)
    return result

async def main():
    print("="*60)
    print("知到播放器 - 严格模式")
    print("规则: 必须看到打勾才切换下一个视频")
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
        
        print("[OK] Connected")
        
        # 设置速度
        await target_page.evaluate('document.querySelectorAll("video")[0].playbackRate = 1.5')
        print("[OK] Speed set to 1.5x")
        
        print("\n[Monitor] Strict check for checkmark...")
        print("-"*60)
        
        videos_completed = 0
        quiz_count = 0
        
        while True:
            await asyncio.sleep(2)
            
            try:
                # 获取视频状态
                video_info = await target_page.evaluate("""
                    () => {
                        const vs = document.querySelectorAll('video');
                        if (vs.length > 0) {
                            return {
                                time: vs[0].currentTime,
                                duration: vs[0].duration,
                                paused: vs[0].paused
                            };
                        }
                        return null;
                    }
                """)
                
                if not video_info:
                    continue
                
                # 严格检查打勾状态
                import json
                current = json.loads(await check_video_completed(target_page))
                
                if not current:
                    continue
                
                progress = video_info['time'] / video_info['duration'] * 100 if video_info['duration'] > 0 else 0
                
                # 显示状态
                check_icon = "[V]" if current['hasCheckmark'] else "[ ]"
                print(f"> {current['text'][:30]:<30} {video_info['time']:.0f}s/{video_info['duration']:.0f}s ({progress:.0f}%) {check_icon}", end="\r")
                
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
                    print(f"\n[!] Quiz!")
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
                
                # 只有看到打勾才切换！
                if current['hasCheckmark']:
                    print(f"\n\n[OK] Checkmark detected! Video {videos_completed + 1} completed!")
                    videos_completed += 1
                    
                    await asyncio.sleep(1)
                    
                    # 找下一个视频
                    next_video = await target_page.evaluate("""
                        () => {
                            const items = document.querySelectorAll('li');
                            let foundCurrent = false;
                            
                            for (const item of items) {
                                const text = item.innerText || '';
                                if (text.match(/^\\d+\\.\\d+/)) {
                                    const className = item.className || '';
                                    
                                    if (foundCurrent) {
                                        // 点击下一个
                                        item.click();
                                        return text.substring(0, 40);
                                    }
                                    
                                    if (className.includes('current') || className.includes('active')) {
                                        foundCurrent = true;
                                    }
                                }
                            }
                            return null;
                        }
                    """)
                    
                    if next_video:
                        print(f"[Next] Switched to: {next_video}")
                        await asyncio.sleep(3)
                        await target_page.evaluate('document.querySelectorAll("video")[0].playbackRate = 1.5')
                    else:
                        print("[DONE] No more videos!")
                        break
                    
                    print("-"*60)
                else:
                    # 如果进度100%但还没打勾
                    if progress > 99:
                        print(f"\n[Wait] Progress 100% but no checkmark yet, waiting...")
                        # 等待打勾出现，最多等30秒
                        for _ in range(30):
                            await asyncio.sleep(1)
                            current2 = json.loads(await check_video_completed(target_page))
                            if current2 and current2['hasCheckmark']:
                                print("[OK] Checkmark appeared!")
                                break
                            print(".", end="", flush=True)
                        print()
            
            except Exception as e:
                print(f"\n[Error] {e}")
        
        print(f"\n\n[Summary] Videos: {videos_completed}, Quizzes: {quiz_count}")
        await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[Stopped]")
