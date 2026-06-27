import sys, time
sys.stdout.reconfigure(encoding='utf-8')

# 模拟 start_edge_incognito 的调用
import subprocess, os

EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
port = 9222
url = "https://suit-sz.yuketang.cn/pro/portal/home/"

subprocess.run(['taskkill', '/F', '/IM', 'msedge.exe'], capture_output=True)
time.sleep(2)

print("启动Edge...")
result = subprocess.run([
    "powershell", "-Command",
    f"Start-Process -FilePath '{EDGE_EXE}' "
    f"-ArgumentList '--remote-debugging-port={port}','--new-window','--start-maximized','{url}'"
], capture_output=True, text=True)

print("returncode:", result.returncode)
print("stdout:", result.stdout[:200])
print("stderr:", result.stderr[:200])

time.sleep(5)
r2 = subprocess.run(['netstat', '-ano'], capture_output=True, text=True)
found = any(':9222' in line and 'LISTENING' in line for line in r2.stdout.splitlines())
print("端口9222监听:", "✅" if found else "❌")

# 测试Selenium连接
print("测试Selenium连接...")
from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service

options = Options()
options.add_experimental_option("debuggerAddress", "localhost:9222")
driver = webdriver.Edge(options=options)
print("✅ Selenium连接成功!")
print("URL:", driver.current_url)
driver.quit()
