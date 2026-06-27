import subprocess
import time

chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

args = [
    chrome_path,
    "--remote-debugging-port=9222",
    "--disable-blink-features=AutomationControlled",
    "--disable-dev-shm-usage",
    "--no-sandbox"
]

print("Starting Chrome...")
proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(f"PID: {proc.pid}")

# Wait
for i in range(15):
    time.sleep(1)
    try:
        import urllib.request
        response = urllib.request.urlopen('http://127.0.0.1:9222/json', timeout=2)
        data = response.read().decode()
        print(f"Ready! {data[:100]}")
        break
    except Exception as e:
        print(f"  Waiting... ({i+1}/15)")
else:
    print("Timeout!")
