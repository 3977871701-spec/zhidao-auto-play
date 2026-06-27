# 智慧职教自动播放器 v2.0

自动化播放智慧职教平台视频课程 + 智能答题 + 题库学习。

## 功能特性

- 自动播放视频课程（支持倍速）
- 智能答题（题库匹配 + 随机策略 + 自动学习）
- 题库持久化（下次遇到同题自动答对）
- 超级防检测（Canvas/WebGL/鼠标轨迹/指纹伪装）
- 支持单选/多选/判断题

## 环境要求

- Python 3.8+
- Chrome/Chromium 浏览器
- Playwright: `pip install playwright && playwright install chromium`

## 快速开始

### 步骤 1: 启动 Chrome（带反检测参数）

```bash
# Windows
chrome.exe --remote-debugging-port=9222 --disable-blink-features=AutomationControlled

# macOS
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=9222 --disable-blink-features=AutomationControlled
```

### 步骤 2: 手动登录

在 Chrome 中打开并登录智慧职教:
https://passport.zhihuishu.com/login

### 步骤 3: 打开视频播放页面

在 Chrome 中打开课程视频页面（如 `https://studyvideoh5.zhihuishu.com/stuStudy?recruitAndCourseId=课程ID`）

### 步骤 4: 运行播放器

```bash
cd zhidao-auto-play/zhidao
python zhidao_master.py
```

## 答题工作流程

```
新题出现
  ├─ [题库有答案] → 自动选择正确答案 → 提交
  └─ [题库无答案] → 随机选一个选项 → 提交
       ↓
显示题目和选项 → 用户在 answer_input.py 中输入正确答案
       ↓
答案存入 question_bank.json → 下一题自动应用
```

## 答题工具（可选）

在新题出现后、播放器继续运行时，打开另一个终端窗口运行：

```bash
python answer_input.py
```

输入正确答案（选项文本），按回车。播放器会自动匹配并记住。

## 配置文件

编辑 `zhidao_master.py` 顶部的配置项：

```python
COURSE_ID = "你的课程ID"        # 从URL中获取
PLAYBACK_SPEED = 1.5           # 播放倍速
MIN_WATCH_PERCENT = 0.85       # 完成阈值
```

## 文件说明

| 文件 | 说明 |
|------|------|
| `zhidao_master.py` | **主播放器**（视频播放 + 答题 + 题库）|
| `answer_input.py` | 答案输入工具（运行时补充答案）|
| `question_bank.json` | 题库文件（自动创建）|
| `stealth_ultra.py` | 旧版防检测参考 |
| `quiz_manager.py` | 旧版答题管理参考 |

## 防检测技术

1. **CDP 注入** — 移除 `webdriver` 等自动化标记
2. **Canvas 指纹随机化** — toDataURL/getImageData 混淆
3. **WebGL 指纹伪造** — getParameter 全覆盖
4. **鼠标轨迹** — 贝塞尔曲线 + 高斯噪声
5. **随机间隔** — 避免固定周期被检测
6. **视口动态变化** — 模拟真实窗口
7. **AudioContext 指纹** — getChannelData 混淆

## 故障排除

### 连接 Chrome 失败

```bash
# 确认 Chrome 正在运行并监听 9222 端口
lsof -i :9222  # macOS
netstat -ano | findstr :9222  # Windows
```

### 视频加载超时

- 检查网络连接
- 确认课程页面已完全加载
- 尝试刷新页面后重新运行

### 被检测为机器人

- 确保 Chrome 已带 `--disable-blink-features=AutomationControlled` 启动
- 尝试降低播放倍速（改为 1.0 或 1.25）
- 确认已登录状态有效（Cookie 未过期）
