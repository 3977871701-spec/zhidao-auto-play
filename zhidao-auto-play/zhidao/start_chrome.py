import subprocess
import os
import time

chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

args = [
    chrome_path,
    "--remote-debugging-port=9222",
    "--disable-blink-features=AutomationControlled",
    "--disable-dev-shm-usage",
    "--no-sandbox",
    "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
]

print(f"Starting Chrome: {chrome_path}")
proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
print(f"PID: {proc.pid}")
time.sleep(3)

# Check if running
result = subprocess.run('tasklist /FI "IMAGENAME eq chrome.exe" /NH', capture_output=True, text=True)
print(result.stdout)
