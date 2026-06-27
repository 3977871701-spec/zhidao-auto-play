"""
等待并处理答题弹窗
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

async def try_answer(page):
    """尝试答题"""
    print("\n" + "="*50)
    print("[QUIZ] 答题弹窗检测到！尝试自动答题...")
    print("="*50)
    
    # 获取弹窗内容
    content = await page.evaluate('''
        () => {
            // 获取所有弹窗内容
            const results = [];
            
            // 方法1: el-dialog
            const dialogs = document.querySelectorAll('.el-dialog__wrapper');
            for (const d of dialogs) {
                const style = window.getComputedStyle(d);
                if (style.display !== 'none') {
                    results.push({
                        type: 'el-dialog',
                        html: d.innerHTML.substring(0, 2000),
                        text: d.innerText.substring(0, 500)
                    });
                }
            }
            
            // 方法2: 直接找题目相关元素
            const quizArea = document.querySelector('.quiz, .question, [class*="quiz"], [class*="question"]');
            if (quizArea) {
                results.push({
                    type: 'quiz-area',
                    html: quizArea.innerHTML.substring(0, 2000),
                    text: quizArea.innerText.substring(0, 500)
                });
            }
            
            return JSON.stringify(results);
        }
    ''')
    
    print(f"[Content] {content[:500]}")
    
    # 查找并点击选项
    print("\n[Action] 尝试点击选项...")
    
    # 尝试各种选择器
    selectors = [
        # 智慧职教可能的选择器
        '.el-radio__input',
        '.el-radio',
        '.el-checkbox__input', 
        '.el-checkbox',
        '[class*="option"]',
        '[class*="choice"]',
        '.topic-option',
        '.answer-option',
        'li.option',
        '.quiz-option'
    ]
    
    clicked = False
    for sel in selectors:
        try:
            elements = await page.query_selector_all(sel)
            for el in elements:
                if await el.is_visible():
                    try:
                        await el.click()
                        txt = await el.inner_text()
                        print(f"[Click] {sel} -> {txt[:30]}")
                        clicked = True
                        await asyncio.sleep(0.3)
                        break
                    except:
                        pass
        except:
            pass
        if clicked:
            break
    
    if not clicked:
        # 直接用JS点击
        clicked = await page.evaluate('''
            () => {
                // 尝试点击任何单选框或多选框
                const inputs = document.querySelectorAll('input[type="radio"], input[type="checkbox"]');
                for (const inp of inputs) {
                    if (inp.offsetParent !== null) {
                        inp.click();
                        return inp.closest('label, span, div')?.innerText || 'clicked';
                    }
                }
                
                // 尝试点击选项文字
                const options = document.querySelectorAll('.option, .choice, [class*="option"]');
                for (const opt of options) {
                    if (opt.offsetParent !== null && opt.innerText.trim()) {
                        opt.click();
                        return opt.innerText.trim().substring(0, 30);
                    }
                }
                
                return null;
            }
        ''')
        if clicked:
            print(f"[JS Click] {clicked}")
    
    # 找提交按钮
    await asyncio.sleep(0.3)
    print("\n[Action] 查找提交按钮...")
    
    submitted = await page.evaluate('''
        () => {
            const btns = document.querySelectorAll('button, a');
            for (const btn of btns) {
                const t = btn.innerText.trim();
                if (t.includes('提交') || t.includes('确定') || t.includes('确认')) {
                    if (btn.offsetParent !== null) {
                        btn.click();
                        return t;
                    }
                }
            }
            return null;
        }
    ''')
    
    if submitted:
        print(f"[Submit] 点击了: {submitted}")
    else:
        print("[Submit] 未找到提交按钮")
    
    print("="*50 + "\n")
    return True

async def main():
    print("="*60)
    print("等待答题弹窗 - 每2秒检查一次")
    print("按 Ctrl+C 停止")
    print("="*60)
    
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    print(f"\n监控页面: {page.url[:50]}...")
                    
                    quiz_count = 0
                    last_dialog_state = False
                    
                    while True:
                        await asyncio.sleep(2)
                        
                        try:
                            # 检查视频状态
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
                            
                            if info:
                                progress = info['time']/info['duration']*100 if info['duration'] > 0 else 0
                                print(f"\r[{info['time']:.0f}s/{info['duration']:.0f}s ({progress:.0f}%)] ", end="", flush=True)
                            
                            # 检查弹窗状态
                            dialog_visible = await page.evaluate('''
                                () => {
                                    const d = document.querySelector('.el-dialog__wrapper');
                                    if (!d) return false;
                                    const style = window.getComputedStyle(d);
                                    return style.display !== 'none' && style.visibility !== 'hidden';
                                }
                            ''')
                            
                            # 检查是否有题目内容
                            has_quiz = await page.evaluate('''
                                () => {
                                    const d = document.querySelector('.el-dialog__wrapper');
                                    if (!d) return false;
                                    const style = window.getComputedStyle(d);
                                    if (style.display === 'none') return false;
                                    const text = d.innerText || '';
                                    // 判断是否是答题弹窗
                                    return text.includes('题') && (
                                        text.includes('选') || 
                                        text.includes('判断') ||
                                        text.includes('填空')
                                    );
                                }
                            ''')
                            
                            if has_quiz and not last_dialog_state:
                                last_dialog_state = True
                                quiz_count += 1
                                print(f"\n\n[!] 检测到答题弹窗 #{quiz_count}!")
                                await try_answer(page)
                            elif not has_quiz:
                                last_dialog_state = False
                                
                        except Exception as e:
                            print(f"\n[Error] {e}")
                    
        await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n[Stopped]")
