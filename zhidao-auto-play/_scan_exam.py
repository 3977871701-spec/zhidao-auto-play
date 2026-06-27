"""扫描当前浏览器页面结构，查看题目HTML"""
import time
from selenium import webdriver

port = 9222

options = webdriver.EdgeOptions()
options.add_experimental_option("debuggerAddress", f"127.0.0.1:{port}")
driver = webdriver.Edge(options=options)

print(f"当前URL: {driver.current_url}")
print(f"页面标题: {driver.title}")
print()

items_count = driver.execute_script('''
    var items = document.querySelectorAll('.subject-item .exercise-item');
    if (items.length === 0) items = document.querySelectorAll('.exercise-item');
    if (items.length === 0) items = document.querySelectorAll('.subject-item');
    return items.length;
''')
print(f"共找到 {items_count} 个题目")

# 获取前3题的完整HTML
html = driver.execute_script('''
    var items = document.querySelectorAll('.subject-item .exercise-item');
    if (items.length === 0) items = document.querySelectorAll('.exercise-item');
    if (items.length === 0) items = document.querySelectorAll('.subject-item');
    var result = [];
    for (var i = 0; i < Math.min(3, items.length); i++) {
        result.push(items[i].outerHTML.substring(0, 3000));
    }
    return result;
''')
for idx, h in enumerate(html):
    print(f"\n{'='*60}")
    print(f"第{idx+1}题 HTML:")
    print(h[:2500])

time.sleep(2)
driver.quit()
