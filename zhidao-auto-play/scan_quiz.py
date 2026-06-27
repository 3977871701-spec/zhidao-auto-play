"""检查判断题选项的实际HTML结构"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
import time, json

opts = Options()
opts.add_experimental_option('debuggerAddress', 'localhost:9222')
driver = webdriver.Edge(service=Service(), options=opts)
time.sleep(2)

handles = driver.window_handles
for h in handles:
    driver.switch_to.window(h)
    if 'examination.xuetangx.com/exam' in driver.current_url:
        break

time.sleep(2)

# 查看第21题（判断题）的完整HTML
result = driver.execute_script('''
    var items = document.querySelectorAll('.subject-item .exercise-item');
    // 第21题 index=20
    var item = items[20];
    if (!item) return 'not found index 20';
    return item.innerHTML;
''')

print('=== 第21题 判断题 HTML ===')
print(result[:3000])

driver.quit()
