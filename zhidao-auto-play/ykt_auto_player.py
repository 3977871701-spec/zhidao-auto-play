# -*- coding: utf-8 -*-
"""
雨课堂视频自动播放器 v4.0
直接连接用户已登录的 Edge 浏览器 | URL递增跳转
"""

import tkinter as tk
from tkinter import messagebox
import threading
import time
import sys
import subprocess
import os

sys.stdout.reconfigure(encoding='utf-8')

from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By
from selenium.common.exceptions import *

# ===== 全局变量 =====
is_running = False
driver = None
log_messages = []
completed_chapters = 0
DEBUG_PORT = 9222
EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
USER_DATA = r"C:\Users\Administrator\AppData\Local\Microsoft\Edge\User Data"


def log(msg):
    timestamp = time.strftime("%H:%M:%S")
    text = f"[{timestamp}] {msg}"
    print(text)
    log_messages.append(text)
    if len(log_messages) > 300:
        log_messages.pop(0)
    try:
        root.after(0, update_log_display)
    except:
        pass


def update_log_display():
    try:
        log_text.config(state="normal")
        log_text.delete("1.0", "end")
        display = "\n".join(log_messages[-80:])
        log_text.insert("1.0", display)
        log_text.see("end")
        log_text.config(state="disabled")
    except:
        pass


def kill_edge():
    """关闭所有 Edge 进程"""
    subprocess.run(["taskkill", "/F", "/IM", "msedge.exe"],
                   capture_output=True, timeout=10)
    time.sleep(1)


def restart_edge_with_debug():
    """重启 Edge，带调试端口，保留用户登录"""
    log("正在重启 Edge（保留登录状态）...")

    # 关闭现有 Edge
    kill_edge()
    time.sleep(1)

    # 用调试端口重启 Edge，使用用户的配置文件
    cmd = [
        EDGE_EXE,
        f"--remote-debugging-port={DEBUG_PORT}",
        f"--user-data-dir={USER_DATA}",
        "--start-maximized",
        "--restore-last-session",
        "https://suit-sz.yuketang.cn/pro/lms/8PSZBjgHaTN/30957770/video/80037117",
    ]
    subprocess.Popen(cmd, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    log("Edge 已启动，等待页面加载...")
    time.sleep(5)  # 等 Edge 完全启动


def connect_to_edge():
    """通过调试端口连接到 Edge"""
    global driver
    log("正在连接 Edge...")

    options = Options()
    options.add_argument(f"--remote-debugging-port={DEBUG_PORT}")
    options.add_experimental_option("debuggerAddress", "localhost:9222")

    service = Service()
    driver = webdriver.Edge(service=service, options=options)
    log("✅ 已连接到 Edge!")
    return True


def play_video():
    """雨课堂专用播放逻辑"""
    global driver, is_running
    if not driver or not is_running:
        return False

    # 等待视频元素出现（最多20秒）
    for wait_i in range(20):
        if not is_running:
            return False
        videos = driver.find_elements(By.TAG_NAME, "video")
        if videos:
            src = videos[0].get_attribute("src") or ""
            if src and len(src) > 10:
                break
        time.sleep(1)
    else:
        log("⚠️ 页面无视频")
        return False

    time.sleep(2)

    try:
        # 方法1: 点击雨课堂播放按钮
        for sel in [".xt_video_bit_play_btn", ".xt_video_player_mask"]:
            try:
                elems = driver.find_elements(By.CSS_SELECTOR, sel)
                for e in elems:
                    if e.is_displayed():
                        e.click()
                        log(f"✅ 点击了 {sel}")
                        time.sleep(1)
                        return True
            except:
                pass

        # 方法2: JS 控制 video
        videos = driver.find_elements(By.CSS_SELECTOR, "video.xt_video_player")
        if not videos:
            videos = driver.find_elements(By.TAG_NAME, "video")
        if videos:
            v = videos[0]
            paused = driver.execute_script("return arguments[0].paused", v)
            if paused:
                log("用 JS 播放视频...")
                driver.execute_script("arguments[0].play()", v)
                time.sleep(1)
            paused2 = driver.execute_script("return arguments[0].paused", v)
            if not paused2:
                log("✅ 视频播放中!")
                return True

            # 直接点击 video 元素
            try:
                driver.execute_script("""
                    var rect = arguments[0].getBoundingClientRect();
                    arguments[0].click();
                """, v)
                time.sleep(1)
                log("✅ 点击 video 元素!")
                return True
            except:
                pass

        # 方法3: 用 JS 模拟点击播放器容器中央
        for sel in [".xt_video_player_container", ".xt_video_player"]:
            try:
                containers = driver.find_elements(By.CSS_SELECTOR, sel)
                for c in containers:
                    if c.is_displayed():
                        driver.execute_script("""
                            var rect = arguments[0].getBoundingClientRect();
                            var evt = new MouseEvent('click', {
                                clientX: rect.left + rect.width/2,
                                clientY: rect.top + rect.height/2,
                                bubbles: true
                            });
                            arguments[0].dispatchEvent(evt);
                        """, c)
                        log("✅ 点击播放器容器中央!")
                        time.sleep(1)
                        return True
            except:
                pass

        log("⚠️ 未找到播放方式")
        return False

    except Exception as e:
        log(f"播放出错: {e}")
        return False


def get_video_status():
    global driver
    try:
        video = driver.find_elements(By.CSS_SELECTOR, "video.xt_video_player")
        if not video:
            video = driver.find_elements(By.TAG_NAME, "video")
        if video:
            return driver.execute_script("""
                return {
                    currentTime: arguments[0].currentTime || 0,
                    duration: arguments[0].duration || 0,
                    paused: arguments[0].paused,
                    ended: arguments[0].ended
                }
            """, video[0])
    except:
        pass
    return None


def try_next_chapter():
    """直接改URL视频ID +1 跳转下一节"""
    global driver, is_running
    if not driver or not is_running:
        return False

    try:
        cur_url = driver.current_url
        parts = cur_url.rstrip("/").split("/")
        if len(parts) < 1:
            log("❌ URL格式不对")
            return False

        last_seg = parts[-1]
        # 检查最后一段是否是纯数字（视频ID）
        if not last_seg.isdigit():
            log(f"⚠️ 当前页面末尾不是数字ID: {last_seg}，尝试点按钮...")
            # 回退到按钮方式
            return _try_next_by_button()

        vid = int(last_seg)
        new_vid = vid + 1
        parts[-1] = str(new_vid)
        new_url = "/".join(parts)

        log(f"🔗 跳转: {vid} → {new_vid}")
        driver.get(new_url)

        # 等待视频加载（最多20秒）
        log("等待新视频加载...")
        for i in range(20):
            if not is_running:
                return False
            time.sleep(1)
            videos = driver.find_elements(By.TAG_NAME, "video")
            if videos:
                src = videos[0].get_attribute("src") or ""
                if src and len(src) > 10:
                    log(f"✅ 视频 {new_vid} 已加载!")
                    time.sleep(2)
                    return True
            # 检查是否跳转到了非视频页面（雨课堂可能会重定向）
            new_real = driver.current_url.rstrip("/").split("/")[-1]
            if new_real != str(new_vid) and new_real.isdigit():
                log(f"⚠️ 被重定向到 {new_real}，可能该ID不存在")
                # 更新URL为新ID，继续
                return True

        # 没找到视频，可能是ID到头了
        log("⚠️ 20秒内未检测到视频，可能已到最后一节")
        return False

    except Exception as e:
        log(f"跳转失败: {e}")
        return False


def _try_next_by_button():
    """备用: 点击「下一单元」按钮"""
    global driver, is_running
    try:
        old_url = driver.current_url
        next_btns = driver.find_elements(By.CSS_SELECTOR, "span.btn-next")
        for btn in next_btns:
            try:
                if btn.is_displayed():
                    log(f"点击「{btn.text.strip()}」...")
                    driver.execute_script("arguments[0].click();", btn)
                    break
            except:
                pass
        else:
            log("❌ 按钮不可点击")
            return False

        for i in range(15):
            if not is_running:
                return False
            time.sleep(1)
            if driver.current_url != old_url:
                log(f"✅ 页面已跳转")
                time.sleep(2)
                return True
        log("⚠️ 页面没跳转")
        return False
    except Exception as e:
        log(f"按钮切换失败: {e}")
        return False


def auto_play_main():
    global is_running, driver, completed_chapters
    completed_chapters = 0
    last_report = 0

    while is_running:
        try:
            # 播放视频
            played = False
            for attempt in range(5):
                if not is_running:
                    break
                if play_video():
                    played = True
                    break
                log(f"等待视频... ({attempt+1}/5)")
                time.sleep(3)

            if not played:
                log("无视频，尝试切换...")
                if not try_next_chapter():
                    log("没有更多章节")
                    break
                continue

            # 监控播放
            last_time = -1
            stuck = 0
            while is_running:
                status = get_video_status()
                if status is None:
                    break

                cur = status.get("currentTime", 0)
                dur = status.get("duration", 0)
                paused = status.get("paused", True)
                ended = status.get("ended", False)

                if ended:
                    log("🎬 播放完毕!")
                    break

                if paused and cur > 1:
                    log("被暂停，恢复播放...")
                    try:
                        v = driver.find_elements(By.TAG_NAME, "video")
                        if v:
                            driver.execute_script("arguments[0].play()", v[0])
                            time.sleep(3)
                    except:
                        pass
                    # 再等一会
                    time.sleep(10)
                    try:
                        v = driver.find_elements(By.TAG_NAME, "video")
                        if v:
                            driver.execute_script("arguments[0].play()", v[0])
                    except:
                        pass
                    continue

                if dur and dur > 0:
                    ci = int(cur)
                    if ci == last_time and not paused:
                        stuck += 1
                        if stuck > 15:
                            log("卡住了，刷新...")
                            driver.refresh()
                            time.sleep(5)
                            break
                    else:
                        stuck = 0
                        last_time = ci

                    if ci > 0 and ci % 30 == 0 and ci != last_report:
                        last_report = ci
                        pct = (cur / dur) * 100
                        log(f"📈 {ci}s / {int(dur)}s ({pct:.0f}%)")

                time.sleep(2)

            if not is_running:
                break

            completed_chapters += 1
            log(f"📚 第 {completed_chapters} 个完成!")

            if not try_next_chapter():
                log("🎉 全部完成!")
                break
            time.sleep(3)

        except Exception as e:
            log(f"❌ 错误: {e}")
            if is_running:
                time.sleep(5)

    log(f"🏁 结束! 完成 {completed_chapters} 个视频")


# ===== 界面 =====
root = tk.Tk()
root.title("🎓 雨课堂自动播放器 v4.0")
root.geometry("760x680")
root.resizable(False, False)

bg_color = "#1a1a2e"
text_color = "#eee"
accent_color = "#00d4ff"
btn_color = "#16213e"
root.configure(bg=bg_color)

tk.Label(root, text="🎓 雨课堂自动播放器", font=("微软雅黑", 18, "bold"),
         bg=bg_color, fg=accent_color).pack(pady=(12, 3))
tk.Label(root, text="连接你已登录的 Edge 浏览器 | 无需重新登录", font=("微软雅黑", 9),
         bg=bg_color, fg="#666").pack()

# 说明
help_text = """📌 使用方法:
  1. 点「连接浏览器」→ 自动重启 Edge（保留登录！）
  2. Edge 打开视频页面（默认从 80037117 开始）
  3. 点「开始播放」→ 播放完自动 URL+1 跳下一节
  4. 视频ID不到底就一直播，到头自动停"""
tk.Label(root, text=help_text, font=("微软雅黑", 9), bg="#0d1117",
         fg="#8b949e", justify="left", anchor="nw", padx=8, pady=6).pack(fill="x", padx=20, pady=5)

# 按钮
ctrl_frame = tk.Frame(root, bg=bg_color)
ctrl_frame.pack(pady=8)
btn_connect = tk.Button(ctrl_frame, text="🌐 连接浏览器", font=("微软雅黑", 11, "bold"),
                        bg="#2980b9", fg="#fff", width=14, height=2)
btn_connect.pack(side="left", padx=8)
start_btn = tk.Button(ctrl_frame, text="▶ 开始播放", font=("微软雅黑", 11, "bold"),
                      bg="#27ae60", fg="#fff", width=14, height=2, state="disabled")
start_btn.pack(side="left", padx=8)
stop_btn = tk.Button(ctrl_frame, text="⏹ 停止", font=("微软雅黑", 11, "bold"),
                     bg="#e74c3c", fg="#fff", width=14, height=2, state="disabled")
stop_btn.pack(side="left", padx=8)


def on_connect():
    global driver
    btn_connect.config(state="disabled", bg="#7f8c8d")
    log("开始连接...")

    def w():
        try:
            restart_edge_with_debug()
            connect_to_edge()
            # 验证页面
            time.sleep(2)
            current_url = driver.current_url
            log(f"当前页面: {current_url[:60]}")
            root.after(0, lambda: start_btn.config(state="normal", bg="#27ae60"))
            root.after(0, lambda: btn_connect.config(state="normal", bg="#2980b9"))
        except Exception as e:
            log(f"❌ 连接失败: {e}")
            root.after(0, lambda: btn_connect.config(state="normal", bg="#2980b9"))

    threading.Thread(target=w, daemon=True).start()


def on_start():
    global is_running
    if is_running:
        return
    if not driver:
        messagebox.showwarning("提示", "请先连接浏览器!")
        return
    is_running = True
    start_btn.config(state="disabled", bg="#7f8c8d")
    stop_btn.config(state="normal", bg="#c0392b")
    btn_connect.config(state="disabled")
    threading.Thread(target=auto_play_main, daemon=True).start()


def on_stop():
    global is_running
    is_running = False
    start_btn.config(state="normal", bg="#27ae60")
    stop_btn.config(state="disabled", bg="#7f8c8d")
    btn_connect.config(state="normal", bg="#2980b9")
    log("⏹ 已停止")


def on_debug():
    """调试: 列出页面上所有按钮和链接"""
    global driver
    if not driver:
        log("⚠️ 先连接浏览器")
        return

    log("===== 页面元素扫描 =====")
    log(f"当前URL: {driver.current_url[:80]}")
    try:
        # 查找所有按钮
        buttons = driver.find_elements(By.CSS_SELECTOR, "button, [role='button'], [class*='btn']")
        log(f"找到 {len(buttons)} 个按钮:")
        for i, b in enumerate(buttons[:30]):
            try:
                text = (b.text or "").strip()
                cls = b.get_attribute("class") or ""
                visible = b.is_displayed()
                if text:
                    log(f"  [{i}] 「{text}」 visible={visible} class={cls[:40]}")
            except:
                pass

        # 查找下一单元按钮的父元素和链接
        log("查找「下一单元」按钮详情:")
        next_btns = driver.find_elements(By.CSS_SELECTOR, "span.btn-next")
        for btn in next_btns:
            try:
                # 检查父元素有没有链接
                parent = driver.execute_script("return arguments[0].parentElement;", btn)
                grandparent = driver.execute_script("return arguments[0].parentElement;", parent) if parent else None

                tag = btn.tag_name
                text = btn.text
                cls = btn.get_attribute("class")
                href = btn.get_attribute("href") or ""
                log(f"  tag={tag} text={text} class={cls}")

                if parent:
                    ptag = parent.tag_name
                    pcls = parent.get_attribute("class") or ""
                    phref = parent.get_attribute("href") or ""
                    log(f"  parent: tag={ptag} class={pcls} href={phref}")

                if grandparent:
                    gtag = grandparent.tag_name
                    ghref = grandparent.get_attribute("href") or ""
                    gcls = grandparent.get_attribute("class") or ""
                    log(f"  grandparent: tag={gtag} class={gcls} href={ghref}")

                # 尝试找最近的 a 标签
                ancestor_a = driver.execute_script("""
                    var el = arguments[0];
                    while (el) {
                        if (el.tagName === 'A') return el;
                        el = el.parentElement;
                    }
                    return null;
                """, btn)
                if ancestor_a:
                    ahref = ancestor_a.get_attribute("href") or ""
                    log(f"  最近的 <a>: href={ahref}")
                    if ahref and ahref != "javascript:void(0)":
                        log(f"  🎯 找到有效链接! {ahref}")
            except Exception as e:
                log(f"  查找失败: {e}")

        # 查找视频元素
        videos = driver.find_elements(By.TAG_NAME, "video")
        log(f"找到 {len(videos)} 个 video 元素")
        for v in videos:
            src = v.get_attribute("src") or ""
            log(f"  video src: {src[:80]}")

        # 查找含「下一」的元素
        log("搜索含「下一」的元素:")
        all_elems = driver.find_elements(By.CSS_SELECTOR, "button, a, span, div")
        for elem in all_elems:
            try:
                text = (elem.text or "").strip()
                if "下一" in text and len(text) < 30:
                    tag = elem.tag_name
                    cls = (elem.get_attribute("class") or "")[:30]
                    visible = elem.is_displayed()
                    href = elem.get_attribute("href") or ""
                    log(f"  🎯 [{tag}] 「{text}」 visible={visible} href={href}")
            except:
                pass

    except Exception as e:
        log(f"扫描出错: {e}")
    log("===== 扫描结束 =====")


btn_connect.config(command=on_connect)
start_btn.config(command=on_start)
stop_btn.config(command=on_stop)
btn_debug = tk.Button(ctrl_frame, text="🔍 扫描页面", font=("微软雅黑", 11, "bold"),
                      bg="#8e44ad", fg="#fff", width=10, height=2)
btn_debug.pack(side="left", padx=5)
btn_debug.config(command=on_debug)

# 日志
tk.Label(root, text="📋 运行日志", font=("微软雅黑", 11, "bold"),
         bg=bg_color, fg=accent_color).pack(anchor="w", padx=20)
log_text = tk.Text(root, font=("Consolas", 9), bg="#0d1117", fg="#c9d1d9",
                   relief="flat", height=14, state="disabled", wrap="word")
log_text.pack(fill="both", padx=20, pady=(3, 10), expand=True)

status_label = tk.Label(root, text="就绪 - 点「连接浏览器」开始", font=("微软雅黑", 10),
                        bg="#0d1117", fg="#58a6ff", pady=3)
status_label.pack(side="bottom", fill="x")

root.update_idletasks()
w, h = root.winfo_width(), root.winfo_height()
sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
root.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

log("✅ 雨课堂自动播放器 v4.0 已启动!")
log("💡 URL递增模式: 播放完自动 +1 跳转，简单粗暴！")
root.mainloop()
