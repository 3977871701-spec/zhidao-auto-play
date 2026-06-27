"""完整扫描当前exam页面"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
import time, json

PORT = 9222

opts = Options()
opts.add_experimental_option('debuggerAddress', f'localhost:{PORT}')
driver = webdriver.Edge(service=Service(), options=opts)
time.sleep(1)

for h in driver.window_handles:
    driver.switch_to.window(h)
    if 'examination' in driver.current_url:
        break
time.sleep(1)

url = driver.current_url
title = driver.title
print(f"URL: {url}")
print(f"Title: {title}")
print()

# 所有可见元素
info = driver.execute_script('''
    var result = [];
    var els = document.querySelectorAll('*');
    for (var i = 0; i < els.length; i++) {
        var el = els[i];
        if (el.offsetParent === null) continue;
        var text = el.textContent.trim();
        if (text.length === 0 || text.length > 40) continue;
        var rect = el.getBoundingClientRect();
        if (rect.width < 15 || rect.height < 8) continue;
        result.push({
            tag: el.tagName,
            text: text.substring(0, 40),
            x: Math.round(rect.x),
            y: Math.round(rect.y),
            w: Math.round(rect.width),
            h: Math.round(rect.height),
            cls: (el.className || '').toString().substring(0, 40)
        });
    }
    return JSON.stringify(result);
''')

items = json.loads(info)
for item in items:
    print(f"[{item['tag']:6s}] ({item['x']:4d},{item['y']:4d}) {item['w']}x{item['h']} | {item['text']}")
    if item['cls']:
        print(f"        class={item['cls']}")

# 弹窗/遮罩
print("\n=== 弹窗/遮罩 ===")
overlays = driver.execute_script('''
    var result = [];
    var all = document.querySelectorAll('*');
    for (var i = 0; i < all.length; i++) {
        var el = all[i];
        var style = window.getComputedStyle(el);
        if (style.position === 'fixed' || style.position === 'absolute') {
            var rect = el.getBoundingClientRect();
            if (rect.width > 200 && rect.height > 200) {
                result.push({
                    tag: el.tagName,
                    cls: (el.className || '').toString().substring(0, 60),
                    w: Math.round(rect.width),
                    h: Math.round(rect.height),
                    opacity: style.opacity,
                    zIndex: style.zIndex,
                    display: style.display,
                    bg: (style.backgroundColor || '').substring(0, 30)
                });
            }
        }
    }
    return JSON.stringify(result);
''')
ov = json.loads(overlays)
print(f"大遮罩: {len(ov)}")
for o in ov:
    print(f"  {o['tag']} z={o['zIndex']} opacity={o['opacity']} display={o['display']} bg={o['bg']}")
    print(f"    {o['w']}x{o['h']} class={o['cls']}")

# body前200字
print("\n=== Body文字 ===")
try:
    body = driver.find_element(By.TAG_NAME, 'body').text[:500]
    print(body)
except:
    print("(empty)")

driver.quit()
