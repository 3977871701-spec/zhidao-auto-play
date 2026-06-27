# -*- coding: utf-8 -*-
"""
雨课堂考试自动答题模块 v7.1 - 全自动
- 自动进入考试（点击开始答题 → 自动破解验证码 → 点击开始）
- 提取所有题目（10单选+10多选+10判断）
- 用搜索引擎找答案
- 自动填入答案
- 自动交卷
"""

import time
import json
import re
import sys
import os
import random
import base64
import pyautogui

sys.stdout.reconfigure(encoding='utf-8')

from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from io import BytesIO


# ============================================================
# 真实鼠标点击（用pyautogui模拟）
# ============================================================

def real_click_element(driver, element, log_func=None):
    """
    用真实鼠标点击页面元素：
    1. JS获取元素相对视口的中心坐标
    2. 加上浏览器窗口屏幕位置
    3. pyautogui.click() 模拟真实鼠标按下
    """
    def log(msg):
        if log_func:
            log_func(msg)
        else:
            print(msg)

    try:
        # 滚动到元素居中
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", element)
        time.sleep(0.5)

        # 获取元素相对视口的中心坐标
        rect = driver.execute_script("""
            var r = arguments[0].getBoundingClientRect();
            return {x: r.left + r.width/2, y: r.top + r.height/2};
        """, element)

        # 获取浏览器窗口在屏幕上的位置
        win_x = driver.execute_script("return window.screenX || window.screenLeft || 0;")
        win_y = driver.execute_script("return window.screenY || window.screenTop || 0;")

        # 浏览器顶部边框（工具栏+标签栏+地址栏）
        # 注意：不能除以2，因为顶部有地址栏/标签栏，底部几乎没有
        outer_h = driver.execute_script("return window.outerHeight;")
        inner_h = driver.execute_script("return window.innerHeight;")
        outer_w = driver.execute_script("return window.outerWidth;")
        inner_w = driver.execute_script("return window.innerWidth;")
        # 顶部偏移 = 整个差值减去底部边框（约8px）
        border_top = (outer_h - inner_h) - 8
        border_left = (outer_w - inner_w) / 2

        # 最终屏幕坐标
        sx = int(rect['x'] + win_x + border_left)
        sy = int(rect['y'] + win_y + border_top)

        log(f"    🖱️ 点击 ({sx}, {sy})")
        pyautogui.moveTo(sx, sy, duration=0.2)
        time.sleep(random.uniform(0.05, 0.15))
        pyautogui.click()
        time.sleep(0.5)
        return True
    except Exception as e:
        log(f"    ⚠️ 鼠标点击失败: {e}")
        return False


def find_and_real_click(driver, keywords, log_func=None):
    """
    在页面上找到文字匹配的可见元素，用真实鼠标点击。
    keywords: ['开始答题', '继续答题', '答题', '开始']
    返回: True/False
    """
    def log(msg):
        if log_func:
            log_func(msg)
        else:
            print(msg)

    for keyword in keywords:
        try:
            elements = driver.execute_script(f'''
                var results = [];
                var els = document.querySelectorAll('div, span, button, a, p, li');
                for (var i = 0; i < els.length; i++) {{
                    if (els[i].textContent.trim() === '{keyword}') {{
                        // 只保留最内层匹配元素
                        var isParent = false;
                        for (var j = 0; j < results.length; j++) {{
                            if (results[j].contains(els[i])) isParent = true;
                        }}
                        for (var j = 0; j < results.length; j++) {{
                            if (els[i].contains(results[j])) {{ results.splice(j, 1); j--; }}
                        }}
                        if (!isParent) results.push(els[i]);
                    }}
                }}
                return results;
            ''')
            if elements:
                for el in elements:
                    visible = driver.execute_script('''
                        var r = arguments[0].getBoundingClientRect();
                        return r.width > 0 && r.height > 0 &&
                               r.top >= -100 && r.bottom <= window.innerHeight + 100;
                    ''', el)
                    if visible:
                        log(f"    🎯 找到: '{keyword}'")
                        return real_click_element(driver, el, log_func)
        except Exception as e:
            pass
    return False


# ============================================================
# 浏览器连接
# ============================================================

def connect_edge(port):
    options = Options()
    options.add_argument(f"--remote-debugging-port={port}")
    options.add_experimental_option("debuggerAddress", f"localhost:{port}")
    service = Service()
    return webdriver.Edge(service=service, options=options)


# ============================================================
# 验证码自动破解
# ============================================================

def solve_captcha(driver, log_func=None):
    """自动破解腾讯滑块验证码，最多重试5次"""
    from PIL import Image

    def log(msg):
        if log_func:
            log_func(msg)
        else:
            print(msg)

    log("🔐 检测到验证码，自动破解中...")

    # 找可见的验证码iframe
    captcha_frame = None
    for iframe in driver.find_elements(By.TAG_NAME, 'iframe'):
        src = iframe.get_attribute('src') or ''
        if ('captcha' in src or 'turing' in src):
            try:
                if iframe.is_displayed():
                    captcha_frame = iframe
                    break
            except:
                pass

    if not captcha_frame:
        log("  ⚠️ 未找到可见的验证码iframe，可能已消失")
        return True  # 验证码可能已经消失了

    for attempt in range(5):
        log(f"  第{attempt+1}次尝试...")

        # 每次重新切换到iframe（因为重试可能需要）
        try:
            driver.switch_to.default_content()
            time.sleep(0.5)

            # 检查验证码是否还可见
            still_visible = False
            for iframe in driver.find_elements(By.TAG_NAME, 'iframe'):
                src = iframe.get_attribute('src') or ''
                if ('captcha' in src or 'turing' in src):
                    try:
                        if iframe.is_displayed():
                            still_visible = True
                            captcha_frame = iframe
                            break
                    except:
                        pass

            if not still_visible:
                log("  ✅ 验证码已消失!")
                return True

            driver.switch_to.frame(captcha_frame)
            time.sleep(1)
        except Exception as e:
            log(f"  ⚠️ 切换iframe失败: {e}")
            continue

        # 获取canvas图像数据
        canvas_info = driver.execute_script('''
            var canvases = document.querySelectorAll('canvas');
            var result = {count: canvases.length, bgUrl: '', sliceUrl: ''};
            for (var i = 0; i < canvases.length; i++) {
                try {
                    var url = canvases[i].toDataURL('image/png');
                    var cls = (canvases[i].className || '').toLowerCase();
                    if (i === 0 && !result.bgUrl) result.bgUrl = url;
                    if (i === 1 && !result.sliceUrl) result.sliceUrl = url;
                    if (cls.indexOf('bg') > -1 && !result.bgUrl) result.bgUrl = url;
                    if (cls.indexOf('slice') > -1 && !result.sliceUrl) result.sliceUrl = url;
                    if (cls.indexOf('puzzle') > -1 && !result.sliceUrl) result.sliceUrl = url;
                } catch(e) {}
            }
            return JSON.stringify(result);
        ''')

        try:
            info = json.loads(canvas_info)
        except:
            log("  ⚠️ 无法读取canvas数据")
            continue

        if not info.get('bgUrl'):
            log("  ⚠️ 背景图片为空")
            continue

        # 分析缺口位置
        gap_x = _analyze_gap(info.get('bgUrl'), info.get('sliceUrl'))

        if gap_x is None:
            gap_x = random.randint(100, 200)
            log(f"  📏 启发式缺口位置: {gap_x}")

        # 找滑块元素
        slider = driver.execute_script('''
            var sels = ['.tc-slider-btn', '.slider-btn', '[class*="slider"]',
                       '[id*="slider"]', '.tc-fail-btn'];
            for (var s = 0; s < sels.length; s++) {
                var el = document.querySelector(sels[s]);
                if (el && el.offsetParent !== null) {
                    var rect = el.getBoundingClientRect();
                    if (rect.width > 20 && rect.width < 100) return el;
                }
            }
            // 按cursor找
            var all = document.querySelectorAll('*');
            for (var i = 0; i < all.length; i++) {
                var r = all[i].getBoundingClientRect();
                var cs = window.getComputedStyle(all[i]);
                if (r.width > 20 && r.width < 100 && r.height > 20 && r.height < 100 &&
                    (cs.cursor === 'move' || cs.cursor === 'pointer' || cs.cursor === 'grab')) {
                    return all[i];
                }
            }
            return null;
        ''')

        if not slider:
            log("  ⚠️ 未找到滑块")
            continue

        # 模拟人类拖动
        try:
            _human_drag(driver, slider, gap_x)
        except Exception as e:
            log(f"  ⚠️ 拖动出错: {e}")
            continue

        time.sleep(2)

        # 检查结果
        driver.switch_to.default_content()
        time.sleep(1)

        # 检查验证码是否消失
        captcha_gone = True
        for iframe in driver.find_elements(By.TAG_NAME, 'iframe'):
            src = iframe.get_attribute('src') or ''
            if ('captcha' in src or 'turing' in src):
                try:
                    if iframe.is_displayed():
                        captcha_gone = False
                except:
                    pass

        if captcha_gone:
            log("  ✅ 验证码通过!")
            return True
        else:
            log("  ⚠️ 验证未通过，重试...")
            time.sleep(2)

    driver.switch_to.default_content()
    log("❌ 验证码破解失败")
    return False


def _analyze_gap(bg_data_url, slice_data_url):
    """分析缺口X坐标"""
    from PIL import Image

    try:
        header, data = bg_data_url.split(',', 1)
        bg_img = Image.open(BytesIO(base64.b64decode(data)))
        bg_w, bg_h = bg_img.size
        pixels = bg_img.load()

        # 计算每列的平均亮度
        col_avg = []
        for x in range(bg_w):
            vals = []
            for y in range(0, bg_h, 2):
                try:
                    p = pixels[x, y]
                    if len(p) >= 3:
                        vals.append((p[0] + p[1] + p[2]) / 3)
                except:
                    pass
            col_avg.append(sum(vals) / len(vals) if vals else 128)

        # 计算相邻列差值，找最大突变区域
        diffs = []
        for i in range(1, len(col_avg)):
            diffs.append(abs(col_avg[i] - col_avg[i-1]))

        # 找差值之和最大的50px窗口（缺口宽度通常40-60px）
        best_pos = None
        best_sum = 0
        window = 50
        for start in range(15, len(diffs) - window):
            s = sum(diffs[start:start + window])
            if s > best_sum:
                best_sum = s
                best_pos = start

        if best_pos:
            return best_pos + window // 2

    except Exception as e:
        pass

    return None


def _human_drag(driver, slider, distance):
    """模拟人类拖动滑块"""
    actions = ActionChains(driver, duration=30)
    actions.move_to_element(slider)
    actions.pause(random.randint(100, 300))
    actions.click_and_hold(slider)
    actions.pause(random.randint(50, 150))

    moved = 0
    while moved < distance:
        remaining = distance - moved
        progress = moved / distance if distance > 0 else 1

        if progress < 0.3:
            step = max(3, int(remaining * random.uniform(0.2, 0.4)))
        elif progress < 0.7:
            step = max(2, int(remaining * random.uniform(0.1, 0.25)))
        else:
            step = max(1, int(remaining * random.uniform(0.05, 0.15)))

        step = min(step, remaining)
        y_jitter = random.randint(-1, 1)
        actions.move_by_offset(step, y_jitter)
        moved += step

        if moved < distance:
            actions.pause(random.randint(5, 30))

    actions.pause(random.randint(150, 400))
    actions.release()
    actions.perform()


def _activate_browser_window(driver, log_func=None):
    """激活浏览器窗口到前台（pyautogui需要窗口在最前面）"""
    def log(msg):
        if log_func:
            log_func(msg)
        else:
            print(msg)
    try:
        # 用JS在页面上弹一个短暂的事件让窗口获得焦点
        driver.execute_script("window.focus();")
        time.sleep(0.3)

        # 用win32gui激活窗口（如果可用）
        try:
            import win32gui
            import win32con
            hwnd = win32gui.GetForegroundWindow()
            # 获取窗口标题找Edge
            def callback(h, result):
                title = win32gui.GetWindowText(h)
                if 'Microsoft Edge' in title or 'Edge' in title:
                    result.append(h)
            windows = []
            win32gui.EnumWindows(callback, windows)
            for h in windows:
                # 确保不是最小化的
                if win32gui.IsWindowVisible(h):
                    win32gui.ShowWindow(h, win32con.SW_RESTORE)
                    win32gui.SetForegroundWindow(h)
                    time.sleep(0.5)
                    log("  🪟 已激活浏览器窗口")
                    return True
        except ImportError:
            log("  ⚠️ 无win32gui，尝试备用方式")
            # 备用：用Alt+Tab模拟
            pyautogui.keyDown('alt')
            time.sleep(0.1)
            pyautogui.press('tab')
            time.sleep(0.1)
            pyautogui.keyUp('alt')
            time.sleep(0.5)
            return True
    except Exception as e:
        log(f"  ⚠️ 激活窗口失败: {e}")
    return False


# ============================================================
# 进入考试
# ============================================================

def enter_exam(driver, log_func=None):
    """
    自动进入考试，用真实鼠标点击按钮：
    1. 鼠标点击"开始答题"/"继续答题"
    2. 如果弹验证码 → 自动破解
    3. 鼠标点击"答题"/"开始"
    """
    def log(msg):
        if log_func:
            log_func(msg)
        else:
            print(msg)

    # 已在答题页？
    if _is_in_exam(driver):
        log("✅ 已在考试答题页面")
        return True

    log("📝 自动进入考试...")

    # 激活浏览器窗口到前台
    _activate_browser_window(driver, log_func)

    # === 第1步：用真实鼠标点击"开始答题"/"继续答题" ===
    for attempt in range(5):
        if _is_in_exam(driver):
            return True

        log(f"  🔍 查找'开始答题'按钮 (第{attempt+1}次)...")

        clicked = find_and_real_click(driver,
            ['开始答题', '继续答题', '开始作答', '答题'], log_func)

        if not clicked:
            # 试 .linkkk CSS选择器
            try:
                btns = driver.find_elements(By.CSS_SELECTOR, '.linkkk')
                for btn in btns:
                    if btn.is_displayed():
                        clicked = real_click_element(driver, btn, log_func)
                        if clicked:
                            break
            except:
                pass

        if clicked:
            break
        time.sleep(2)

    time.sleep(4)

    # === 切换到考试窗口（点击"开始答题"后可能打开了新窗口）===
    log("  🔄 检查窗口...")
    for h in driver.window_handles:
        try:
            driver.switch_to.window(h)
            if 'examination.xuetangx.com' in driver.current_url:
                log(f"  ✅ 找到考试窗口")
                break
        except:
            pass
    time.sleep(2)

    # 检查是否已在答题页
    if _is_in_exam(driver):
        log("✅ 已进入答题页面!")
        return True

    # === 检查验证码 ===
    has_captcha = False
    for iframe in driver.find_elements(By.TAG_NAME, 'iframe'):
        src = iframe.get_attribute('src') or ''
        if ('captcha' in src or 'turing' in src):
            try:
                if iframe.is_displayed():
                    has_captcha = True
                    break
            except:
                pass

    if has_captcha:
        log("  🔐 检测到验证码，自动破解...")
        ok = solve_captcha(driver, log_func)
        if ok:
            log("  ✅ 验证码通过!")
        else:
            log("  ⏳ 验证码破解失败，等待手动完成（120秒）...")
            for w in range(40):
                time.sleep(3)
                still = False
                for iframe in driver.find_elements(By.TAG_NAME, 'iframe'):
                    src = iframe.get_attribute('src') or ''
                    if 'captcha' in src or 'turing' in src:
                        try:
                            if iframe.is_displayed():
                                still = True
                        except:
                            pass
                if not still:
                    log("  ✅ 验证码已消失!")
                    break
            time.sleep(2)

    # === 第2步：点击"开始"按钮（el-message-box弹窗里的按钮）===
    # 先激活浏览器窗口到前台（pyautogui需要窗口在最前面）
    time.sleep(1)
    _activate_browser_window(driver, log_func)

    for attempt in range(8):
        if _is_in_exam(driver):
            log("✅ 已进入答题页面!")
            return True

        log(f"  🔍 查找'开始'按钮 (第{attempt+1}次)...")

        clicked = False

        # 方式1: 用 find_and_real_click 搜索所有元素（最宽泛）
        clicked = find_and_real_click(driver, ['开始'], log_func)

        if not clicked:
            # 方式2: 专门找 el-message-box 里的 button
            try:
                msg_box = driver.find_elements(By.CSS_SELECTOR, '.el-message-box')
                if msg_box:
                    for box in msg_box:
                        if box.is_displayed():
                            btns = box.find_elements(By.TAG_NAME, 'button')
                            for btn in btns:
                                text = btn.text.strip()
                                if '开始' in text:
                                    clicked = real_click_element(driver, btn, log_func)
                                    if clicked:
                                        break
                if not clicked:
                    # 方式3: 找所有可见的 button，匹配文字包含"开始"
                    for btn in driver.find_elements(By.TAG_NAME, 'button'):
                        try:
                            if btn.is_displayed():
                                text = btn.text.strip()
                                if text == '开始' or text.startswith('开始'):
                                    clicked = real_click_element(driver, btn, log_func)
                                    if clicked:
                                        break
                        except:
                            pass
            except:
                pass

        if not clicked:
            # 方式4: JS暴力点击
            try:
                result = driver.execute_script('''
                    var btns = document.querySelectorAll('button');
                    for (var i = 0; i < btns.length; i++) {
                        if (btns[i].offsetParent !== null &&
                            btns[i].textContent.trim() === '开始') {
                            btns[i].click();
                            return 'clicked';
                        }
                    }
                    // 也找span/a/div等
                    var all = document.querySelectorAll('span, a, div');
                    for (var i = 0; i < all.length; i++) {
                        var t = all[i].textContent.trim();
                        if (t === '开始' && all[i].offsetParent !== null &&
                            all[i].getBoundingClientRect().width > 0) {
                            all[i].click();
                            return 'clicked span';
                        }
                    }
                    return 'not found';
                ''')
                if 'clicked' in str(result):
                    log(f"  ✅ JS点击: {result}")
                    clicked = True
            except:
                pass

        if clicked:
            time.sleep(3)
        else:
            log("  ⏳ 未找到'开始'按钮，重试...")
            time.sleep(2)

    if _is_in_exam(driver):
        log("✅ 已进入答题页面!")
        return True

    log("⚠️ 未能自动进入考试")
    return False


def _is_in_exam(driver):
    """检查是否已在考试答题页面"""
    try:
        url = driver.current_url
        # 已跳转到 examination.xuetangx.com 的答题页
        if 'examination.xuetangx.com' in url and '/exam/' in url:
            return True
        # 页面上有题目
        questions = driver.find_elements(By.CSS_SELECTOR,
            '.subject-item .exercise-item, .exam-question, .question-item')
        if len(questions) >= 5:
            return True
    except:
        pass
    return False


# ============================================================
# 提取题目
# ============================================================

def extract_questions(driver, log_func=None):
    """从考试页面提取所有题目（增强版：多种选择器+详细日志）"""
    def log(msg):
        if log_func:
            log_func(msg)
        else:
            print(msg)

    # 第一步：诊断页面DOM结构（打印给调试用）
    try:
        dom_diag = driver.execute_script('''
            var info = [];
            // 试各种选择器
            var sels = [
                '.subject-item .exercise-item',
                '.exercise-item', 
                '.subject-item',
                '.el-form-item',
                '.question-wrap',
                '.quiz-body .question-item',
                '.exam-paper .question',
            ];
            for (var s = 0; s < sels.length; s++) {
                var els = document.querySelectorAll(sels[s]);
                info.push(sels[s] + ' => ' + els.length);
            }
            // 看页面整体结构
            info.push('--- page structure ---');
            var mainEls = document.querySelectorAll('main, #app, .exam-container, .quiz-container, .paper-body, .exam-body');
            for (var i = 0; i < mainEls.length; i++) {
                info.push('container: ' + mainEls[i].tagName + '.' + mainEls[i].className.substring(0, 60));
            }
            // 看有多少radio/checkbox
            var radios = document.querySelectorAll('.el-radio');
            var cbs = document.querySelectorAll('.el-checkbox');
            info.push('total radios: ' + radios.length);
            info.push('total checkboxes: ' + cbs.length);
            // 看前几个radio的value
            for (var i = 0; i < Math.min(radios.length, 10); i++) {
                var inp = radios[i].querySelector('input');
                var label = radios[i].querySelector('.el-radio__label');
                var v = inp ? inp.value : '?';
                var t = label ? label.textContent.trim().substring(0, 30) : '?';
                info.push('radio[' + i + '] value=' + v + ' label=' + t);
            }
            for (var i = 0; i < Math.min(cbs.length, 10); i++) {
                var inp = cbs[i].querySelector('input');
                var label = cbs[i].querySelector('.el-checkbox__label');
                var v = inp ? inp.value : '?';
                var t = label ? label.textContent.trim().substring(0, 30) : '?';
                info.push('checkbox[' + i + '] value=' + v + ' label=' + t);
            }
            return info.join('\\n');
        ''')
        log("🔍 DOM诊断:")
        for line in dom_diag.split('\n'):
            log(f"  {line}")
    except Exception as e:
        log(f"  ⚠️ DOM诊断失败: {e}")

    # 第二步：用JS提取题目（增强版）
    js_code = '''
        var result = {selector: '', questions: []};
        // 多种选择器尝试
        var selectors = [
            '.subject-item .exercise-item',
            '.exercise-item', 
            '.subject-item',
            '.el-form-item.is-bordered-top',
            '.question-wrap',
            '.exam-paper .question',
            '.quiz-body .question-item'
        ];
        var items = [];
        for (var s = 0; s < selectors.length; s++) {
            items = document.querySelectorAll(selectors[s]);
            if (items.length > 0) {
                result.selector = selectors[s] + ' (' + items.length + ')';
                break;
            }
        }
        if (items.length === 0) {
            // 最后兜底：找所有包含 el-radio 或 el-checkbox 的父容器
            var allRadios = document.querySelectorAll('.el-radio');
            var parents = new Set();
            for (var i = 0; i < allRadios.length; i++) {
                var p = allRadios[i].closest('.exercise-item, .subject-item, .el-form-item, .question-wrap, [class*="question"], [class*="subject"]');
                if (p) parents.add(p);
            }
            var allCbs = document.querySelectorAll('.el-checkbox');
            for (var i = 0; i < allCbs.length; i++) {
                var p = allCbs[i].closest('.exercise-item, .subject-item, .el-form-item, .question-wrap, [class*="question"], [class*="subject"]');
                if (p) parents.add(p);
            }
            items = Array.from(parents);
            if (items.length > 0) result.selector = 'FALLBACK_PARENTS (' + items.length + ')';
        }

        for (var i = 0; i < items.length; i++) {
            var item = items[i];
            var q = {index: i + 1, type: 'unknown', question: '', options: {}};

            var cbs = item.querySelectorAll('.el-checkbox');
            var radios = item.querySelectorAll('.el-radio');

            q.radioCount = radios.length;
            q.checkboxCount = cbs.length;

            if (cbs.length > 0) {
                q.type = 'multiple';
            } else if (radios.length > 0) {
                // 判断是判断题还是单选题
                // 方式1: 检查radio input的value
                var hasTF = false;
                var hasLetter = false;
                radios.forEach(function(r) {
                    var inp = r.querySelector('input');
                    if (inp) {
                        var v = inp.value.trim().toUpperCase();
                        if (v === 'TRUE' || v === 'FALSE') hasTF = true;
                        if (v.length === 1 && v >= 'A' && v <= 'F') hasLetter = true;
                    }
                });
                // 方式2: 检查label内容（判断题label通常是"正确"/"错误"）
                if (!hasTF && !hasLetter) {
                    radios.forEach(function(r) {
                        var label = r.querySelector('.el-radio__label');
                        if (label) {
                            var t = label.textContent.trim();
                            if (t === '正确' || t === '错误') hasTF = true;
                        }
                    });
                }
                
                if (hasTF && !hasLetter) {
                    q.type = 'judge';
                } else {
                    q.type = 'single';
                }
            }

            // 提取题目文本
            var titleEl = item.querySelector('.subject-title, .question-title, .exercise-title, .el-form-item__label, .subject-describe');
            if (titleEl) {
                q.question = titleEl.textContent.trim();
            } else {
                // 向上找标题
                var header = item.querySelector('h3, h4, .title, .question-text, .stem, .subject-stem');
                if (header) {
                    q.question = header.textContent.trim();
                } else {
                    // 取第一个较长的文本元素
                    var textEls = item.querySelectorAll('p, span, div');
                    for (var j = 0; j < textEls.length; j++) {
                        var t = textEls[j].textContent.trim();
                        // 排除选项文本（选项通常以A. B.开头或很短）
                        if (t.length > 8 && t.length < 500 && !/^[A-F][.、．：:]/.test(t) && t !== '正确' && t !== '错误') {
                            q.question = t;
                            break;
                        }
                    }
                }
            }

            // 提取选项
            if (q.type === 'single' || q.type === 'multiple') {
                var labels = item.querySelectorAll('.el-radio__label, .el-checkbox__label');
                labels.forEach(function(label) {
                    var text = label.textContent.trim();
                    if (text.length > 0 && text.length < 200) {
                        // 匹配 "A." 或 "A、" 开头
                        var m = text.match(/^([A-Fa-f])[.、．：:\\s]/);
                        if (m) {
                            q.options[m[1].toUpperCase()] = text;
                        } else {
                            // 如果没有A.格式，按顺序分配字母
                            // 不分配，但记录原始文本
                            if (!q._rawLabels) q._rawLabels = [];
                            q._rawLabels.push(text);
                        }
                    }
                });
                
                // 如果通过label没提取到选项，尝试用input的value来构建
                if (Object.keys(q.options).length === 0 && (q.type === 'single' || q.type === 'multiple')) {
                    var selector2 = q.type === 'multiple' ? '.el-checkbox' : '.el-radio';
                    var els2 = item.querySelectorAll(selector2);
                    els2.forEach(function(el, idx) {
                        var inp = el.querySelector('input');
                        var label = el.querySelector('.el-radio__label, .el-checkbox__label');
                        var v = inp ? inp.value.trim().toUpperCase() : '';
                        var t = label ? label.textContent.trim() : '';
                        if (v && v.length === 1 && v >= 'A' && v <= 'F') {
                            q.options[v] = t.length > 0 ? v + '. ' + t : v;
                        } else if (t && t.length > 0) {
                            // 用顺序分配字母
                            var letter = String.fromCharCode(65 + idx);  // A, B, C, D...
                            q.options[letter] = letter + '. ' + t;
                        }
                    });
                }
            }
            if (q.type === 'judge') {
                q.options['true'] = '正确';
                q.options['false'] = '错误';
            }

            result.questions.push(q);
        }
        return JSON.stringify(result);
    '''

    try:
        result_str = driver.execute_script(js_code)
        parsed = json.loads(result_str)
        selector = parsed.get('selector', 'unknown')
        log(f"  📌 使用选择器: {selector}")
        questions = parsed.get('questions', [])
        return questions
    except Exception as e:
        log(f"  ⚠️ 提取题目失败: {e}")
        return []


# ============================================================
# 搜索答案
# ============================================================


def _build_prompt(question_text, options_text, q_type, current_answer=None):
    """根据题型构造AI提示词，支持作答和验证两种模式"""
    if current_answer:
        if q_type == 'judge':
            label = '正确' if current_answer == 'true' else '错误'
            return f"""验证判断题：题目：{question_text} 当前答案：{label}。如果正确回复"正确"，如果错误回复正确答案。只回复。"""
        else:
            return f"""验证选择题：题目：{question_text} {options_text} 当前答案：{current_answer}。如果正确回复"正确"，如果错误回复正确答案字母。只回复。"""

    if q_type == 'judge':
        return f"判断题，只回答正确或错误：{question_text}"
    elif q_type == 'multiple':
        return f"多选题，直接回复正确选项字母用逗号分隔如A,B,D：{question_text} {options_text}"
    else:
        return f"单选题，直接回复正确选项字母：{question_text} {options_text}"


def _call_ai_api(prompt):
    """
    调用AI API答题（Pollinations免费，不需要任何Key）。
    如果有智谱Key(ai_key.txt)则优先用智谱。
    """
    import requests

    # 优先：智谱官方API（如果有Key的话，速度快且稳定）
    api_key = ''
    key_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ai_key.txt')
    if os.path.exists(key_file):
        try:
            with open(key_file, 'r') as f:
                api_key = f.read().strip()
        except:
            pass
    if api_key:
        try:
            resp = requests.post(
                "https://open.bigmodel.cn/api/paas/v4/chat/completions",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={
                    "model": "glm-4-flash",
                    "messages": [
                        {"role": "system", "content": "你是专业答题助手，只输出答案字母或正确/错误，不要任何多余文字。"},
                        {"role": "user", "content": prompt}
                    ],
                    "temperature": 0.05, "max_tokens": 50
                }, timeout=15
            )
            data = resp.json()
            if 'choices' in data and data['choices']:
                c = data['choices'][0]['message']['content'].strip()
                if c and len(c) < 200:
                    return c
        except:
            pass

    # 免费：Pollinations AI（不需要Key，较慢约20-30s）
    try:
        resp = requests.post(
            "https://text.pollinations.ai/",
            json={
                "messages": [
                    {"role": "system", "content": "你是专业答题助手，只输出答案字母或正确/错误，不要任何多余文字。"},
                    {"role": "user", "content": prompt}
                ],
                "model": "openai", "temperature": 0
            }, timeout=25
        )
        text = resp.text.strip()
        if text and len(text) < 200:
            return text
    except:
        pass

    return None


def _parse_ai_response(text, q_type, verify_mode=False):
    """解析AI返回的答案文本，过滤无关内容"""
    if not text:
        return None
    text = text.strip()
    # 过滤无关返回（错误信息、拒绝回答等）
    skip_words = ['抱歉', '建议', '无法', '不能', '盗用', '风险', '不安全', '停止使用', 
                  '来源网站', '合法权益', '数据隐私', 'c.binjie', '作为AI']
    for w in skip_words:
        if w in text:
            return None

    if verify_mode:
        if text.startswith('正确') and len(text) <= 10:
            return '__correct__'
        if q_type == 'judge':
            return 'false' if '错误' in text[:10] else 'true'
        letters = re.findall(r'[A-F]', text.upper())
        if letters:
            return letters[0] if q_type == 'single' else ','.join(dict.fromkeys(letters))
        return None

    if q_type == 'judge':
        return 'false' if '错误' in text[:10] else 'true'

    # 只从简短回复中提取字母（长回复可能是解释而非答案）
    letters = re.findall(r'[A-F]', text.upper())
    if letters:
        seen = set()
        result = []
        for l in letters:
            if l not in seen:
                seen.add(l)
                result.append(l)
        # 单选：只取第一个字母
        # 多选：如果回复很短（<=20字符），取所有；否则只取第一个
        if q_type == 'single':
            return result[0]
        elif len(text) <= 20:
            return ','.join(result)
        else:
            return result[0]
    return None


def _baidu_search(question_text, q_type):
    """百度搜索原题找答案（增强版：搜索+结果提取）"""
    import urllib.request
    import urllib.parse

    # 搜索关键词：题目 + 答案/正确答案
    for keyword_suffix in ['答案', '正确答案', '']:
        query = urllib.parse.quote(f"{question_text} {keyword_suffix}")
        try:
            url = f"https://www.baidu.com/s?wd={query}"
            req = urllib.request.Request(url, headers={
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            })
            resp = urllib.request.urlopen(req, timeout=10)
            html = resp.read().decode('utf-8', errors='ignore')
            # 清除HTML标签
            clean = re.sub(r'<[^>]+>', ' ', html)
            # 多空格合并
            clean = re.sub(r'\s+', ' ', clean)

            # 匹配答案格式
            for p in [
                r'正确答案[是为：:\s]*([A-F]+)',
                r'答案[是为：:\s]*([A-F]+)',
                r'(?:答案是|答案为)[：:\s]*([A-F]+)',
                r'参考答案[：:\s]*([A-F]+)',
                r'标准答案[：:\s]*([A-F]+)',
                r'解析[：:]\s*.*?[答案是选]?([A-F])',
            ]:
                m = re.search(p, clean)
                if m:
                    return m.group(1).upper()

            # 判断题：统计关键词出现次数
            if q_type == 'judge':
                body = clean[:15000]
                # 更精确的判断题答案匹配
                true_patterns = [
                    r'(?:正确答案|答案|参考答案)[是为：:\s]*正确',
                    r'(?:回答|认为)[是为：:\s]*正确',
                ]
                false_patterns = [
                    r'(?:正确答案|答案|参考答案)[是为：:\s]*错误',
                    r'(?:回答|认为)[是为：:\s]*错误',
                ]
                for p in true_patterns:
                    if re.search(p, body):
                        return 'true'
                for p in false_patterns:
                    if re.search(p, body):
                        return 'false'
                # 统计
                tc = len(re.findall(r'正确', body))
                fc = len(re.findall(r'错误', body))
                if tc > fc + 2:
                    return 'true'
                elif fc > tc + 2:
                    return 'false'

            # 第一个关键词有结果就不搜索第二个了
            if keyword_suffix:
                return None
        except:
            pass
    return None


def _load_question_bank():
    """加载本地题库"""
    bank_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'question_bank.json')
    if os.path.exists(bank_path):
        try:
            with open(bank_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('questions', [])
        except:
            pass
    return []


def _match_question(question_text, q_type, bank):
    """
    在题库中模糊匹配题目，返回答案或None。
    多层匹配：完全 → 包含 → 去停用词 → 相似度
    """
    # 清理题目文本
    clean_q = re.sub(r'^[\d\s.、（）()]+', '', question_text.strip())
    clean_q = re.sub(r'[，。？?!！\s（）()]+$', '', clean_q).strip()
    if len(clean_q) < 4:
        return None

    # 去停用词版本
    stop_chars = '的在了和与是及等中一上下个有被把让给向从到我国当前年多少为以'
    q_core = re.sub(f'[{stop_chars}]', '', clean_q)
    q_core = re.sub(r'\s+', '', q_core)

    for item in bank:
        if item.get('type') != q_type:
            continue
        bank_q = item.get('question', '').strip()
        bank_q = re.sub(r'^[\d\s.、（）()]+', '', bank_q)
        bank_q = re.sub(r'[，。？?!！\s（）()]+$', '', bank_q).strip()
        if len(bank_q) < 4:
            continue

        bank_core = re.sub(f'[{stop_chars}]', '', bank_q)
        bank_core = re.sub(r'\s+', '', bank_core)

        # 1. 完全匹配
        if clean_q == bank_q:
            return item.get('answer')

        # 2. 互相包含（题目包含题库或反之）
        if clean_q in bank_q or bank_q in clean_q:
            return item.get('answer')

        # 3. 核心关键词完全匹配（去掉停用词后一样）
        if len(q_core) >= 8 and q_core == bank_core:
            return item.get('answer')

        # 4. 核心关键词包含关系
        if len(q_core) >= 10 and (q_core in bank_core or bank_core in q_core):
            return item.get('answer')

    return None


def _save_to_bank(question_text, options, q_type, answer):
    """将新答案保存到题库（AI搜到的答案也存起来）"""
    bank_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'question_bank.json')
    try:
        with open(bank_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except:
        data = {"name": "形势与政策题库", "version": "2025.4.15", "source": "搜狐/菜鸟答题网/百度搜索/AI", "questions": []}

    # 检查是否已存在
    for item in data['questions']:
        if item.get('question', '').strip() == question_text.strip():
            return  # 已存在不重复添加

    entry = {"type": q_type, "question": question_text.strip(), "answer": answer}
    if options and q_type != 'judge':
        entry["options"] = options

    data['questions'].append(entry)
    with open(bank_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# 全局题库缓存（避免每次答题都重新加载）
_question_bank_cache = None


def search_answer(question_text, options_text, q_type='single'):
    """
    智能搜索答案：题库 → 必应+AI(必应搜到的给AI参考) → 百度 → 纯AI
    """
    global _question_bank_cache

    # 1. 题库匹配（毫秒级）
    if _question_bank_cache is None:
        _question_bank_cache = _load_question_bank()
    if _question_bank_cache:
        result = _match_question(question_text, q_type, _question_bank_cache)
        if result:
            return result

    # 2. 必应搜索 + AI辅助
    bing_result = _bing_search(question_text, q_type)
    if bing_result and _is_valid_answer(bing_result, q_type, options_text):
        # 必应直接找到了答案格式（如"答案：B"）
        _save_if_valid(question_text, options_text, q_type, bing_result)
        return bing_result

    # 3. AI作答（如果必应返回了摘要，作为参考传给AI）
    prompt = _build_prompt(question_text, options_text, q_type)
    if bing_result and isinstance(bing_result, str) and len(bing_result) > 50:
        # 必应返回了搜索摘要（不是直接答案），加到提示词里
        prompt += f"\n\n以下是网上搜索到的参考信息：\n{bing_result[:1500]}"

    ai_text = _call_ai_api(prompt)
    if ai_text:
        answer = _parse_ai_response(ai_text, q_type)
        if answer and _is_valid_answer(answer, q_type, options_text):
            _save_if_valid(question_text, options_text, q_type, answer)
            return answer

    # 4. 百度搜索兜底
    result = _baidu_search(question_text, q_type)
    if result and _is_valid_answer(result, q_type, options_text):
        return result

    return None


def _save_if_valid(question_text, options_text, q_type, answer):
    """答案有效时保存到题库"""
    try:
        opts = {}
        if q_type != 'judge' and options_text:
            for m in re.finditer(r'([A-F])[.、:：]\s*(.+?)(?=[A-F][.、:：]|$)', options_text):
                opts[m.group(1)] = m.group(2).strip()
        _save_to_bank(question_text, opts, q_type, answer)
    except:
        pass


def _is_valid_answer(answer, q_type, options_text):
    """验证答案是否在选项范围内"""
    if not answer:
        return False
    if q_type == 'judge':
        return answer in ('true', 'false')
    if q_type == 'single':
        if len(answer) == 1 and 'A' <= answer.upper() <= 'F':
            # 如果有选项文本，验证字母在选项中
            if options_text:
                return answer.upper() in options_text.upper()
            return True
        return False
    if q_type == 'multiple':
        letters = answer.split(',')
        if options_text:
            for l in letters:
                if l.strip() not in options_text.upper():
                    return False
        return True
    return True


def _bing_search(question_text, q_type):
    """必应搜索，返回搜索结果摘要文本（可能含答案也可能没有）"""
    import urllib.request
    import urllib.parse
    query = urllib.parse.quote(f"{question_text} 答案")
    try:
        url = f"https://cn.bing.com/search?q={query}&setlang=zh-CN"
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept-Language': 'zh-CN,zh;q=0.9'
        })
        resp = urllib.request.urlopen(req, timeout=10)
        html = resp.read().decode('utf-8', errors='ignore')
        if len(html) < 5000:
            return None
        clean = re.sub(r'<[^>]+>', ' ', html)
        clean = re.sub(r'\s+', ' ', clean)

        # 先尝试直接匹配答案格式
        for p in [
            r'正确答案[是为：:\s]*([A-F]+)',
            r'答案[是为：:\s]*([A-F]+)',
            r'(?:答案是|答案为|参考答案)[：:\s]*([A-F]+)',
        ]:
            m = re.search(p, clean)
            if m:
                return m.group(1).upper()

        # 判断题特殊处理
        if q_type == 'judge':
            for p2 in [r'(?:正确答案|答案)[是为：:\s]*正确', r'(?:正确答案|答案)[是为：:\s]*错误']:
                if '错误' in p2 and re.search(p2, clean[:8000]):
                    return 'false'
                if '正确' in p2 and re.search(p2, clean[:8000]):
                    return 'true'
            # 统计
            body = clean[:8000]
            tc = len(re.findall(r'\b正确\b', body))
            fc = len(re.findall(r'\b错误\b', body))
            if tc > fc + 3:
                return 'true'
            elif fc > tc + 3:
                return 'false'

        # 返回搜索摘要（给AI做参考）
        return clean[:3000]
    except:
        pass
    return None


def verify_answer(question_text, options_text, q_type, current_answer):
    """
    验证已填答案是否正确。用AI检查。
    返回: None=答案正确或无法验证, 其他=修正后的答案
    """
    prompt = _build_prompt(question_text, options_text, q_type, current_answer)
    ai_text = _call_ai_api(prompt)
    if ai_text:
        result = _parse_ai_response(ai_text, q_type, verify_mode=True)
        if result == '__correct__':
            return None
        if result and result != current_answer:
            return result
    return None


# ============================================================
# 填入答案
# ============================================================

def fill_answer(driver, q_index, q_type, answer, log_func=None):
    """在页面上用真实鼠标点击填入答案"""
    def log(msg):
        if log_func:
            log_func(msg)
        else:
            print(msg)

    # 使用和 extract_questions 一样的选择器逻辑
    find_items_js = '''
        var selectors = [
            '.subject-item .exercise-item',
            '.exercise-item', 
            '.subject-item',
            '.el-form-item.is-bordered-top',
            '.question-wrap',
            '.exam-paper .question',
            '.quiz-body .question-item'
        ];
        var items = [];
        for (var s = 0; s < selectors.length; s++) {
            items = document.querySelectorAll(selectors[s]);
            if (items.length > 0) break;
        }
        if (items.length === 0) {
            var allEls = document.querySelectorAll('.el-radio, .el-checkbox');
            var parents = new Set();
            for (var i = 0; i < allEls.length; i++) {
                var p = allEls[i].closest('.exercise-item, .subject-item, .el-form-item, .question-wrap, [class*="question"], [class*="subject"]');
                if (p) parents.add(p);
            }
            items = Array.from(parents);
        }
        return items;
    '''

    items = driver.execute_script(find_items_js)
    if not items or q_index >= len(items):
        log(f"  ⚠️ 第{q_index+1}题：找不到题目元素 (items={len(items) if items else 0}, idx={q_index})")
        return "not found"

    # 用JS找到选项元素
    if q_type in ('single', 'judge'):
        js = f'''
            var items = arguments[0];
            var item = items[{q_index}];
            if (!item) return {{error: 'item not found'}};
            
            var selector = '.el-radio';
            var els = item.querySelectorAll(selector);
            
            var results = [];
            for (var i = 0; i < els.length; i++) {{
                var input = els[i].querySelector('input');
                var label = els[i].querySelector('.el-radio__label');
                results.push({{
                    value: input ? input.value : '',
                    text: label ? label.textContent.trim() : '',
                    checked: input ? input.checked : false
                }});
            }}
            
            // 找目标选项
            for (var i = 0; i < els.length; i++) {{
                var input = els[i].querySelector('input');
                if (input) {{
                    var v = input.value.trim();
                    // 匹配 true/false 或字母
                    if (v === '{answer}' || v.toUpperCase() === '{answer}') {{
                        return {{element: els[i], info: 'value=' + v + ' text=' + (els[i].querySelector('.el-radio__label') || {{}}).textContent.trim().substring(0, 20)}};
                    }}
                    // 对于判断题，如果value是字母格式，也检查label
                    var label = els[i].querySelector('.el-radio__label');
                    if (label) {{
                        var labelText = label.textContent.trim();
                        if ('{answer}' === 'true' && (labelText === '正确' || labelText.indexOf('正确') === 0)) {{
                            return {{element: els[i], info: 'label_match=true'}};
                        }}
                        if ('{answer}' === 'false' && (labelText === '错误' || labelText.indexOf('错误') === 0)) {{
                            return {{element: els[i], info: 'label_match=false'}};
                        }}
                    }}
                }}
            }}
            return {{error: 'option not found', answer: '{answer}', available: results}};
        '''
        found = driver.execute_script(js, items)
        if found and 'element' in found:
            el = found['element']
            driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
            time.sleep(0.2)
            real_click_element(driver, el, log_func)
            return f"ok: {answer} ({found.get('info', '')})"
        else:
            log(f"  ⚠️ 选项未找到: answer={answer}")
            if found and 'available' in found:
                for a in found['available']:
                    log(f"     可用: value={a['value']} text={a['text'][:30]} checked={a['checked']}")
            return f"option not found: {answer}"

    elif q_type == 'multiple':
        # 多选逐个点
        clicked = []
        for letter in answer:
            js_multi = f'''
                var items = arguments[0];
                var item = items[{q_index}];
                if (!item) return null;
                var cbs = item.querySelectorAll('.el-checkbox');
                for (var i = 0; i < cbs.length; i++) {{
                    var input = cbs[i].querySelector('input');
                    if (input) {{
                        var v = input.value.trim();
                        if (v === '{letter}' || v.toUpperCase() === '{letter}') {{
                            return cbs[i];
                        }}
                        var label = cbs[i].querySelector('.el-checkbox__label');
                        if (label && label.textContent.trim().indexOf('{letter}.') === 0) {{
                            return cbs[i];
                        }}
                    }}
                }}
                return null;
            '''
            el = driver.execute_script(js_multi, items)
            if el:
                driver.execute_script("arguments[0].scrollIntoView({block:'center'});", el)
                time.sleep(0.2)
                real_click_element(driver, el, log_func)
                clicked.append(letter)
                time.sleep(0.3)
            else:
                log(f"  ⚠️ 选项{letter}未找到")
        log(f"  多选已选: {','.join(clicked)}")
        return ','.join(clicked)
    else:
        return 'unknown'


# ============================================================
# 自动交卷
# ============================================================

def submit_exam(driver, log_func=None):
    """用真实鼠标点击自动交卷"""
    def log(msg):
        if log_func:
            log_func(msg)
        else:
            print(msg)

    log("📤 自动交卷...")

    # 用真实鼠标点击交卷按钮
    clicked = find_and_real_click(driver, ['交卷', '提交试卷', '提交'], log_func)
    if not clicked:
        log("  ⚠️ 未找到交卷按钮")
        return False

    time.sleep(3)

    # 处理 alert 确认框
    for _ in range(3):
        try:
            alert = driver.switch_to.alert
            log(f"  ⚠️ 弹窗: {alert.text}")
            alert.accept()
            time.sleep(2)
        except:
            break

    # 处理页面上的确认按钮
    time.sleep(2)
    find_and_real_click(driver, ['确定', '确认', '确认交卷', '我知道了'], log_func)

    log("  ✅ 交卷完成!")
    return True


# ============================================================
# 主流程
# ============================================================

def auto_exam(port, log_func=None, driver=None):
    """
    全自动答题流程
    """
    def log(msg):
        if log_func:
            log_func(msg)
        else:
            print(msg)

    # 1. 连接浏览器
    if driver is None:
        log("🔌 连接浏览器...")
        driver = connect_edge(port)
        time.sleep(2)

    # 2. 进入考试（如果还没在答题页面）
    if not _is_in_exam(driver):
        log("📝 进入考试...")
        if not enter_exam(driver, log_func):
            log("❌ 无法进入考试")
            return False
    else:
        log("✅ 已在考试答题页面")

    time.sleep(3)

    # 3. 提取题目
    log("📋 提取题目...")
    questions = extract_questions(driver, log_func)
    log(f"✅ 共 {len(questions)} 道题")

    single_n = sum(1 for q in questions if q['type'] == 'single')
    multi_n = sum(1 for q in questions if q['type'] == 'multiple')
    judge_n = sum(1 for q in questions if q['type'] == 'judge')
    unknown_n = sum(1 for q in questions if q['type'] == 'unknown')
    log(f"   单选:{single_n} 多选:{multi_n} 判断:{judge_n} 未知:{unknown_n}")

    # 打印每道题的简要信息方便调试
    for q in questions:
        idx = q['index']
        qt = q['type']
        qtxt = q.get('question', '')[:40]
        rc = q.get('radioCount', '?')
        cc = q.get('checkboxCount', '?')
        opts = q.get('options', {})
        log(f"  #{idx} [{qt}] r={rc} c={cc} opts={len(opts)} q={qtxt}")

    if not questions:
        log("❌ 未提取到题目")
        return False

    # 4. 逐题搜索答案并填入
    log("🔍 搜索答案并填入...")
    answers_map = {}  # {题号: 答案}
    no_answer = []

    for q in questions:
        idx = q['index']
        q_type = q['type']
        question_text = q.get('question', '')
        log(f"📌 第{idx}题 [{q_type}]: {question_text[:50]}")

        if not question_text:
            log(f"  ⚠️ 题目为空，跳过")
            no_answer.append(idx)
            continue

        # 如果是unknown类型，尝试根据radio/checkbox数量推断
        if q_type == 'unknown':
            rc = q.get('radioCount', 0)
            cc = q.get('checkboxCount', 0)
            if cc > 0:
                q_type = 'multiple'
                log(f"  ℹ️ 推断为多选题 (checkbox={cc})")
            elif rc > 0:
                # 检查是否是判断题
                q_type = 'single'  # 默认当作单选
                log(f"  ℹ️ 推断为单选题 (radio={rc})")

        if q_type == 'judge':
            answer = search_answer(question_text, '正确 错误', q_type)
            if answer:
                answers_map[idx] = answer
                label = '正确' if answer == 'true' else '错误'
                log(f"  → 🔎 答案: {label}")
                fill_answer(driver, idx - 1, q_type, answer, log_func)
            else:
                log(f"  ⚠️ 未找到答案，跳过")
                no_answer.append(idx)

        elif q_type in ('single', 'multiple'):
            opts = q.get('options', {})
            if not opts:
                # 如果没有提取到选项文本但知道有radio，仍然尝试答题
                rc = q.get('radioCount', 0)
                cc = q.get('checkboxCount', 0)
                if rc > 0 or cc > 0:
                    log(f"  ⚠️ 无选项文本但有{rc}个radio/{cc}个checkbox，尝试用题目搜索答案")
                    # 不传选项文本，让AI直接判断
                    options_text = ''
                else:
                    log(f"  ⚠️ 未提取到选项且无radio/checkbox，跳过")
                    no_answer.append(idx)
                    continue
            else:
                options_text = ' '.join(f"{k}.{v}" for k, v in opts.items())
            log(f"  选项: {options_text[:80] if options_text else '(无)'}")

            answer = search_answer(question_text, options_text, q_type)
            if answer:
                answers_map[idx] = answer
                log(f"  → 🔎 答案: {answer}")
                fill_answer(driver, idx - 1, q_type, answer, log_func)
            else:
                log(f"  ⚠️ 未找到答案，跳过")
                no_answer.append(idx)
        else:
            log(f"  ⚠️ 未知题型 [{q_type}]，跳过")
            no_answer.append(idx)

        time.sleep(0.3)

    # 5. 汇总
    answered = len(questions) - len(no_answer)
    log(f"{'='*40}")
    log(f"📊 初次答题完成: {answered}/{len(questions)}")

    # 6. 🔍 检查阶段：逐题验证答案，有错就修改
    log(f"{'='*40}")
    log("🔍 二次检查答案...")

    _activate_browser_window(driver, log_func)
    corrected = 0

    for q in questions:
        idx = q['index']
        q_type = q['type']

        if idx in no_answer or idx not in answers_map:
            continue

        question_text = q.get('question', '')
        current_answer = answers_map[idx]

        if q_type in ('single', 'multiple'):
            opts = q.get('options', {})
            options_text = ' '.join(f"{k}.{v}" for k, v in opts.items())
        else:
            options_text = '正确 错误'

        # 用AI验证当前答案
        log(f"  🔄 检查第{idx}题 (当前: {current_answer})...")
        fix = verify_answer(question_text, options_text, q_type, current_answer)

        if fix:
            # AI建议修正
            log(f"  ✏️ 修正第{idx}题: {current_answer} → {fix}")
            answers_map[idx] = fix

            # 先清除旧答案再选新的
            if q_type == 'multiple':
                # 多选：需要先清除所有已选
                for old_letter in current_answer.split(','):
                    find_items_js = '''
                        var selectors = [
                            '.subject-item .exercise-item',
                            '.exercise-item', '.subject-item',
                            '.el-form-item.is-bordered-top', '.question-wrap'
                        ];
                        var items = [];
                        for (var s = 0; s < selectors.length; s++) {
                            items = document.querySelectorAll(selectors[s]);
                            if (items.length > 0) break;
                        }
                        return items;
                    '''
                    items_list = driver.execute_script(find_items_js)
                    js_clear = f'''
                        var items = arguments[0];
                        var item = items[{idx - 1}];
                        if (!item) return null;
                        var cbs = item.querySelectorAll('.el-checkbox');
                        for (var i = 0; i < cbs.length; i++) {{
                            var input = cbs[i].querySelector('input');
                            if (input) {{
                                var v = input.value.trim();
                                if (v === '{old_letter}' || v.toUpperCase() === '{old_letter}') {{
                                    if (input.checked) return cbs[i];
                                }}
                            }}
                        }}
                        return null;
                    '''
                    el = driver.execute_script(js_clear, items_list)
                    if el:
                        real_click_element(driver, el, log_func)
                        time.sleep(0.2)

            # 填入新答案
            fill_answer(driver, idx - 1, q_type, fix, log_func)
            corrected += 1
        else:
            log(f"  ✅ 第{idx}题答案正确")

        time.sleep(0.5)

    log(f"{'='*40}")
    log(f"🔍 检查完成! 修正了 {corrected} 题")

    if no_answer:
        log(f"未找到答案: 第{no_answer}题")

    # 7. 自动交卷
    time.sleep(2)
    submit_exam(driver, log_func)

    return True


def detect_exam_page(driver):
    """检测当前页面是否是考试/测验页面（需要答题）"""
    try:
        url = driver.current_url
        # examination 域名的答题页（已进入）
        if 'examination.xuetangx.com' in url:
            return True
        # yuketang 域名的考试入口页（还没进入）
        if '/exam/' in url and 'yuketang.cn' in url:
            return True
        # 页面上有"开始答题"按钮
        body = driver.find_element(By.TAG_NAME, "body").text[:500]
        if '开始答题' in body or '继续答题' in body or '开始作答' in body:
            return True
        # 有考试相关的按钮
        for sel in ['.linkkk', '.btn-quiz']:
            if driver.find_elements(By.CSS_SELECTOR, sel):
                return True
    except:
        pass
    return False


if __name__ == "__main__":
    auto_exam(9222)
