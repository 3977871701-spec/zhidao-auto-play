import subprocess, time, sys
sys.stdout.reconfigure(encoding='utf-8')

print("正在关闭所有Edge...")
subprocess.run(['taskkill', '/F', '/IM', 'msedge.exe'], capture_output=True)
time.sleep(2)

print("正在启动Edge...")
ps = r"""
Start-Process -FilePath "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" -ArgumentList "--remote-debugging-port=9222","--new-window","https://www.baidu.com"
"""
result = subprocess.run(
    ['powershell', '-Command', ps],
    capture_output=True, text=True
)
print("结果:", result.returncode)
print("stdout:", result.stdout)
print("stderr:", result.stderr)

time.sleep(5)
r2 = subprocess.run(['netstat', '-ano'], capture_output=True, text=True)
for line in r2.stdout.splitlines():
    if ':9222' in line and 'LISTENING' in line:
        print("✅ 端口9222已监听!")
        break
else:
    print("❌ 端口9222未监听")
