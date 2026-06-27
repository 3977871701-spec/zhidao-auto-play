import warnings; warnings.filterwarnings('ignore')
import sys, io, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
from selenium import webdriver

options = webdriver.EdgeOptions()
options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
driver = webdriver.Edge(options=options)

# 用百度搜索
q = '中美两国元首在韩国釜山会晤 这次会晤发生在什么时候'
driver.execute_script(f"window.open('https://www.baidu.com/s?wd={q}')")
time.sleep(3)

# 切到新标签
driver.switch_to.window(driver.window_handles[-1])
time.sleep(2)

html = driver.page_source
clean = re.sub(r'<[^>]+>', ' ', html)
clean = re.sub(r'\s+', ' ', clean)

print(f"页面长度: {len(clean)}")

# 搜索结果
for m in re.finditer(r'(?:2024|2025|釜山|会晤)', clean):
    start = max(0, m.start()-30)
    end = min(len(clean), m.end()+50)
    t = clean[start:end].strip()
    if len(t) > 30 and '百度' not in t and 'baidu' not in t:
        print(t[:200])
        print()

# 关闭标签回到考试
driver.close()
driver.switch_to.window(driver.window_handles[0])
driver.quit()
