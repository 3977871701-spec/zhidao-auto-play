import warnings; warnings.filterwarnings('ignore')
import requests, time, re

apis = [
    ('SearXNG-1', 'https://search.sapti.me/search'),
    ('SearXNG-2', 'https://searx.tiekoetter.com/search'),
    ('SearXNG-3', 'https://search.ononoki.org/search'),
]

query = '中美两国元首在韩国釜山会晤 这次会晤发生在什么时候'
for name, url in apis:
    try:
        t0 = time.time()
        r = requests.get(url, params={'q': query, 'format': 'json'}, timeout=10)
        dt = time.time() - t0
        if r.status_code == 200:
            data = r.json()
            results = data.get('results', [])[:3]
            for x in results:
                title = x.get('title', '')[:80]
                content = x.get('content', '')[:200]
                print(f'{name} ({dt:.1f}s):')
                print(f'  {title}')
                print(f'  {content}')
            if not results:
                print(f'{name} ({dt:.1f}s): no results')
        else:
            print(f'{name}: HTTP {r.status_code}')
    except Exception as e:
        print(f'{name}: {e}')
    print()
