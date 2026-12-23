"""v81 적용: v81/site_v80_backup → site/ (멱등). 조사 자동 보정. 바뀐 구절은 v81/diff.txt"""
import json, os, re, sys, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, ".."); sys.path.insert(0, HERE)
R = importlib.import_module("v81_rules")
SRC = f"{ROOT}/v81/site_v80_backup"; DST = f"{ROOT}/site"

def batchim(ch):
    o = ord(ch)
    if 0xAC00 <= o <= 0xD7A3: return (o - 0xAC00) % 28 != 0
    return ch in "0136781LMNRlmnr]"          # 숫자·영문 끝은 대략적으로

JOSA = [("이에요", "예요"), ("이었", "였"), ("으로", "로"), ("이랑", "랑"), ("이나", "나"), ("이라", "라"),
        ("이", "가"), ("을", "를"), ("은", "는"), ("과", "와")]
JMAP = {}
for a, b in JOSA: JMAP[a] = (a, b); JMAP[b] = (a, b)
JRE = "|".join(sorted(JMAP, key=len, reverse=True))

LOG = []
def rep(s, old, new, where):
    if old not in s: return s
    ob, nb = batchim(old[-1]), batchim(new[-1])
    if not re.match(r"[가-힣]", old[-1]) or not re.match(r"[가-힣]", new[-1]):
        out = s.replace(old, new)
    else:
        def f(m):
            j = m.group(1)
            if j is None: return new
            nxt = s[m.end():m.end() + 1]
            if j in ("이", "가") and nxt and re.match(r"[가-힣]", nxt) and j + nxt not in ("이에", "이었", "이나", "이라", "이랑"):
                # '이'/'가' 뒤에 한글이 바로 붙으면 조사가 아닐 수 있음(예: 결제가능) → 그대로
                if j == "이" and nxt in "다며면지고": return new + ("이" if nb else "")   # 서술격 '이다/이면'
                return new + j
            if j in ("으로", "로"):
                lc = new[-1]; rieul = 0xAC00 <= ord(lc) <= 0xD7A3 and (ord(lc) - 0xAC00) % 28 == 8
                return new + ("으로" if nb and not rieul else "로")
            a, b = JMAP[j]
            return new + (a if nb else b)
        out = re.sub(re.escape(old) + f"({JRE})?", f, s)
    if out != s:
        for m in re.finditer(re.escape(new), out):
            pass
        LOG.append((where, old, new))
    return out

def protect(s):
    keep = {}
    for i, p in enumerate(R.PROTECT):
        if p in s:
            k = f"\u0000P{i}\u0000"; keep[k] = p; s = s.replace(p, k)
    return s, keep

def unprotect(s, keep):
    for k, p in keep.items(): s = s.replace(k, p)
    return s

def apply_rules(s, rules, where):
    s, keep = protect(s)
    for old, new in rules: s = rep(s, old, new, where)
    return unprotect(s, keep)

def walk(x, rules, where):
    if isinstance(x, str): return apply_rules(x, rules, where)
    if isinstance(x, list): return [walk(v, rules, where) for v in x]
    if isinstance(x, dict): return {k: walk(v, rules, where) for k, v in x.items()}
    return x

changed = {}
for q in range(1, 9):
    d = json.load(open(f"{SRC}/book/q{q}.json", encoding="utf-8"))
    out = {}
    for cid, v in d.items():
        nv = walk(v, R.SEC.get(cid, []) + R.GLOBAL, cid)
        if nv != v: changed[cid] = (v, nv)
        out[cid] = nv
    json.dump(out, open(f"{DST}/book/q{q}.json", "w", encoding="utf-8"), ensure_ascii=False)

s = open(f"{SRC}/index.html", encoding="utf-8").read()
s2 = apply_rules(s, R.INDEX + R.GLOBAL, "index")
open(f"{DST}/index.html", "w", encoding="utf-8").write(s2)

# 바뀐 구절 기록 (문장 단위)
def sents(t): return re.split(r"(?<=[.?!。])\s+|\n", t)
with open(f"{ROOT}/v81/diff.txt", "w", encoding="utf-8") as fo:
    for cid, (a, b) in changed.items():
        A = sents(json.dumps(a, ensure_ascii=False).replace("\\n", "\n")); Bs = sents(json.dumps(b, ensure_ascii=False).replace("\\n", "\n"))
        sa = set(A)
        fo.write(f"## {cid}\n")
        for x in Bs:
            if x not in sa: fo.write("   + " + x[:240] + "\n")
    A = s.split("\n"); Bn = s2.split("\n")
    fo.write("## index.html\n")
    for x, y in zip(A, Bn):
        if x != y:
            for p, q_ in zip(re.split(r'(?<=["。.?!])', x), re.split(r'(?<=["。.?!])', y)):
                if p != q_: fo.write("   - " + p[-200:] + "\n   + " + q_[-200:] + "\n")
json.dump(sorted(changed), open(f"{ROOT}/v81/changed.json", "w"))
print("changed sections", len(changed), "index changed", s != s2)
