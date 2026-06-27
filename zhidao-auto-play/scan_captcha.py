"""扫描验证码iframe结构"""
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
from selenium.webdriver.common.by import By
import time, json

PORT = 9222

opts = Options()
opts.add_experimental_option('debuggerAddress', f'localhost:{PORT}')
driver = webdriver.Edge(service=Service(), options=opts)
time.sleep(2)

# 找到验证码iframe
iframes = driver.find_elements(By.TAG_NAME, 'iframe')
print(f"iframe数量: {len(iframes)}")

captcha_frame = None
for i, iframe in enumerate(iframes):
    src = iframe.get_attribute('src') or ''
    print(f"  [{i}] {src[:100]}")
    if 'captcha' in src or 'turing' in src:
        captcha_frame = iframe
        print(f"  >>> 找到验证码iframe!")
        
        # 获取iframe位置和大小
        try:
            size = iframe.size
            loc = iframe.location
            print(f"  位置: {loc}, 大小: {size}")
        except:
            pass

if not captcha_frame:
    print("未找到验证码iframe")
    driver.quit()
    exit()

# 切换到iframe
driver.switch_to.frame(captcha_frame)
time.sleep(2)

# 扫描iframe内部结构
print("\n=== iframe内部 ===")
print(f"URL: {driver.current_url}")

# 所有元素
elements = driver.find_elements(By.XPATH, '//*')
print(f"元素总数: {len(elements)}")

# 找图片
imgs = driver.find_elements(By.TAG_NAME, 'img')
print(f"\n图片数量: {len(imgs)}")
for i, img in enumerate(imgs):
    src = img.get_attribute('src') or ''
    cls = img.get_attribute('class') or ''
    style = img.get_attribute('style') or ''
    w = img.get_attribute('width') or ''
    h = img.get_attribute('height') or ''
    print(f"  [{i}] class={cls} src={src[:80]}... w={w} h={h}")
    print(f"       style={style[:100]}")

# 找canvas
canvases = driver.find_elements(By.TAG_NAME, 'canvas')
print(f"\nCanvas数量: {len(canvases)}")
for i, c in enumerate(canvases):
    cls = c.get_attribute('class') or ''
    w = c.get_attribute('width') or ''
    h = c.get_attribute('height') or ''
    print(f"  [{i}] class={cls} w={w} h={h}")

# 找div（看滑块相关）
divs = driver.find_elements(By.CSS_SELECTOR, 'div[id], div[class]')
print(f"\n有class/id的div数量: {len(divs)}")
for i, d in enumerate(divs[:30]):
    cls = d.get_attribute('class') or ''
    did = d.get_attribute('id') or ''
    text = d.text.strip()[:30]
    if cls or did:
        print(f"  [{i}] id={did} class={cls} text={text}")

# 找所有可见元素的位置
print("\n=== 可拖拽元素 ===")
draggable = driver.execute_script('''
    var all = document.querySelectorAll('*');
    var result = [];
    for (var i = 0; i < all.length; i++) {
        var el = all[i];
        var style = window.getComputedStyle(el);
        if (style.cursor === 'pointer' || style.cursor === 'move' || 
            el.className.indexOf('slider') > -1 || el.className.indexOf('btn') > -1 ||
            el.className.indexOf('drag') > -1 || el.id.indexOf('slider') > -1 ||
            el.id.indexOf('btn') > -1) {
            var rect = el.getBoundingClientRect();
            result.push({
                tag: el.tagName,
                id: el.id,
                cls: el.className.substring(0, 60),
                text: el.textContent.substring(0, 30),
                w: rect.width,
                h: rect.height,
                x: rect.x,
                y: rect.y,
                cursor: style.cursor
            });
        }
    }
    return JSON.stringify(result);
''')
items = json.loads(draggable)
for item in items:
    print(f"  {item['tag']} id={item['id']} cls={item['cls']} cursor={item['cursor']} size={item['w']}x{item['h']} pos=({item['x']},{item['y']}) text={item['text']}")

driver.quit()
