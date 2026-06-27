import subprocess
import time

chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

# 使用临时用户数据目录
user_data_dir = r"C:\Users\Administrator\AppData\Local\Temp\chrome-debug"

args = [
    chrome_path,
    "--remote-debugging-port=9222",
    "--disable-blink-features=AutomationControlled",
    "--disable-dev-shm-usage",
    "--no-sandbox",
    f"--user-data-dir={user_data_dir}",
    "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
]

print("Starting Chrome with debug port...")
proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(f"Chrome PID: {proc.pid}")

# 等待Chrome启动
for i in range(10):
    time.sleep(1)
    try:
        import urllib.request
        response = urllib.request.urlopen('http://127.0.0.1:9222/json', timeout=2)
        data = response.read().decode()
        print(f"Debug port ready! Pages: {data[:200]}")
        break
    except:
        print(f"  Waiting... ({i+1}/10)")
else:
    print("Timeout waiting for debug port")
