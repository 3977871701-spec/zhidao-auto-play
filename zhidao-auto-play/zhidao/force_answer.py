"""
强制检查并答题
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os
import json

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    print(f"URL: {page.url}")
                    
                    # 获取视频状态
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
                    print(f"Video: {info['time']:.0f}s / {info['duration']:.0f}s")
                    
                    # 查找所有弹窗
                    print("\n查找弹窗...")
                    
                    dialogs_html = await page.evaluate("""
                        () => {
                            const results = [];
                            
                            // 方法1: 标准弹窗
                            const standard = document.querySelector('.el-dialog__wrapper');
                            if (standard) {
                                const style = window.getComputedStyle(standard);
                                results.push({
                                    type: 'el-dialog__wrapper',
                                    display: style.display,
                                    visible: style.display !== 'none',
                                    text: standard.innerText.substring(0, 500)
                                });
                            }
                            
                            // 方法2: 查找所有包含"题"的元素
                            const allWithQuestion = [];
                            document.querySelectorAll('*').forEach(el => {
                                const text = el.innerText || '';
                                if (text.includes('题') && text.includes('选') && text.length < 1000) {
                                    const rect = el.getBoundingClientRect();
                                    if (rect.width > 50 && rect.height > 50 && rect.top > 0 && rect.top < 800) {
                                        allWithQuestion.push({
                                            tag: el.tagName,
                                            class: el.className.substring(0, 30),
                                            text: text.substring(0, 200)
                                        });
                                    }
                                }
                            });
                            
                            return JSON.stringify({
                                standard: results,
                                withQuestion: allWithQuestion.slice(0, 5)
                            });
                        }
                    """)
                    
                    import json
                    data = json.loads(dialogs_html)
                    
                    print("\n标准弹窗:")
                    for d in data.get('standard', []):
                        print(f"  {d['type']}: visible={d['visible']}")
                        print(f"  内容: {d['text'][:200]}")
                    
                    print("\n包含题目的元素:")
                    for q in data.get('withQuestion', []):
                        print(f"  {q['tag']}.{q['class']}: {q['text'][:80]}")
                    
                    # 截图
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\quiz_now.png")
                    print("\n截图: quiz_now.png")
                    
                    # 尝试答题
                    print("\n尝试答题...")
                    
                    # 点击选项
                    answer_result = await page.evaluate("""
                        () => {
                            // 找弹窗
                            const dialog = document.querySelector('.el-dialog__wrapper');
                            if (!dialog) return 'no dialog';
                            
                            // 找选项
                            const options = dialog.querySelectorAll('li, .option, [class*="option"], .answer');
                            for (const opt of options) {
                                const text = opt.innerText.trim();
                                if (text && text.length > 1 && text.length < 200) {
                                    opt.click();
                                    return 'clicked: ' + text.substring(0, 30);
                                }
                            }
                            
                            // 找单选框
                            const radios = dialog.querySelectorAll('input[type="radio"], input[type="checkbox"]');
                            if (radios.length > 0) {
                                radios[0].click();
                                return 'clicked radio ' + radios.length;
                            }
                            
                            return 'no option found';
                        }
                    """)
                    print(f"点击结果: {answer_result}")
                    
                    await asyncio.sleep(0.5)
                    
                    # 点击提交
                    submit_result = await page.evaluate("""
                        () => {
                            // 在弹窗中找提交按钮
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
                                    return 'clicked global: ' + text;
                                }
                            }
                            
                            return 'no submit button';
                        }
                    """)
                    print(f"提交结果: {submit_result}")
                    
        await browser.close()

asyncio.run(main())
