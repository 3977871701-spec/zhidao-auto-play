import warnings; warnings.filterwarnings('ignore')
import sys, io, time, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
import requests

# 测试多个国内免费AI接口
tests = [
    # (名字, URL, payload格式)
    ('47.111', 'https://api.47.111.112.94.nip.io/v1/chat/completions', {
        'model': 'gpt-3.5-turbo',
        'messages': [{'role': 'user', 'content': '单选题：中美会晤发生在什么时候？A.2024年10月 B.2025年10月 C.2026年10月。只答字母'}],
        'temperature': 0
    }),
    ('free-gpt', 'https://api.free-gpt.xyz/v1/chat/completions', {
        'model': 'gpt-3.5-turbo',
        'messages': [{'role': 'user', 'content': '单选题：中俄关系相处之道？A.军事同盟 B.不结盟不对抗 C.结伴不结盟。只答字母'}],
        'temperature': 0
    }),
]

for name, url, payload in tests:
    t0 = time.time()
    try:
        r = requests.post(url, json=payload, timeout=15,
                          headers={'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'})
        dt = time.time() - t0
        if r.status_code == 200:
            try:
                data = r.json()
                if 'choices' in data:
                    c = data['choices'][0]['message']['content'].strip()
                    print(f'{name} ({dt:.1f}s): {c[:100]}')
                else:
                    print(f'{name} ({dt:.1f}s): {r.text[:100]}')
            except:
                print(f'{name} ({dt:.1f}s): {r.text[:100]}')
        else:
            print(f'{name}: HTTP {r.status_code} ({dt:.1f}s)')
    except Exception as e:
        print(f'{name}: {str(e)[:80]} ({time.time()-t0:.1f}s)')
