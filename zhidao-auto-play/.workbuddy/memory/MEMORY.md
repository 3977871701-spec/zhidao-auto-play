# MEMORY.md

## 雨课堂自动播放器
- 用户需要自动播放雨课堂视频并自动切换章节
- 使用 Selenium + Edge remote debugging port (9222) 连接用户已登录的Edge
- 雨课堂URL格式: `https://suit-sz.yuketang.cn/pro/lms/{course_id}/{lesson_id}/video/{video_id}`
- v4.0 使用 URL视频ID递增方式切换（ID+1），不再依赖点击"下一单元"按钮
- 关键选择器: `.xt_video_bit_play_btn`(播放按钮), `video.xt_video_player`(视频元素), `span.btn-next`(下一单元按钮-备用)
- 播放策略: 4层fallback → CSS点击 → JS play() → 容器中央点击
- 需要处理: 非视频页面(测验/文档)、视频暂停恢复、卡住检测刷新

## 雨课堂多账号无痕窗口方案
- 每个账号用独立端口(9222+) + 独立user-data-dir(`C:\ykt_port_{port}`)
- 启动命令: `msedge.exe --remote-debugging-port={port} --user-data-dir={dir} --inprivate --new-window`
- 端口分配必须检查已使用端口避免冲突（删除账号后重添加会冲突）
- 关键: 必须用 `--inprivate`（Edge官方参数），`--incognito` 不被识别
- InPrivate窗口需要配合独立user-data-dir才能实现多窗口独立

## 雨课堂考试自动答题
- 考试页面域名: `examination.xuetangx.com`（从雨课堂跳转）
- 页面一次显示所有30道题（滚动查看），不需要翻页
- 单选题: `el-radio` + `input[type="radio"] value="A/B/C/D"`
- 多选题: `el-checkbox` + `input[type="checkbox"] value="A/B/C/D/E/F"`
- 判断题: `el-radio` + `input[type="radio"] value="true/false"`（图标check/close）
- 进入考试需经过: 点击"开始答题" → 可能弹腾讯滑块验证码 → 点击"开始"
- v8.0: 答题策略 = 题库匹配 → 百度搜原题 → AI作答(GLM-4/GPT-3.5) → 搜索兜底
- v8.0: 新增本地题库 `question_bank.json`(92题)，AI搜到的新答案自动保存到题库
- v8.0: 二次检查流程，30题答完后逐题AI验证有错自动修正
- v8.0: 用win32gui激活浏览器窗口，pyautogui点击坐标偏移修正(outerH-innerH-8)
- `detect_exam_page()`: 检测当前页面是否是考试/测验
- `auto_exam()` 支持 `driver=` 参数，复用已有连接不重新创建
- `solve_captcha()`: 自动破解腾讯滑块验证码（canvas图像分析找缺口+ActionChains模拟拖动）
- `real_click_element()`: pyautogui物理鼠标点击，需要浏览器窗口在前台
