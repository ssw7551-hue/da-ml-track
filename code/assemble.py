"""work/qN 의 built.md + meta.json + qN_post.P 를 live 순서로 합쳐 site/book/qN.json 생성. 남은 옛 데이터 언급 보고."""
import json, os, sys, importlib, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, ".."); sys.path.insert(0, HERE)
q = sys.argv[1]
L = json.load(open(f"{ROOT}/live/book/{q}.json", encoding="utf-8"))
try: P = importlib.import_module(f"{q}_post").P
except ModuleNotFoundError: P = {}
W = f"{ROOT}/work/{q}"; out = {}
for cid, v in L.items():
    v = dict(v)
    if os.path.exists(f"{W}/{cid}.built.md"): v["body"] = open(f"{W}/{cid}.built.md", encoding="utf-8").read()
    if os.path.exists(f"{W}/{cid}.meta.json"): v.update(json.load(open(f"{W}/{cid}.meta.json", encoding="utf-8")))
    for field, a, b in P.get(cid, []):
        if field == "body":
            if v["body"].count(a) != 1: print("!! body miss", cid, a[:40]); continue
            v["body"] = v["body"].replace(a, b)
        else:
            s = json.dumps({k: v[k] for k in ("goals","practice","pitfalls","exercises","more")}, ensure_ascii=False)
            if s.count(a) != 1: print("!! meta miss", cid, a[:40], s.count(a)); continue
            v.update(json.loads(s.replace(a, b)))
    out[cid] = v
for extra in sys.argv[2:]:   # 새 절: id:after
    cid, after = extra.split(":"); m = json.load(open(f"{W}/{cid}.meta.json", encoding="utf-8"))
    m["body"] = open(f"{W}/{cid}.built.md", encoding="utf-8").read()
    ks = list(out); i = ks.index(after) + 1
    out = {k: (m if k == cid else out[k]) for k in ks[:i] + [cid] + ks[i:]}
json.dump(out, open(f"{ROOT}/site/book/{q}.json", "w", encoding="utf-8"), ensure_ascii=False)
BAD = r"\bolist|Olist|DA마켓|make_damarket|Kaggle|Cookie|gate_30|gate_40|Bike Sharing|Telco"
for cid, v in out.items():
    s = json.dumps(v, ensure_ascii=False)
    for m in re.finditer(BAD, s): print("left", cid, s[max(0, m.start()-60):m.end()+40].replace("\\n", "⏎"))
print(len(out), "chapters")
