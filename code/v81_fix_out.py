"""verify.json의 새 출력으로 지정 블록 교체 + 산문 숫자 보정 (site/book 직접 수정)"""
import json, sys, re
sys.path.insert(0, 'kdata')
from build import FENCE
r = json.load(open('v81/verify.json'))
TARGET = {"q2-multi": [1], "q6-choose": [3]}
PROSE = {"q6-choose": [("1D CNN(0.847)이 가장 나았어요", "1D CNN(0.791)이 가장 나았어요"),
                       ("CNN 0.872 → 0.891", "CNN 0.857 → 0.883"),
                       ("1D CNN은 0.839 · 0.823으로 오히려 낮아요", "1D CNN은 0.826 · 0.827로 오히려 낮아요")]}
for q in (2, 6):
    p = f'site/book/q{q}.json'; d = json.load(open(p))
    for cid, idx in TARGET.items():
        if cid not in d: continue
        body = d[cid]['body']; k = -1
        def rep(m):
            global k
            if (m.group(1).strip().split() or [''])[0] != 'output': return m.group(0)
            k += 1
            return f"```output\n{r[cid]['outs'][k]}\n```" if k in idx else m.group(0)
        body = FENCE.sub(rep, body)
        s = json.dumps({**d[cid], 'body': body}, ensure_ascii=False)
        for a, b in PROSE.get(cid, []):
            a_, b_ = json.dumps(a, ensure_ascii=False)[1:-1], json.dumps(b, ensure_ascii=False)[1:-1]
            assert s.count(a_) == 1, (cid, a); s = s.replace(a_, b_)
        d[cid] = json.loads(s)
    json.dump(d, open(p, 'w'), ensure_ascii=False)
print('ok')
