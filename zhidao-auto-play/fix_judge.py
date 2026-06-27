"""只补答判断题"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
import time

PORT = 9222

JUDGE_ANSWERS = {
    "21": "true",
    "22": "false",
    "23": "false",
    "24": "true",
    "25": "true",
    "26": "false",
    "27": "true",
    "28": "false",
    "29": "false",
    "30": "true",
}

opts = Options()
opts.add_experimental_option('debuggerAddress', f'localhost:{PORT}')
driver = webdriver.Edge(service=Service(), options=opts)
time.sleep(2)

handles = driver.window_handles
for h in handles:
    driver.switch_to.window(h)
    if 'examination.xuetangx.com/exam' in driver.current_url:
        break
time.sleep(2)

# 判断题从第21题开始，index=20
for num_str, value in JUDGE_ANSWERS.items():
    q_index = int(num_str) - 1  # 第21题index=20
    
    js = f'''
        var items = document.querySelectorAll('.subject-item .exercise-item');
        var item = items[{q_index}];
        if (!item) return 'not found';
        var radios = item.querySelectorAll('.el-radio');
        for (var i = 0; i < radios.length; i++) {{
            var input = radios[i].querySelector('input[type="radio"]');
            if (input && input.value === '{value}') {{
                radios[i].click();
                return 'clicked: {value}';
            }}
        }}
        return 'not found';
    '''
    result = driver.execute_script(js)
    label = '正确' if value == 'true' else '错误'
    print(f'第{num_str}题 [{label}]: {result}')
    time.sleep(0.5)

print('\n判断题补答完成！请在页面检查后手动交卷。')
