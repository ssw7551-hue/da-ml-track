"""모의고사(text/exam/mock.md)의 계산 답을 코드로 다시 구해 글에 적힌 값과 맞는지 본다. 실행: python code/check_mock.py"""
import io, itertools, math, os, re, sqlite3, contextlib, sys
from collections import deque
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, f"{R}/code")
from mock_read import read
M = {m["id"]: m for m in read()}; bad = 0; seen = set()
def ck(mid, k, *want):
    """k번 답(6 = 서술형)에 want가 모두 적혀 있는가"""
    global bad
    m = M[mid]; a = m["quiz"][k]["a"] if k < 6 else m["write"]["a"]; seen.add((mid, k)); miss = [w for w in map(str, want) if w not in a]
    if miss: bad += 1; print("BAD", mid, k, "없는 값", miss, "|", a[:120])
def code(mid, k): return re.search(r"```\w+\n(.*?)```", M[mid]["quiz"][k]["q"], re.S)[1]

# ── 알고리즘 1회 ──
g = dict(n=1000, count=0); exec(code("m-algo-1", 0), g); ck("m-algo-1", 0, f"{g['count']:,}번")
T = lambda n: 1 if n == 1 else 2 * T(n // 2) + n; ck("m-algo-1", 1, f"T(8) = {T(8)}")
def ins(t, v): return [v, None, None] if t is None else ([t[0], ins(t[1], v), t[2]] if v < t[0] else [t[0], t[1], ins(t[2], v)])
t = None
for v in (50, 30, 70, 20, 40, 60, 35): t = ins(t, v)
post = lambda t: post(t[1]) + post(t[2]) + [t[0]] if t else []; n, c = t, 1
while n[0] != 35: n = n[1] if 35 < n[0] else n[2]; c += 1
ck("m-algo-1", 2, f"{c}번", " ".join(map(str, post(t))))
H = [[] for _ in range(7)]
for v in (10, 17, 24, 5, 12): H[v % 7].append(v)
ck("m-algo-1", 3, f"{H[3].index(24) + 1}번", f"{5 / 7:.2f}")
G = {v: sorted({a if b == v else b for a, b in ("AB", "AC", "BD", "CD", "CE", "DF", "EF") if v in (a, b)}) for v in "ABCDEF"}
q, B = deque("A"), ["A"]
while q:
    for w in G[q.popleft()]:
        if w not in B: B.append(w); q.append(w)
D = []
def dfs(v): D.append(v); [dfs(w) for w in G[v] if w not in D]
dfs("A"); ck("m-algo-1", 4, " ".join(B), " ".join(D))
subs = lambda s: {"".join(c) for r in range(len(s) + 1) for c in itertools.combinations(s, r)}
L = max(len(x) for x in subs("ABCB") & subs("BDCB")); assert {x for x in subs("ABCB") & subs("BDCB") if len(x) == L} == {"BCB"}; ck("m-algo-1", 5, "BCB", f"길이는 {L}")
def dijk(E, s):
    d, done, pre = {s: 0}, [], {}
    while set(d) - set(done):
        u = min(set(d) - set(done), key=d.get); done.append(u)
        for a, b, w in E:
            if a == u and b not in done and d[u] + w < d.get(b, 1e9): d[b], pre[b] = d[u] + w, u
    return d, done, pre
d, o, pre = dijk([("S", "A", 4), ("S", "B", 1), ("B", "A", 2), ("A", "C", 5), ("B", "C", 8), ("C", "D", 3), ("B", "D", 13)], "S"); p = ["D"]
while p[-1] != "S": p.append(pre[p[-1]])
ck("m-algo-1", 6, ", ".join(f"{v}({d[v]})" for v in o), "→".join(p[::-1]), f"길이는 {d['D']}")
# ── 알고리즘 2회 ──
def merge(a, b):
    a, b, c = list(a), list(b), 0
    while a and b: c += 1; (a if a[0] < b[0] else b).pop(0)
    return c
C = [merge(x, sorted(set(range(8)) - set(x))) for x in itertools.combinations(range(8), 4)]; ck("m-algo-2", 0, f"많으면 {max(C)}번", f"적으면 {min(C)}번")
h = [3, 9, 2, 7, 5]
for i in range(len(h) // 2 - 1, -1, -1):
    while 2 * i + 1 < len(h):
        j = max((x for x in (2 * i + 1, 2 * i + 2) if x < len(h)), key=h.__getitem__)
        if h[i] >= h[j]: break
        h[i], h[j] = h[j], h[i]; i = j
ck("m-algo-2", 1, str(h))
grp, tot, skip, cnt = {v: v for v in "ABCDE"}, 0, None, 0
for w, a, b in sorted([(4, "A", "B"), (2, "A", "C"), (1, "B", "C"), (5, "B", "D"), (8, "C", "D"), (10, "C", "E"), (2, "D", "E")]):
    if cnt == 4: break
    if grp[a] == grp[b]: skip = skip or f"{a}-{b}"; continue
    x, y = grp[a], grp[b]; grp = {v: x if g_ == y else g_ for v, g_ in grp.items()}; tot += w; cnt += 1
ck("m-algo-2", 2, f"간선은 {skip}이고", f"합은 {tot}이")
E = [("S", "A", 4), ("S", "B", 5), ("B", "A", -3), ("A", "C", 2)]; bf = dict.fromkeys("SABC", 1e9); bf["S"] = 0
for _ in range(3):
    for a, b, w in E: bf[b] = min(bf[b], bf[a] + w)
ck("m-algo-2", 3, f"진짜 답은 {bf['C']}이고", f"다익스트라는 {dijk(E, 'S')[0]['C']}이라고")
g = {}; exec(code("m-algo-2", 4), g); calls, f0 = [], g["power"]
g["power"] = lambda x, n: (calls.append(n), f0(x, n))[1]; assert g["power"](2, 100) == 2 ** 100; ck("m-algo-2", 4, f"{len(calls)}번", ", ".join(map(str, calls)))
hh = next(h for h in range(20) if 2 ** (h + 1) - 1 >= 100); ck("m-algo-2", 5, f"{hh}이에요", 2 ** (hh + 1) - 1, 2 ** hh - 1)
it = dict(A=(2, 3), B=(3, 4), C=(4, 6)); best = max((c for r in range(4) for c in itertools.combinations(it, r) if sum(it[x][0] for x in c) <= 6), key=lambda c: sum(it[x][1] for x in c)); ck("m-algo-2", 6, f"{'와 '.join(best)}를 담은 {sum(it[x][1] for x in best)}")
# ── 전산 1회 ──
ck("m-cs-1", 0, f"{1000 + 20 + 20 + 18:,}바이트", f"{1000 / 1058:.1%}"); ck("m-cs-1", 1, f"전송 지연은 {1500 * 8 / 12e6 * 1e3:.0f}ms", f"전파 지연은 {2e6 / 2e8 * 1e3:.0f}ms")
db = sqlite3.connect(":memory:"); db.executescript("CREATE TABLE T(점수 INT); INSERT INTO T VALUES(80),(90),(NULL);"); ck("m-cs-1", 2, ", ".join(f"{db.execute(s).fetchone()[0]:g}" for s in code("m-cs-1", 2).strip().split(";") if s.strip()))
def clo(s, F):
    s = set(s)
    while any(set(a) <= s and not set(b) <= s for a, b in F): s |= {c for a, b in F if set(a) <= s for c in b}
    return s
F = [("A", "B"), ("B", "C"), ("CD", "A")]; K = [k for r in range(1, 5) for k in map("".join, itertools.combinations("ABCD", r)) if clo(k, F) == set("ABCD")]; K = [k for k in K if not any(set(x) < set(k) for x in K)]; ck("m-cs-1", 3, ", ".join(K) + "예요")
left, q, now, end, seq = dict(P1=5, P2=3, P3=1), deque(["P1", "P2", "P3"]), 0, {}, []
while q:
    x = q.popleft(); r = min(2, left[x]); now += r; left[x] -= r; seq.append(x)
    if left[x]: q.append(x)
    else: end[x] = now
W = [end["P1"] - 5, end["P2"] - 3, end["P3"] - 1]; ck("m-cs-1", 4, f"P1은 {end['P1']}, P2는 {end['P2']}, P3은 {end['P3']}에", ", ".join(map(str, W)), f"{sum(W) / 3:.2f}", ", ".join(seq))
a, b = pow(2, 5, 13), pow(2, 7, 13); assert pow(b, 5, 13) == pow(a, 7, 13); ck("m-cs-1", 5, f"{a}과 {b}을 보내고 키는 {pow(b, 5, 13)}이")
# ── 전산 2회 ──
import ipaddress as ip
N = {"A": "10.1.0.0/16", "B": "10.1.8.0/21", "C": "10.1.12.0/24", "D": "0.0.0.0/0"}; hit = [k for k, v in N.items() if ip.ip_address("10.1.13.7") in ip.ip_network(v)]; ck("m-cs-2", 0, max(hit, key=lambda k: ip.ip_network(N[k]).prefixlen) + "예요", str(ip.ip_network(N["B"])[-1])); assert hit == ["A", "B", "D"]
ck("m-cs-2", 1, f"{(5 + 99) * 2}ns", f"{1000 / 208:.1f}배")
src = code("m-cs-2", 2); need_b = {(0, True), (0, False), (1, True), (1, False)}; run = lambda a, b: {(0, a > 0), (1, b > 0)}; ts = [(a, b) for a in (0, 1) for b in (0, 1)]
mn = lambda need: next(r for r in range(1, 5) for c in itertools.combinations(ts, r) if need <= set().union(*(run(*t) for t in c))); ck("m-cs-2", 2, f"문장은 {mn({(0, True), (1, True)})}개, 분기는 {mn(need_b)}개")
out = io.StringIO()
with contextlib.redirect_stdout(out): exec(code("m-cs-2", 3), {})
ck("m-cs-2", 3, out.getvalue().strip()); ck("m-cs-2", 4, f"{.8 * 110 + .2 * 210:.0f}ns")
P = [1, 2, 4, 9, 11]; near = lambda c: [min((0, 1), key=lambda i: abs(x - c[i])) for x in P]; g0 = near([1, 4]); c1 = [sum(x for x, k in zip(P, g0) if k == i) / g0.count(i) for i in (0, 1)]; mv = [x for x, k, l in zip(P, g0, near(c1)) if k != l]; ck("m-cs-2", 5, f"{c1[0]:g}와 {c1[1]:g}이", f"다음 바퀴에는 {mv[0]}가"); assert len(mv) == 1
# ── 통계 ──
from scipy import stats as st
import numpy as np
mu = .6 * 10 + .4 * 25; ck("m-stat-1", 0, f"평균은 {mu:g}분", f"분산은 {.6 * 4 + .4 * 9 + .6 * (10 - mu) ** 2 + .4 * (25 - mu) ** 2:g}이"); ck("m-stat-1", 1, f"{st.norm.sf((92 - 80) / 8):.3f}"); ck("m-stat-1", 2, f"{9 / 36}")
ob = [14, 6, 9, 12, 5, 14]; assert sum(ob) == 60; x2 = st.chisquare(ob); ck("m-stat-1", 3, f"{x2.statistic:.1f}"); assert x2.pvalue > .05 and round(st.chi2.isf(.05, 5), 2) == 11.07
n0 = 1.96 ** 2 * .25 / .03 ** 2; ck("m-stat-1", 4, f"{math.ceil(n0):,}명", f"{n0:.1f}"); x1 = 2 + .5 * 8; ck("m-stat-1", 5, f"내일은 {x1:g}, 모레는 {2 + .5 * x1:g}", f"미래는 {2 / .5:g}에")
Fv = ((140 - 100) / 2) / (100 / 25); assert round(st.f.isf(.05, 2, 25), 2) == 3.39 and Fv > 3.39; ck("m-stat-1", 6, f"20/4 = {Fv:g}", "(2, 25)")
ck("m-stat-2", 0, f"{st.poisson.sf(1, 2):.3f}", f"{st.poisson.cdf(1, 2):.3f}"); assert round(math.exp(-2), 4) == .1353; ck("m-stat-2", 1, f"평균은 {st.beta(2, 3).mean():.1f}", f"{1 - .9 ** 4:.4f}", "0.344"); ck("m-stat-2", 2, "Gamma(5, 30)", f"{5 / 30:.3f}")
assert abs(st.gamma.pdf(.2, 5, scale=1 / 30) / st.gamma.pdf(.1, 5, scale=1 / 30) - (st.gamma.pdf(.2, 2, scale=.1) * .2 ** 3 * math.exp(-4)) / (st.gamma.pdf(.1, 2, scale=.1) * .1 ** 3 * math.exp(-2))) < 1e-9
ck("m-stat-2", 3, f"확률은 {1 / (1 + math.exp(3 - .05 * 60)):g}", f"{math.exp(.5):.2f}배"); assert round(math.exp(.5), 3) == 1.649; ck("m-stat-2", 4, f"F값은 {(48 / 3) / ((100 - 48 - 28) / 12):g}이", "(3, 12)")
ev, V = np.linalg.eigh([[5, 2], [2, 2]]); ck("m-stat-2", 5, f"{ev[1]:.0f}과 {ev[0]:.0f}", f"{ev[1] / ev.sum():.1%}"); assert abs(V[0, 1] / V[1, 1] - 2) < 1e-9
X = np.random.default_rng(1).gamma(2, 3, (200000, 10)); e = X.mean(1) / 2; assert abs(e.mean() - 3) < .01 and abs(e.var() - 9 / 20) < .01; ck("m-stat-2", 6, "x̄/2", "θ²/(2n)", "2/θ²")
left = [(m, k) for m in M for k in range(7) if (m, k) not in seen]; print("계산 확인", len(seen), "| 말로만 답하는 문제", left, "| BAD", bad); sys.exit(bool(bad) or left != [("m-cs-1", 6), ("m-cs-2", 6)])
