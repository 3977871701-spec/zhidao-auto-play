"""
智慧职教自动播放器 - 支持答题
使用 Playwright 自动化播放视频课程
"""

import sys
import asyncio
import json
import random
from playwright.async_api import async_playwright, Page, Browser, Playwright

import config


class ZhidaoPlayer:
    """智慧职教视频自动播放器"""

    def __init__(self):
        self.playwright: Optional[Playwright] = None
        self.browser: Optional[Browser] = None
        self.context = None
        self.page: Optional[Page] = None
        self.is_logged_in = False

    async def init_browser(self):
        """初始化浏览器"""
        print("正在启动浏览器...", flush=True)
        self.playwright = await async_playwright().start()
        
        if config.SAVE_LOGIN_STATE:
            try:
                with open(config.LOGIN_STATE_FILE, 'r', encoding='utf-8') as f:
                    login_data = json.load(f)
                    cookies = login_data.get('cookies', [])
                    
                self.context = await self.playwright.chromium.launch_persistent_context(
                    headless=config.HEADLESS,
                    args=['--disable-blink-features=AutomationControlled']
                )
                await self.context.add_cookies(cookies)
                
                self.page = self.context.pages[0] if self.context.pages else await self.context.new_page()
                await self.page.goto("https://onlineweb.zhihuishu.com/onlinestuh5")
                await asyncio.sleep(2)
                
                if 'login' not in self.page.url.lower():
                    print("已加载登录状态，跳过登录", flush=True)
                    self.is_logged_in = True
                    return
                else:
                    print("登录状态已过期，需要重新登录", flush=True)
                    await self.context.close()
                    self.context = None
            except Exception as e:
                print(f"加载登录状态失败: {e}", flush=True)
                if self.context:
                    try:
                        await self.context.close()
                    except:
                        pass
                self.context = None
        
        if self.context is None:
            self.browser = await self.playwright.chromium.launch(
                headless=config.HEADLESS,
                args=['--disable-blink-features=AutomationControlled']
            )
            self.page = await self.browser.new_page(
                viewport={'width': 1920, 'height': 1080}
            )
        
        await self.page.set_extra_http_headers({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        print("浏览器启动成功", flush=True)

    async def close(self):
        """关闭浏览器"""
        if self.context:
            try:
                await self.context.close()
            except:
                pass
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        print("浏览器已关闭", flush=True)

    async def login(self) -> bool:
        """登录智慧职教 - 手动模式"""
        print("正在打开登录页面...", flush=True)
        await self.page.goto("https://passport.zhihuishu.com/login?service=https%3A%2F%2Fonlineservice-api.zhihuishu.com%2Fgateway%2Ff%2Fv1%2Flogin%2Fgologin%3Ffromurl%3Dhttps%253A%252F%252Fonlineweb.zhihuishu.com%252F")
        await asyncio.sleep(config.WAIT_BEFORE_PLAY)

        try:
            await self.page.wait_for_selector('input[type="text"]', timeout=10000)
            print("页面加载完成，请手动登录并完成滑块验证...", flush=True)
            print("登录完成后，程序将自动继续...", flush=True)
            
            max_wait = 600
            waited = 0
            while waited < max_wait:
                await asyncio.sleep(5)
                current_url = self.page.url
                print(f"当前URL: {current_url} (已等待 {waited}s)", flush=True)
                
                if 'login' not in current_url.lower() and 'passport' not in current_url.lower():
                    print("检测到登录成功！", flush=True)
                    self.is_logged_in = True
                    
                    if config.SAVE_LOGIN_STATE and self.context:
                        try:
                            cookies = await self.context.cookies()
                            with open(config.LOGIN_STATE_FILE, 'w', encoding='utf-8') as f:
                                json.dump({
                                    'cookies': cookies,
                                    'url': current_url
                                }, f, ensure_ascii=False, indent=2)
                            print(f"登录状态已保存到 {config.LOGIN_STATE_FILE}", flush=True)
                        except Exception as e:
                            print(f"保存登录状态失败: {e}", flush=True)
                    
                    return True
                
                waited += 5
            
            print("等待登录超时", flush=True)
            return False
            
        except Exception as e:
            print(f"登录过程出错: {e}", flush=True)
            return False

    async def navigate_to_course(self):
        """导航到课程页面"""
        if not config.COURSE_ID:
            print("未设置课程ID，请在 config.py 中设置 COURSE_ID", flush=True)
            return False

        course_url = f"https://onlineweb.zhihuishu.com/onlinestuh5?courseId={config.COURSE_ID}"
        print(f"正在导航到课程页面: {course_url}", flush=True)
        await self.page.goto(course_url)
        await self.page.wait_for_load_state('networkidle', timeout=30000)
        await asyncio.sleep(config.WAIT_BEFORE_PLAY)
        return True

    async def handle_quiz(self):
        """处理答题弹窗"""
        print("检测到答题弹窗，正在自动答题...", flush=True)
        try:
            # 等待答题弹窗出现
            await asyncio.sleep(1)
            
            # 尝试查找题目
            question_selectors = [
                '.question-text',
                '.quiz-question',
                '[class*="question"]',
                '.topic-item',
                '.subjective-question',
            ]
            
            for selector in question_selectors:
                try:
                    questions = await self.page.query_selector_all(selector)
                    if questions:
                        print(f"使用选择器 {selector} 找到 {len(questions)} 个题目", flush=True)
                        break
                except:
                    pass
            
            # 查找选项
            option_selectors = [
                'input[type="radio"]',
                'input[type="checkbox"]',
                '.option-item',
                '[class*="option"]',
                '.answer-item',
            ]
            
            for selector in option_selectors:
                try:
                    options = await self.page.query_selector_all(selector)
                    if options:
                        print(f"找到 {len(options)} 个选项", flush=True)
                        # 选择所有选项（默认全选）
                        for opt in options:
                            try:
                                await opt.click()
                                await asyncio.sleep(0.2)
                            except:
                                pass
                        break
                except:
                    pass
            
            # 查找提交按钮
            submit_selectors = [
                '.submit-btn',
                '.confirm-btn',
                '.sure-btn',
                '[class*="submit"]',
                '[class*="confirm"]',
                'button:has-text("提交")',
                'button:has-text("确定")',
            ]
            
            for selector in submit_selectors:
                try:
                    btn = await self.page.wait_for_selector(selector, timeout=3000)
                    if btn:
                        await btn.click()
                        print("已提交答案", flush=True)
                        await asyncio.sleep(1)
                        break
                except:
                    pass
                        
        except Exception as e:
            print(f"答题处理出错: {e}", flush=True)

    async def check_and_handle_popups(self):
        """检查并处理弹窗"""
        try:
            # 检查是否有答题相关的弹窗
            dialog_selectors = [
                '.el-dialog',
                '[role="dialog"]',
                '.dialog-quiz',
                '.quiz-modal',
            ]
            
            for selector in dialog_selectors:
                try:
                    dialog = await self.page.query_selector(selector)
                    if dialog:
                        # 检查是否可见
                        is_visible = await dialog.is_visible()
                        if is_visible:
                            print(f"检测到弹窗: {selector}", flush=True)
                            # 检查是否是答题弹窗
                            dialog_text = await dialog.text_content()
                            if any(keyword in dialog_text.lower() for keyword in ['quiz', 'question', '答题', '题', '选项']):
                                await self.handle_quiz()
                                return True
                except:
                    pass
            return False
        except:
            return False

    async def get_video_list(self) -> list:
        """获取视频列表"""
        print("正在获取视频列表...", flush=True)

        videos = []
        try:
            # 等待页面加载完成
            await self.page.wait_for_load_state('networkidle', timeout=20000)
            await asyncio.sleep(5)
            
            # 滚动页面以加载所有内容
            await self.page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
            await asyncio.sleep(2)
            
            # 尝试多种选择器
            selectors = [
                'li',
                '.catalog-item',
                '.chapter-item',
                '.lesson-item',
                '.video-item',
                '[class*="item"]',
                '.table-of-contents li',
                '.catalog-list li',
            ]
            
            for selector in selectors:
                try:
                    elements = await self.page.query_selector_all(selector)
                    if elements and len(elements) > 0:
                        print(f"选择器 '{selector}': 找到 {len(elements)} 个元素", flush=True)
                        
                        # 检查这些元素是否包含视频相关内容
                        for idx, elem in enumerate(elements[:20]):  # 只检查前20个
                            try:
                                text = await elem.text_content()
                                # 如果包含时长、分钟、视频等关键词，认为是视频
                                if any(kw in text for kw in ['分钟', '课时', '视频', 'Chapter', 'Lesson', '视频', '播放']):
                                    videos.append({
                                        'index': len(videos) + 1,
                                        'title': text.strip()[:50],
                                        'element': elem
                                    })
                            except:
                                pass
                        
                        if videos:
                            print(f"从 {selector} 选择了 {len(videos)} 个视频", flush=True)
                            break
                except:
                    pass
            
            # 如果还没找到，尝试查找iframe
            if not videos:
                print("尝试在iframe中查找...", flush=True)
                iframes = await self.page.query_selector_all('iframe')
                print(f"找到 {len(iframes)} 个iframe", flush=True)
                
        except Exception as e:
            print(f"获取视频列表失败: {e}", flush=True)

        print(f"共找到 {len(videos)} 个视频", flush=True)
        return videos

    async def play_video(self, video_info: dict) -> bool:
        """播放单个视频"""
        element = video_info['element']
        title = video_info['title']
        
        try:
            await element.click()
            print(f"已点击播放视频: {title}", flush=True)
            await asyncio.sleep(5)  # 等待视频加载

            try:
                await self.page.wait_for_selector('video', timeout=10)
                
                # 设置播放速度
                speed = config.PLAYBACK_SPEED
                await self.page.evaluate(f"""
                    const videos = document.querySelectorAll('video');
                    videos.forEach(v => v.playbackRate = {speed});
                """)
                print(f"已设置播放速度: {config.PLAYBACK_SPEED}x", flush=True)
                
                await self.page.evaluate("""
                    const videos = document.querySelectorAll('video');
                    videos.forEach(v => v.play());
                """)
                
            except Exception as e:
                print(f"视频播放器可能未找到: {e}", flush=True)

            return True

        except Exception as e:
            print(f"播放视频失败: {e}", flush=True)
            return False

    async def wait_for_video_complete(self, video_info: dict) -> bool:
        """等待视频播放完成"""
        title = video_info['title']
        print(f"等待视频完成: {title}", flush=True)

        for attempt in range(200):
            try:
                # 检查弹窗
                await self.check_and_handle_popups()
                
                # 获取当前播放进度
                progress = await self.page.evaluate("""
                    const videos = document.querySelectorAll('video');
                    if (videos.length > 0) {
                        const v = videos[0];
                        return { current: v.currentTime, duration: v.duration };
                    }
                    return null;
                """)

                if progress and progress['duration'] > 0:
                    watch_percent = progress['current'] / progress['duration']
                    print(f"进度: {watch_percent*100:.1f}% ({progress['current']:.0f}s / {progress['duration']:.0f}s)", flush=True)
                    
                    if watch_percent >= config.MIN_WATCH_PERCENT:
                        print(f"视频 [{title}] 观看达到 {config.MIN_WATCH_PERCENT*100}% 以上，视为完成", flush=True)
                        return True

                await asyncio.sleep(config.CHECK_INTERVAL)

            except Exception as e:
                print(f"检查进度出错: {e}", flush=True)
                await asyncio.sleep(config.CHECK_INTERVAL)

        print(f"视频 [{title}] 等待完成超时", flush=True)
        return True

    async def run(self):
        """运行主流程"""
        try:
            await self.init_browser()

            if not self.is_logged_in:
                login_success = await self.login()
                if not login_success:
                    print("登录失败，程序退出", flush=True)
                    return

            await self.navigate_to_course()

            videos = await self.get_video_list()
            
            if not videos:
                print("未找到任何视频", flush=True)
                return

            for video in videos:
                print(f"开始播放第 {video['index']} 个视频: {video['title']}", flush=True)
                
                play_success = await self.play_video(video)
                if not play_success:
                    print(f"视频 {video['title']} 播放失败，跳过", flush=True)
                    continue
                
                await self.wait_for_video_complete(video)
                await asyncio.sleep(config.CHAPTER_WAIT_TIME)

            print("所有视频播放完成！", flush=True)

        except Exception as e:
            print(f"程序运行出错: {e}", flush=True)
        finally:
            await self.close()


async def main():
    player = ZhidaoPlayer()
    await player.run()


if __name__ == "__main__":
    from typing import Optional, Dict, List
    asyncio.run(main())
