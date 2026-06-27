"""
答题弹窗处理 - 完善版
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os
import json

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

async def capture_and_answer(page):
    """捕获答题内容并尝试智能答题"""
    print("\n" + "="*60)
    print("[!] 检测到答题弹窗！")
    print("="*60)
    
    # 获取答题内容
    quiz_data = await page.evaluate("""
        () => {
            // 找到答题弹窗
            const dialog = document.querySelector('.el-dialog__wrapper, .el-dialog, [role="dialog"]');
            if (!dialog) return null;
            
            const style = window.getComputedStyle(dialog);
            if (style.display === 'none') return null;
            
            // 获取题目文字
            let question = '';
            const questionEls = dialog.querySelectorAll('h1, h2, h3, h4, p, [class*="question"], [class*="title"]');
            for (const el of questionEls) {
                const text = el.innerText.trim();
                if (text.length > 5 && text.length < 500) {
                    question = text;
                    break;
                }
            }
            
            // 如果没找到，尝试获取所有文字
            if (!question) {
                const text = dialog.innerText;
                // 提取题目部分（通常在选项之前）
                const match = text.match(/(.{10,200}?)[\s\S]{0,50}(A|B|C|D|正确|错误|选择|判断)/);
                if (match) {
                    question = match[1].substring(0, 200);
                } else {
                    question = text.substring(0, 200);
                }
            }
            
            // 获取选项
            const options = [];
            
            // 方法1: 查找所有可能包含选项的元素
            const allEls = dialog.querySelectorAll('*');
            for (const el of allEls) {
                const text = el.innerText.trim();
                // 选项格式: "A. xxx" 或 "A xxx" 或 "① xxx"
                if (text.match(/^[A-D][.、：:]\s*.{3,100}/) || 
                    text.match(/^[①②③④]\s*.{3,100}/) ||
                    text.match(/^选项[一二三四]\s*.{3,50}/)) {
                    if (!options.includes(text)) {
                        options.push(text);
                    }
                }
            }
            
            // 方法2: 查找列表项
            const items = dialog.querySelectorAll('li, .option-item, [class*="option"]');
            for (const item of items) {
                const text = item.innerText.trim();
                if (text && text.length > 2 && text.length < 200) {
                    // 检查是否已经选中了
                    const isSelected = item.classList.contains('active') ||
                                       item.classList.contains('selected') ||
                                       item.querySelector('input')?.checked;
                    
                    options.push({text: text, selected: isSelected});
                }
            }
            
            // 方法3: 查找单选/多选按钮
            const radios = dialog.querySelectorAll('input[type="radio"], input[type="checkbox"]');
            for (let i = 0; i < radios.length; i++) {
                const radio = radios[i];
                const label = radio.closest('label');
                const text = label ? label.innerText.trim() : `选项 ${String.fromCharCode(65 + i)}`;
                if (text && text.length > 0) {
                    options.push({
                        text: text,
                        selected: radio.checked,
                        value: radio.value
                    });
                }
            }
            
            // 获取提交按钮
            let submitBtn = null;
            const btns = dialog.querySelectorAll('button');
            for (const btn of btns) {
                const text = btn.innerText.trim();
                if (text.includes('提交') || text.includes('确定') || text.includes('确认')) {
                    submitBtn = text;
                    break;
                }
            }
            
            return JSON.stringify({
                question: question,
                options: options,
                submitBtn: submitBtn,
                dialogClass: dialog.className.substring(0, 30)
            });
        }
    """)
    
    if not quiz_data:
        print("[!] 无法获取答题内容")
        return False
    
    import json
    data = json.loads(quiz_data)
    
    print(f"\n[题目]: {data.get('question', 'N/A')[:200]}")
    
    print(f"\n[选项]:")
    options = data.get('options', [])
    if isinstance(options, list) and len(options) > 0:
        if isinstance(options[0], dict):
            for i, opt in enumerate(options[:5]):
                sel = "[X]" if opt.get('selected') else "[ ]"
                print(f"  {i+1}. {sel} {opt.get('text', '')[:60]}")
        else:
            for i, opt in enumerate(options[:5]):
                print(f"  {i+1}. {str(opt)[:60]}")
    else:
        print("  (未找到选项)")
    
    print(f"\n[提交按钮]: {data.get('submitBtn', 'N/A')}")
    
    # 智能答题逻辑
    print("\n[自动答题中...]")
    
    # 点击选项
    clicked = await page.evaluate("""
        () => {
            const dialog = document.querySelector('.el-dialog__wrapper, .el-dialog, [role="dialog"]');
            if (!dialog) return false;
            
            // 方法1: 点击第一个单选框
            const radio = dialog.querySelector('input[type="radio"]');
            if (radio) {
                radio.click();
                return 'clicked radio';
            }
            
            // 方法2: 点击选项容器
            const optionEl = dialog.querySelector('.el-radio, .el-checkbox, [class*="option"]');
            if (optionEl) {
                optionEl.click();
                return 'clicked option: ' + optionEl.innerText.substring(0, 30);
            }
            
            // 方法3: 点击第一个选项li
            const li = dialog.querySelector('li');
            if (li) {
                li.click();
                return 'clicked li: ' + li.innerText.substring(0, 30);
            }
            
            return null;
        }
    """)
    
    print(f"  点击结果: {clicked}")
    
    await asyncio.sleep(0.5)
    
    # 点击提交按钮
    submitted = await page.evaluate("""
        () => {
            const dialog = document.querySelector('.el-dialog__wrapper, .el-dialog, [role="dialog"]');
            if (!dialog) return false;
            
            const btns = dialog.querySelectorAll('button');
            for (const btn of btns) {
                const text = btn.innerText.trim();
                if (text.includes('提交') || text.includes('确定') || text.includes('确认')) {
                    btn.click();
                    return text;
                }
            }
            
            // 尝试页面级别的按钮
            const allBtns = document.querySelectorAll('button');
            for (const btn of allBtns) {
                const text = btn.innerText.trim();
                if (text.includes('提交') || text.includes('确定')) {
                    btn.click();
                    return text;
                }
            }
            
            return null;
        }
    """)
    
    if submitted:
        print(f"  提交按钮: {submitted}")
        print("[OK] 已提交答案！")
    else:
        print("[!] 未找到提交按钮")
    
    print("="*60)
    return True

async def main():
    print("="*60)
    print("答题处理器 - 检测到弹窗自动答题")
    print("="*60)
    
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    print(f"\n[监控中] {page.url[:50]}...")
                    
                    quiz_count = 0
                    last_was_quiz = False
                    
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
                                            duration: vs[0].duration,
                                            paused: vs[0].paused
                                        };
                                    }
                                    return null;
                                }
                            """)
                            
                            if info:
                                print(f"\r[{info['time']:.0f}s/{info['duration']:.0f}s] ", end="", flush=True)
                            
                            # 检测答题弹窗
                            is_quiz = await page.evaluate("""
                                () => {
                                    const dialog = document.querySelector('.el-dialog__wrapper, .el-dialog, [role="dialog"]');
                                    if (!dialog) return false;
                                    const style = window.getComputedStyle(dialog);
                                    if (style.display === 'none') return false;
                                    const text = dialog.innerText || '';
                                    return text.includes('题') && (
                                        text.includes('选') || 
                                        text.includes('判断') ||
                                        text.includes('填空') ||
                                        text.includes('答题')
                                    );
                                }
                            """)
                            
                            if is_quiz and not last_was_quiz:
                                last_was_quiz = True
                                quiz_count += 1
                                await capture_and_answer(page)
                            elif not is_quiz:
                                last_was_quiz = False
                                
                        except Exception as e:
                            print(f"\n[Error] {e}")
            
            await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[Stopped]")
