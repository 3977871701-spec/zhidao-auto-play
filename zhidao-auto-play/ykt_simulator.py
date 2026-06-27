# -*- coding: utf-8 -*-
"""
雨课堂自动播放器 - 模拟测试模式
不打开浏览器，不播放视频，不发网络请求
纯日志输出，用于测试流程和调试
"""

import time
import random
import json
import os
import sys
from datetime import datetime
from dataclasses import dataclass, field
from typing import Optional

sys.stdout.reconfigure(encoding='utf-8')

# ===== 配置 =====
SIMULATE_CONFIG_FILE = r"D:\zhidao-auto-play\ykt_accounts.json"
SIMULATE_STATE_FILE = r"D:\zhidao-auto-play\ykt_sim_state.json"
EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

# 模拟参数（可配置）
SIM_VIDEO_DURATION_MIN = 30   # 视频最短时长(秒)
SIM_VIDEO_DURATION_MAX = 120  # 视频最长时长(秒)
SIM_STUCK_CHANCE = 0.1        # 卡住概率(每次检查)
SIM_PAUSE_CHANCE = 0.1        # 暂停概率(每次检查)
SIM_EXAM_CHANCE = 0.08        # 遇到考试页概率(每个视频)
SIM_ERROR_CHANCE = 0.05       # 随机错误概率
SIM_NETWORK_SLOW = 0.05       # 网络慢概率
SIM_PROGRESS_INTERVAL = 15    # 进度日志间隔(秒)
SIM_CHECK_INTERVAL = 2        # 状态检查间隔(秒)


@dataclass
class SimVideo:
    video_id: int
    duration: int = 0
    current_time: int = 0
    paused: bool = False
    ended: bool = False
    stuck_count: int = 0
    was_paused: bool = False  # 曾被暂停过
    refresh_count: int = 0    # 刷新次数


@dataclass
class SimAccount:
    name: str
    course_id: str
    lesson_id: str
    start_video: int
    port: int
    state_file: str = ""

    # 运行时状态
    running: bool = False
    connected: bool = False
    current_video_id: int = 0
    completed_count: int = 0
    total_watch_time: int = 0
    exam_pages_hit: int = 0
    errors: int = 0
    refreshes: int = 0

    current_video: Optional[SimVideo] = None
    last_log_time: int = 0

    def log(self, msg, console=True):
        timestamp = datetime.now().strftime("%H:%M:%S")
        line = f"[{self.name}][{timestamp}] {msg}"
        if console:
            print(line)
        self._write_log(line)

    def _write_log(self, line):
        if not self.state_file:
            return
        try:
            with open(self.state_file, "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except:
            pass

    def save_checkpoint(self):
        """保存当前进度到检查点文件"""
        data = {
            "account": self.name,
            "course_id": self.course_id,
            "lesson_id": self.lesson_id,
            "current_video_id": self.current_video_id,
            "completed_count": self.completed_count,
            "total_watch_time": self.total_watch_time,
            "exam_pages_hit": self.exam_pages_hit,
            "errors": self.errors,
            "saved_at": datetime.now().isoformat(),
        }
        try:
            ckpt_file = self.state_file.replace("_log.txt", "_checkpoint.json")
            with open(ckpt_file, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except:
            pass

    def load_checkpoint(self):
        """加载检查点，恢复进度"""
        try:
            ckpt_file = self.state_file.replace("_log.txt", "_checkpoint.json")
            if os.path.exists(ckpt_file):
                with open(ckpt_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if data.get("account") == self.name:
                    self.current_video_id = data.get("current_video_id", self.start_video)
                    self.completed_count = data.get("completed_count", 0)
                    self.total_watch_time = data.get("total_watch_time", 0)
                    self.exam_pages_hit = data.get("exam_pages_hit", 0)
                    self.errors = data.get("errors", 0)
                    return True
        except:
            pass
        return False


class SimEdgeBrowser:
    """模拟 Edge 浏览器连接"""

    def __init__(self, account: SimAccount):
        self.account = account
        self.start_url = ""
        self.current_url = ""
        self.is_private_window = False

    def open_inprivate_window(self, url: str):
        """模拟打开无痕窗口"""
        self.start_url = url
        self.is_private_window = True
        self.account.log(f"🆕 [SIM] 打开无痕窗口: Edge --inprivate --new-window")
        self.account.log(f"    远程调试端口: {self.account.port}")
        self.account.log(f"    User-Data-Dir: C:\\ykt_port_{self.account.port}")
        self.account.log(f"    访问 URL: {url[:70]}...")
        self.account.log(f"✅ [SIM] 无痕窗口已打开 (模拟)")

    def connect(self):
        """模拟连接到 Edge 远程调试"""
        self.account.log(f"🔗 [SIM] 连接 Edge 远程调试端口 {self.account.port}...")
        time.sleep(0.5)  # 模拟连接延迟
        self.current_url = self.start_url
        self.account.log(f"✅ [SIM] 已连接到 Edge (模拟)")

    def navigate(self, url: str):
        """模拟导航到 URL"""
        self.account.log(f"🌐 [SIM] 导航: {url}")
        self.current_url = url
        time.sleep(0.3)

    def get_current_url(self):
        return self.current_url

    def get_page_text(self):
        """模拟获取页面文本"""
        return "[SIMULATED PAGE TEXT]"

    def quit(self):
        self.account.log(f"🚪 [SIM] 关闭 Edge 无痕窗口 (模拟)")
        self.current_url = ""


class SimExamDetector:
    """模拟考试页面检测"""

    def __init__(self, account: SimAccount):
        self.account = account
        self.exam_count = 0

    def detect(self, browser: SimEdgeBrowser) -> bool:
        """模拟检测考试页面（基于概率）"""
        r = random.random()
        if r < SIM_EXAM_CHANCE:
            self.exam_count += 1
            self.account.exam_pages_hit += 1
            self.account.log(f"📝 [SIM] 检测到考试页面 (概率触发 #{self.exam_count})")
            return True
        return False

    def simulate_exam_handling(self, browser: SimEdgeBrowser):
        """模拟考试页面答题处理"""
        self.account.log(f"⏭  [SIM] 答题功能已暂停，跳过考试页面...")
        time.sleep(1)


class SimVideoPlayer:
    """模拟视频播放器"""

    def __init__(self, account: SimAccount):
        self.account = account
        self.play_attempts = 0

    def wait_for_video(self, browser: SimEdgeBrowser) -> bool:
        """模拟等待视频元素加载"""
        self.account.log(f"⏳ [SIM] 等待视频元素加载...")
        for i in range(3):
            time.sleep(0.5)
            self.account.log(f"    检查中... ({i+1}/3)")
        self.account.log(f"✅ [SIM] 视频已就绪，src加载完成")
        return True

    def play(self) -> bool:
        """模拟播放视频"""
        self.play_attempts += 1
        methods = [
            ("点击播放按钮", ".xt_video_bit_play_btn"),
            ("点击播放器遮罩", ".xt_video_player_mask"),
            ("JS play()", ""),
            ("点击 video 元素", ""),
        ]
        method_name, selector = methods[min(self.play_attempts - 1, len(methods) - 1)]
        self.account.log(f"▶  [SIM] 尝试播放方式 {self.play_attempts}: {method_name}")
        if selector:
            self.account.log(f"    选择器: {selector}")
        time.sleep(0.3)

        if random.random() < SIM_ERROR_CHANCE and self.play_attempts < 3:
            self.account.log(f"⚠️  [SIM] 播放失败，尝试下一种方式...")
            return False

        self.account.log(f"✅ [SIM] 视频开始播放!")
        return True

    def get_status(self) -> dict:
        """获取当前视频播放状态"""
        v = self.account.current_video
        if not v:
            return {}
        return {
            "currentTime": v.current_time,
            "duration": v.duration,
            "paused": v.paused,
            "ended": v.ended,
        }

    def handle_pause(self):
        """模拟处理暂停恢复"""
        self.account.log(f"⏸  [SIM] 视频被暂停，恢复播放...")
        time.sleep(0.3)
        if self.account.current_video:
            self.account.current_video.paused = False
            self.account.current_video.was_paused = True

    def handle_stuck(self):
        """模拟处理卡住"""
        self.account.refreshes += 1
        self.account.log(f"🔄 [SIM] ⚠️ 卡住超过阈值，刷新页面... (第{self.account.refreshes}次)")
        time.sleep(1)


class SimProgressTracker:
    """模拟播放进度跟踪器"""

    def __init__(self, account: SimAccount):
        self.account = account
        self.last_time_logged = 0

    def update(self, status: dict):
        """更新进度"""
        v = self.account.current_video
        if not v:
            return

        cur = status.get("currentTime", 0)
        dur = status.get("duration", 0)
        paused = status.get("paused", False)
        ended = status.get("ended", False)

        # 进度日志
        if dur and dur > 0 and int(cur) > 0 and int(cur) % SIM_PROGRESS_INTERVAL == 0:
            if int(cur) != self.last_time_logged:
                self.last_time_logged = int(cur)
                pct = (cur / dur) * 100
                self.account.log(f"📈 [SIM] 进度: {int(cur)}s / {int(dur)}s ({pct:.0f}%)")

    def check_stuck(self, status: dict) -> bool:
        """检查是否卡住"""
        v = self.account.current_video
        if not v or not status:
            return False

        cur = status.get("currentTime", 0)
        dur = status.get("duration", 0)
        paused = status.get("paused", False)

        if dur and dur > 0:
            ci = int(cur)
            if ci == v.current_time and not paused:
                v.stuck_count += 1
                if v.stuck_count > 15:
                    return True
            else:
                v.stuck_count = 0
                v.current_time = ci

        # 随机触发卡住（用于测试）
        if random.random() < SIM_STUCK_CHANCE:
            v.stuck_count += 2

        return v.stuck_count > 15

    def check_pause(self, status: dict):
        """检查是否暂停"""
        cur = status.get("currentTime", 0)
        paused = status.get("paused", False)
        if paused and cur > 1:
            return True
        return False


class SimVideoNavigator:
    """模拟视频导航（下一个）"""

    def __init__(self, account: SimAccount):
        self.account = account
        self.max_video_id = account.start_video + 50  # 模拟最多50个视频

    def go_next(self, browser: SimEdgeBrowser) -> bool:
        """模拟跳转下一视频"""
        old_id = self.account.current_video_id
        new_id = old_id + 1

        if new_id > self.max_video_id:
            self.account.log(f"🎉 [SIM] 已到达最后一个视频 (ID: {old_id})")
            return False

        self.account.log(f"🔗 [SIM] 跳转: {old_id} → {new_id}")
        self.account.log(f"    新 URL: .../{self.account.lesson_id}/video/{new_id}")

        # 模拟网络延迟
        time.sleep(0.5)

        # 随机决定新视频情况
        roll = random.random()
        if roll < 0.05:
            self.account.log(f"⚠️  [SIM] 新页面无视频（可能是文档/考试页）")
            # 仍然更新ID，下次循环会处理
            self.account.current_video_id = new_id
            self.account.current_video = SimVideo(video_id=new_id)
            return True  # 继续处理
        elif roll < 0.1:
            self.account.log(f"❌ [SIM] 新页面加载失败，网络错误")
            self.account.errors += 1
            time.sleep(1)
            return True  # 重试

        self.account.current_video_id = new_id
        self.account.current_video = SimVideo(video_id=new_id)
        self.account.log(f"✅ [SIM] 视频 {new_id} 已加载")
        return True


# ===== 模拟主循环 =====

def sim_load_accounts():
    """加载账号配置"""
    if os.path.exists(SIMULATE_CONFIG_FILE):
        try:
            with open(SIMULATE_CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            pass

    # 默认账号
    return [{
        "name": "模拟账号",
        "course_id": "8PSZBjgHaTN",
        "lesson_id": "30957770",
        "start_video": 80037117,
        "port": 9222,
    }]


def sim_auto_play_loop(account_data: dict, simulate: bool = True,
                       speed_multiplier: float = 10.0,
                       max_videos: int = 10,
                       resume_from_checkpoint: bool = False):
    """
    模拟自动播放主循环

    参数:
        account_data: 账号配置字典
        simulate: True=纯模拟，False=实际运行(调用真实函数)
        speed_multiplier: 加速倍数，10表示视频以10x速度播放（仅模拟）
        max_videos: 最大模拟视频数量
        resume_from_checkpoint: 是否从检查点恢复
    """
    account = SimAccount(
        name=account_data["name"],
        course_id=account_data["course_id"],
        lesson_id=account_data["lesson_id"],
        start_video=int(account_data["start_video"]),
        port=account_data["port"],
        state_file=os.path.join(os.path.dirname(SIMULATE_STATE_FILE),
                                 f"sim_{account_data['name']}_log.txt"),
    )

    print("\n" + "=" * 60)
    print(f"🧪 模拟播放器 - 账号: {account.name}")
    print("=" * 60)
    print(f"  课程ID:    {account.course_id}")
    print(f"  课时ID:    {account.lesson_id}")
    print(f"  起始视频:  {account.start_video}")
    print(f"  调试端口:  {account.port}")
    print(f"  加速倍数:  {speed_multiplier}x")
    print(f"  最大视频:  {max_videos}")
    print(f"  恢复进度:  {'是' if resume_from_checkpoint else '否'}")
    print("=" * 60 + "\n")

    # 日志文件
    log_dir = os.path.dirname(account.state_file)
    os.makedirs(log_dir, exist_ok=True)
    if os.path.exists(account.state_file):
        os.remove(account.state_file)

    account.log(f"🚀 模拟播放器启动")
    account.log(f"    目标课程: {account.course_id}")
    account.log(f"    起始视频: {account.start_video}")

    # 恢复检查点
    if resume_from_checkpoint and account.load_checkpoint():
        account.log(f"📦 从检查点恢复: 视频 {account.current_video_id}, "
                    f"已完成 {account.completed_count} 个")

    # 初始化各模块
    browser = SimEdgeBrowser(account)
    exam_detector = SimExamDetector(account)
    video_player = SimVideoPlayer(account)
    progress_tracker = SimProgressTracker(account)
    video_navigator = SimVideoNavigator(account)

    account.running = True
    account.connected = True

    # 设置起始视频
    if account.current_video_id == 0:
        account.current_video_id = account.start_video
    account.current_video = SimVideo(video_id=account.current_video_id)

    video_url = (f"https://suit-sz.yuketang.cn/pro/lms/"
                 f"{account.course_id}/{account.lesson_id}/video/{account.current_video_id}")

    # ===== 步骤1: 打开无痕窗口 =====
    account.log(f"\n{'─' * 50}")
    account.log(f"📋 步骤1: 打开无痕窗口")
    account.log(f"{'─' * 50}")
    browser.open_inprivate_window("https://suit-sz.yuketang.cn/pro/portal/home/")
    time.sleep(0.5)

    # ===== 步骤2: 连接浏览器 =====
    account.log(f"\n{'─' * 50}")
    account.log(f"📋 步骤2: 连接浏览器")
    account.log(f"{'─' * 50}")
    browser.connect()
    time.sleep(0.5)

    # ===== 步骤3: 检测登录状态 =====
    account.log(f"\n{'─' * 50}")
    account.log(f"📋 步骤3: 检测登录状态")
    account.log(f"{'─' * 50}")
    account.log(f"✅ [SIM] 已登录（模拟跳过登录）")
    time.sleep(0.3)

    # ===== 步骤4: 跳转到视频页 =====
    account.log(f"\n{'─' * 50}")
    account.log(f"📋 步骤4: 跳转到视频页")
    account.log(f"{'─' * 50}")
    account.log(f"🌐 {video_url}")
    browser.navigate(video_url)
    time.sleep(0.5)

    account.log(f"✅ 视频页已加载，开始模拟播放流程...")
    account.log("")

    # ===== 主循环 =====
    cycle = 0
    while account.running and account.completed_count < max_videos:
        cycle += 1
        account.log(f"\n{'═' * 50}")
        account.log(f"📺 循环 #{cycle} | 当前视频: {account.current_video_id} | "
                    f"已完成: {account.completed_count}/{max_videos}")
        account.log(f"{'═' * 50}")

        # ---- 检测考试页面 ----
        if exam_detector.detect(browser):
            exam_detector.simulate_exam_handling(browser)
            account.log(f"🔗 尝试跳转下一视频...")
            if not video_navigator.go_next(browser):
                account.log(f"🎉 全部视频模拟完成!")
                break
            account.save_checkpoint()
            continue

        # ---- 等待视频加载 ----
        account.log(f"\n[播放尝试] 等待视频加载...")
        if not video_player.wait_for_video(browser):
            account.log(f"⚠️ 视频加载失败，跳转下一视频...")
            if not video_navigator.go_next(browser):
                break
            continue

        # ---- 播放视频 ----
        account.log(f"\n[播放尝试] 开始播放...")
        played = False
        for attempt in range(5):
            if not account.running:
                break
            account.log(f"    尝试 {attempt + 1}/5...")
            time.sleep(0.3)
            if video_player.play():
                played = True
                break

        if not played:
            account.log(f"⚠️ 无法播放，跳转下一视频...")
            if not video_navigator.go_next(browser):
                break
            continue

        # ---- 监控播放进度 ----
        account.log(f"\n[进度监控] 开始监控...")
        v = account.current_video

        # 初始化视频时长
        v.duration = random.randint(SIM_VIDEO_DURATION_MIN, SIM_VIDEO_DURATION_MAX)
        account.log(f"📺 [SIM] 视频时长: {v.duration}s (随机生成)")

        # 模拟播放进度
        sim_interval = SIM_CHECK_INTERVAL * speed_multiplier  # 实际等待时间
        tick = 0
        last_progress_log = 0

        while account.running and not v.ended:
            # 模拟时间推进
            time_advance = sim_interval

            # 随机事件
            evt = random.random()
            if evt < SIM_PAUSE_CHANCE and not v.paused:
                v.paused = True
                account.log(f"⏸  [EVENT] 视频被暂停! (random event)")
                video_player.handle_pause()

            if evt < SIM_ERROR_CHANCE and tick > 5:
                account.log(f"⚠️  [EVENT] 网络波动，短暂卡顿...")
                time.sleep(0.5)
                continue

            # 更新进度
            if not v.paused:
                v.current_time += time_advance
                account.total_watch_time += time_advance

            tick += 1

            status = video_player.get_status()

            # 检查暂停
            if video_player.get_status().get("paused", False):
                if v.current_time > 1:
                    video_player.handle_pause()

            # 检查卡住
            if progress_tracker.check_stuck(status):
                video_player.handle_stuck()
                v.current_time = max(0, v.current_time - 5)
                break  # 重新进入播放

            # 检查结束
            if v.current_time >= v.duration:
                v.ended = True
                v.current_time = v.duration
                account.log(f"🎬 [SIM] 视频播放完毕! ({v.duration}s)")
                break

            # 进度日志
            if int(v.current_time) - last_progress_log >= SIM_PROGRESS_INTERVAL:
                last_progress_log = int(v.current_time)
                pct = (v.current_time / v.duration) * 100 if v.duration else 0
                account.log(f"📈 [SIM] 进度: {int(v.current_time)}s / {v.duration}s ({pct:.0f}%)")

            # 实际等待（缩短用于模拟）
            time.sleep(0.1)  # 快速模拟

        if not account.running:
            break

        # ---- 视频完成 ----
        account.completed_count += 1
        account.log(f"✅ [SIM] 第 {account.completed_count} 个视频完成!")
        account.save_checkpoint()

        # ---- 跳转下一视频 ----
        account.log(f"\n[导航] 准备跳转下一视频...")
        if not video_navigator.go_next(browser):
            account.log(f"🎉 全部完成! 共完成 {account.completed_count} 个视频")
            break

        time.sleep(1)

    # ===== 清理 =====
    account.log(f"\n{'═' * 60}")
    account.log(f"🏁 模拟运行结束")
    account.log(f"{'═' * 60}")
    account.log(f"  总视频数:   {account.completed_count}")
    account.log(f"  总时长:     {account.total_watch_time}s")
    account.log(f"  遇到考试:   {account.exam_pages_hit} 次")
    account.log(f"  刷新次数:   {account.refreshes} 次")
    account.log(f"  错误次数:   {account.errors} 次")
    account.log(f"  最后视频:   {account.current_video_id}")

    # 保存最终状态
    account.save_checkpoint()

    return {
        "account": account.name,
        "completed": account.completed_count,
        "total_time": account.total_watch_time,
        "exam_pages": account.exam_pages_hit,
        "errors": account.errors,
        "refreshes": account.refreshes,
        "last_video_id": account.current_video_id,
    }


def run_simulation(accounts=None, speed: float = 10.0, max_videos: int = 10,
                   resume: bool = False, verbose: bool = True):
    """
    运行模拟测试

    参数:
        accounts: 账号列表，默认从 ykt_accounts.json 加载
        speed: 模拟速度倍数，10=10倍速（数字越大模拟越快）
        max_videos: 最大模拟视频数量
        resume: 是否从检查点恢复
        verbose: 是否打印详细日志
    """
    if accounts is None:
        accounts = sim_load_accounts()

    print(f"\n{'#' * 60}")
    print(f"# 🧪 雨课堂自动播放器 - 模拟测试模式")
    print(f"# {'─' * 56}")
    print(f"# 账号数量: {len(accounts)}")
    print(f"# 模拟速度: {speed}x")
    print(f"# 最大视频: {max_videos} 个/账号")
    print(f"# 恢复进度: {'是' if resume else '否'}")
    print(f"# {'#' * 60}\n")

    results = []
    for acc_data in accounts:
        try:
            result = sim_auto_play_loop(
                acc_data,
                simulate=True,
                speed_multiplier=speed,
                max_videos=max_videos,
                resume_from_checkpoint=resume,
            )
            results.append(result)
        except Exception as e:
            print(f"❌ 账号 {acc_data.get('name', '?')} 模拟出错: {e}")
            import traceback
            traceback.print_exc()

    # 汇总
    print(f"\n{'#' * 60}")
    print(f"# 📊 模拟测试汇总")
    print(f"# {'─' * 56}")
    total_videos = sum(r.get("completed", 0) for r in results)
    total_exams = sum(r.get("exam_pages", 0) for r in results)
    total_errors = sum(r.get("errors", 0) for r in results)
    print(f"# 完成视频: {total_videos} 个")
    print(f"# 遇到考试: {total_exams} 次")
    print(f"# 总错误数: {total_errors} 次")
    print(f"# {'#' * 60}\n")

    return results


# ===== 命令行入口 =====

def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="雨课堂自动播放器 - 模拟测试模式",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python ykt_simulator.py                        # 运行模拟测试（默认配置）
  python ykt_simulator.py --speed 20             # 快速模拟（20倍速）
  python ykt_simulator.py --max-videos 5         # 只模拟5个视频
  python ykt_simulator.py --resume               # 从检查点恢复
  python ykt_simulator.py --accounts 1,2          # 只模拟账号1和2
  python ykt_simulator.py --config test.json      # 使用自定义配置
        """
    )

    parser.add_argument("--speed", "-s", type=float, default=10.0,
                        help="模拟速度倍数 (默认: 10)")
    parser.add_argument("--max-videos", "-m", type=int, default=10,
                        help="每个账号最大模拟视频数 (默认: 10)")
    parser.add_argument("--resume", "-r", action="store_true",
                        help="从检查点恢复进度")
    parser.add_argument("--accounts", "-a", type=str, default="",
                        help="指定账号编号，逗号分隔，如: 1,2,3")
    parser.add_argument("--config", "-c", type=str, default="",
                        help="自定义账号配置文件路径")
    parser.add_argument("--verbose", "-v", action="store_true", default=False,
                        help="详细输出 (默认开启)")
    parser.add_argument("--quiet", action="store_true",
                        help="静默模式（最小输出）")

    args = parser.parse_args()

    # 加载账号
    config_path = args.config if args.config else SIMULATE_CONFIG_FILE
    if args.config and os.path.exists(args.config):
        with open(args.config, "r", encoding="utf-8") as f:
            accounts = json.load(f)
    elif os.path.exists(config_path):
        with open(config_path, "r", encoding="utf-8") as f:
            accounts = json.load(f)
    else:
        print(f"⚠️ 配置文件不存在: {config_path}，使用默认账号")
        accounts = [{
            "name": "默认账号",
            "course_id": "8PSZBjgHaTN",
            "lesson_id": "30957770",
            "start_video": 80037117,
            "port": 9222,
        }]

    # 过滤账号
    if args.accounts:
        selected = set(args.accounts.split(","))
        accounts = [a for a in accounts if str(accounts.index(a) + 1) in selected
                    or a.get("name", "") in selected]
        if not accounts:
            print(f"⚠️ 没有找到匹配的账号: {args.accounts}")
            return

    # 打印配置
    print(f"\n📋 测试配置:")
    print(f"  配置文件: {config_path}")
    print(f"  账号数量: {len(accounts)}")
    for i, a in enumerate(accounts):
        print(f"    [{i+1}] {a['name']} | 端口:{a['port']} | "
              f"课程:{a['course_id']} | 起始视频:{a['start_video']}")

    run_simulation(
        accounts=accounts,
        speed=args.speed,
        max_videos=args.max_videos,
        resume=args.resume,
        verbose=args.verbose,
    )


if __name__ == "__main__":
    main()
