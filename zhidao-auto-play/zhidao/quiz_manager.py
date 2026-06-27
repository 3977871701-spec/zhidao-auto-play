"""
答题管理 - AI识别正确答案
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os
import json
import hashlib

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# 题库文件
QUESTION_BANK_FILE = "D:\\zhidao-auto-play\\zhidao\\question_bank.json"

def load_question_bank():
    """加载题库"""
    try:
        with open(QUESTION_BANK_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return {}

def save_question_bank(bank):
    """保存题库"""
    with open(QUESTION_BANK_FILE, 'w', encoding='utf-8') as f:
        json.dump(bank, f, ensure_ascii=False, indent=2)

def get_question_hash(question):
    """获取题目哈希"""
    return hashlib.md5(question.encode('utf-8')).hexdigest()[:16]

def save_quiz(question, options):
    """保存当前题目到文件供AI分析"""
    quiz_data = {
        'question': question,
        'options': options,
        'timestamp': str(asyncio.get_event_loop().time())
    }
    with open('D:\\zhidao-auto-play\\zhidao\\current_quiz.json', 'w', encoding='utf-8') as f:
        json.dump(quiz_data, f, ensure_ascii=False, indent=2)

async def capture_quiz(page):
    """捕获答题内容"""
    result = await page.evaluate("""
        () => {
            const dialog = document.querySelector('.el-dialog__wrapper');
            if (!dialog) return null;
            
            const style = window.getComputedStyle(dialog);
            if (style.display === 'none') return null;
            
            // 获取题目
            let question = '';
            const text = dialog.innerText || '';
            
            // 提取题目（通常在选项之前）
            const lines = text.split('\\n').filter(l => l.trim());
            let questionLine = '';
            for (const line of lines) {
                if (line.includes('题') || line.includes('?')) {
                    questionLine = line;
                    break;
                }
            }
            if (!questionLine) {
                questionLine = text.substring(0, 200);
            }
            question = questionLine.trim();
            
            // 获取选项
            const options = [];
            const optionTexts = text.match(/[A-D][.、:：]\s*[^A-D\n]+/g) || [];
            for (const opt of optionTexts) {
                options.push(opt.trim());
            }
            
            // 如果没找到，尝试其他格式
            if (options.length === 0) {
                const items = dialog.querySelectorAll('li, .option');
                items.forEach(item => {
                    const t = item.innerText.trim();
                    if (t && t.length > 1 && t.length < 200) {
                        options.push(t);
                    }
                });
            }
            
            return JSON.stringify({
                question: question,
                options: options,
                fullText: text.substring(0, 1000)
            });
        }
    """)
    return json.loads(result) if result else None

async def click_first_option(page):
    """点击第一个选项"""
    await page.evaluate("""
        () => {
            const dialog = document.querySelector('.el-dialog__wrapper');
            if (!dialog) return;
            
            // 点击单选框
            const radio = dialog.querySelector('input[type="radio"]');
            if (radio) {
                radio.click();
                return;
            }
            
            // 点击选项
            const opt = dialog.querySelector('.el-radio, .el-checkbox, [class*="option"]');
            if (opt) {
                opt.click();
                return;
            }
            
            // 点击第一个li
            const li = dialog.querySelector('li');
            if (li) li.click();
        }
    """)

async def submit_answer(page):
    """提交答案"""
    await page.evaluate("""
        () => {
            const dialog = document.querySelector('.el-dialog__wrapper');
            if (!dialog) return;
            
            const btns = dialog.querySelectorAll('button');
            for (const btn of btns) {
                const text = btn.innerText.trim();
                if (text.includes('提交') || text.includes('确定') || text.includes('确认')) {
                    btn.click();
                    return;
                }
            }
        }
    """)

async def main():
    print("="*60)
    print("答题AI助手")
    print("="*60)
    
    # 加载题库
    question_bank = load_question_bank()
    print(f"已加载 {len(question_bank)} 道历史题目")
    
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    quiz_count = 0
                    last_quiz = None
                    
                    while True:
                        await asyncio.sleep(1)
                        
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
                        
                        # 检测答题弹窗
                        has_quiz = await page.evaluate("""
                            () => {
                                const d = document.querySelector('.el-dialog__wrapper');
                                if (!d) return false;
                                const style = window.getComputedStyle(d);
                                if (style.display === 'none') return false;
                                const text = d.innerText || '';
                                return text.includes('题') && (text.includes('选') || text.includes('判断'));
                            }
                        """)
                        
                        if has_quiz and last_quiz != 'quiz':
                            last_quiz = 'quiz'
                            quiz_count += 1
                            
                            print("\n\n" + "="*60)
                            print(f"[{quiz_count}] 检测到答题弹窗!")
                            print("="*60)
                            
                            # 捕获题目
                            quiz = await capture_quiz(page)
                            
                            if quiz:
                                question = quiz.get('question', '')
                                options = quiz.get('options', [])
                                
                                print(f"\n[题目] {question[:200]}")
                                
                                print(f"\n[选项]")
                                for i, opt in enumerate(options[:5]):
                                    print(f"  {i+1}. {opt[:80]}")
                                
                                # 生成题目哈希
                                q_hash = get_question_hash(question)
                                print(f"\n[题目标识] {q_hash}")
                                
                                # 检查题库
                                if q_hash in question_bank:
                                    correct_answer = question_bank[q_hash]
                                    print(f"[题库命中] 已知正确答案!")
                                    
                                    # 点击正确答案
                                    for i, opt in enumerate(options):
                                        if correct_answer.lower() in opt.lower() or opt.lower() in correct_answer.lower():
                                            print(f"[选择] 选项 {i+1}: {opt[:50]}")
                                            # 点击对应选项
                                            await page.evaluate(f"""
                                                () => {{
                                                    const dialog = document.querySelector('.el-dialog__wrapper');
                                                    const opts = dialog.querySelectorAll('li, .option, [class*="option"]');
                                                    if (opts[{i}]) opts[{i}].click();
                                                }}
                                            """)
                                            break
                                else:
                                    print("[新题目] 等待正确答案...")
                                    # 先点击第一个选项
                                    await click_first_option(page)
                                    # 保存题目
                                    save_quiz(question, options)
                                    print("[保存] 题目已保存到 current_quiz.json")
                                    print("[等待] 请告诉我正确答案，我将记住!")
                                
                                await asyncio.sleep(0.5)
                                await submit_answer(page)
                                print("[完成] 已提交答案")
                            
                            print("="*60)
                            
                        elif not has_quiz:
                            last_quiz = None
                        
                        # 检查是否有用户提供了正确答案
                        try:
                            with open('D:\\zhidao-auto-play\\zhidao\\answer_input.txt', 'r', encoding='utf-8') as f:
                                answer = f.strip()
                                if answer:
                                    # 读取并清除
                                    with open('D:\\zhidao-auto-play\\zhidao\\answer_input.txt', 'w', encoding='utf-8') as wf:
                                        pass
                                    
                                    # 加载当前题目
                                    try:
                                        with open('D:\\zhidao-auto-play\\zhidao\\current_quiz.json', 'r', encoding='utf-8') as f:
                                            quiz = json.load(f)
                                            q_hash = get_question_hash(quiz['question'])
                                            question_bank[q_hash] = answer
                                            save_question_bank(question_bank)
                                            print(f"\n[记忆] 已记住: {quiz['question'][:30]}... -> {answer}")
                                    except:
                                        pass
                        except:
                            pass
        
        await browser.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n[Stopped]")
