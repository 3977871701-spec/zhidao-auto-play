# -*- coding: utf-8 -*-
"""测试：同时打开两个 InPrivate 无痕窗口，各自独立端口"""
import subprocess, time

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

def open_inprivate(port, user_dir, url, label):
    print(f"[{label}] 启动 port={port}, dir={user_dir} ...")
    subprocess.Popen([
        "powershell", "-Command",
        f"Start-Process -FilePath '{EDGE}' "
        f"-ArgumentList '--remote-debugging-port={port}','--user-data-dir={user_dir}','--inprivate','--new-window','--start-maximized','{url}'"
    ])

# 实例1：账号A 无痕
open_inprivate(19300, r"C:\ykt_test_A", "https://www.baidu.com", "账号A")
time.sleep(8)

# 实例2：账号B 无痕（不关闭实例A）
open_inprivate(19400, r"C:\ykt_test_B", "https://www.bing.com", "账号B")
time.sleep(8)

# 检查端口
print("\n===== 端口检测结果 =====")
r = subprocess.run(["netstat", "-ano"], capture_output=True, text=True)
found = 0
for line in r.stdout.splitlines():
    if "19300" in line or "19400" in line:
        print(line)
        found += 1

if found >= 2:
    print("\n✅ 两个无痕窗口端口都在监听！可以同时控制")
else:
    print(f"\n❌ 只检测到 {found} 个端口")
