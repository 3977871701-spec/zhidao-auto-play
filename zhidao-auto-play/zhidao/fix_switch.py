"""
正确切换到下一个视频 - 修复版
"""
import asyncio
from playwright.async_api import async_playwright
import sys
import os
import json

os.environ['PYTHONIOENCODING'] = 'utf-8'
sys.stdout.reconfigure(encoding='utf-8', errors='replace')

async def get_video_list(page):
    """获取视频列表"""
    result = await page.evaluate("""
        () => {
            const videos = [];
            const items = document.querySelectorAll('li');
            
            items.forEach((item, index) => {
                const text = item.innerText || '';
                // 匹配视频格式: "1.1 xxx" 或 "2.3 xxx"
                const match = text.match(/^(\\d+\\.\\d+)\\s*([^\\n]+)/);
                if (match) {
                    const chapter = match[1];
                    const title = match[2].trim().substring(0, 40);
                    
                    // 检查是否当前播放
                    const className = item.className || '';
                    const isCurrent = className.includes('current') || 
                                     className.includes('active') ||
                                     className.includes('playing');
                    
                    // 检查是否已完成(有打勾)
                    const hasFinished = className.includes('finished') ||
                                       className.includes('complete') ||
                                       item.querySelector('[class*="check"]') !== null;
                    
                    videos.push({
                        index: index,
                        chapter: chapter,
                        title: title,
                        isCurrent: isCurrent,
                        hasFinished: hasFinished,
                        fullText: text.substring(0, 80)
                    });
                }
            });
            
            return JSON.stringify(videos);
        }
    """)
    return json.loads(result)

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.connect_over_cdp("http://127.0.0.1:9222")
        
        for ctx in browser.contexts:
            for page in ctx.pages:
                if 'studyvideoh5' in page.url:
                    print(f"URL: {page.url}")
                    
                    # 获取视频列表
                    videos = await get_video_list(page)
                    
                    print("\n=== 视频列表 ===")
                    for i, v in enumerate(videos):
                        status = ""
                        if v['isCurrent']:
                            status = ">>> [PLAYING]"
                        if v['hasFinished']:
                            status += " [V]"
                        print(f"{i}. {status} {v['chapter']} {v['title']}")
                    
                    # 找到当前播放的视频
                    current_idx = -1
                    for i, v in enumerate(videos):
                        if v['isCurrent']:
                            current_idx = i
                            break
                    
                    print(f"\n当前播放: 索引 {current_idx}")
                    
                    if current_idx >= 0 and current_idx + 1 < len(videos):
                        next_video = videos[current_idx + 1]
                        print(f"应该切换到: {next_video['chapter']} {next_video['title']}")
                        
                        # 获取页面上的所有li元素
                        all_items = await page.query_selector_all('li')
                        
                        print(f"\n总li元素数: {len(all_items)}")
                        print(f"目标索引: {next_video['index']}")
                        
                        # 点击下一个视频
                        target_index = next_video['index']
                        if target_index < len(all_items):
                            print(f"\n点击索引 {target_index} 的元素...")
                            
                            # 获取元素信息
                            elem_info = await all_items[target_index].evaluate("""
                                () => {
                                    return {
                                        tagName: this.tagName,
                                        className: this.className.substring(0, 50),
                                        innerText: this.innerText.substring(0, 50),
                                        children: this.children.length
                                    };
                                }
                            """)
                            print(f"元素信息: {elem_info}")
                            
                            # 点击
                            await all_items[target_index].click()
                            print("点击完成!")
                            
                            await asyncio.sleep(3)
                            
                            # 检查是否切换成功
                            videos_after = await get_video_list(page)
                            for v in videos_after:
                                if v['isCurrent']:
                                    print(f"\n切换后当前: {v['chapter']} {v['title']}")
                                    
                                    # 如果还是3.1，尝试另一种方法
                                    if '3.1' in v['chapter']:
                                        print("切换失败，尝试另一种方法...")
                                        
                                        # 直接通过URL或其他方式切换
                                        # 或者查找视频链接
                                        next_link = await page.evaluate("""
                                            () => {
                                                // 查找视频列表中当前播放的下一个
                                                const items = document.querySelectorAll('li');
                                                let foundCurrent = false;
                                                
                                                for (const item of items) {
                                                    const text = item.innerText || '';
                                                    const match = text.match(/^(\\d+\\.\\d+)/);
                                                    
                                                    if (foundCurrent && match) {
                                                        // 这是当前播放的下一个
                                                        // 查找里面的链接
                                                        const link = item.querySelector('a');
                                                        if (link) {
                                                            return {
                                                                href: link.href,
                                                                text: link.innerText
                                                            };
                                                        }
                                                        // 直接点击
                                                        item.click();
                                                        return {clicked: text.substring(0, 30)};
                                                    }
                                                    
                                                    // 检查是否是当前播放
                                                    const className = item.className || '';
                                                    if (className.includes('current') || className.includes('active')) {
                                                        foundCurrent = true;
                                                    }
                                                }
                                                
                                                return null;
                                            }
                                        """)
                                        print(f"尝试结果: {next_link}")
                                    break
                            
                            # 设置速度
                            await page.evaluate('document.querySelectorAll("video")[0].playbackRate = 1.5')
                            await page.evaluate('document.querySelectorAll("video")[0].play()')
                            print("已设置1.5x并播放")
                    
                    await page.screenshot(path="D:\\zhidao-auto-play\\zhidao\\switch_check.png")
                    print("\n截图已保存")
        
        await browser.close()

asyncio.run(main())
