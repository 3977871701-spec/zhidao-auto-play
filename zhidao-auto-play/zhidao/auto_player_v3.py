"""
知到视频播放器 v3 - 自动切换视频
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

COURSE_ID = '495f5f58475d4859454a5858594d5b445f'

async def find_and_click_next(page):
    """查找并点击下一个视频"""
    try:
        # 查找当前播放的视频项
        result = await page.evaluate('''
            () => {
                const items = document.querySelectorAll("li");
                for (let i = 0; i < items.length; i++) {
                    const item = items[i];
                    // 检查是否高亮/正在播放
                    const isActive = item.classList.contains("active") ||
                                   item.getAttribute("class").includes("playing") ||
                                   item.getAttribute("class").includes("current");
                    
                    if (isActive) {
                        // 找到下一个
                        const next = items[i + 1];
                        if (next) {
                            // 模拟点击
                            const clickEvent = new MouseEvent("click", {
                                bubbles: true,
                                cancelable: true,
                                view: window
                            });
                            next.dispatchEvent(clickEvent);
                            return {found: true, index: i + 1, text: next.innerText.substring(0, 30)};
                        }
                    }
                }
                
                // 如果没找到高亮项，尝试直接点击下一个可见的未完成视频
                for (let i = 0; i < items.length; i++) {
                    const item = items[i];
                    const rect = item.getBoundingClientRect();
                    // 跳过不可见或已完成的项目
                    if (rect.top < 100 || rect.top > 600) continue;
                    if (item.classList.contains("completed") || item.getAttribute("class").includes("finished")) continue;
                    
                    // 点击它
                    item.click();
                    return {found: true, index: i, text: item.innerText.substring(0, 30)};
                }
                
                return {found: false};
            }
        ''')
        return result
    except Exception as e:
        return {"found": False, "error": str(e)}

async def main():
    print("="*60)
    print("ZhiDao Player v3 - Auto Switch")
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
        
        print(f"[OK] Connected to video page")
        
        # 播放
        await target_page.evaluate('document.querySelector("video").playbackRate = 1.5')
        await target_page.evaluate('document.querySelector("video").play()')
        print("[OK] Playing at 1.5x")
        
        print("\n[Monitor] Monitoring (Ctrl+C to stop)...")
        print("-"*60)
        
        videos_completed = 0
        quiz_count = 0
        last_time = 0
        
        while True:
            await asyncio.sleep(2)
            
            try:
                # 获取视频状态
                info = await target_page.evaluate('''
                    () => {
                        const v = document.querySelector("video");
                        if (!v) return null;
                        return {
                            time: v.currentTime,
                            duration: v.duration,
                            paused: v.paused,
                            speed: v.playbackRate
                        };
                    }
                ''')
                
                if not info or info['duration'] == 0:
                    continue
                
                progress = info['time'] / info['duration'] * 100
                status = ">" if not info['paused'] else "||"
                
                print(f"{status} Video{videos_completed+1} | {info['time']:.0f}s/{info['duration']:.0f}s ({progress:.0f}%) | {info['speed']}x", end="\r")
                
                # 如果暂停，尝试播放
                if info['paused'] and info['time'] < info['duration'] * 0.9:
                    await target_page.evaluate('document.querySelector("video").play()')
                
                # 检测答题弹窗
                has_quiz = await target_page.evaluate('''
                    () => {
                        const d = document.querySelector(".el-dialog__wrapper");
                        if (!d) return false;
                        const style = window.getComputedStyle(d);
                        if (style.display === "none") return false;
                        const text = d.innerText || "";
                        return text.includes("题") && (text.includes("选") || text.includes("判断") || text.includes("填空"));
                    }
                ''')
                
                if has_quiz:
                    print(f"\n[!] Quiz #{quiz_count+1} detected!")
                    quiz_count += 1
                    
                    # 自动答题 - 点击第一个选项
                    await target_page.evaluate('''
                        () => {
                            // 点击单选框
                            const opt = document.querySelector(".el-radio__input, .el-radio, [class*='option']");
                            if (opt) opt.click();
                        }
                    ''')
                    await asyncio.sleep(0.3)
                    
                    # 点击提交
                    await target_page.evaluate('''
                        () => {
                            const btns = document.querySelectorAll("button");
                            for (const btn of btns) {
                                if (btn.innerText.includes("提交") || btn.innerText.includes("确定")) {
                                    btn.click();
                                    break;
                                }
                            }
                        }
                    ''')
                    print("    [OK] Auto-answered")
                
                # 检测视频是否完成 (90%以上)
                if info['time'] >= info['duration'] * 0.9 and info['time'] > last_time:
                    videos_completed += 1
                    print(f"\n\n[OK] Video {videos_completed} completed!")
                    last_time = info['time']
                    
                    # 等待加载
                    await asyncio.sleep(2)
                    
                    # 尝试切换下一个视频
                    print("[Next] Looking for next video...")
                    next_result = await find_and_click_next(target_page)
                    
                    if next_result and next_result.get('found'):
                        print(f"    [OK] Clicked: {next_result.get('text')}")
                        await asyncio.sleep(3)
                        
                        # 检查是否切换成功
                        new_info = await target_page.evaluate('''
                            () => {
                                const v = document.querySelector("video");
                                return v ? {time: v.currentTime, duration: v.duration} : null;
                            }
                        ''')
                        
                        if new_info and new_info['duration'] > 0:
                            print(f"    [OK] New video: {new_info['duration']}s")
                            # 设置速度
                            await target_page.evaluate('document.querySelector("video").playbackRate = 1.5')
                            await target_page.evaluate('document.querySelector("video").play()')
                            last_time = 0  # 重置
                        else:
                            print("    [!] Failed to switch video")
                    else:
                        print("    [!] No next video found")
                    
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
