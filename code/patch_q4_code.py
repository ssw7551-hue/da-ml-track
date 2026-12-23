import json, sys
sys.path.insert(0, "code"); from q4_code2 import NEW, EDIT
p = "site/index.html"; s = open(p, encoding="utf-8").read()
def span(k):
    i = s.find(f'"{k}": {{"lang"'); assert i >= 0, k; j = s.index("{", i); d = 0
    for x in range(j, len(s)):
        if s[x] == "{": d += 1
        elif s[x] == "}":
            d -= 1
            if d == 0: return j, x + 1
def put(k, obj):
    global s; j, x = span(k); s = s[:j] + json.dumps(obj, ensure_ascii=False) + s[x:]
def get(k): j, x = span(k); return json.loads(s[j:x])
for k, (note, steps) in NEW.items():
    e = get(k); e["note"] = note
    e["steps"] = [{"code": c, "ex": ex, "lang": "python", "note": ""} for c, ex in steps]; put(k, e)
for k, a, b in EDIT:
    e = get(k); t = json.dumps(e, ensure_ascii=False); A = json.dumps(a, ensure_ascii=False)[1:-1]; B = json.dumps(b, ensure_ascii=False)[1:-1]
    assert t.count(A) == 1, (k, a[:50], t.count(A)); put(k, json.loads(t.replace(A, B)))
open(p, "w", encoding="utf-8").write(s)
