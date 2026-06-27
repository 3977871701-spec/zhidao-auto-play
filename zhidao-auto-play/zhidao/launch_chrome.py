import subprocess
import time
import sys

chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

args = [
    chrome_path,
    "--remote-debugging-port=9222",
    "--disable-blink-features=AutomationControlled",
    "--disable-dev-shm-usage",
    "--no-sandbox",
    "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
]

print("Starting Chrome with debug port 9222...")
proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(f"Chrome PID: {proc.pid}")

# Wait for Chrome to start
time.sleep(5)

# Check if debug port is available
import urllib.request
try:
    response = urllib.request.urlopen('http://127.0.0.1:9222/json', timeout=5)
    print("Debug port is ready!")
    print(response.read().decode()[:500])
except Exception as e:
    print(f"Debug port not ready: {e}")
