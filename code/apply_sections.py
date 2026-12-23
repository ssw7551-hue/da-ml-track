"""live/book/qN.json 본문의 '데이터 분석에서는 이렇게 써요' 절만 K-데이터 버전으로 빌드해 갈아 끼운다.
사용: python apply_sections.py q2 [id ...]   → work/q2/<id>.sec.md, <id>.built.md, <id>.meta.json"""
import json, os, sys, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "kdata"))
from build import build
q = sys.argv[1]; only = sys.argv[2:]
S = importlib.import_module(f"{q}_sections").S
L = json.load(open(os.path.join(ROOT, f"live/book/{q}.json"), encoding="utf-8"))
W = os.path.join(ROOT, "work", q); os.makedirs(W, exist_ok=True)
os.chdir(W)
KEY = "\n### 데이터 분석에서는 이렇게 써요"
for cid, new in S.items():
    if only and cid not in only: continue
    try: built, outs = build(new, cid)
    except Exception as e: print('!!!!! FAIL', cid, str(e)[-1500:]); continue
    open(f"{cid}.sec.md", "w", encoding="utf-8").write(built)
    b = L[cid]["body"]
    i = b.index(KEY); j = b.find("\n### ", i + 5)
    full = b[:i] + built.rstrip("\n") + "\n" + (b[j:] if j > 0 else "")
    if os.path.exists(f"{cid}.post.py"):            # 절 밖의 문구 교체 (old → new 쌍)
        for a, c in eval(open(f"{cid}.post.py", encoding="utf-8").read()):
            assert full.count(a) == 1, (cid, a[:50]); full = full.replace(a, c)
    open(f"{cid}.built.md", "w", encoding="utf-8").write(full)
    if not os.path.exists(f"{cid}.meta.json"):
        json.dump({k: L[cid][k] for k in ("min", "goals", "practice", "pitfalls", "exercises", "more")},
                  open(f"{cid}.meta.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("=====", cid); print("\n---\n".join(outs))
