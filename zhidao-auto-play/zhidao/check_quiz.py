"""
检查并处理答题弹窗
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
                    print(f"Page: {page.url}")
                    
                    # 获取视频状态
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
                    print(f"Video: {info['time']:.0f}s / {info['duration']:.0f}s")
                    
                    # 截图
                    await page.screenshot(path='D:\\zhidao-auto-play\\zhidao\\quiz_check.png')
                    print("Screenshot: quiz_check.png")
                    
                    # 查找所有弹窗
                    print("\n=== 查找弹窗 ===")
                    
                    # 方法1: 通过JS查找
                    dialogs = await page.evaluate('''
                        () => {
                            const results = [];
                            // 查找所有可能包含题目的元素
                            const allElements = document.querySelectorAll('*');
                            for (const el of allElements) {
                                const text = el.innerText || '';
                                // 如果包含这些关键词，可能是题目
                                if (text.includes('题') && text.includes('选') && el.children.length > 1) {
                                    const rect = el.getBoundingClientRect();
                                    if (rect.width > 100 && rect.height > 100 && rect.top < window.innerHeight) {
                                        results.push({
                                            tag: el.tagName,
                                            class: el.className,
                                            text: text.substring(0, 200),
                                            visible: el.offsetParent !== null
                                        });
                                    }
                                }
                            }
                            return results;
                        }
                    ''')
                    
                    print(f"Found {len(dialogs)} potential quiz elements")
                    for d in dialogs[:3]:
                        print(f"\n--- {d['tag']} .{d['class'][:30]} (visible:{d['visible']}) ---")
                        print(d['text'][:150])
                    
                    # 方法2: 查找标准弹窗
                    print("\n=== 标准弹窗 ===")
                    standard = await page.evaluate('''
                        () => {
                            const sels = [
                                '.el-dialog__wrapper',
                                '.el-dialog',
                                '[role="dialog"]',
                                '.dialog',
                                '.modal',
                                '.popup'
                            ];
                            for (const sel of sels) {
                                const el = document.querySelector(sel);
                                if (el) {
                                    const style = window.getComputedStyle(el);
                                    const rect = el.getBoundingClientRect();
                                    return {
                                        sel,
                                        display: style.display,
                                        visibility: style.visibility,
                                        visible: style.display !== 'none' && style.visibility !== 'hidden' && rect.width > 0,
                                        text: el.innerText?.substring(0, 300)
                                    };
                                }
                            }
                            return null;
                        }
                    ''')
                    
                    if standard:
                        print(f"Standard dialog: {standard['sel']}")
                        print(f"Visible: {standard['visible']}")
                        print(f"Content: {standard['text']}")
                    else:
                        print("No standard dialog found")
                    
        await browser.close()

asyncio.run(main())
