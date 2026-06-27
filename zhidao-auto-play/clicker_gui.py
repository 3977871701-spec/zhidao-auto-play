# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import messagebox
import ctypes
import ctypes.wintypes
import time
import threading
import sys

sys.stdout.reconfigure(encoding='utf-8')

# ===== Windows 底层 API =====
user32 = ctypes.windll.user32

# SendInput 结构体定义
class MOUSEINPUT(ctypes.Structure):
    _fields_ = [
        ("dx", ctypes.c_long),
        ("dy", ctypes.c_long),
        ("mouseData", ctypes.c_ulong),
        ("dwFlags", ctypes.c_ulong),
        ("time", ctypes.c_ulong),
        ("dwExtraInfo", ctypes.POINTER(ctypes.c_ulong)),
    ]

class INPUT_UNION(ctypes.Union):
    _fields_ = [("mi", MOUSEINPUT)]

class INPUT(ctypes.Structure):
    _fields_ = [("type", ctypes.c_ulong), ("union", INPUT_UNION)]

INPUT_MOUSE = 0
MOUSEEVENTF_MOVE        = 0x0001
MOUSEEVENTF_LEFTDOWN    = 0x0002
MOUSEEVENTF_LEFTUP      = 0x0004
MOUSEEVENTF_ABSOLUTE    = 0x8000

def _send_mouse(flags, dx=0, dy=0):
    """发送鼠标事件（SendInput方式）"""
    extra = ctypes.c_ulong(0)
    inp = INPUT()
    inp.type = INPUT_MOUSE
    inp.union.mi.dx = dx
    inp.union.mi.dy = dy
    inp.union.mi.mouseData = 0
    inp.union.mi.dwFlags = flags
    inp.union.mi.time = 0
    inp.union.mi.dwExtraInfo = ctypes.pointer(extra)
    sent = user32.SendInput(1, ctypes.byref(inp), ctypes.sizeof(INPUT))
    if sent == 0:
        err = ctypes.get_last_error()
        raise RuntimeError(f"SendInput失败, 错误码: {err}")

def get_mouse_pos():
    """获取当前鼠标屏幕坐标"""
    point = ctypes.wintypes.POINT()
    user32.GetCursorPos(ctypes.byref(point))
    return point.x, point.y

def get_top_level_window(x, y):
    """获取坐标处的顶层窗口句柄（浏览器主窗口）"""
    point = ctypes.wintypes.POINT(int(x), int(y))
    child = user32.WindowFromPoint(point)
    # 从子窗口向上找主窗口
    hwnd = child
    while hwnd:
        parent = user32.GetParent(hwnd)
        if parent == 0 or parent == hwnd:
            break
        hwnd = parent
    return hwnd

def force_foreground(hwnd):
    """强制把窗口拉到前台（更可靠的方式）"""
    if not hwnd or not user32.IsWindow(hwnd):
        return
    # 恢复最小化的窗口
    if user32.IsIconic(hwnd):
        user32.ShowWindow(hwnd, 9)  # SW_RESTORE
        time.sleep(0.1)
    # Windows限制：只有前台进程才能SetForegroundWindow
    # 用AttachThreadInput绕过这个限制
    fore_thread = user32.GetWindowThreadProcessId(user32.GetForegroundWindow(), None)
    cur_thread = user32.GetWindowThreadProcessId(hwnd, None)
    if fore_thread != cur_thread:
        user32.AttachThreadInput(fore_thread, cur_thread, True)
    user32.SetForegroundWindow(hwnd)
    user32.ShowWindow(hwnd, 9)
    time.sleep(0.05)
    if fore_thread != cur_thread:
        user32.AttachThreadInput(fore_thread, cur_thread, False)

def real_click(x, y, press_duration=0.05, hwnd=None):
    """
    模拟真实鼠标点击
    流程: 激活窗口 → 等窗口就绪 → SetCursorPos移动 → SendInput按下 → 等待 → SendInput松开
    """
    # 1. 激活目标窗口
    if hwnd:
        try:
            force_foreground(hwnd)
        except:
            pass
        time.sleep(0.15)  # 等窗口完全激活

    # 2. 用SetCursorPos移动鼠标（最可靠的方式）
    user32.SetCursorPos(int(x), int(y))
    time.sleep(0.03)  # 等鼠标到位

    # 3. SendInput 左键按下
    _send_mouse(MOUSEEVENTF_LEFTDOWN)
    time.sleep(press_duration)  # 保持按下

    # 4. SendInput 左键松开
    _send_mouse(MOUSEEVENTF_LEFTUP)
    time.sleep(0.02)


# ===== 全局变量 =====
is_running = False
is_capturing = False
click_count = 0
mode = "pair"
points = []       # [(x, y, hwnd), ...]
current_point_index = 0
pair_point1 = None   # (x, y, hwnd)
pair_point2 = None   # (x, y, hwnd)

# ===== 创建窗口 =====
root = tk.Tk()
root.title("⚡ 全局连点器 v4.0")
root.geometry("680x780")
root.resizable(False, False)

bg_color = "#1a1a2e"
text_color = "#eee"
accent_color = "#00d4ff"
btn_color = "#16213e"
root.configure(bg=bg_color)

# ===== 顶部提示 =====
tk.Label(root, text="快捷键: F1=获取点1 | Shift+F1=获取点2 | F2=开始 | F3/ESC=停止",
         font=("微软雅黑", 9), bg="#0d1117", fg="#58a6ff", pady=4).pack(side="top", fill="x")

# ===== 模式选择 =====
mode_frame = tk.Frame(root, bg=bg_color)
mode_frame.pack(pady=8)
tk.Label(mode_frame, text="📌 选择模式", font=("微软雅黑", 14, "bold"), bg=bg_color, fg=accent_color).pack()
mode_var = tk.StringVar(value="pair")

status_label = tk.Label(root, text="就绪 - 请先设置位置", font=("微软雅黑", 11),
                        bg="#0d1117", fg="#58a6ff", relief="sunken", anchor="w")
status_label.pack(side="bottom", fill="x", padx=10, pady=5)

def on_mode_change():
    global mode
    mode = mode_var.get()
    if mode == "pair":
        multi_frame.pack_forget()
        pair_frame.pack(pady=8, fill="x", padx=20)
        status_label.config(text="当前模式: 配对点击")
    else:
        pair_frame.pack_forget()
        multi_frame.pack(pady=8, fill="x", padx=20)
        status_label.config(text="当前模式: 多点循环")

tk.Radiobutton(mode_frame, text="💑 配对点击", variable=mode_var, value="pair",
               font=("微软雅黑", 12), bg=bg_color, fg=text_color, selectcolor=btn_color,
               activebackground=bg_color, command=on_mode_change).pack(side="left", padx=20)
tk.Radiobutton(mode_frame, text="📍 多点循环", variable=mode_var, value="multi",
               font=("微软雅黑", 12), bg=bg_color, fg=text_color, selectcolor=btn_color,
               activebackground=bg_color, command=on_mode_change).pack(side="left", padx=20)

# ===== 配对点击区域 =====
pair_frame = tk.Frame(root, bg=bg_color)

def capture_position(point_num):
    global is_capturing, pair_point1, pair_point2
    if is_capturing:
        return
    is_capturing = True
    set_btns(False)
    for i in range(3, 0, -1):
        lb = "点1" if point_num == 1 else "点2"
        root.after(0, lambda l=lb, n=i: status_label.config(text=f"⏱️ 获取{l}: {n}秒后记录，请移动鼠标..."))
        time.sleep(1)
    x, y = get_mouse_pos()
    hwnd = get_top_level_window(x, y)
    if point_num == 1:
        pair_point1 = (x, y, hwnd)
        root.after(0, lambda: point1_label.config(text=f"✅ X={x}, Y={y}"))
        root.after(0, lambda: status_label.config(text=f"✅ 点1已记录! (窗口: {hwnd})"))
    else:
        pair_point2 = (x, y, hwnd)
        root.after(0, lambda: point2_label.config(text=f"✅ X={x}, Y={y}"))
        root.after(0, lambda: status_label.config(text=f"✅ 点2已记录! (窗口: {hwnd})"))
    is_capturing = False
    set_btns(True)

def set_btns(enabled):
    s = "normal" if enabled else "disabled"
    c1 = accent_color if enabled else "#7f8c8d"
    c2 = "#e74c3c" if enabled else "#7f8c8d"
    btn_get1.config(state=s, bg=c1)
    btn_get2.config(state=s, bg=c1)
    btn_add.config(state=s, bg=c1)
    btn_clear.config(state=s, bg=c2)

def get_point1():
    if is_running or is_capturing: return
    threading.Thread(target=lambda: capture_position(1), daemon=True).start()

def get_point2():
    if is_running or is_capturing: return
    threading.Thread(target=lambda: capture_position(2), daemon=True).start()

tk.Label(pair_frame, text="📍 点1", font=("微软雅黑", 12, "bold"), bg=bg_color, fg=text_color).grid(row=0, column=0, sticky="w", pady=4)
point1_label = tk.Label(pair_frame, text="未设置", font=("微软雅黑", 11), bg=btn_color, fg="#aaa", width=20, anchor="w")
point1_label.grid(row=0, column=1, padx=10, pady=4)
btn_get1 = tk.Button(pair_frame, text="🎯 获取", command=get_point1, font=("微软雅黑", 11, "bold"), bg=accent_color, fg="#000", width=8)
btn_get1.grid(row=0, column=2, pady=4)

tk.Label(pair_frame, text="📍 点2", font=("微软雅黑", 12, "bold"), bg=bg_color, fg=text_color).grid(row=1, column=0, sticky="w", pady=4)
point2_label = tk.Label(pair_frame, text="未设置", font=("微软雅黑", 11), bg=btn_color, fg="#aaa", width=20, anchor="w")
point2_label.grid(row=1, column=1, padx=10, pady=4)
btn_get2 = tk.Button(pair_frame, text="🎯 获取", command=get_point2, font=("微软雅黑", 11, "bold"), bg=accent_color, fg="#000", width=8)
btn_get2.grid(row=1, column=2, pady=4)

# ===== 多点循环区域 =====
multi_frame = tk.Frame(root, bg=bg_color)

def add_multi_point():
    global is_capturing
    if is_running or is_capturing: return
    is_capturing = True
    set_btns(False)
    for i in range(3, 0, -1):
        root.after(0, lambda n=i: status_label.config(text=f"⏱️ 添加: {n}秒后..."))
        time.sleep(1)
    x, y = get_mouse_pos()
    hwnd = get_top_level_window(x, y)
    points.append((x, y, hwnd))
    root.after(0, update_list)
    root.after(0, lambda: status_label.config(text=f"✅ 已添加: X={x}, Y={y}"))
    is_capturing = False
    set_btns(True)

def update_list():
    t = "\n".join([f"  {i+1}. X={p[0]}, Y={p[1]}" for i, p in enumerate(points)]) or "  (暂无)"
    multi_list.config(text=t)
    cnt.config(text=f"共 {len(points)} 个")

def clear_list():
    global points
    points = []
    update_list()

tk.Label(multi_frame, text="📋 点击列表", font=("微软雅黑", 12, "bold"), bg=bg_color, fg=text_color).pack(anchor="w")
multi_list = tk.Label(multi_frame, text="  (暂无)", font=("Consolas", 10), bg=btn_color, fg="#aaa", justify="left", width=45, height=5, anchor="nw")
multi_list.pack(pady=4)
bf = tk.Frame(multi_frame, bg=bg_color)
bf.pack(pady=4)
btn_add = tk.Button(bf, text="➕ 添加", command=add_multi_point, font=("微软雅黑", 11), bg=accent_color, fg="#000")
btn_add.pack(side="left", padx=5)
btn_clear = tk.Button(bf, text="🗑️ 清空", command=clear_list, font=("微软雅黑", 11), bg="#e74c3c", fg="#fff")
btn_clear.pack(side="left", padx=5)
cnt = tk.Label(multi_frame, text="共 0 个", font=("微软雅黑", 10), bg=bg_color, fg="#888")
cnt.pack()

# ===== 按下时长 =====
press_frame = tk.Frame(root, bg=bg_color)
press_frame.pack(pady=8, fill="x", padx=20)
tk.Label(press_frame, text="🖱️ 每次按下时长:", font=("微软雅黑", 12, "bold"), bg=bg_color, fg=accent_color).pack(anchor="w")
pf = tk.Frame(press_frame, bg=bg_color)
pf.pack(anchor="w")
press_var = tk.StringVar(value="0.1")
tk.Entry(pf, textvariable=press_var, font=("微软雅黑", 11), width=6, justify="center").pack(side="left", padx=5)
tk.Label(pf, text="秒  (越大越容易被识别)", font=("微软雅黑", 10), bg=bg_color, fg="#888").pack(side="left")
pqf = tk.Frame(press_frame, bg=bg_color)
pqf.pack(anchor="w", pady=3)
for v, l in [("0.05","极短"), ("0.1","默认"), ("0.2","中等"), ("0.5","长按"), ("1.0","超长")]:
    def sp(val=v): press_var.set(val)
    tk.Button(pqf, text=l, command=sp, font=("微软雅黑", 9), bg=btn_color, fg=text_color, width=6).pack(side="left", padx=2)

# ===== 间隔设置 =====
interval_frame = tk.Frame(root, bg=bg_color)
interval_frame.pack(pady=8, fill="x", padx=20)
tk.Label(interval_frame, text="⏱️ 间隔时间", font=("微软雅黑", 12, "bold"), bg=bg_color, fg=accent_color).pack(anchor="w")
pif = tk.Frame(interval_frame, bg=bg_color)
pif.pack(fill="x")
tk.Label(pif, text="点1→点2:", font=("微软雅黑", 11), bg=bg_color, fg=text_color).grid(row=0, column=0, padx=5)
interval1_var = tk.StringVar(value="0.5")
tk.Entry(pif, textvariable=interval1_var, font=("微软雅黑", 11), width=6, justify="center").grid(row=0, column=1)
tk.Label(pif, text="秒", font=("微软雅黑", 11), bg=bg_color, fg=text_color).grid(row=0, column=2)
tk.Label(pif, text="点2→点1:", font=("微软雅黑", 11), bg=bg_color, fg=text_color).grid(row=1, column=0, padx=5)
interval2_var = tk.StringVar(value="0.5")
tk.Entry(pif, textvariable=interval2_var, font=("微软雅黑", 11), width=6, justify="center").grid(row=1, column=1)
tk.Label(pif, text="秒", font=("微软雅黑", 11), bg=bg_color, fg=text_color).grid(row=1, column=2)

mif = tk.Frame(interval_frame, bg=bg_color)
tk.Label(mif, text="多点间隔:", font=("微软雅黑", 11), bg=bg_color, fg=text_color).grid(row=0, column=0, padx=5)
multi_interval_var = tk.StringVar(value="0.5")
tk.Entry(mif, textvariable=multi_interval_var, font=("微软雅黑", 11), width=6, justify="center").grid(row=0, column=1)
tk.Label(mif, text="秒", font=("微软雅黑", 11), bg=bg_color, fg=text_color).grid(row=0, column=2)

qf = tk.Frame(interval_frame, bg=bg_color)
qf.pack(anchor="w", pady=3)
tk.Label(qf, text="快捷:", font=("微软雅黑", 9), bg=bg_color, fg="#888").pack(side="left", padx=3)
for v, l in [("0.1","0.1s"), ("0.3","0.3s"), ("0.5","0.5s"), ("1","1s"), ("2","2s")]:
    def si(val=v): interval1_var.set(val); interval2_var.set(val); multi_interval_var.set(val)
    tk.Button(qf, text=l, command=si, font=("微软雅黑", 9), bg=btn_color, fg=text_color, width=5).pack(side="left", padx=1)

# ===== 时长 =====
dur_frame = tk.Frame(root, bg=bg_color)
dur_frame.pack(pady=8, fill="x", padx=20)
tk.Label(dur_frame, text="⏰ 运行时长", font=("微软雅黑", 12, "bold"), bg=bg_color, fg=accent_color).pack(anchor="w")
dif = tk.Frame(dur_frame, bg=bg_color)
dif.pack(anchor="w")
tk.Label(dif, text="分钟:", font=("微软雅黑", 11), bg=bg_color, fg=text_color).grid(row=0, column=0)
duration_min_var = tk.StringVar(value="0")
tk.Entry(dif, textvariable=duration_min_var, font=("微软雅黑", 11), width=4, justify="center").grid(row=0, column=1, padx=3)
tk.Label(dif, text="秒:", font=("微软雅黑", 11), bg=bg_color, fg=text_color).grid(row=0, column=2, padx=5)
duration_sec_var = tk.StringVar(value="30")
tk.Entry(dif, textvariable=duration_sec_var, font=("微软雅黑", 11), width=4, justify="center").grid(row=0, column=3, padx=3)
tk.Label(dif, text="(0=无限)", font=("微软雅黑", 9), bg=bg_color, fg="#888").grid(row=0, column=4, padx=8)
dqf = tk.Frame(dur_frame, bg=bg_color)
dqf.pack(anchor="w", pady=3)
for m, s, l in [(0,30,"30秒"),(1,0,"1分钟"),(5,0,"5分钟"),(10,0,"10分钟"),(30,0,"30分钟")]:
    def sd(mv=m, sv=s): duration_min_var.set(str(mv)); duration_sec_var.set(str(sv))
    tk.Button(dqf, text=l, command=sd, font=("微软雅黑", 9), bg=btn_color, fg=text_color, width=6).pack(side="left", padx=1)

# ===== 控制按钮 =====
cf = tk.Frame(root, bg=bg_color)
cf.pack(pady=12)
start_btn = tk.Button(cf, text="▶ 开始", command=None, font=("微软雅黑", 16, "bold"), bg="#27ae60", fg="#fff", width=10, height=2)
start_btn.pack(side="left", padx=10)
stop_btn = tk.Button(cf, text="⏹ 停止", command=None, font=("微软雅黑", 16, "bold"), bg="#e74c3c", fg="#fff", width=10, height=2, state="disabled")
stop_btn.pack(side="left", padx=10)

# ===== 状态 =====
sf = tk.Frame(root, bg=bg_color)
sf.pack(pady=8, fill="x", padx=20)
click_count_label = tk.Label(sf, text="已点击: 0 次", font=("微软雅黑", 13), bg=bg_color, fg="#f39c12")
click_count_label.pack(side="left", padx=15)
remaining_label = tk.Label(sf, text="剩余: --", font=("微软雅黑", 13), bg=bg_color, fg="#9b59b6")
remaining_label.pack(side="right", padx=15)

# ===== 点击逻辑 =====
def clicking_loop():
    global is_running, click_count, current_point_index, start_time
    click_count = 0
    current_point_index = 0
    start_time = time.time()
    try:
        dm = int(duration_min_var.get() or 0)
        ds = int(duration_sec_var.get() or 0)
        total = dm * 60 + ds if (dm > 0 or ds > 0) else None
    except:
        total = None
    try:
        press_dur = float(press_var.get() or 0.1)
    except:
        press_dur = 0.1

    if mode == "pair":
        if not pair_point1 or not pair_point2:
            root.after(0, lambda: messagebox.showwarning("提示", "请先设置点1和点2!"))
            root.after(0, stop_clicking)
            return
        i1 = float(interval1_var.get() or 0.5)
        i2 = float(interval2_var.get() or 0.5)
        p1x, p1y, p1hwnd = pair_point1
        p2x, p2y, p2hwnd = pair_point2
        root.after(0, lambda: status_label.config(text="🔄 运行中..."))
        first_click = True
        while is_running:
            if total and (time.time() - start_time) >= total: break
            try:
                real_click(p1x, p1y, press_dur, p1hwnd if first_click else None)
            except Exception as e:
                root.after(0, lambda: status_label.config(text=f"❌ 点1错误: {e}"))
                break
            click_count += 1
            root.after(0, lambda c=click_count: click_count_label.config(text=f"已点击: {c} 次 (点1)"))
            update_rem(start_time, total)
            if not is_running: break
            time.sleep(i1)
            if total and (time.time() - start_time) >= total: break
            try:
                real_click(p2x, p2y, press_dur, p2hwnd if first_click else None)
            except Exception as e:
                root.after(0, lambda: status_label.config(text=f"❌ 点2错误: {e}"))
                break
            click_count += 1
            root.after(0, lambda c=click_count: click_count_label.config(text=f"已点击: {c} 次 (点2)"))
            update_rem(start_time, total)
            if not is_running: break
            time.sleep(i2)
            first_click = False
    else:
        if not points:
            root.after(0, lambda: messagebox.showwarning("提示", "请先添加位置!"))
            root.after(0, stop_clicking)
            return
        iv = float(multi_interval_var.get() or 0.5)
        root.after(0, lambda: status_label.config(text="🔄 运行中..."))
        first_click = True
        while is_running:
            if total and (time.time() - start_time) >= total: break
            p = points[current_point_index]
            try:
                real_click(p[0], p[1], press_dur, p[2] if first_click else None)
            except Exception as e:
                root.after(0, lambda: status_label.config(text=f"❌ 错误: {e}"))
                break
            click_count += 1
            root.after(0, lambda c=click_count: click_count_label.config(text=f"已点击: {c} 次"))
            update_rem(start_time, total)
            current_point_index = (current_point_index + 1) % len(points)
            if not is_running: break
            time.sleep(iv)
            first_click = False
    root.after(0, stop_clicking)

def update_rem(start, total):
    if total:
        rem = max(0, int(total - (time.time() - start)))
        m, s = divmod(rem, 60)
        root.after(0, lambda: remaining_label.config(text=f"剩余: {m}分{s}秒"))

def start_clicking():
    global is_running
    if is_running or is_capturing: return
    is_running = True
    start_btn.config(state="disabled", bg="#7f8c8d")
    stop_btn.config(state="normal", bg="#c0392b")
    status_label.config(text="🔄 运行中... 按F3停止")
    # 最小化窗口，避免挡住浏览器
    root.iconify()
    threading.Thread(target=clicking_loop, daemon=True).start()

def stop_clicking():
    global is_running
    is_running = False
    start_btn.config(state="normal", bg="#27ae60")
    stop_btn.config(state="disabled", bg="#7f8c8d")
    remaining_label.config(text="剩余: --")
    status_label.config(text=f"⏹ 已停止 - 共 {click_count} 次")
    root.after(100, restore_window)

def restore_window():
    try:
        root.deiconify()
        root.lift()
        root.focus_force()
    except:
        pass

start_btn.config(command=start_clicking)
stop_btn.config(command=stop_clicking)

# ===== 快捷键 =====
root.bind("<F1>", lambda e: get_point1() if mode == "pair" else add_multi_point())
root.bind("<Shift-F1>", lambda e: get_point2())
root.bind("<F2>", lambda e: start_clicking())
root.bind("<F3>", lambda e: stop_clicking() if is_running else None)
root.bind("<Escape>", lambda e: stop_clicking() if is_running else None)

# ===== 窗口设置 =====
root.update_idletasks()
w, h = root.winfo_width(), root.winfo_height()
sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
root.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")
pair_frame.pack(pady=8, fill="x", padx=20)
root.mainloop()
