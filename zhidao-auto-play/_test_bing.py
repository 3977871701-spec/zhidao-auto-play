import warnings; warnings.filterwarnings('ignore')
import sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import urllib.request, urllib.parse, re

q = '中美两国元首在韩国釜山会晤 就事关中美关系的重大问题深入沟通 这次会晤发生在'
url = f'https://cn.bing.com/search?q={urllib.parse.quote(q)}&setlang=zh-CN'
req = urllib.request.Request(url, headers={
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept-Language': 'zh-CN,zh;q=0.9',
})
resp = urllib.request.urlopen(req, timeout=10)
html = resp.read().decode('utf-8', errors='ignore')

# 看搜索结果摘要
clean = re.sub(r'<[^>]+>', ' ', html)
clean = re.sub(r'\s+', ' ', clean)

# 找 "2024" 或 "2025" 相关内容
for m in re.finditer(r'[^。]*(?:2024|2025|釜山|会晤)[^。]*', clean):
    t = m.group().strip()
    if len(t) > 20 and len(t) < 200:
        print(t[:150].encode('utf-8', errors='replace').decode('utf-8'))
        print()
