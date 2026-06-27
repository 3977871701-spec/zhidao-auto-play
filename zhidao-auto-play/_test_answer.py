import warnings; warnings.filterwarnings('ignore')
import sys, time
sys.path.insert(0, r'D:\zhidao-auto-play')
import auto_exam, importlib
importlib.reload(auto_exam)
from auto_exam import search_answer

tests = [
    ('中美两国元首在韩国釜山会晤就事关中美关系的重大问题深入沟通达成重要共识这次会晤发生在', 'A.2024年10月30日 B.2025年10月30日 C.2026年10月30日 D.2027年10月30日', 'single'),
    ('中俄关系走出了一条什么样的相处之道树立了相邻国家关系的典范', 'A.军事同盟共同防御 B.不结盟不对抗不针对第三方 C.结伴不结盟 D.战略伙伴关系', 'single'),
    ('从历史看人类惨遭战乱的主要原因是', 'A.经济危机频发 B.出现了侵略性大国或大国之间的矛盾难以调和 C.民族宗教冲突 D.恐怖主义', 'single'),
]

for q, opts, t in tests:
    t0 = time.time()
    ans = search_answer(q, opts, t)
    dt = time.time() - t0
    print(f'{dt:.1f}s [{t}] {q[:30]}... -> {ans}')
    print()
