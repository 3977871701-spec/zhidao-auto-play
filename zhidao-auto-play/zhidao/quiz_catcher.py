"""
答题弹窗检测 - 捕获题目内容
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

async def capture_quiz(page):
    """捕获答题弹窗内容"""
    print("\n" + "="*60)
    print("[!] 答题弹窗检测到！")
    print("="*60)
    
    # 获取弹窗内容
    quiz_content = await page.evaluate('''
        () => {
            const d = document.querySelector(".el-dialog__wrapper");
            if (!d) return null;
            
            return {
                // 获取题目文字
                question: (() => {
                    const els = d.querySelectorAll("*");
                    for (const el of els) {
                        const text = el.innerText || "";
                        if (text.includes("题") && text.length > 10 && text.length < 500) {
                            return text.substring(0, 300);
                        }
                    }
                    return d.innerText.substring(0, 300);
                })(),
                
                // 获取所有选项
                options: Array.from(d.querySelectorAll("li, .option, [class*='option'], .answer"))
                    .filter(el => el.offsetParent !== null)
                    .map(el => el.innerText.trim())
                    .filter(t => t.length > 0 && t.length < 100)
                    .slice(0, 10)
            };
        }
    ''')
    
    if quiz_content:
        print("\n[题目内容]:")
        print(quiz_content.get('question', 'N/A'))
        
        print("\n[选项]:")
        for i, opt in enumerate(quiz_content.get('options', [])):
            print(f"  {i+1}. {opt}")
        
        # 截图
        await page.screenshot(path='D:\\zhidao-auto-play\\zhidao\\quiz_capture.png')
        print("\n[截图已保存: quiz_capture.png]")
    
    print("="*60)
    return quiz_content

async def try_smart_answer(page, quiz_content):
    """尝试智能答题"""
    if not quiz_content:
        return False
    
    options = quiz_content.get('options', [])
    if not options:
        return False
    
    # 这里可以实现一些简单的逻辑
    # 比如：选择最短的选项（有时正确）
    # 或者根据关键词判断
    
    # 暂时还是选择第一个，但标记为待确认
    print("\n[自动答题] 暂时选择第一个选项（待确认）")
    
    # 点击第一个选项
    await page.evaluate('''
        () => {
            const d = document.querySelector(".el-dialog__wrapper");
            if (!d) return;
            
            // 尝试点击第一个单选/多选选项
            const inputs = d.querySelectorAll('input[type="radio"], input[type="checkbox"]');
            if (inputs.length > 0) {
                inputs[0].click();
                return;
            }
            
            // 尝试点击选项容器
            const opts = d.querySelectorAll("li, .option, [class*='option']");
            for (const opt of opts) {
                if (opt.offsetParent !== null && opt.innerText.trim()) {
                    opt.click();
                    break;
                }
            }
        }
    ''')
    
    await asyncio.sleep(0.3)
    
    # 点击提交
    await page.evaluate('''
        () => {
            const d = document.querySelector(".el-dialog__wrapper");
            if (!d) return;
            
            const btns = d.querySelectorAll("button");
            for (const btn of btns) {
                const t = btn.innerText.trim();
                if (t.includes("提交") || t.includes("确定") || t.includes("确认")) {
                    btn.click();
                    return;
                }
            }
            
            // 尝试整个页面的提交按钮
            const allBtns = document.querySelectorAll("button");
            for (const btn of allBtns) {
                const t = btn.innerText.trim();
                if (t.includes("提交") || t.includes("确定")) {
                    btn.click();
                    return;
                }
            }
        }
    ''')
    
    print("[完成] 已提交答案（需要确认是否正确）")
    return True

async def main():
    print("="*60)
    print("答题弹窗检测器")
    print("检测到答题时会截图并显示题目内容")
    print("按 Ctrl+C 停止")
    print("="*60)
    
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    print(f"\n[监控] {page.url[:50]}...")
                    
                    quiz_count = 0
                    last_dialog_state = False
                    
                    while True:
                        await asyncio.sleep(1)
                        
                        try:
                            # 视频状态
                            info = await page.evaluate('''
                                () => {
                                    const v = document.querySelector("video");
                                    if (!v) return null;
                                    return {
                                        time: v.currentTime,
                                        duration: v.duration,
                                        paused: v.paused
                                    };
                                }
                            ''')
                            
                            if info and info['duration'] > 0:
                                print(f"\r[{info['time']:.0f}s/{info['duration']:.0f}s] ", end="", flush=True)
                            
                            # 检测弹窗
                            dialog_visible = await page.evaluate('''
                                () => {
                                    const d = document.querySelector(".el-dialog__wrapper");
                                    if (!d) return false;
                                    const style = window.getComputedStyle(d);
                                    return style.display !== "none" && style.visibility !== "hidden";
                                }
                            ''')
                            
                            # 检测是否是答题弹窗
                            is_quiz = await page.evaluate('''
                                () => {
                                    const d = document.querySelector(".el-dialog__wrapper");
                                    if (!d) return false;
                                    const style = window.getComputedStyle(d);
                                    if (style.display === "none") return false;
                                    const text = d.innerText || "";
                                    return text.includes("题") && (
                                        text.includes("选") || 
                                        text.includes("判断") ||
                                        text.includes("填空") ||
                                        text.includes("答题")
                                    );
                                }
                            ''')
                            
                            if is_quiz and not last_dialog_state:
                                last_dialog_state = True
                                quiz_count += 1
                                print(f"\n\n[!] 检测到答题弹窗 #{quiz_count}!")
                                
                                # 捕获内容
                                quiz_content = await capture_quiz(page)
                                
                                # 尝试自动答题
                                await try_smart_answer(page, quiz_content)
                                
                                print(f"\n请告诉我题目和正确答案，我会记住！")
                                
                            elif not is_quiz:
                                last_dialog_state = False
                                
                        except Exception as e:
                            print(f"\n[Error] {e}")
        
        await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[Stopped]")
