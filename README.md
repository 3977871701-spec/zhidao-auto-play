# 知到/智慧职教 自动播放器

智慧职教（zhihuishu.com）平台视频课程自动播放 + 智能答题工具集合。包含知到平台专用播放器和雨课堂多账号批量播放器，通过 Playwright/Selenium 连接浏览器实现自动化刷课，具备题库学习、多重防检测等能力。

## 功能特性

### 知到平台播放器（主功能）

- **自动视频播放**：连接已登录的 Chrome 浏览器，自动播放智慧职教课程视频
- **倍速播放**：支持自定义播放速度（默认 1.5 倍速）
- **自动切集**：视频播放完成后自动切换下一章节
- **智能答题**：
  - 自动检测视频播放中的答题弹窗（`.el-dialog__wrapper` 等）
  - 优先从本地题库匹配已知答案
  - 题库无答案时使用智能策略（单选/多选/判断题分别处理）
  - 支持用户通过文件输入正确答案，系统自动学习记忆
- **题库持久化**：JSON 文件存储，MD5 指纹匹配，跨会话保留
- **超级防检测**（v2.0 全面升级）：
  - 移除 `webdriver` 等自动化标记
  - 删除 Playwright/Selenium CDP 注入变量
  - 伪造完整 Chrome Runtime API（chrome.runtime, chrome.app, chrome.storage 等）
  - 伪造 navigator 属性（deviceMemory, hardwareConcurrency, plugins, mimeTypes 等）
  - Canvas 指纹随机化（toDataURL + getImageData 噪声注入）
  - WebGL 指纹伪造（getParameter 全参数覆盖）
  - AudioContext 指纹混淆（getChannelData 噪声）
  - Function.toString 检测防护
  - 贝塞尔曲线鼠标轨迹 + 高斯噪声
  - 随机鼠标抖动、滚动、视口变化

### 雨课堂多账号播放器

- **多账号并行**：每个账号独立 Edge 无痕窗口，完全隔离
- **GUI 界面**：Tkinter 图形界面，支持连接浏览器、开始/停止播放
- **URL 递增跳转**：视频播放完后自动 URL+1 跳转下一节
- **Selenium 驱动**：通过 Edge WebDriver 控制浏览器

### 答题管理工具

- **独立答题监控**：`quiz_manager.py` 专注答题弹窗检测和答案管理
- **答案输入工具**：通过文件接口输入正确答案，播放器自动学习
- **Token 用量监控面板**：Flask Web 仪表盘，统计 API Token 使用情况

## 技术栈

| 组件 | 技术 |
|------|------|
| 浏览器自动化 | Playwright (async API) / Selenium |
| 浏览器连接 | Chrome DevTools Protocol (CDP) / Edge WebDriver |
| 防检测 | 自定义 JavaScript 注入（Canvas/WebGL/Audio 指纹伪造） |
| 人类行为模拟 | 贝塞尔曲线鼠标轨迹 + 高斯噪声 + 随机延迟 |
| 题库存储 | JSON 文件 + MD5 指纹 |
| GUI 界面 | Tkinter |
| Token 监控 | Flask + HTML/JS 仪表盘 |

## 目录结构

```
zhidao-auto-play/
├── zhidao-auto-play/
│   ├── zhidao/                       # 知到平台播放器（核心）
│   │   ├── zhidao_master.py          # **主播放器**（视频播放 + 答题 + 题库 + 防检测）
│   │   ├── quiz_manager.py           # 答题管理工具（独立答题监控）
│   │   ├── config.py                 # 配置文件（账号、课程、播放参数）
│   │   ├── requirements.txt          # Python 依赖
│   │   ├── README.md                 # 知到播放器详细说明
│   │   ├── *.bat                     # Windows 批处理启动脚本
│   │   ├── *.png                     # 截图（调试参考）
│   │   └── （多个历史版本脚本）        # zhidao_v3.py, zhidao_simple.py, stealth_*.py 等
│   │
│   ├── ykt_auto_player.py            # 雨课堂自动播放器 v4.0（Selenium + Edge + Tkinter GUI）
│   ├── ykt_multi_player.py           # 雨课堂多账号批量播放器 v7.3
│   ├── ykt_simulator.py              # 雨课堂模拟器
│   ├── ykt_accounts.json             # 多账号配置文件
│   ├── token-dashboard/              # Token 用量监控面板
│   │   ├── app.py                    # Flask 后端
│   │   ├── token_tracker.py          # Token 数据解析
│   │   ├── index.html                # 前端仪表盘页面
│   │   └── README.md
│   ├── test_multi_incognito.py       # 多窗口测试脚本
│   └── test_gui_click.py             # GUI 点击测试脚本
│
└── README.md
```

## 安装方法

### 环境要求

- Python 3.8+
- Google Chrome 或 Microsoft Edge 浏览器

### 安装步骤

```bash
# 1. 安装 Python 依赖
pip install playwright asyncio

# 2. 安装 Playwright 浏览器驱动
playwright install chromium

# 如需使用雨课堂播放器（Selenium + Edge）
pip install selenium
```

## 使用方法

### 知到平台播放器

#### 步骤 1：启动 Chrome（带调试端口）

```bash
# Windows
chrome.exe --remote-debugging-port=9222 --disable-blink-features=AutomationControlled

# macOS
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome \
  --remote-debugging-port=9222 \
  --disable-blink-features=AutomationControlled
```

#### 步骤 2：手动登录智慧职教

在 Chrome 中打开 `https://passport.zhihuishu.com/login` 并登录。

#### 步骤 3：打开课程视频页面

导航到目标课程的视频播放页面。

#### 步骤 4：运行播放器

```bash
cd zhidao-auto-play/zhidao
python zhidao_master.py
```

#### 步骤 5：答题补充（可选）

遇到新题时，播放器会显示题目和选项。在另一个终端窗口输入正确答案：

```bash
# 方式一：通过 answer_input.py
python answer_input.py
# 然后输入答案文本，按回车

# 方式二：直接写入文件
echo "正确答案" > ~/zhidao-data/answer_input.txt
```

### 雨课堂播放器（GUI）

```bash
cd zhidao-auto-play
python ykt_auto_player.py
```

1. 点击「连接浏览器」→ 自动重启 Edge（保留登录状态）
2. Edge 打开视频页面
3. 点击「开始播放」→ 播放完自动 URL+1 跳下一节

### 配置说明

编辑 `zhidao/config.py` 或 `zhidao_master.py` 顶部配置：

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| `COURSE_ID` | - | 课程 ID（从 URL 获取） |
| `PLAYBACK_SPEED` | 1.5 | 播放倍速 |
| `MIN_WATCH_PERCENT` | 0.85 | 完成判定百分比 |
| `HEADLESS` | False | 是否无头模式 |

### 答题工作流程

```
新题弹窗出现
  ├─ [题库有答案] → 自动选择正确答案 → 提交
  └─ [题库无答案] → 随机选一个选项 → 提交
       ↓
  显示题目和选项 → 用户输入正确答案
       ↓
  答案存入 question_bank.json → 下次自动答对
```

### 防检测技术详解

| 技术 | 说明 |
|------|------|
| webdriver 隐藏 | 移除 navigator.webdriver 标记 |
| CDP 变量清理 | 删除 Playwright/Selenium 注入的全局变量 |
| Chrome Runtime 伪造 | 完整伪造 chrome.runtime/app/storage/tabs 等 API |
| Navigator 伪造 | 伪造 deviceMemory, hardwareConcurrency, plugins 等 |
| Canvas 指纹 | toDataURL/getImageData 注入随机噪声 |
| WebGL 指纹 | getParameter 返回伪造的 GPU 信息 |
| Audio 指纹 | getChannelData 注入微小噪声 |
| Function.toString | 检测防护，返回 `[native code]` |
| 鼠标轨迹 | 贝塞尔曲线 + 高斯噪声，模拟真人手抖 |
| 随机行为 | 鼠标抖动、随机滚动、视口尺寸变化、随机延迟 |
