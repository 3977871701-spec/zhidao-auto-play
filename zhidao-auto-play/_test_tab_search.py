import warnings; warnings.filterwarnings('ignore')
import sys, io, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
from selenium import webdriver

options = webdriver.EdgeOptions()
options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
driver = webdriver.Edge(options=options)

# 在新标签打开必应搜索
q = '中美两国元首在韩国釜山会晤 这次会晤发生在什么时候'
driver.execute_script(f"window.open('https://cn.bing.com/search?q={q.replace(' ', '+')}&setlang=zh-CN')")
time.sleep(2)

# 切到新标签
driver.switch_to.window(driver.window_handles[-1])
time.sleep(2)

html = driver.page_source
clean = re.sub(r'<[^>]+>', ' ', html)
clean = re.sub(r'\s+', ' ', clean)

# 提取搜索结果摘要
for m in re.finditer(r'[^。]*(?:2024|2025|釜山|会晤)[^。]*', clean):
    t = m.group().strip()
    if 20 < len(t) < 200 and 'bing' not in t.lower() and 'microsoft' not in t.lower():
        print(t[:180])
        print()

# 关闭搜索标签
driver.close()
# 切回考试标签
driver.switch_to.window(driver.window_handles[0])
driver.quit()
