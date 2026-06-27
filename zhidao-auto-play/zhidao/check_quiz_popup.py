"""
检查答题弹窗内容
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    print(f"URL: {page.url}")
                    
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
                        print(f"Video: {info['time']:.0f}s / {info['duration']:.0f}s")
                    
                    # 检查答题弹窗
                    quiz_info = await page.evaluate("""
                        () => {
                            // 查找所有弹窗
                            const dialogs = document.querySelectorAll('.el-dialog__wrapper, .el-dialog, [role="dialog"], .dialog, .modal, .popup');
                            
                            const results = [];
                            dialogs.forEach(d => {
                                const style = window.getComputedStyle(d);
                                const rect = d.getBoundingClientRect();
                                
                                // 只看可见的
                                if (style.display !== 'none' && style.visibility !== 'hidden' && rect.width > 100) {
                                    const text = d.innerText || '';
                                    const html = d.innerHTML || '';
                                    
                                    results.push({
                                        tag: d.tagName,
                                        class: d.className.substring(0, 50),
                                        rect: {w: Math.round(rect.width), h: Math.round(rect.height)},
                                        text: text.substring(0, 500),
                                        hasQuestion: text.includes('题'),
                                        hasOption: text.includes('选') || text.includes('A') || text.includes('B') || text.includes('C')
                                    });
                                }
                            });
                            
                            return JSON.stringify(results);
                        }
                    """)
                    
                    import json
                    dialogs = json.loads(quiz_info)
                    
                    print(f"\n=== 发现 {len(dialogs)} 个弹窗 ===")
                    
                    for i, dlg in enumerate(dialogs):
                        print(f"\n弹窗 {i+1}: {dlg['tag']}.{dlg['class']}")
                        print(f"  大小: {dlg['rect']['w']}x{dlg['rect']['h']}")
                        print(f"  包含题目: {dlg['hasQuestion']}")
                        print(f"  包含选项: {dlg['hasOption']}")
                        print(f"  内容:\n{dlg['text'][:300]}")
                        
                        if dlg['hasOption']:
                            # 获取选项详情
                            options = await page.evaluate("""
                                () => {
                                    const d = document.querySelector('.el-dialog__wrapper');
                                    if (!d) return '[]';
                                    
                                    const opts = [];
                                    
                                    // 方法1: 查找选项列表
                                    const items = d.querySelectorAll('li, .option, [class*="option"], .answer-item');
                                    items.forEach(item => {
                                        const text = item.innerText.trim();
                                        if (text && text.length < 200) {
                                            // 检查是否被选中
                                            const isSelected = item.classList.contains('active') ||
                                                           item.classList.contains('selected') ||
                                                           item.querySelector('input')?.checked ||
                                                           item.className.includes('checked');
                                            opts.push({
                                                text: text.substring(0, 100),
                                                selected: isSelected
                                            });
                                        }
                                    });
                                    
                                    // 方法2: 查找单选/多选框
                                    const radios = d.querySelectorAll('input[type="radio"], input[type="checkbox"]');
                                    radios.forEach((r, idx) => {
                                        const label = r.closest('label') || r.parentElement;
                                        if (label) {
                                            opts.push({
                                                text: label.innerText?.trim().substring(0, 100) || `选项${idx+1}`,
                                                selected: r.checked
                                            });
                                        }
                                    });
                                    
                                    return JSON.stringify(opts);
                                }
                            """)
                            
                            print(f"\n  选项详情:")
                            opt_list = json.loads(options)
                            for j, opt in enumerate(opt_list[:5]):
                                sel = "[X]" if opt['selected'] else "[ ]"
                                print(f"    {j+1}. {sel} {opt['text'][:60]}")
                    
                    # 截图
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\quiz_popup.png")
                    print("\n截图已保存: quiz_popup.png")
        
        await browser.close()

asyncio.run(main())
