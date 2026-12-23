"""바뀐 절 중 ```output 블록이 있는 절을 다시 실행해 출력 대조. 인자: cid… (없으면 전부)"""
import json, os, sys, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); sys.path.insert(0, f"{ROOT}/kdata")
from build import run_body, FENCE
ch = json.load(open(f"{ROOT}/v81/changed.json")); only = sys.argv[1:]
B = {}
for q in range(1, 9): B.update(json.load(open(f"{ROOT}/site/book/q{q}.json")))
O = {}
for q in range(1, 9): O.update(json.load(open(f"{ROOT}/v81/site_v80_backup/book/q{q}.json")))
os.makedirs(f"{ROOT}/v81/run", exist_ok=True); os.chdir(f"{ROOT}/v81/run")
res = {}
for cid in ch:
    if only and cid not in only: continue
    body = B[cid]["body"]
    if "```output" not in body: continue
    have = [m.group(2).rstrip("\n") for m in FENCE.finditer(body) if (m.group(1).strip().split() or [""])[0] == "output"]
    try: outs = run_body(body, cid)
    except Exception as e: print("FAIL", cid, str(e)[-400:]); res[cid] = "fail"; continue
    bad = [i for i, (a, b) in enumerate(zip(have, outs)) if a.strip() != b.strip()]
    print(cid, "blocks", len(have), "mismatch", bad); res[cid] = {"bad": bad, "outs": outs}
    for i in bad[:3]:
        print("   HAVE:", have[i][:300].replace("\n", "⏎")); print("   NEW :", outs[i][:300].replace("\n", "⏎"))
json.dump(res, open(f"{ROOT}/v81/verify.json", "w"), ensure_ascii=False)
