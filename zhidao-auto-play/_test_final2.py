import warnings; warnings.filterwarnings('ignore')
import sys, io, time
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.path.insert(0, r'D:\zhidao-auto-play')
import auto_exam, importlib
importlib.reload(auto_exam)
from auto_exam import search_answer

# 真实考试题
q = '中美两国元首在韩国釜山会晤就事关中美关系的重大问题深入沟通达成重要共识这次会晤发生在'
opts = 'A.2024年10月30日 B.2025年10月30日 C.2025年12月4日 D.2026年1月5日'
t0 = time.time()
ans = search_answer(q, opts, 'single')
dt = time.time() - t0
print(f'{dt:.1f}s -> {ans}')
