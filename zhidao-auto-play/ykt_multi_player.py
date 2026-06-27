# -*- coding: utf-8 -*-
"""
雨课堂视频自动播放器 v7.3 - 多账号多窗口全自动刷视频
每个账号独立 Edge 无痕窗口，完全隔离
（答题功能已暂停，仅保留自动刷视频）
"""

import tkinter as tk
from tkinter import messagebox, simpledialog
import threading
import subprocess
import time
import requests
import time
import sys
import subprocess
import os
import json
import shutil

sys.stdout.reconfigure(encoding='utf-8')

from selenium import webdriver
from selenium.webdriver.edge.service import Service
from selenium.webdriver.edge.options import Options
from selenium.webdriver.common.by import By

from auto_exam import detect_exam_page

# ===== 常量 =====
EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
CONFIG_FILE = r"D:\zhidao-auto-play\ykt_accounts.json"

DEFAULT_ACCOUNTS = [
    {
        "name": "账号1",
        "course_id": "8PSZBjgHaTN",
        "lesson_id": "30957770",
        "start_video": "80037117",
        "port": 9222,
    }
]


# ===== 配置 =====

def load_accounts():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass
    return DEFAULT_ACCOUNTS


def save_accounts(accounts):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(accounts, f, ensure_ascii=False, indent=2)


# ===== Edge 控制 =====

def kill_port(port):
    """只杀掉占用指定端口的 Edge 进程"""
    try:
        result = subprocess.run(["netstat", "-ano"], capture_output=True, text=True)
        for line in result.stdout.splitlines():
            if f":{port}" in line and "LISTENING" in line:
                parts = line.strip().split()
                if len(parts) >= 5 and parts[-1].isdigit():
                    subprocess.run(["taskkill", "/F", "/PID", parts[-1]],
                                  capture_output=True, timeout=10)
                break
    except:
        pass
    time.sleep(1)


def start_edge_inprivate(account, url):
    """打开 Edge 无痕窗口（独立user-data-dir确保隔离）"""
    port = account["port"]
    user_data = f"C:\\ykt_port_{port}"

    # 清空旧数据目录确保全新会话
    if os.path.exists(user_data):
        shutil.rmtree(user_data, ignore_errors=True)
    os.makedirs(user_data, exist_ok=True)

    subprocess.Popen([
        "powershell", "-Command",
        f"Start-Process -FilePath '{EDGE_EXE}' "
        f"-ArgumentList '--remote-debugging-port={port}',"
        f"'--user-data-dir={user_data}',"
        f"'--inprivate','--new-window','--start-maximized','{url}'"
    ])
    time.sleep(5)


def connect_edge(port):
    """连接到 Edge 远程调试"""
    options = Options()
    options.add_argument(f"--remote-debugging-port={port}")
    options.add_experimental_option("debuggerAddress", f"localhost:{port}")
    service = Service()
    return webdriver.Edge(service=service, options=options)


# ===== 视频播放 =====

def get_video_status(driver):
    try:
        videos = driver.find_elements(By.CSS_SELECTOR, "video.xt_video_player")
        if not videos:
            videos = driver.find_elements(By.TAG_NAME, "video")
        if videos:
            return driver.execute_script("""
                return {
                    currentTime: arguments[0].currentTime || 0,
                    duration: arguments[0].duration || 0,
                    paused: arguments[0].paused,
                    ended: arguments[0].ended
                }
            """, videos[0])
    except:
        pass
    return None


def play_video(driver, log_func):
    """尝试多种方式播放视频"""
    # 等待视频加载
    for _ in range(20):
        videos = driver.find_elements(By.TAG_NAME, "video")
        if videos and videos[0].get_attribute("src") and len(videos[0].get_attribute("src")) > 10:
            break
        time.sleep(1)
    else:
        log_func("⚠️ 页面无视频")
        return False

    time.sleep(2)

    try:
        # 方式1: 点击播放按钮
        for sel in [".xt_video_bit_play_btn", ".xt_video_player_mask", ".vjs-big-play-button"]:
            for e in driver.find_elements(By.CSS_SELECTOR, sel):
                if e.is_displayed():
                    e.click()
                    log_func(f"✅ 点击 {sel}")
                    time.sleep(1)
                    return True

        # 方式2: JS play()
        videos = driver.find_elements(By.TAG_NAME, "video")
        if videos:
            v = videos[0]
            if driver.execute_script("return arguments[0].paused", v):
                driver.execute_script("arguments[0].play()", v)
                time.sleep(1)
                if not driver.execute_script("return arguments[0].paused", v):
                    log_func("✅ 视频播放中!")
                    return True
            else:
                log_func("✅ 视频已在播放")
                return True

        log_func("⚠️ 未找到播放方式")
        return False
    except Exception as e:
        log_func(f"播放出错: {e}")
        return False


def try_next(driver, log_func):
    """URL ID+1 跳转下一个视频"""
    try:
        parts = driver.current_url.rstrip("/").split("/")
        last = parts[-1]

        if not last.isdigit():
            log_func(f"⚠️ 非视频页面")
            return False

        new_vid = int(last) + 1
        parts[-1] = str(new_vid)
        new_url = "/".join(parts)

        log_func(f"🔗 跳转: {last} → {new_vid}")
        driver.get(new_url)

        for _ in range(15):
            videos = driver.find_elements(By.TAG_NAME, "video")
            if videos and videos[0].get_attribute("src") and len(videos[0].get_attribute("src")) > 10:
                log_func(f"✅ 视频 {new_vid} 已加载")
                time.sleep(2)
                return True
            time.sleep(1)

        log_func("⚠️ 未检测到视频，可能是考试/文档页面")
        return True  # 返回True让主循环继续处理（可能是考试页面）
    except Exception as e:
        log_func(f"跳转失败: {e}")
        return False


# ===== 主循环 =====

def auto_play_loop(account, log_queue, status_queue):
    """
    全自动主循环：
    刷视频 → 遇到考试自动答题 → 答完继续刷视频 → 直到全部完成
    """
    driver = None
    completed_videos = 0

    def log(msg):
        log_queue.put((account["name"], msg))

    def set_status(s):
        status_queue.put((account["name"], s))

    set_status("连接中")

    try:
        driver = connect_edge(account["port"])
        set_status("已连接")
        log(f"✅ 已连接 {account['name']}")
    except Exception as e:
        log(f"❌ 连接失败: {e}")
        set_status("连接失败")
        return

    while account["running"]:
        # ========== 检查是否是考试页面（答题功能已暂停，跳过） ==========
        try:
            if detect_exam_page(driver):
                log("📝 检测到考试页面，答题功能已暂停，跳过...")
                time.sleep(3)
                if not account["running"]:
                    break
                if not try_next(driver, log):
                    log("🎉 全部完成!")
                    break
                continue
        except Exception as e:
            log(f"页面检测出错: {e}")

        # ========== 播放视频 ==========
        set_status("播放中")
        played = False

        for attempt in range(5):
            if not account["running"]:
                break
            if play_video(driver, log):
                played = True
                break
            log(f"等待视频... ({attempt+1}/5)")
            time.sleep(3)

        if not played:
            # 没视频，可能是考试页面，再检测一次
            try:
                if detect_exam_page(driver):
                    continue
            except:
                pass
            if not try_next(driver, log):
                log("🎉 没有更多章节!")
                break
            continue

        # ========== 监控播放进度 ==========
        last_time = -1
        stuck = 0

        while account["running"]:
            status = get_video_status(driver)
            if status is None:
                break

            cur = status.get("currentTime", 0)
            dur = status.get("duration", 0)
            paused = status.get("paused", True)
            ended = status.get("ended", False)

            if ended:
                log("🎬 视频播放完毕!")
                break

            # 被暂停则恢复
            if paused and cur > 1:
                log("⏸ 被暂停，恢复播放...")
                try:
                    v = driver.find_elements(By.TAG_NAME, "video")
                    if v:
                        driver.execute_script("arguments[0].play()", v[0])
                except:
                    pass
                time.sleep(5)
                continue

            # 卡住检测
            if dur and dur > 0:
                ci = int(cur)
                if ci == last_time and not paused:
                    stuck += 1
                    if stuck > 15:
                        log("⚠️ 卡住，刷新页面...")
                        driver.refresh()
                        time.sleep(5)
                        break
                else:
                    stuck = 0
                    last_time = ci

                # 进度日志
                if ci > 0 and ci % 30 == 0:
                    pct = (cur / dur) * 100
                    log(f"📈 {ci}s / {int(dur)}s ({pct:.0f}%)")

            time.sleep(2)

        if not account["running"]:
            break

        completed_videos += 1
        log(f"📚 第 {completed_videos} 个视频完成")

        # 下一个
        if not try_next(driver, log):
            log("🎉 全部完成!")
            break
        time.sleep(3)

    # 清理
    try:
        driver.quit()
    except:
        pass

    set_status("已停止")
    log(f"🏁 完成 {completed_videos} 个视频")


# ===== GUI =====

class AccountPanel(tk.Frame):
    def __init__(self, parent, account, on_remove):
        super().__init__(parent, bg="#16213e", bd=2, relief="groove")
        self.account = account
        self.on_remove = on_remove
        self.thread = None
        self._build_ui()

    def _build_ui(self):
        acc = self.account

        # 标题栏
        header = tk.Frame(self, bg="#0f3460")
        header.pack(fill="x")
        tk.Label(header, text=f"🔷 {acc['name']} (端口:{acc['port']})",
                 font=("微软雅黑", 11, "bold"), bg="#0f3460", fg="#00d4ff"
                 ).pack(side="left", padx=10, pady=6)
        tk.Button(header, text="✕ 删除", font=("微软雅黑", 9),
                  bg="#c0392b", fg="#fff", command=self.on_remove,
                  relief="flat", cursor="hand2").pack(side="right", padx=8)

        # 状态
        self.status_label = tk.Label(self, text="⏸ 未连接",
            font=("微软雅黑", 10), bg="#16213e", fg="#aaa", anchor="w")
        self.status_label.pack(fill="x", padx=10, pady=(5, 0))

        # 按钮栏
        btn_frame = tk.Frame(self, bg="#16213e")
        btn_frame.pack(pady=8, padx=10, fill="x")

        self.btn_connect = tk.Button(btn_frame, text="🌐 连接浏览器",
            font=("微软雅黑", 10), bg="#2980b9", fg="#fff",
            width=12, command=self._on_connect, relief="flat", cursor="hand2")
        self.btn_connect.pack(side="left", padx=4)

        self.btn_start = tk.Button(btn_frame, text="▶ 开始播放",
            font=("微软雅黑", 10), bg="#27ae60", fg="#fff",
            width=12, state="disabled", command=self._on_start, relief="flat", cursor="hand2")
        self.btn_start.pack(side="left", padx=4)

        self.btn_stop = tk.Button(btn_frame, text="⏹ 停止",
            font=("微软雅黑", 10), bg="#e74c3c", fg="#fff",
            width=8, state="disabled", command=self._on_stop, relief="flat", cursor="hand2")
        self.btn_stop.pack(side="left", padx=4)

        # 日志
        self.log_text = tk.Text(self, font=("Consolas", 8), bg="#0d1117",
                                fg="#c9d1d9", relief="flat", height=6, state="disabled")
        self.log_text.pack(fill="both", padx=10, pady=(0, 8), expand=True)

        self._poll_queues()

    def _poll_queues(self):
        try:
            while True:
                try:
                    tag, msg = self.account["log_queue"].get_nowait()
                    self._append_log(f"[{tag}] {msg}")
                except:
                    break
            while True:
                try:
                    tag, s = self.account["status_queue"].get_nowait()
                    self.status_label.config(text=f"📌 {s}")
                except:
                    break
        except:
            pass
        self.after(500, self._poll_queues)

    def _append_log(self, msg):
        try:
            self.log_text.config(state="normal")
            self.log_text.insert("end", msg + "\n")
            self.log_text.see("end")
            self.log_text.config(state="disabled")
        except:
            pass

    def _on_connect(self):
        def w():
            import queue as _queue
            self.account["log_queue"] = _queue.Queue()
            self.account["status_queue"] = _queue.Queue()

            self.btn_connect.config(state="disabled", bg="#7f8c8d", text="启动中...")

            try:
                acc = self.account
                video_url = (f"https://suit-sz.yuketang.cn/pro/lms/"
                             f"{acc['course_id']}/{acc['lesson_id']}/video/{acc['start_video']}")

                # 打开无痕窗口到雨课堂首页
                self._append_log("打开无痕窗口...")
                start_edge_inprivate(acc, "https://suit-sz.yuketang.cn/pro/portal/home/")
                time.sleep(5)

                # 连接并检测登录状态
                self._append_log("连接浏览器...")
                driver = connect_edge(acc["port"])
                time.sleep(3)

                # 检测登录（首页没"登录"按钮=已登录）
                login_btns = driver.find_elements(By.CSS_SELECTOR, ".login-btn")
                is_logged_in = len(login_btns) == 0

                if is_logged_in:
                    self._append_log("✅ 已登录! 跳转到视频页...")
                    driver.get(video_url)
                    time.sleep(5)
                else:
                    self._append_log("⚠️ 未登录，请在无痕窗口里手动登录")
                    self._append_log("   （点击「登录」按钮，填写账号密码）")
                    self.btn_connect.config(state="normal", bg="#e67e22", text="⏳ 等待登录...")

                    # 等用户登录，最多120秒
                    for i in range(40):
                        time.sleep(3)
                        try:
                            btns = driver.find_elements(By.CSS_SELECTOR, ".login-btn")
                            if len(btns) == 0:
                                self._append_log("✅ 登录成功!")
                                break
                        except:
                            pass
                    else:
                        self._append_log("❌ 登录超时（120秒）")
                        self.btn_connect.config(state="normal", bg="#2980b9", text="🌐 重试")
                        return

                    # 登录成功后跳视频页
                    self._append_log("跳转到视频页...")
                    driver.get(video_url)
                    time.sleep(5)

                self._append_log(f"✅ {acc['name']} 已连接!")
                self.btn_connect.config(state="disabled", bg="#7f8c8d", text="已连接")
                self.btn_start.config(state="normal", bg="#27ae60")

            except Exception as e:
                self._append_log(f"❌ 连接失败: {e}")
                self.btn_connect.config(state="normal", bg="#2980b9", text="🌐 重试")

        threading.Thread(target=w, daemon=True).start()

    def _on_start(self):
        self.account["running"] = True
        self.btn_start.config(state="disabled", bg="#7f8c8d")
        self.btn_stop.config(state="normal", bg="#c0392b")
        self.thread = threading.Thread(target=auto_play_loop,
                                       args=(self.account,
                                             self.account["log_queue"],
                                             self.account["status_queue"]),
                                       daemon=True)
        self.thread.start()

    def _on_stop(self):
        self.account["running"] = False
        self.btn_start.config(state="normal", bg="#27ae60")
        self.btn_stop.config(state="disabled", bg="#7f8c8d")


class MainWindow:
    def __init__(self):
        self.accounts = load_accounts()
        q = __import__("queue")
        for acc in self.accounts:
            acc["running"] = False
            acc["log_queue"] = q.Queue()
            acc["status_queue"] = q.Queue()

        self.root = tk.Tk()
        self.root.title("🎓 雨课堂自动播放器 v7.3 - 自动刷视频")
        self.root.geometry("620x750")
        self.root.configure(bg="#1a1a2e")

        tk.Label(self.root, text="🎓 雨课堂多账号自动播放器",
                 font=("微软雅黑", 16, "bold"), bg="#1a1a2e", fg="#00d4ff").pack(pady=10)

        tk.Label(self.root,
                 text="📌 自动刷视频（答题功能已暂停）",
                 font=("微软雅黑", 9), bg="#1a1a2e", fg="#666").pack()

        # 滚动区域
        self.scroll_frame = tk.Frame(self.root, bg="#1a1a2e")
        self.scroll_frame.pack(fill="both", padx=15, pady=10, expand=True)

        self.canvas = tk.Canvas(self.scroll_frame, bg="#1a1a2e", highlightthickness=0)
        self.scrollbar = tk.Scrollbar(self.scroll_frame, orient="vertical", command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg="#1a1a2e")

        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")
        self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.inner.bind("<Configure>",
                        lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

        self.panels = []
        for acc in self.accounts:
            self._add_panel(acc)

        # 底部按钮
        bottom = tk.Frame(self.root, bg="#1a1a2e")
        bottom.pack(pady=10)

        tk.Button(bottom, text="➕ 添加账号", font=("微软雅黑", 10, "bold"),
                  bg="#27ae60", fg="#fff", width=14, command=self._add_account,
                  relief="flat", cursor="hand2").pack(side="left", padx=8)

        tk.Button(bottom, text="💾 保存配置", font=("微软雅黑", 10),
                  bg="#2980b9", fg="#fff", width=14, command=self._save,
                  relief="flat", cursor="hand2").pack(side="left", padx=8)

        # 居中
        self.root.update_idletasks()
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        w, h = self.root.winfo_width(), self.root.winfo_height()
        self.root.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

    def _add_panel(self, account):
        panel = AccountPanel(self.inner, account,
                             lambda p=account: self._remove_account(p))
        panel.pack(fill="x", pady=5, padx=5)
        self.panels.append(panel)

    def _remove_account(self, account):
        self.accounts.remove(account)
        for p in self.panels:
            if p.account is account:
                p.destroy()
                self.panels.remove(p)
                break

    def _add_account(self):
        name = simpledialog.askstring("添加账号", "输入账号名称:")
        if not name:
            return

        used_ports = {a["port"] for a in self.accounts}
        port = 9222
        while port in used_ports:
            port += 1

        q = __import__("queue")
        new_acc = {
            "name": name,
            "course_id": "8PSZBjgHaTN",
            "lesson_id": "30957770",
            "start_video": "80037117",
            "port": port,
            "running": False,
            "log_queue": q.Queue(),
            "status_queue": q.Queue(),
        }
        self.accounts.append(new_acc)
        self._add_panel(new_acc)
        self._save()

        messagebox.showinfo("提示",
            f"账号「{name}」已添加!\n\n"
            "操作步骤:\n"
            "1. 点击「连接浏览器」→ 弹出无痕窗口\n"
            "2. 在窗口里登录雨课堂账号\n"
            "3. 登录成功后自动跳到视频页\n"
            "4. 点击「开始播放」→ 自动刷视频\n"
            "   • 自动播放视频\n"
            "   • 遇到考试/非视频页面自动跳过\n"
            "   • 直到全部完成")

    def _save(self):
        to_save = []
        for acc in self.accounts:
            to_save.append({
                "name": acc["name"],
                "course_id": acc["course_id"],
                "lesson_id": acc["lesson_id"],
                "start_video": acc["start_video"],
                "port": acc["port"],
            })
        save_accounts(to_save)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    MainWindow().run()
