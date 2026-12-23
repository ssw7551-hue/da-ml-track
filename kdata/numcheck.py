"""본문(코드 밖) 숫자가 같은 절의 출력 블록에 있는지 대조. 없으면 의심으로 출력."""
import re, sys
FENCE = re.compile(r"```([^\n]*)\n(.*?)```", re.S)
NUM = re.compile(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d+\.\d+|\d{3,})(?![\w])")
def norm(x): return x.replace(",", "")
def variants(x):
    v = {norm(x)}
    if "." in x:
        f = float(norm(x)); d = len(x.split(".")[1])
        v |= {f"{f/100:.{d+2}f}", f"{f/100:.{d+2}f}".rstrip("0"), f"{f:.{d}f}"}
    return v
def check(md, allow=()):
    outs = " ".join(m.group(2) for m in FENCE.finditer(md) if m.group(1).strip().startswith("output"))
    pool = set(norm(n) for n in NUM.findall(outs))
    # 출력 속 비율을 %로도
    for n in list(pool):
        if "." in n:
            f = float(n)
            for d in (1, 2): pool.add(f"{f*100:.{d}f}")
    prose = FENCE.sub("", md)
    prose = re.sub(r"\$[^$]*\$", "", prose)                      # 수식 제외
    bad = []
    for n in NUM.findall(prose):
        if re.fullmatch(r"20\d\d", norm(n)) or norm(n) in allow: continue   # 연도
        if not (variants(n) & pool): bad.append(n)
    return bad
if __name__ == "__main__":
    for p in sys.argv[1:]:
        b = check(open(p).read())
        print(p.split("/")[-1], "의심:", sorted(set(b)) if b else 0)
