"""
持续监控答题弹窗并答题
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

async def monitor_and_answer(page):
    """监控并答题"""
    
    # 1. 查找弹窗内容
    quiz_info = await page.evaluate("""
        () => {
            // 查找所有可能的弹窗
            const results = [];
            
            // 方法1: el-dialog
            const elDialog = document.querySelector('.el-dialog__wrapper');
            if (elDialog) {
                const style = window.getComputedStyle(elDialog);
                if (style.display !== 'none') {
                    results.push({
                        type: 'el-dialog',
                        text: elDialog.innerText.substring(0, 1000)
                    });
                }
            }
            
            // 方法2: 直接查找包含"题"的可点击元素
            const allEls = document.querySelectorAll('*');
            const quizEls = [];
            for (const el of allEls) {
                const text = el.innerText || '';
                // 检查是否包含题目和选项关键词
                if (text.includes('题') && (text.includes('选') || text.includes('A') || text.includes('B') || text.includes('C') || text.includes('D'))) {
                    const rect = el.getBoundingClientRect();
                    // 只看可见且在视口内的
                    if (rect.width > 0 && rect.height > 0 && rect.top > 0 && rect.top < window.innerHeight) {
                        // 检查是否是弹窗类型
                        const pEl = el.parentElement;
                        if (pEl && (pEl.className.includes('dialog') || pEl.className.includes('modal') || pEl.className.includes('popup'))) {
                            quizEls.push({
                                text: el.innerText.substring(0, 200),
                                parentClass: pEl.className.substring(0, 50)
                            });
                        }
                    }
                }
            }
            
            return JSON.stringify({
                dialogs: results,
                quizElements: quizEls.slice(0, 3)
            });
        }
    """)
    
    return quiz_info

async def do_answer(page):
    """执行答题"""
    print("\n" + "="*50)
    print("[答题] 检测到答题弹窗，开始答题...")
    print("="*50)
    
    # 获取题目内容
    question = await page.evaluate("""
        () => {
            const dialog = document.querySelector('.el-dialog__wrapper');
            if (!dialog) return null;
            
            const style = window.getComputedStyle(dialog);
            if (style.display === 'none') return null;
            
            // 获取题目文本
            let questionText = '';
            const els = dialog.querySelectorAll('h1, h2, h3, h4, p, div');
            for (const el of els) {
                const text = el.innerText.trim();
                if (text.length > 10 && text.length < 300) {
                    questionText = text;
                    break;
                }
            }
            if (!questionText) {
                questionText = dialog.innerText.substring(0, 200);
            }
            
            // 获取选项
            const options = [];
            const items = dialog.querySelectorAll('li, .option-item, [class*="option"]');
            items.forEach(item => {
                const text = item.innerText.trim();
                if (text && text.length > 0 && text.length < 200) {
                    options.push(text.substring(0, 100));
                }
            });
            
            return JSON.stringify({
                question: questionText,
                options: options
            });
        }
    """)
    
    if question:
        import json
        data = json.loads(question)
        print(f"\n题目: {data.get('question', 'N/A')[:150]}")
        print(f"\n选项:")
        for i, opt in enumerate(data.get('options', [])[:4]):
            print(f"  {i+1}. {opt[:60]}")
    
    # 点击选项
    print("\n[操作] 点击选项...")
    clicked = await page.evaluate("""
        () => {
            const dialog = document.querySelector('.el-dialog__wrapper');
            if (!dialog) return 'no dialog';
            
            // 点击第一个选项
            const firstOpt = dialog.querySelector('li:first-child, .option-item:first-child, [class*="option"]:first-child');
            if (firstOpt) {
                firstOpt.click();
                return 'clicked first option';
            }
            
            // 点击单选框
            const radio = dialog.querySelector('input[type="radio"]');
            if (radio) {
                radio.click();
                return 'clicked radio';
            }
            
            // 点击label
            const label = dialog.querySelector('label');
            if (label) {
                label.click();
                return 'clicked label';
            }
            
            return 'no option clicked';
        }
    """)
    print(f"  {clicked}")
    
    await asyncio.sleep(0.3)
    
    # 点击提交
    print("[操作] 点击提交...")
    submitted = await page.evaluate("""
        () => {
            const dialog = document.querySelector('.el-dialog__wrapper');
            if (!dialog) return 'no dialog';
            
            const btns = dialog.querySelectorAll('button');
            for (const btn of btns) {
                const text = btn.innerText.trim();
                if (text.includes('提交') || text.includes('确定') || text.includes('确认')) {
                    btn.click();
                    return 'clicked: ' + text;
                }
            }
            
            // 全局查找
            const allBtns = document.querySelectorAll('button');
            for (const btn of allBtns) {
                const text = btn.innerText.trim();
                if (text.includes('提交') || text.includes('确定')) {
                    btn.click();
                    return 'global clicked: ' + text;
                }
            }
            
            return 'no submit';
        }
    """)
    print(f"  {submitted}")
    
    print("="*50)
    return True

async def main():
    print("="*60)
    print("答题监控器 - 每秒检查一次答题弹窗")
    print("="*60)
    
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    quiz_count = 0
                    last_quiz_state = False
                    
                    while True:
                        await asyncio.sleep(1)
                        
                        try:
                            # 检查视频状态
                            info = await page.evaluate("""
                                () => {
                                    const vs = document.querySelectorAll('video');
                                    if (vs.length > 0) {
                                        return {
                                            time: vs[0].currentTime,
                                            duration: vs[0].duration
                                        };
                                    }
                                    return null;
                                }
                            """)
                            
                            if info:
                                print(f"\r[{info['time']:.0f}s/{info['duration']:.0f}s] ", end="", flush=True)
                            
                            # 检查是否有答题弹窗
                            quiz_info = await monitor_and_answer(page)
                            import json
                            data = json.loads(quiz_info)
                            
                            # 判断是否有答题弹窗
                            has_quiz = False
                            
                            # 检查el-dialog
                            for d in data.get('dialogs', []):
                                text = d.get('text', '')
                                if '题' in text and ('选' in text or 'A' in text or 'B' in text):
                                    has_quiz = True
                                    break
                            
                            # 检测状态变化
                            if has_quiz and not last_quiz_state:
                                last_quiz_state = True
                                quiz_count += 1
                                print(f"\n\n[!] 检测到答题弹窗 #{quiz_count}!")
                                await do_answer(page)
                            elif not has_quiz:
                                last_quiz_state = False
                                
                        except Exception as e:
                            print(f"\n[Error] {e}")
            
            await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[Stopped]")
