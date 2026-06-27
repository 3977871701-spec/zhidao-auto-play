import warnings; warnings.filterwarnings('ignore')
import sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\zhidao-auto-play')
import auto_exam, importlib
importlib.reload(auto_exam)
from auto_exam import search_answer

tests = [
    ('中美两国元首在韩国釜山会晤就事关中美关系的重大问题深入沟通达成重要共识这次会晤发生在', 'A.2024年10月30日 B.2025年10月30日 C.2026年10月30日', 'single'),
    ('中俄关系走出了一条什么样的相处之道树立了相邻国家关系的典范', 'A.军事同盟 B.不结盟不对抗不针对第三方 C.结伴不结盟 D.战略伙伴', 'single'),
]

for q, opts, t in tests:
    t0 = time.time()
    ans = search_answer(q, opts, t)
    dt = time.time() - t0
    print(f'{dt:.1f}s -> {ans} | {q[:35]}...')
