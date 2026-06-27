# -*- coding: utf-8 -*-
"""
智能全局连点器 v2.0
支持多屏幕、多点位、分钟级定时控制
需要安装: pip install pyautogui Pillow
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import time
import json
import os
import sys

# 尝试导入 pyautogui
try:
    import pyautogui
    PYAUTOGUI_AVAILABLE = True
except ImportError:
    PYAUTOGUI_AVAILABLE = False
    messagebox.showwarning("警告", "请先安装 pyautogui:\npip install pyautogui")

# 尝试导入win32api
try:
    import win32api
    import win32con
    import win32gui
    import win32ui
    from ctypes import windll, c_long, byref, POINT
    WIN32_AVAILABLE = True
except ImportError:
    WIN32_AVAILABLE = False

class ClickerApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("⚡ 智能全局连点器 v2.0")
        self.root.geometry("600x750")
        self.root.resizable(True, True)
        self.root.minsize(500, 650)

        # 样式配置
        self.bg_color = "#1a1a2e"
        self.panel_color = "#16213e"
        self.accent_color = "#6366f1"
        self.success_color = "#10b981"
        self.danger_color = "#ef4444"
        self.text_color = "#e0e0e0"
        self.dim_color = "#888"

        self.root.configure(bg=self.bg_color)

        # 状态变量
        self.is_running = False
        self.is_paused = False
        self.click_points = []  # [(x, y, name), ...]
        self.selected_point_index = -1
        self.selected_for_edit = -1
        self.total_clicks = 0
        self.start_time = None

        # 时长设置
        self.duration_minutes = tk.IntVar(value=0)
        self.duration_seconds = tk.IntVar(value=30)
        self.max_duration = None  # 最大点击次数（基于时长计算）

        # 点击设置
        self.click_interval_ms = tk.IntVar(value=500)
        self.click_count = tk.IntVar(value=1)  # 每次触发点击几个点
        self.repeat_mode = tk.StringVar(value="duration")  # duration | count | forever

        # 加载保存的点位
        self.load_points()

        # 创建UI
        self.create_ui()

        # 绑定快捷键
        self.root.bind('<F1>', lambda e: self.quick_add_point())
        self.root.bind('<F2>', lambda e: self.start_clicking())
        self.root.bind('<F3>', lambda e: self.stop_clicking())
        self.root.bind('<Escape>', lambda e: self.stop_clicking())

        # 更新显示
        self.update_display()

    def create_ui(self):
        """创建界面"""
        # 主容器
        main_frame = tk.Frame(self.root, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # 标题
        title_frame = tk.Frame(main_frame, bg=self.bg_color)
        title_frame.pack(fill=tk.X, pady=(0, 15))

        tk.Label(
            title_frame,
            text="⚡ 智能全局连点器",
            font=("微软雅黑", 20, "bold"),
            fg=self.accent_color,
            bg=self.bg_color
        ).pack(side=tk.LEFT)

        tk.Label(
            title_frame,
            text="全局 · 多点位 · 跨屏幕",
            font=("微软雅黑", 10),
            fg=self.dim_color,
            bg=self.bg_color
        ).pack(side=tk.RIGHT, pady=5)

        # 顶部信息栏
        info_frame = tk.Frame(main_frame, bg=self.panel_color, padx=15, pady=10)
        info_frame.pack(fill=tk.X, pady=(0, 15))
        info_frame.configure(relief=tk.RIDGE, borderwidth=1)

        # 状态指示
        self.status_label = tk.Label(
            info_frame,
            text="⏸️ 待机中",
            font=("微软雅黑", 12),
            fg=self.dim_color,
            bg=self.panel_color
        )
        self.status_label.pack(side=tk.LEFT)

        # 点击统计
        self.click_count_label = tk.Label(
            info_frame,
            text="已点击: 0 次",
            font=("微软雅黑", 12),
            fg=self.text_color,
            bg=self.panel_color
        )
        self.click_count_label.pack(side=tk.RIGHT)

        # ===== 左侧面板：点位列表 =====
        left_frame = tk.Frame(main_frame, bg=self.bg_color)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # 点位管理标题
        tk.Label(
            left_frame,
            text="📍 点击点位",
            font=("微软雅黑", 12, "bold"),
            fg=self.text_color,
            bg=self.bg_color
        ).pack(anchor=tk.W, pady=(0, 10))

        # 点位列表框架
        list_frame = tk.Frame(left_frame, bg=self.panel_color, padx=10, pady=10)
        list_frame.pack(fill=tk.BOTH, expand=True)

        # 点位列表（带滚动条）
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.point_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            bg=self.panel_color,
            fg=self.text_color,
            font=("Consolas", 10),
            selectbackground=self.accent_color,
            selectforeground="white",
            relief=tk.FLAT,
            highlightthickness=0,
            activestyle="none"
        )
        self.point_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.point_listbox.yview)

        self.point_listbox.bind('<Double-Button-1>', self.on_point_double_click)
        self.point_listbox.bind('<<ListboxSelect>>', self.on_point_select)

        # 点位按钮
        btn_frame = tk.Frame(left_frame, bg=self.bg_color)
        btn_frame.pack(fill=tk.X, pady=(10, 0))

        tk.Button(
            btn_frame,
            text="🎯 添加当前鼠标",
            command=self.add_point_at_mouse,
            bg=self.accent_color,
            fg="white",
            font=("微软雅黑", 9),
            relief=tk.FLAT,
            padx=10,
            pady=5,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=(0, 5))

        tk.Button(
            btn_frame,
            text="🗑️ 删除选中",
            command=self.delete_selected_point,
            bg="#4a4a5a",
            fg="white",
            font=("微软雅黑", 9),
            relief=tk.FLAT,
            padx=10,
            pady=5,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=(0, 5))

        tk.Button(
            btn_frame,
            text="🧹 清空",
            command=self.clear_all_points,
            bg="#4a4a5a",
            fg="white",
            font=("微软雅黑", 9),
            relief=tk.FLAT,
            padx=10,
            pady=5,
            cursor="hand2"
        ).pack(side=tk.LEFT)

        # ===== 右侧面板：设置 =====
        right_frame = tk.Frame(main_frame, bg=self.bg_color)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(15, 0))

        # 时长设置
        duration_card = self.create_card(right_frame, "⏱️ 点击时长")
        duration_inner = tk.Frame(duration_card, bg=self.panel_color)
        duration_inner.pack(fill=tk.X, padx=10, pady=10)

        # 分钟选择
        tk.Label(duration_inner, text="分钟:", bg=self.panel_color, fg=self.text_color, font=("微软雅黑", 10)).grid(row=0, column=0, sticky=tk.W, pady=5)

        minute_frame = tk.Frame(duration_inner, bg=self.panel_color)
        minute_frame.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))

        self.minute_spin = tk.Spinbox(
            minute_frame,
            from_=0,
            to=999,
            width=5,
            textvariable=self.duration_minutes,
            font=("Consolas", 12),
            justify=tk.CENTER,
            bg=self.panel_color,
            fg=self.text_color,
            buttonbackground=self.accent_color,
            relief=tk.FLAT
        )
        self.minute_spin.pack(side=tk.LEFT)

        tk.Label(duration_inner, text="  秒:", bg=self.panel_color, fg=self.text_color, font=("微软雅黑", 10)).grid(row=0, column=2, sticky=tk.W, padx=(10, 0), pady=5)

        self.second_spin = tk.Spinbox(
            duration_inner,
            from_=0,
            to=59,
            width=5,
            textvariable=self.duration_seconds,
            font=("Consolas", 12),
            justify=tk.CENTER,
            bg=self.panel_color,
            fg=self.text_color,
            relief=tk.FLAT
        )
        self.second_spin.grid(row=0, column=3, sticky=tk.W, pady=5)

        # 快捷时长按钮
        quick_duration_frame = tk.Frame(duration_card, bg=self.panel_color)
        quick_duration_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        for mins, label in [(0, "30秒"), (1, "1分钟"), (5, "5分钟"), (10, "10分钟"), (30, "30分钟")]:
            tk.Button(
                quick_duration_frame,
                text=label,
                command=lambda m=mins: self.set_duration(m),
                bg="#3a3a4a",
                fg=self.text_color,
                font=("微软雅黑", 9),
                relief=tk.FLAT,
                padx=8,
                pady=3,
                cursor="hand2"
            ).pack(side=tk.LEFT, padx=(0, 5))

        # 点击间隔
        interval_card = self.create_card(right_frame, "⚡ 点击间隔")
        interval_inner = tk.Frame(interval_card, bg=self.panel_color)
        interval_inner.pack(fill=tk.X, padx=10, pady=10)

        tk.Label(interval_inner, text="间隔:", bg=self.panel_color, fg=self.text_color, font=("微软雅黑", 10)).pack(side=tk.LEFT)

        self.interval_spin = tk.Spinbox(
            interval_inner,
            from_=50,
            to=10000,
            increment=50,
            width=6,
            textvariable=self.click_interval_ms,
            font=("Consolas", 12),
            justify=tk.CENTER,
            bg=self.panel_color,
            fg=self.text_color,
            relief=tk.FLAT
        )
        self.interval_spin.pack(side=tk.LEFT, padx=(10, 5))

        tk.Label(interval_inner, text="ms", bg=self.panel_color, fg=self.dim_color, font=("微软雅黑", 10)).pack(side=tk.LEFT)

        # 快捷间隔
        quick_interval_frame = tk.Frame(interval_card, bg=self.panel_color)
        quick_interval_frame.pack(fill=tk.X, padx=10, pady=(0, 10))

        for ms, label in [(100, "100ms"), (200, "200ms"), (500, "500ms"), (1000, "1秒"), (2000, "2秒")]:
            tk.Button(
                quick_interval_frame,
                text=label,
                command=lambda m=ms: self.set_interval(m),
                bg="#3a3a4a",
                fg=self.text_color,
                font=("微软雅黑", 9),
                relief=tk.FLAT,
                padx=8,
                pady=3,
                cursor="hand2"
            ).pack(side=tk.LEFT, padx=(0, 5))

        # 剩余时间显示
        self.remaining_label = tk.Label(
            right_frame,
            text="剩余时间: --:--",
            font=("微软雅黑", 11),
            fg=self.dim_color,
            bg=self.bg_color
        )
        self.remaining_label.pack(pady=(10, 0))

        # ===== 底部控制按钮 =====
        control_frame = tk.Frame(main_frame, bg=self.panel_color, padx=15, pady=15)
        control_frame.pack(fill=tk.X, pady=(15, 0))
        control_frame.configure(relief=tk.RIDGE, borderwidth=1)

        # 开始按钮
        self.start_btn = tk.Button(
            control_frame,
            text="▶️ 开始 (F2)",
            command=self.start_clicking,
            bg=self.success_color,
            fg="white",
            font=("微软雅黑", 14, "bold"),
            relief=tk.FLAT,
            padx=30,
            pady=12,
            cursor="hand2",
            state=tk.DISABLED
        )
        self.start_btn.pack(side=tk.LEFT, padx=(0, 10))

        # 停止按钮
        self.stop_btn = tk.Button(
            control_frame,
            text="⏹️ 停止 (F3)",
            command=self.stop_clicking,
            bg=self.danger_color,
            fg="white",
            font=("微软雅黑", 14, "bold"),
            relief=tk.FLAT,
            padx=30,
            pady=12,
            cursor="hand2",
            state=tk.DISABLED
        )
        self.stop_btn.pack(side=tk.LEFT, padx=(0, 10))

        # 提示
        tip_frame = tk.Frame(control_frame, bg=self.panel_color)
        tip_frame.pack(side=tk.RIGHT)

        tk.Label(
            tip_frame,
            text="💡 F1: 添加鼠标位置 | F2: 开始 | F3/ESC: 停止",
            font=("微软雅黑", 9),
            fg=self.dim_color,
            bg=self.panel_color
        ).pack(anchor=tk.E)

        self.update_point_list()

    def create_card(self, parent, title):
        """创建卡片容器"""
        card = tk.Frame(parent, bg=self.panel_color, padx=10, pady=10)
        card.pack(fill=tk.X, pady=(0, 10))
        card.configure(relief=tk.RIDGE, borderwidth=1)

        tk.Label(
            card,
            text=title,
            font=("微软雅黑", 11, "bold"),
            fg=self.text_color,
            bg=self.panel_color
        ).pack(anchor=tk.W, pady=(0, 5))

        return card

    def set_duration(self, minutes):
        """设置时长"""
        self.duration_minutes.set(minutes)
        self.update_display()

    def set_interval(self, ms):
        """设置间隔"""
        self.click_interval_ms.set(ms)
        self.update_display()

    def add_point_at_mouse(self):
        """添加当前鼠标位置"""
        if WIN32_AVAILABLE:
            try:
                cursor = POINT()
                windll.user32.GetCursorPos(byref(cursor))
                x, y = cursor.x, cursor.y
            except:
                x, y = 0, 0
        else:
            try:
                x, y = pyautogui.position()
            except:
                x, y = 0, 0

        name = f"点 {len(self.click_points) + 1}"
        self.click_points.append((x, y, name))
        self.save_points()
        self.update_point_list()
        self.update_display()

    def quick_add_point(self):
        """快捷添加点位"""
        self.add_point_at_mouse()

    def on_point_select(self, event):
        """点位选中"""
        selection = self.point_listbox.curselection()
        if selection:
            self.selected_point_index = selection[0]

    def on_point_double_click(self, event):
        """双击点位 - 跳转"""
        selection = self.point_listbox.curselection()
        if selection:
            idx = selection[0]
            x, y, name = self.click_points[idx]
            try:
                if WIN32_AVAILABLE:
                    windll.user32.SetCursorPos(x, y)
                else:
                    pyautogui.moveTo(x, y)
            except:
                pass

    def delete_selected_point(self):
        """删除选中的点位"""
        if self.selected_point_index >= 0 and self.selected_point_index < len(self.click_points):
            del self.click_points[self.selected_point_index]
            self.selected_point_index = -1
            self.save_points()
            self.update_point_list()
            self.update_display()

    def clear_all_points(self):
        """清空所有点位"""
        if self.click_points:
            if messagebox.askyesno("确认", "确定要清空所有点位吗？"):
                self.click_points = []
                self.save_points()
                self.update_point_list()
                self.update_display()

    def update_point_list(self):
        """更新点位列表"""
        self.point_listbox.delete(0, tk.END)
        for i, (x, y, name) in enumerate(self.click_points):
            self.point_listbox.insert(tk.END, f"{i+1}. {name} ({x}, {y})")

    def update_display(self):
        """更新界面显示"""
        # 更新开始按钮状态
        if len(self.click_points) > 0:
            self.start_btn.configure(state=tk.NORMAL)
        else:
            self.start_btn.configure(state=tk.DISABLED)

        # 计算总时长
        total_seconds = self.duration_minutes.get() * 60 + self.duration_seconds.get()
        interval_sec = self.click_interval_ms.get() / 1000

        if interval_sec > 0 and total_seconds > 0:
            max_clicks = int(total_seconds / interval_sec)
            self.remaining_label.configure(
                text=f"预计最大点击: ~{max_clicks} 次",
                fg=self.dim_color
            )
        else:
            self.remaining_label.configure(
                text="剩余时间: --:--",
                fg=self.dim_color
            )

    def start_clicking(self):
        """开始点击"""
        if not self.click_points:
            messagebox.showwarning("提示", "请先添加至少一个点击点位！")
            return

        if not PYAUTOGUI_AVAILABLE and not WIN32_AVAILABLE:
            messagebox.showerror("错误", "无法执行点击操作，请安装 pyautogui 或 pywin32")
            return

        self.is_running = True
        self.is_paused = False
        self.total_clicks = 0
        self.start_time = time.time()

        # 计算最大点击次数
        total_seconds = self.duration_minutes.get() * 60 + self.duration_seconds.get()
        interval_sec = self.click_interval_ms.get() / 1000
        self.max_duration = int(total_seconds / interval_sec) if interval_sec > 0 else None

        # 更新UI状态
        self.status_label.configure(text="🔄 点击中...", fg=self.success_color)
        self.start_btn.configure(state=tk.DISABLED)
        self.stop_btn.configure(state=tk.NORMAL)

        # 启动点击线程
        self.click_thread = threading.Thread(target=self.click_worker, daemon=True)
        self.click_thread.start()

        # 更新计时显示
        self.update_timer()

    def click_worker(self):
        """点击工作线程"""
        interval_sec = self.click_interval_ms.get() / 1000

        while self.is_running:
            if self.is_paused:
                time.sleep(0.1)
                continue

            # 检查是否超时
            if self.max_duration and self.total_clicks >= self.max_duration:
                self.root.after(0, self.stop_clicking)
                break

            # 执行点击
            for x, y, name in self.click_points:
                if not self.is_running:
                    break
                try:
                    if WIN32_AVAILABLE:
                        # Windows API 点击
                        windll.user32.mouse_event(2, 0, 0, 0, 0)  # MOUSEEVENTF_LEFTDOWN
                        windll.user32.mouse_event(4, 0, 0, 0, 0)  # MOUSEEVENTF_LEFTUP
                        windll.user32.SetCursorPos(x, y)
                    else:
                        pyautogui.click(x, y)
                except Exception as e:
                    print(f"点击失败: {e}")

                time.sleep(0.05)  # 点之间的小间隔

            self.total_clicks += 1
            self.root.after(0, self.update_click_count)

            # 等待间隔
            time.sleep(interval_sec)

    def update_click_count(self):
        """更新点击计数"""
        self.click_count_label.configure(text=f"已点击: {self.total_clicks} 次")

    def update_timer(self):
        """更新计时显示"""
        if not self.is_running:
            return

        if self.start_time and self.max_duration:
            elapsed = time.time() - self.start_time
            remaining = max(0, self.max_duration - self.total_clicks)

            # 显示剩余时间
            remaining_sec = int(remaining * (self.click_interval_ms.get() / 1000))
            mins = remaining_sec // 60
            secs = remaining_sec % 60
            self.remaining_label.configure(
                text=f"剩余: {mins:02d}:{secs:02d}",
                fg="#f59e0b"
            )

        self.root.after(100, self.update_timer)

    def stop_clicking(self):
        """停止点击"""
        self.is_running = False
        self.status_label.configure(text="⏸️ 已停止", fg=self.danger_color)
        self.start_btn.configure(state=tk.NORMAL)
        self.stop_btn.configure(state=tk.DISABLED)
        self.remaining_label.configure(text="已结束", fg=self.dim_color)

    def save_points(self):
        """保存点位到文件"""
        try:
            save_path = os.path.join(os.path.dirname(__file__), "clicker_points.json")
            with open(save_path, "w", encoding="utf-8") as f:
                json.dump(self.click_points, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存失败: {e}")

    def load_points(self):
        """加载保存的点位"""
        try:
            save_path = os.path.join(os.path.dirname(__file__), "clicker_points.json")
            if os.path.exists(save_path):
                with open(save_path, "r", encoding="utf-8") as f:
                    self.click_points = json.load(f)
        except Exception as e:
            print(f"加载失败: {e}")
            self.click_points = []

    def run(self):
        """运行应用"""
        self.root.mainloop()


if __name__ == "__main__":
    if not WIN32_AVAILABLE and not PYAUTOGUI_AVAILABLE:
        messagebox.showerror(
            "缺少依赖",
            "请安装必要的库:\n\npip install pyautogui\npip install pywin32\npip install Pillow"
        )

    app = ClickerApp()
    app.run()
