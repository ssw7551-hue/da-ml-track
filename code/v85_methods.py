"""분석법 모음집: text/methods/*.txt(글) + code_*.py(코드)를 실행해 site/book/methods.json 을 만든다. 코드는 두 번 돌려 출력이 같은지 본다."""
import glob, io, json, os, re, sys, contextlib
from concurrent.futures import ProcessPoolExecutor
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def codes():
    d = {}
    for f in sorted(glob.glob(f"{R}/text/methods/code_*.py")):
        for b in re.split(r"^#### ", open(f, encoding="utf-8").read(), flags=re.M)[1:]:
            k, c = b.split("\n", 1); assert k not in d, k; d[k.strip()] = c.rstrip()
    return d
def once(c):
    o = io.StringIO()
    import pandas as pd
    pd.reset_option("display"); pd.set_option("display.unicode.east_asian_width", True); pd.set_option("display.width", 200)
    with contextlib.redirect_stdout(o): exec(compile(c, "<m>", "exec"), {"__name__": "m"})
    return "\n".join(x.rstrip() for x in o.getvalue().rstrip().split("\n"))
def run(kc):
    k, c = kc
    try: a, b = once(c), once(c)
    except Exception as e: return k, None, repr(e)
    return k, a, "" if a == b else "두 번 실행한 출력이 다름"
def texts():
    G, M, cur = [], [], None
    for f in sorted(glob.glob(f"{R}/text/methods/text_*.txt")):
        for ln in open(f, encoding="utf-8").read().splitlines():
            if not ln.strip(): continue
            if ln[0] == "@": a = ln[1:].split(" | "); G.append(dict(id=a[0], name=a[1], desc=a[2])); continue
            if ln.startswith("## "): a = ln[3:].split(" | "); cur = dict(id=a[0], g=a[1], name=a[2], one=a[3]); M.append(cur); continue
            k, v = ln.split(":", 1); v = v.strip()
            assert k in ("key", "when", "need", "avoid", "easy", "math", "assume", "walk", "read", "say", "secs", "like") and k not in cur, (cur["id"], k)
            cur[k] = [x.strip() for x in v.split(" | ")] if k in ("when", "avoid", "assume") else v.split() if k in ("secs", "like") else [x.strip() for x in v.split(" // ")] if k == "walk" else v
    return G, M
if __name__ == "__main__":
    import v85_apply as A
    G, M = texts(); C = codes(); ids = [m["id"] for m in M]
    assert len(set(ids)) == len(ids) and set(ids) == set(C), (set(ids) ^ set(C))
    secs = {k for q in range(1, 9) for k in json.load(open(f"{R}/site/book/q{q}.json", encoding="utf-8"))}
    with ProcessPoolExecutor() as ex: res = {k: (a, e) for k, a, e in ex.map(run, C.items())}
    bad = [(k, e) for k, (a, e) in res.items() if e]; assert not bad, bad
    num = re.compile(r"\d[\d,]*\.?\d*")
    for m in M:
        k = m["id"]; assert set(m["like"]) <= set(ids) and set(m["secs"]) <= secs and m["g"] in {g["id"] for g in G}, k
        out = res[k][0]; g = A.words("python", C[k], set(), " ".join(m["walk"]))
        m["code"] = f"```python\n{C[k]}\n```\n```walk\n" + "\n".join(m.pop("walk")) + ("\n?? " + " ;; ".join(f"{a} = {b}" for a, b in g) if g else "") + f"\n```\n```output\n{out}\n```"
        m["read"] = m["read"].replace("\\n", "\n"); m["math"] = m["math"].replace("$$ ", "$$\n\n")
        pool = {x.replace(",", "").rstrip(".") for x in num.findall(out + C[k])}
        pool |= {f"{float(x) * 100:.{d}f}" for x in list(pool) for d in (0, 1)} | {f"{float(x):.{d}f}" for x in list(pool) for d in (0, 1, 2)}
        odd = [x for x in num.findall(re.sub(r"\$[^$]*\$", "", m["read"] + " " + m["say"])) if x.replace(",", "").rstrip(".") not in pool and len(x.replace(",", "").rstrip(".")) > 1]
        if odd: print("출력에 없는 숫자", k, odd)
    json.dump(dict(groups=G, items=M), open(f"{R}/site/book/methods.json", "w", encoding="utf-8"), ensure_ascii=False)
    print("분석법", len(M), "묶음", len(G))
