# -*- coding: utf-8 -*-
"""
智慧职教自动播放器 v2.1 - 修复登录后扫描问题 + 滑块验证处理
"""

import asyncio
import json
import sys
import os
import time
from typing import Optional, List, Dict

sys.stdout.reconfigure(encoding='utf-8')

from playwright.async_api import async_playwright, Page, Browser

import config


class ZhidaoPlayerV2:
    """智慧职教视频自动播放器 v2.1"""

    def __init__(self):
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.context = None
        self.page: Optional[Page] = None
        self.is_logged_in = False
        self.completed_videos = set()
        self.checkpoint_file = "zhidao_checkpoint.json"
        self.total_completed = 0

        self._load_checkpoint()

    def _load_checkpoint(self):
        if os.path.exists(self.checkpoint_file):
            try:
                with open(self.checkpoint_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.completed_videos = set(data.get("completed_videos", []))
                    self.total_completed = data.get("total_completed", 0)
                    print(f"📂 已加载断点: {len(self.completed_videos)} 个视频已完成")
            except:
                pass

    def _save_checkpoint(self):
        try:
            with open(self.checkpoint_file, "w", encoding="utf-8") as f:
                json.dump({
                    "completed_videos": list(self.completed_videos),
                    "total_completed": self.total_completed,
                    "last_update": time.strftime("%Y-%m-%d %H:%M:%S")
                }, f, ensure_ascii=False, indent=2)
        except:
            pass

    def log(self, msg, tag="INFO"):
        timestamp = time.strftime("%H:%M:%S")
        print(f"[{timestamp}] [{tag}] {msg}")
        sys.stdout.flush()

    async def init_browser(self):
        """初始化浏览器"""
        self.log("正在启动浏览器...")

        try:
            self.playwright = await async_playwright().start()
            
            # 尝试加载已保存的登录状态
            if config.SAVE_LOGIN_STATE and os.path.exists(config.LOGIN_STATE_FILE):
                try:
                    with open(config.LOGIN_STATE_FILE, 'r', encoding='utf-8') as f:
                        login_data = json.load(f)
                        cookies = login_data.get('cookies', [])
                    
                    # 使用已保存的cookies创建context
                    self.context = await self.playwright.chromium.launch_persistent_context(
                        headless=config.HEADLESS,
                        args=['--disable-blink-features=AutomationControlled']
                    )
                    
                    # 清除旧cookies并添加保存的cookies
                    await self.context.clear_cookies()
                    for cookie in cookies:
                        try:
                            await self.context.add_cookies([cookie])
                        except:
                            pass
                    
                    self.page = self.context.pages[0] if self.context.pages else await self.context.new_page()
                    await self.page.goto("https://onlineweb.zhihuishu.com/onlinestuh5", timeout=30000)
                    await asyncio.sleep(3)
                    
                    current_url = self.page.url.lower()
                    if 'login' not in current_url and 'passport' not in current_url:
                        self.log("✅ 已加载登录状态，跳过登录")
                        self.is_logged_in = True
                        return
                    else:
                        self.log("⚠️ 登录状态已过期，需要重新登录")
                        await self.context.close()
                        self.context = None
                except Exception as e:
                    self.log(f"加载登录状态失败: {e}")
                    if self.context:
                        try:
                            await self.context.close()
                        except:
                            pass
                    self.context = None

            # 启动新浏览器
            if self.context is None:
                self.browser = await self.playwright.chromium.launch(
                    headless=config.HEADLESS,
                    args=[
                        '--disable-blink-features=AutomationControlled',
                        '--disable-dev-shm-usage',
                        '--no-sandbox'
                    ]
                )
                self.context = await self.browser.new_context(
                    viewport={'width': 1920, 'height': 1080},
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                )
                self.page = await self.context.new_page()

            self.log("✅ 浏览器启动成功")
        except Exception as e:
            self.log(f"❌ 浏览器启动失败: {e}", "ERROR")
            raise

    async def close(self):
        try:
            if self.context:
                await self.context.close()
            if self.browser:
                await self.browser.close()
            if self.playwright:
                await self.playwright.stop()
        except:
            pass

    async def wait_for_slider_or_login(self) -> bool:
        """等待并处理滑块验证"""
        self.log("检测滑块验证...")
        
        # 等待滑块出现（最多30秒）
        for _ in range(30):
            try:
                # 查找滑块相关元素
                slider = await self.page.query_selector('.nc_wrapper, #nc_1_n1z, .slider-mask, [class*="slider"]')
                if slider:
                    is_visible = await slider.is_visible()
                    if is_visible:
                        self.log("⚠️ 检测到滑块验证，请在浏览器中手动完成", "WARN")
                        await asyncio.sleep(3)
                        continue
                
                # 查找登录按钮是否可点击
                login_btn = await self.page.query_selector('button[type="submit"], .login-btn')
                if login_btn:
                    # 尝试点击登录
                    try:
                        await login_btn.click()
                        await asyncio.sleep(2)
                    except:
                        pass
                
            except:
                pass
            
            await asyncio.sleep(1)
        
        return True

    async def login(self) -> bool:
        """登录智慧职教"""
        self.log("正在打开登录页面...")
        
        login_url = (
            "https://passport.zhihuishu.com/login?"
            "service=https%3A%2F%2Fonlineservice-api.zhihuishu.com%2Fgateway%2Ff%2Fv1%2Flogin%2Fgologin%3Ffromurl%3Dhttps%253A%252F%252Fonlineweb.zhihuishu.com%252F"
        )
        
        try:
            await self.page.goto(login_url, timeout=60000)
            await asyncio.sleep(3)
            
            # 等待页面完全加载
            await self.page.wait_for_load_state('domcontentloaded', timeout=30000)
            
            # 检查是否有滑块验证
            await self.wait_for_slider_or_login()
            
            self.log("📌 请在浏览器中手动登录（填写账号密码，完成滑块验证）")
            self.log("   登录成功后程序会自动继续...")
            
            # 等待登录成功
            max_wait = 600
            waited = 0
            last_url = ""
            
            while waited < max_wait:
                await asyncio.sleep(5)
                waited += 5
                
                current_url = self.page.url.lower()
                
                # 检测登录成功
                if 'login' not in current_url and 'passport' not in current_url:
                    # 额外检查：确保URL包含有效页面
                    if current_url and 'zhihuishu' in current_url:
                        self.log("✅ 检测到登录成功！")
                        self.is_logged_in = True
                        
                        # 保存登录状态
                        if config.SAVE_LOGIN_STATE:
                            try:
                                cookies = await self.context.cookies()
                                with open(config.LOGIN_STATE_FILE, 'w', encoding='utf-8') as f:
                                    json.dump({
                                        'cookies': cookies,
                                        'url': self.page.url
                                    }, f, ensure_ascii=False, indent=2)
                                self.log(f"✅ 登录状态已保存")
                            except Exception as e:
                                self.log(f"保存登录状态失败: {e}")
                        
                        return True
                
                # 定期输出状态
                if waited % 30 == 0:
                    self.log(f"等待登录中... ({waited}s / {max_wait}s)")
                    self.log(f"   当前URL: {current_url[:80]}")
                    
                    # 检测是否有错误信息
                    try:
                        error_text = await self.page.query_selector('.error-tips, .error-msg, [class*="error"]')
                        if error_text:
                            error = await error_text.text_content()
                            if error and len(error.strip()) > 0:
                                self.log(f"   错误提示: {error.strip()}", "WARN")
                    except:
                        pass
                
                last_url = current_url
            
            self.log("❌ 登录超时", "ERROR")
            return False
            
        except Exception as e:
            self.log(f"❌ 登录过程出错: {e}", "ERROR")
            return False

    async def wait_for_page_ready(self, timeout=60):
        """等待页面完全加载"""
        self.log("等待页面加载...")
        
        # 等待网络空闲
        try:
            await self.page.wait_for_load_state('networkidle', timeout=timeout * 1000)
        except:
            pass
        
        # 额外等待
        await asyncio.sleep(3)
        
        # 滚动页面加载所有内容
        for _ in range(3):
            await self.page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
            await asyncio.sleep(1)
        
        self.log("✅ 页面已加载")
        return True

    async def navigate_to_course(self):
        """导航到课程页面"""
        if not config.COURSE_ID:
            self.log("❌ 未设置课程ID，请在 config.py 中设置 COURSE_ID", "ERROR")
            return False

        course_url = f"https://onlineweb.zhihuishu.com/onlinestuh5?courseId={config.COURSE_ID}"
        self.log(f"正在导航到课程页面...")
        
        try:
            await self.page.goto(course_url, timeout=60000)
            await self.wait_for_page_ready()
            return True
        except Exception as e:
            self.log(f"❌ 导航到课程失败: {e}", "ERROR")
            return False

    async def get_video_list(self) -> List[Dict]:
        """获取视频列表"""
        self.log("正在获取视频列表...")
        videos = []

        try:
            # 等待页面加载
            await asyncio.sleep(5)
            
            # 多次滚动加载所有内容
            for _ in range(5):
                await self.page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
                await asyncio.sleep(1)

            # 截图调试
            try:
                await self.page.screenshot(path='debug_page.png')
                self.log("已保存页面截图: debug_page.png")
            except:
                pass
            
            # 获取页面HTML用于调试
            try:
                page_content = await self.page.content()
                self.log(f"页面大小: {len(page_content)} 字符")
            except:
                pass
            
            # 打印当前URL
            current_url = self.page.url
            self.log(f"当前URL: {current_url}")
            
            # 尝试查找iframe
            try:
                iframes = await self.page.query_selector_all('iframe')
                self.log(f"找到 {len(iframes)} 个iframe")
                
                for i, iframe in enumerate(iframes):
                    try:
                        src = await iframe.get_attribute('src')
                        self.log(f"  iframe[{i}]: {src[:100] if src else '无src'}")
                    except:
                        pass
            except:
                pass

            # 方法1: 直接查找所有链接和列表项
            selectors_to_try = [
                '.catalog-content_inner .catalog-list li',
                '.video-lecture-item',
                '.chapter-video',
                'li[data-type="video"]',
                '.catalog-item',
                '.lesson-item',
                '[class*="catalog"] li',
                '[class*="video"] li',
                '.table-body tr',
                '.video-list tr',
                'li',
            ]

            for selector in selectors_to_try:
                try:
                    elements = await self.page.query_selector_all(selector)
                    if elements and len(elements) > 3:
                        self.log(f"选择器 '{selector}': 找到 {len(elements)} 个元素")
                        
                        temp_videos = []
                        for idx, elem in enumerate(elements):
                            try:
                                text = await elem.text_content()
                                text = ' '.join(text.split())  # 规范化空白
                                
                                # 跳过空白或太短的
                                if len(text.strip()) < 5:
                                    continue
                                
                                # 获取链接
                                link = None
                                try:
                                    href = await elem.query_selector('a')
                                    if href:
                                        link = await href.get_attribute('href')
                                except:
                                    pass
                                
                                # 判断是否是视频
                                if any(kw in text for kw in ['分钟', '时长', '播放', 'video', 'VIDEO', 'chapter', 'Chapter', '课时', '学习', '已完成', '未学习']):
                                    temp_videos.append({
                                        'index': len(temp_videos) + 1,
                                        'title': text.strip()[:80],
                                        'link': link,
                                        'element': elem
                                    })
                                    
                            except:
                                continue
                        
                        if len(temp_videos) > len(videos):
                            videos = temp_videos
                            self.log(f"从 '{selector}' 提取了 {len(videos)} 个视频")
                        
                        if len(videos) > 10:
                            break
                except:
                    continue

            # 方法2: 如果还没找到，检查是否是iframe嵌套
            if len(videos) < 3:
                self.log("尝试在iframe中查找视频...")
                try:
                    # 查找主内容iframe
                    main_iframe = await self.page.query_selector('#mainFrame, iframe[name*="main"], iframe[src*="video"]')
                    if main_iframe:
                        src = await main_iframe.get_attribute('src')
                        self.log(f"找到主内容iframe: {src[:100] if src else '无'}")
                        
                        # 尝试切换到iframe
                        try:
                            frame = await main_iframe.content_frame()
                            if frame:
                                elements = await frame.query_selector_all('li, .item')
                                self.log(f"在主iframe中找到 {len(elements)} 个元素")
                        except Exception as e:
                            self.log(f"切换iframe失败: {e}")
                except:
                    pass

            # 方法3: 尝试执行JS获取视频列表
            if len(videos) < 3:
                self.log("尝试JS方式获取视频列表...")
                try:
                    video_data = await self.page.evaluate("""
                        () => {
                            // 尝试从页面JS数据中获取视频列表
                            const scripts = document.querySelectorAll('script');
                            let videoList = [];
                            
                            for (let script of scripts) {
                                let content = script.textContent || '';
                                // 查找视频相关数据
                                if (content.includes('video') || content.includes('chapter')) {
                                    // 尝试解析
                                    let match = content.match(/videoId["\\s:]+(\d+)/g);
                                    if (match) {
                                        videoList = match.map(m => m.match(/\\d+/)[0]);
                                        break;
                                    }
                                }
                            }
                            
                            // 返回找到的视频URL
                            const links = document.querySelectorAll('a[href*="video"], a[href*="chapter"]');
                            let results = [];
                            links.forEach((link, idx) => {
                                if (idx < 50) {
                                    results.push({
                                        href: link.href,
                                        text: link.textContent.trim().substring(0, 50)
                                    });
                                }
                            });
                            
                            return { videos: videoList, links: results };
                        }
                    """)
                    self.log(f"JS方式找到: {video_data}")
                except Exception as e:
                    self.log(f"JS方式失败: {e}")

        except Exception as e:
            self.log(f"获取视频列表失败: {e}", "ERROR")

        self.log(f"✅ 共找到 {len(videos)} 个视频")
        return videos

    async def handle_quiz(self) -> bool:
        """处理答题弹窗"""
        self.log("📝 检测到答题弹窗，开始自动答题...", "WARN")
        
        try:
            await asyncio.sleep(2)

            # 查找题目
            question_selectors = [
                '.quiz-question-text',
                '.question-text',
                '.subject-title',
                '.question-title',
                '[class*="question"]',
                '.quiz-question',
            ]
            
            questions = []
            for selector in question_selectors:
                try:
                    els = await self.page.query_selector_all(selector)
                    if els:
                        questions = els
                        self.log(f"找到 {len(questions)} 个题目")
                        break
                except:
                    continue

            if not questions:
                self.log("未找到题目，尝试其他方式...")
                quiz_area = await self.page.query_selector('.quiz-modal, .quiz-container, [class*="quiz"], [class*="question"]')
                if quiz_area:
                    questions = [quiz_area]

            # 选择答案
            option_selectors = [
                'input[type="radio"]',
                'input[type="checkbox"]',
                '.option-item',
                '.answer-option',
                '[class*="option"]',
                '[class*="choice"]',
            ]
            
            for selector in option_selectors:
                try:
                    options = await self.page.query_selector_all(selector)
                    if options and len(options) > 0:
                        self.log(f"找到 {len(options)} 个选项")
                        for opt in options[:4]:
                            try:
                                if await opt.is_visible():
                                    await opt.click()
                                    await asyncio.sleep(0.3)
                            except:
                                continue
                        break
                except:
                    continue

            # 提交
            submit_selectors = [
                '.submit-btn',
                '.confirm-btn',
                '.sure-btn',
                '.submit-question-btn',
                '[class*="submit"]',
                'button:has-text("提交")',
                'button:has-text("确定")',
            ]
            
            for selector in submit_selectors:
                try:
                    btn = await self.page.query_selector(selector)
                    if btn and await btn.is_visible():
                        await btn.click()
                        self.log("✅ 已提交答案")
                        await asyncio.sleep(2)
                        break
                except:
                    continue

            # 关闭
            if not submitted:
                close_selectors = ['.el-icon-close', '.close-btn', '[class*="close"]']
                for selector in close_selectors:
                    try:
                        close_btn = await self.page.query_selector(selector)
                        if close_btn:
                            await close_btn.click()
                            break
                    except:
                        continue

            return True

        except Exception as e:
            self.log(f"答题处理出错: {e}", "ERROR")
            return False

    async def check_popups(self):
        """检查并处理弹窗"""
        try:
            dialog_selectors = [
                '.el-dialog',
                '[role="dialog"]',
                '.quiz-modal',
                '.quiz-container',
                '[class*="quiz-modal"]',
                '[class*="question-modal"]',
            ]
            
            for selector in dialog_selectors:
                try:
                    dialog = await self.page.query_selector(selector)
                    if dialog and await dialog.is_visible():
                        text = await dialog.text_content()
                        if any(kw in text.lower() for kw in ['quiz', 'question', '答题', '题目', '选项', '答案']):
                            await self.handle_quiz()
                            return True
                except:
                    pass

            # 关闭广告
            close_btn = await self.page.query_selector('.el-icon-close, .close-btn, [class*="close"]')
            if close_btn:
                try:
                    if await close_btn.is_visible():
                        await close_btn.click()
                        await asyncio.sleep(1)
                except:
                    pass

            return False
        except:
            return False

    async def play_video(self, video_info: dict) -> bool:
        """播放视频"""
        title = video_info.get('title', 'Unknown')[:50]
        self.log(f"▶ 开始播放: {title}")

        try:
            # 点击视频元素
            if video_info.get('element'):
                try:
                    await video_info['element'].click()
                    await asyncio.sleep(3)
                except Exception as e:
                    self.log(f"点击元素失败: {e}")
            
            # 等待视频加载
            for attempt in range(10):
                try:
                    video_elements = await self.page.query_selector_all('video')
                    if video_elements:
                        for v in video_elements:
                            src = await v.get_attribute('src')
                            if src and 'blob:' not in src and len(src) > 10:
                                self.log(f"✅ 视频已加载")
                                break
                        break
                except:
                    pass
                await asyncio.sleep(1)
            
            await asyncio.sleep(2)

            # 播放
            played = False
            
            # 方式1: 点击播放按钮
            for selector in ['.vjs-big-play-button', '.play-btn', '.video-play-btn', '[class*="play"]', '[class*="player"]']:
                try:
                    btns = await self.page.query_selector_all(selector)
                    for btn in btns:
                        if await btn.is_visible():
                            await btn.click()
                            await asyncio.sleep(1)
                            played = True
                            break
                    if played:
                        break
                except:
                    continue

            # 方式2: JS播放
            try:
                result = await self.page.evaluate("""
                    () => {
                        const videos = document.querySelectorAll('video');
                        for (let v of videos) {
                            if (v.offsetParent !== null) {
                                if (v.paused) {
                                    v.play().then(() => {}).catch(() => {});
                                }
                                v.playbackRate = arguments[0];
                            }
                        }
                        return { played: true };
                    }
                """, config.PLAYBACK_SPEED)
                if result:
                    played = True
                    self.log(f"✅ 已设置播放速度: {config.PLAYBACK_SPEED}x")
            except Exception as e:
                self.log(f"JS播放失败: {e}")

            return played

        except Exception as e:
            self.log(f"❌ 播放视频失败: {e}", "ERROR")
            return False

    async def wait_for_video_complete(self, video_info: dict) -> bool:
        """等待视频播放完成"""
        title = video_info.get('title', 'Unknown')[:50]
        video_key = f"{config.COURSE_ID}_{video_info.get('index', 0)}"
        
        if video_key in self.completed_videos:
            self.log(f"⏭️ 视频已完成后跳过: {title}")
            return True

        self.log(f"⏳ 等待视频完成: {title}")
        self.log(f"   (完成后阈值: {config.MIN_WATCH_PERCENT*100}%)")

        last_progress = -1
        stuck_count = 0
        check_count = 0

        while True:
            check_count += 1
            
            try:
                await self.check_popups()

                progress_data = await self.page.evaluate("""
                    () => {
                        const videos = document.querySelectorAll('video');
                        for (let v of videos) {
                            if (v.offsetParent !== null) {
                                return {
                                    current: v.currentTime,
                                    duration: v.duration,
                                    paused: v.paused,
                                    ended: v.ended
                                };
                            }
                        }
                        return null;
                    }
                """)
                
                if progress_data:
                    cur = progress_data.get('current', 0)
                    dur = progress_data.get('duration', 0)
                    paused = progress_data.get('paused', True)
                    ended = progress_data.get('ended', False)
                    
                    if ended or (dur > 0 and cur / dur >= config.MIN_WATCH_PERCENT):
                        self.log(f"✅ 视频完成! ({cur:.0f}s / {dur:.0f}s)")
                        self.completed_videos.add(video_key)
                        self.total_completed += 1
                        self._save_checkpoint()
                        return True
                    
                    if dur > 0:
                        pct = (cur / dur) * 100
                        progress = int(pct)
                        if progress != last_progress and progress % 10 == 0:
                            self.log(f"📺 {progress:.0f}% ({cur:.0f}s / {dur:.0f}s)")
                            last_progress = progress
                        
                        if cur == last_progress and not paused:
                            stuck_count += 1
                            if stuck_count > 30:
                                self.log("⚠️ 视频卡住，尝试刷新...")
                                await self.page.reload()
                                await asyncio.sleep(5)
                                await self.play_video(video_info)
                                stuck_count = 0
                        else:
                            stuck_count = 0
                            last_progress = int(cur)
                    
                    if paused and cur > 5:
                        self.log("⏸ 视频暂停，尝试恢复...")
                        try:
                            await self.page.evaluate("""
                                () => {
                                    const videos = document.querySelectorAll('video');
                                    videos.forEach(v => {
                                        if (!v.paused) return;
                                        v.play().catch(() => {});
                                    });
                                }
                            """)
                            await asyncio.sleep(2)
                        except:
                            pass
                else:
                    self.log("⚠️ 未检测到视频元素")
                    await asyncio.sleep(3)
                    video_elements = await self.page.query_selector_all('video')
                    if not video_elements:
                        return False

                await asyncio.sleep(2)
                
                if check_count > 300:
                    self.log("⚠️ 视频等待超时，跳过")
                    return True

            except Exception as e:
                self.log(f"检查进度出错: {e}", "ERROR")
                await asyncio.sleep(2)

    async def run(self):
        """运行主流程"""
        self.log("=" * 60)
        self.log("  智慧职教自动播放器 v2.1")
        self.log("  修复: 登录后扫描 + 滑块验证")
        self.log("=" * 60)

        try:
            # 1. 初始化浏览器
            await self.init_browser()

            # 2. 登录
            if not self.is_logged_in:
                if not await self.login():
                    self.log("❌ 登录失败，程序退出", "ERROR")
                    return

            # 3. 登录成功后，等待页面稳定
            self.log("等待页面稳定...")
            await asyncio.sleep(5)

            # 4. 导航到课程
            if not await self.navigate_to_course():
                self.log("❌ 无法导航到课程，程序退出", "ERROR")
                return

            # 5. 获取视频列表
            videos = await self.get_video_list()
            
            if not videos:
                self.log("❌ 未找到任何视频", "ERROR")
                self.log("提示: 请检查COURSE_ID是否正确，或截图debug_page.png分析页面")
                return

            self.log(f"📋 共 {len(videos)} 个视频")

            # 6. 逐个处理视频
            for i, video in enumerate(videos):
                self.log("-" * 40)
                self.log(f"📌 进度: {i+1}/{len(videos)}")
                
                video_key = f"{config.COURSE_ID}_{video.get('index', 0)}"
                if video_key in self.completed_videos:
                    self.log("⏭️ 已完成后跳过")
                    continue

                play_ok = await self.play_video(video)
                if not play_ok:
                    self.log("⚠️ 播放失败，尝试继续...")
                    await asyncio.sleep(5)
                
                complete_ok = await self.wait_for_video_complete(video)
                if not complete_ok:
                    self.log("⚠️ 视频未正常完成，尝试下一章节")
                
                await asyncio.sleep(config.CHAPTER_WAIT_TIME)

            self.log("=" * 60)
            self.log(f"🎉 全部完成! 共处理 {self.total_completed} 个视频")
            self.log("=" * 60)

        except KeyboardInterrupt:
            self.log("⚠️ 用户中断，程序退出")
        except Exception as e:
            self.log(f"❌ 程序出错: {e}", "ERROR")
        finally:
            await self.close()
            self._save_checkpoint()


async def main():
    """主入口"""
    print("")
    print("=" * 60)
    print("  🎓 智慧职教自动播放器 v2.1")
    print("  📺 自动刷视频 + 自动答题")
    print("  🔧 修复: 登录后扫描 + 滑块验证处理")
    print("=" * 60)
    print("")
    
    player = ZhidaoPlayerV2()
    await player.run()


if __name__ == "__main__":
    asyncio.run(main())
