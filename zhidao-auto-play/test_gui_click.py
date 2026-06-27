# -*- coding: utf-8 -*-
"""测试：模拟点连接按钮的完整流程"""
import sys, time, subprocess, os
sys.stdout.reconfigure(encoding='utf-8')

EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
port = 9222

def kill_port(port):
    try:
        result = subprocess.run(["netstat", "-ano"], capture_output=True, text=True)
        for line in result.stdout.splitlines():
            if f":{port}" in line and "LISTENING" in line:
                parts = line.split()
                for i, p in enumerate(parts):
                    if p == "LISTENING" and i > 0:
                        pid = parts[i-1]
                        print(f"杀掉端口{port}的进程 PID={pid}")
                        subprocess.run(["taskkill", "/F", "/PID", pid], capture_output=True)
                        break
                break
    except Exception as e:
        print(f"kill_port error: {e}")
    time.sleep(1)

def start_edge(account, url):
    port = account["port"]
    kill_port(port)
    print(f"启动 Edge 端口={port} url={url}")
    ps_cmd = (
        f'Start-Process -FilePath "{EDGE_EXE}" '
        f'-ArgumentList "--remote-debugging-port={port}","--new-window","--start-maximized","{url}"'
    )
    print(f"PowerShell命令: {ps_cmd}")
    result = subprocess.run(["powershell", "-Command", ps_cmd], capture_output=True, text=True)
    print(f"subprocess结果: returncode={result.returncode}")
    if result.stderr:
        print(f"stderr: {result.stderr}")

def connect_edge(port):
    from selenium import webdriver
    from selenium.webdriver.edge.options import Options
    from selenium.webdriver.edge.service import Service
    options = Options()
    options.add_experimental_option("debuggerAddress", f"localhost:{port}")
    return webdriver.Edge(service=Service(), options=options)

# 测试
account = {"port": 9222, "name": "测试账号"}
url = "https://suit-sz.yuketang.cn/pro/portal/home/"

print("=== 开始测试 ===")
start_edge(account, url)
time.sleep(5)

# 检查端口
r = subprocess.run(["netstat", "-ano"], capture_output=True, text=True)
found = any(f":{port}" in l and "LISTENING" in l for l in r.stdout.splitlines())
print(f"端口{port}监听: {'✅' if found else '❌'}")

# 尝试连接
try:
    driver = connect_edge(port)
    print(f"✅ Selenium连接成功! URL={driver.current_url}")
    driver.quit()
except Exception as e:
    print(f"❌ Selenium连接失败: {e}")

print("=== 测试完成 ===")
