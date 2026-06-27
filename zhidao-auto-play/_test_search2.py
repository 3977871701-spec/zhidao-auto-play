import warnings; warnings.filterwarnings('ignore')
import urllib.request, urllib.parse, time

# 测试百度
t0 = time.time()
try:
    q = urllib.parse.quote('2024年GDP增长目标 答案')
    url = f'https://www.baidu.com/s?wd={q}'
    req = urllib.request.Request(url, headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept-Language': 'zh-CN,zh;q=0.9',
        'Accept': 'text/html'
    })
    resp = urllib.request.urlopen(req, timeout=15)
    html = resp.read().decode('utf-8', errors='ignore')
    print(f'百度: {time.time()-t0:.1f}s, {len(html)} bytes')
    # 看返回内容
    import re
    clean = re.sub(r'<[^>]+>', ' ', html)
    # 找含有答案的片段
    for m in re.finditer(r'答案[^。]{0,20}', clean):
        print(f'  {m.group()}')
except Exception as e:
    print(f'百度: {time.time()-t0:.1f}s - {e}')

print()

# 测试Bing
t0 = time.time()
try:
    q2 = urllib.parse.quote('2024年GDP增长目标 5% 答案')
    url2 = f'https://cn.bing.com/search?q={q2}'
    req2 = urllib.request.Request(url2, headers={
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept-Language': 'zh-CN,zh;q=0.9'
    })
    resp2 = urllib.request.urlopen(req2, timeout=15)
    html2 = resp2.read().decode('utf-8', errors='ignore')
    print(f'必应: {time.time()-t0:.1f}s, {len(html2)} bytes')
    clean2 = re.sub(r'<[^>]+>', ' ', html2)
    for m in re.finditer(r'答案[^。]{0,30}', clean2):
        print(f'  {m.group()}')
except Exception as e:
    print(f'必应: {time.time()-t0:.1f}s - {e}')
