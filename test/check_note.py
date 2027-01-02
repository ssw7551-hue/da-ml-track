"""한 장 노트와 실력 확인 문제에 나온 숫자를 다시 계산한다. 실행: python3 test/check_note.py"""
import ipaddress, math, sqlite3, numpy as np
from scipy import stats
def eq(a, b, t=5e-4): assert np.allclose(a, b, atol=t), (a, b)
# 알고리즘: 1·5·7원으로 10원
f = [0] + [99] * 10
for n in range(1, 11): f[n] = min(f[n - c] for c in (1, 5, 7) if c <= n) + 1
assert f[10] == 2 and f[5] == 1
g, left = [], 10
for c in (7, 5, 1):
    while left >= c: g.append(c); left -= c
assert g == [7, 1, 1, 1]
# 네트워크
N = list(ipaddress.ip_network("192.168.10.0/24").subnets(new_prefix=26))[0]; H = list(N.hosts())
assert str(N) == "192.168.10.0/26" and len(H) == 62 and str(H[0])[-2:] == ".1" and str(H[-1])[-3:] == ".62" and str(N.broadcast_address)[-3:] == ".63" and 2**5 < 52 <= 2**6
# 데이터베이스
q = sqlite3.connect(":memory:"); q.executescript("create table branch(id,name);create table consult(id,branch_id);insert into branch values(1,'전주'),(2,'원주'),(3,'제주');insert into consult values(1,1),(2,1),(3,1),(4,2);")
S = "SELECT b.name, COUNT({}) AS n FROM branch b {} JOIN consult c ON c.branch_id = b.id GROUP BY b.id, b.name HAVING COUNT({}) < 3 ORDER BY n"
assert q.execute(S.format("c.id", "LEFT", "c.id")).fetchall() == [("제주", 0), ("원주", 1)] and q.execute(S.format("c.id", "", "c.id")).fetchall() == [("원주", 1)] and ("제주", 1) in q.execute(S.format("*", "LEFT", "*")).fetchall()
# 임계 경로, SJF·FCFS, 캐시
assert max(3 + 5 + 4, 3 + 2 + 4) == 12
P = {"P1": (0, 5), "P2": (1, 3), "P3": (2, 1)}
def run(pick):
    t, w, left = 0, {}, dict(P)
    while left: k = pick({a: v for a, v in left.items() if v[0] <= t}); t += P[k][1]; w[k] = (t, t - P[k][0], t - P[k][0] - P[k][1]); del left[k]
    return w
a, b = run(lambda r: min(r, key=lambda k: r[k][1])), run(lambda r: min(r, key=lambda k: r[k][0]))
assert a == {"P1": (5, 5, 0), "P3": (6, 4, 3), "P2": (9, 8, 5)} and [b[k][2] for k in ("P1", "P2", "P3")] == [0, 4, 6]; eq(8 / 3, 2.67, 5e-3); eq(10 / 3, 3.33, 5e-3)
eq(2 + .1 * 60, 8); eq(.9 * 2 + .1 * 60, 7.8)
# 혼동행렬
tp, fp, fn, tn = 30, 10, 20, 140; pr, re = tp / (tp + fp), tp / (tp + fn); assert tp + fp + fn + tn == 200; eq((tp + tn) / 200, .85); eq(pr, .75); eq(re, .6); eq(2 * pr * re / (pr + re), .667)
# 추정
x = np.array([4, 2, 3, 5, 1]); grid = np.linspace(.5, 8, 7501); eq(grid[np.argmax([stats.poisson.logpmf(x, l).sum() for l in grid])], 3, 1e-3); eq(math.exp(-3), .050, 5e-4); eq(stats.beta(9, 5).mean(), .643)
# 검정과 회귀
xs, ys = np.array([1, 2, 3, 4]), np.array([2, 3, 5, 6]); r = stats.linregress(xs, ys); eq([r.slope, r.intercept, r.rvalue**2], [1.4, .5, .98]); eq(((ys - 4)**2).sum(), 10); eq(((xs - 2.5) * (ys - 4)).sum(), 7)
eq((53 - 50) / (12 / 6), 1.5); assert 1.5 < stats.norm.ppf(.95); eq(1 / (1 - .9), 10); eq(math.exp(.4), 1.49, 5e-3)
# 실험과 표본
A = [[4, 5, 6], [7, 8, 9], [5, 6, 7]]; v = np.array(A); ct = v.sum()**2 / 9; eq([ct, (v**2).sum() - ct, (v.sum(1)**2).sum() / 3 - ct], [361, 20, 14]); eq(stats.f_oneway(*A).statistic, 7); eq(stats.f.ppf(.95, 2, 6), 5.14, 5e-3)
w = np.array([600 * 10, 400 * 30]); assert list(90 * w / w.sum()) == [30, 60]; eq(.9 * 2.25, 2.025); eq(math.sqrt(2.025), 1.42, 5e-3)
# 시계열과 다변량
eq([2 / .4, 4 / (1 - .36), .6**2], [5, 6.25, .36]); eq(.2 / (1 - .9), 2); eq(4.5 / 5, .9)
# 실력 확인
q.executescript("create table c(k);create table o(k);insert into c values('A'),('B'),('C'),('D');insert into o values('A'),('A'),('B'),('D');"); assert q.execute("select count(*) from c left join o using(k)").fetchone()[0] == 5
assert np.median([1, 2, 3, 4, 90]) == np.median([1, 2, 3, 4, 900]) == 3; eq(20 / math.sqrt(400), 1); assert stats.chisquare([5200, 4800]).pvalue < 1e-4 < 1e-3
assert (130 - 100) - (95 - 80) == 15 and 8 / 10 == .8 and 8 / 20 == .4 and 1000 // 50 * 10 == 200
c = {}
for k in "banana": c[k] = c.get(k, 0) + 1
assert str(c) == "{'b': 1, 'a': 3, 'n': 2}"
# 나이와 사용액 그대로 k-means: 묶음이 사용액만으로 갈린다
R = np.random.default_rng(0); age, pay = R.uniform(20, 60, 600), R.uniform(100, 5000, 600)
from sklearn.cluster import KMeans
def sep(z, L): m = [z[L == k].mean() for k in range(3)]; return sum((L == k).mean() * (m[k] - z.mean())**2 for k in range(3)) / z.var()
L = KMeans(3, n_init=5, random_state=0).fit_predict(np.c_[age, pay]); assert sep(pay, L) > .85 and sep(age, L) < .05
# 반복 측정을 독립으로 보면 업종 효과의 표준오차가 작다
d = [];
for _ in range(400):
    g, u = np.repeat(R.permutation([0] * 25 + [1] * 25), 12), np.repeat(R.normal(0, 1, 50), 12); yy = u + R.normal(0, 1, 600); d.append((yy[g == 1].mean() - yy[g == 0].mean(), math.sqrt(yy[g == 1].var(ddof=1) / 300 + yy[g == 0].var(ddof=1) / 300)))
d = np.array(d); assert d[:, 0].std() > 2 * d[:, 1].mean()
print("노트와 실력 확인 숫자 모두 맞음")
