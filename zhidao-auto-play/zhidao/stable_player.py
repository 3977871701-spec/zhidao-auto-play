"""
稳定的知到视频播放器 - 处理页面跳转
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

COURSE_ID = '495f5f58475d4859454a5858594d5b445f'

async def main():
    print("="*60)
    print("ZhiDao Stable Player - 处理页面跳转")
    print("="*60)
    
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        target_page = None
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url or 'user.zhihuishu' in page.url:
                    target_page = page
                    break
        
        if not target_page:
            print("[ERROR] 找不到视频页面!")
            await browser.close()
            return
        
        print(f"[OK] 当前页面: {target_page.url}")
        
        # 如果在账号页面，导航到课程
        if 'user.zhihuishu' in target_page.url:
            print("[REDIRECT] 检测到账号页面，导航回课程...")
            await target_page.goto(f'https://studyvideoh5.zhihuishu.com/stuStudy?recruitAndCourseId={COURSE_ID}')
            await asyncio.sleep(3)
            print(f"[OK] 已导航到: {target_page.url}")
        
        # 设置播放
        print("\n[Setup] 设置1.5倍速并播放...")
        try:
            await target_page.evaluate('document.querySelector("video").playbackRate = 1.5')
            await target_page.evaluate('document.querySelector("video").play()')
            print("[OK] 开始播放!")
        except Exception as e:
            print(f"[Error] {e}")
        
        print("\n[Monitor] 开始监控 (Ctrl+C停止)...")
        print("-"*60)
        
        videos_completed = 0
        quiz_count = 0
        redirect_count = 0
        
        while True:
            await asyncio.sleep(2)
            
            try:
                # 检查URL
                current_url = target_page.url
                
                # 如果跳转到账号页面，自动恢复
                if 'user.zhihuishu' in current_url:
                    redirect_count += 1
                    print(f"\n[!] 检测到跳转 #{redirect_count} -> 账号页面")
                    print("    导航回课程...")
                    await target_page.goto(f'https://studyvideoh5.zhihuishu.com/stuStudy?recruitAndCourseId={COURSE_ID}')
                    await asyncio.sleep(3)
                    await target_page.evaluate('document.querySelector("video").playbackRate = 1.5')
                    await target_page.evaluate('document.querySelector("video").play()')
                    print("    已恢复播放!")
                    continue
                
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
                
                if info and info['duration'] > 0:
                    progress = info['time']/info['duration']*100
                    status = ">" if not info['paused'] else "||"
                    print(f"{status} Video{videos_completed+1} | {info['time']:.0f}s/{info['duration']:.0f}s ({progress:.0f}%) | {info['speed']}x | Redirects:{redirect_count}", end="\r")
                    
                    # 如果暂停且未完成，尝试播放
                    if info['paused'] and info['time'] < info['duration'] * 0.85:
                        await target_page.evaluate('document.querySelector("video").play()')
                    
                    # 检查答题弹窗
                    has_quiz = await target_page.evaluate('''
                        () => {
                            const d = document.querySelector('.el-dialog__wrapper');
                            if (!d) return false;
                            const style = window.getComputedStyle(d);
                            if (style.display === 'none') return false;
                            const text = d.innerText || '';
                            return text.includes('题') && (text.includes('选') || text.includes('判断') || text.includes('填空'));
                        }
                    ''')
                    
                    if has_quiz:
                        print(f"\n[!] 答题弹窗 #{quiz_count+1}!")
                        quiz_count += 1
                        
                        # 自动答题
                        await target_page.evaluate('''
                            () => {
                                // 点击第一个选项
                                const opt = document.querySelector('.el-radio__input, .el-radio, [class*="option"]');
                                if (opt) opt.click();
                            }
                        ''')
                        await asyncio.sleep(0.3)
                        
                        # 提交
                        await target_page.evaluate('''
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
                        print("    已自动答题")
                    
                    # 视频完成
                    if info['time'] >= info['duration'] * 0.85:
                        videos_completed += 1
                        print(f"\n[OK] Video {videos_completed} 完成!")
                        
                        # 等待一下
                        await asyncio.sleep(2)
                        
                        # 尝试点击下一节
                        try:
                            buttons = await target_page.query_selector_all('button, a')
                            for btn in buttons:
                                try:
                                    text = await btn.inner_text()
                                    if '下一' in text and await btn.is_visible():
                                        await btn.click()
                                        print("    点击了'下一节'")
                                        await asyncio.sleep(3)
                                        break
                                except:
                                    pass
                        except:
                            pass
                        
                        # 重新设置播放
                        await target_page.evaluate('document.querySelector("video").playbackRate = 1.5')
                        await target_page.evaluate('document.querySelector("video").play()')
                        print("    开始播放下一个")
                        
                        print("-"*60)
                        
            except Exception as e:
                print(f"\n[Error] {e}")
        
        print(f"\n\n[Summary] Videos: {videos_completed}, Quizzes: {quiz_count}, Redirects: {redirect_count}")
        await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[Stopped]")
