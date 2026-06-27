# 智慧职教自动播放器配置文件

# ============ 账号信息 ============
USERNAME = "17718801089"  # 学号/手机号
PASSWORD = "Lhy20051013"  # 密码

# ============ 课程信息 ============
# 课程ID，从URL中获取，例如 https://onlineweb.zhihuishu.com/onlinestuh5?courseId=123456
COURSE_ID = "495f5f58475d4859454a5858594d5b445f"

# 章节ID列表（可选，留空则自动遍历所有章节）
# CHAPTER_IDS = []

# ============ 播放设置 ============
# 最小观看时长百分比（到达此百分比后算完成）
MIN_WATCH_PERCENT = 0.85

# 播放速度（1.0 = 正常，1.5 = 1.5倍速，2.0 = 2倍速）
PLAYBACK_SPEED = 1.5

# 每个视频播放前等待时间（秒）
WAIT_BEFORE_PLAY = 3

# 检查视频完成间隔（秒）
CHECK_INTERVAL = 5

# 章节间等待时间（秒）
CHAPTER_WAIT_TIME = 2

# ============ 浏览器设置 ============
# 是否使用无头模式（不显示浏览器窗口）
HEADLESS = False

# 是否保存登录状态（首次手动登录后保存，之后自动加载）
SAVE_LOGIN_STATE = True

# 登录状态文件路径
LOGIN_STATE_FILE = "login_state.json"

# 浏览器用户数据目录（留空则使用临时目录）
USER_DATA_DIR = ""

# ============ 日志设置 ============
LOG_LEVEL = "INFO"  # DEBUG, INFO, WARNING, ERROR
LOG_FILE = "zhidao_player.log"