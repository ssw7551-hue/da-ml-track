"""새 절 빌드: python build_new.py <module> [ids] → work/q4/<id>.built.md + meta.json (RAW는 모듈에)"""
import json, os, sys, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "kdata"))
from build import build
mod = importlib.import_module(sys.argv[1]); only = sys.argv[2:]
W = os.path.join(ROOT, "work", "q4"); os.makedirs(W, exist_ok=True); os.chdir(W)
for cid, body in mod.B.items():
    if only and cid not in only: continue
    try: built, outs = build(body.lstrip("\n"), cid)
    except Exception as e: print("!!!!! FAIL", cid, str(e)[-1500:]); continue
    open(f"{cid}.built.md", "w", encoding="utf-8").write(built)
    json.dump(mod.M[cid], open(f"{cid}.meta.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("=====", cid); print("\n---\n".join(outs))
