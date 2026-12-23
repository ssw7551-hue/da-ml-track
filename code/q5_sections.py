"""5권 '데이터 분석에서는 이렇게 써요' 절: DA마켓 → K카드·K1·K2 (수학·코딩 기초를 한국 금융 데이터로)."""
import json, os
PD = 'pd.set_option("display.unicode.east_asian_width", True)'
HK = '''import numpy as np, pandas as pd, time
from kdata import make_kcard
''' + PD + '''
T = make_kcard(seed=2026); tx = T["txns"]
ok = tx[(tx.txn_type == "승인") & ~tx.txn_id.isin(tx.orig_txn_id) & (tx.approved_at < "2025-08-31")]   # 취소 안 된 승인, 적재 중단 전'''
HG = '''import numpy as np, pandas as pd, time
from kdata import make_guarantee
''' + PD + '''
g = make_guarantee(seed=2026).dropna(subset=["매출액"])
g = g[g.보증일자 < "2024-01-01"].copy()                                 # 보증 후 12개월을 다 지켜본 건만
y12 = ((g.사고여부 == 1) & ((g.사고일자 - g.보증일자).dt.days <= 365)).values.astype(float)   # 12개월 안 사고'''
HGX = HG + '''
X = np.c_[np.ones(len(g)), np.log(g.매출액.values), g.업력.values, g.신용점수.values / 100]; y = np.log(g.보증금액.values)   # 로그 보증금액 회귀'''
HR = '''import numpy as np, pandas as pd, time
from kdata import make_card_region
''' + PD + '''
R = make_card_region(seed=2026)                                         # K1: 월 × 시도 × 업종 × 성별 × 연령대 카드 이용 집계
R = R[R.기준년월.str[:4] == "2024"]'''


def sec(intro, code, read="{READ}"):
    return f"\n### 데이터 분석에서는 이렇게 써요\n{intro}\n```python\n{code}\n```\n```output\n<<OUT>>\n```\n\n**읽기**: {read}\n"


S = {}
S["q5-py"] = sec("거래 ID로 승인 금액을 찾는 일을 리스트 탐색과 딕셔너리 조회로 각각 해 보고, 자료구조 선택이 실제 처리 시간을 얼마나 바꾸는지 재요.",
HK + '''
ids = ok.txn_id.tolist()[:3000]; vals = ok.amount.tolist()[:3000]
queries = ids[::3]
t = time.perf_counter(); r1 = [vals[ids.index(q)] for q in queries]; t1 = time.perf_counter() - t
lut = dict(zip(ids, vals)); t = time.perf_counter(); r2 = [lut[q] for q in queries]; t2 = time.perf_counter() - t
steps = sum(ids.index(q) + 1 for q in queries)                      # 리스트는 앞에서부터 하나씩 비교
print(f"조회 {len(queries)}번 | 결과 같음 {r1 == r2} | 리스트 비교 횟수 {steps:,}번 vs 딕셔너리 해시 조회 {len(queries)}번 | 리스트가 10배 넘게 느림: {t1 > 10 * t2}")''')
S["q5-numpy"] = sec("보증 건마다 '매출 대비 보증금액 비율 = 보증금액 / 매출액'을 파이썬 반복문과 NumPy 벡터화로 계산해 결과와 속도를 비교해요.",
HG + '''
a, s = g.보증금액.values, g.매출액.values
t = time.perf_counter(); loop = [ai / si for ai, si in zip(a, s)]; t1 = time.perf_counter() - t
t = time.perf_counter(); vec = a / s; t2 = time.perf_counter() - t
print(f"행 {len(a):,} | 같은 결과 {np.allclose(loop, vec)} | 벡터화가 10배 넘게 빠름: {t1 > 10 * t2} | 매출 대비 보증금액 중앙값 {np.median(vec):.3f}")''')
S["q5-linalg"] = sec("고객 × 업종 이용 건수 행렬을 만들고, 내적·코사인 유사도로 '같은 사람들이 함께 쓰는 업종'을 찾아요.",
HK + '''
x = ok.merge(T["cards"][["card_id", "person_id"]], on="card_id").merge(T["merchants"][["merchant_id", "industry_l"]], on="merchant_id")
M = pd.crosstab(x.person_id, x.industry_l)                              # 고객 × 업종 행렬
V = M.values.T.astype(float); V = V / np.linalg.norm(V, axis=1, keepdims=True)
S = pd.DataFrame(V @ V.T, index=M.columns, columns=M.columns)
print(f"행렬 크기 {M.shape} | 랭크 {np.linalg.matrix_rank(M.values)}")
top = S.where(~np.eye(len(S), dtype=bool)).stack().sort_values(ascending=False)
print(top.iloc[::2].head(3).round(3).to_string()); print(top.iloc[::2].tail(2).round(3).to_string())''')
S["q5-lsq"] = sec("보증금액(로그)을 매출액(로그)·업력·신용점수로 설명하는 회귀를 정규방정식으로 직접 풀고, statsmodels 결과와 같은지 확인해요.",
HGX + '''
import statsmodels.api as sm
b = np.linalg.solve(X.T @ X, X.T @ y)
print("직접 계산:", b.round(4).tolist()); print("statsmodels:", sm.OLS(y, X).fit().params.round(4).tolist())
print(f"잔차와 X의 직교 확인 max|Xᵀe| = {np.abs(X.T @ (y - X @ b)).max():.2e}")''')
S["q5-eig"] = sec("시도 × 업종 카드 이용금액 비중 행렬(K1, 2024년)을 SVD로 분해해, 몇 개의 축으로 지역 차이가 대부분 설명되는지 봐요.",
HR + '''
M = R.pivot_table("이용금액", "시도명", "업종대분류", "sum", fill_value=0)
Z = (M.T / M.sum(1)).T.values; Z = Z - Z.mean(0)                     # 시도별 업종 비중, 열 중심화
U, s, Vt = np.linalg.svd(Z, full_matrices=False)
print(f"행렬 크기 {M.shape} | 특이값² 비중:", (s ** 2 / (s ** 2).sum()).round(3)[:4].tolist())
print("1번째 축에서 무게가 큰 업종:", pd.Series(Vt[0], M.columns).abs().sort_values(ascending=False).head(3).index.tolist())
print("1번째 축 양 끝 시도:", pd.Series(U[:, 0], M.index).sort_values().index[[0, 1, -2, -1]].tolist())''')
S["q5-grad"] = sec("보증 사고(12개월 안) 로지스틱 손실의 그래디언트를 공식으로 구하고, 수치 미분과 같은지 확인해요.",
HGX + '''
Xs = (X - X.mean(0)) / np.r_[1, X[:, 1:].std(0)]; Xs[:, 0] = 1; t = y12
sig = lambda z: 1 / (1 + np.exp(-z))
loss = lambda w: -np.mean(t * np.log(sig(Xs @ w)) + (1 - t) * np.log(1 - sig(Xs @ w)))
w = np.array([-3.0, 0.5, 0.2, 0.0]); g_ = Xs.T @ (sig(Xs @ w) - t) / len(t)
num = np.array([(loss(w + h) - loss(w - h)) / 2e-6 for h in np.eye(4) * 1e-6])
print("공식:", g_.round(5).tolist()); print("수치:", num.round(5).tolist()); print(f"최대 차이 {np.abs(g_ - num).max():.1e}")''')
S["q5-gd"] = sec("같은 보증금액 회귀를 경사하강으로 풀 때, 변수를 표준화하느냐에 따라 수렴 속도가 얼마나 달라지는지 봐요.",
HGX + '''
def gd(X, y, lr, steps=3000):
    b = np.zeros(X.shape[1])
    for k in range(steps):
        b -= lr * 2 * X.T @ (X @ b - y) / len(y)
        if not np.isfinite(b).all() or np.abs(b).max() > 1e8: return f"{k + 1}걸음 만에 발산"
        if np.mean((X @ b - y) ** 2) - mse_opt < 1e-4: return f"{k + 1}걸음"
    return f"{steps}걸음(미수렴)"
mse_opt = np.mean((X @ np.linalg.lstsq(X, y, rcond=None)[0] - y) ** 2)
Xs = X.copy(); Xs[:, 1:] = (X[:, 1:] - X[:, 1:].mean(0)) / X[:, 1:].std(0)
print(f"원 척도 lr=0.01: {gd(X, y, 0.01)} | 원 척도 lr=0.0001: {gd(X, y, 0.0001)} | 표준화 lr=0.1: {gd(Xs, y, 0.1)}")''')
S["q5-mle"] = sec("일별 카드 승인 건수를 포아송으로 보고, 로그우도를 직접 최대화해 λ를 추정해요. 표본평균과 같아야 해요.",
HK + '''
from scipy.optimize import minimize_scalar
from scipy.special import gammaln
k = ok[(ok.approved_at >= "2025-05-01") & (ok.approved_at < "2025-08-01")].groupby(ok.approved_at.dt.date).size().values
nll = lambda lam: -np.sum(k * np.log(lam) - lam - gammaln(k + 1))
lam = minimize_scalar(nll, bounds=(1, 500), method="bounded").x
print(f"일수 {len(k)} | MLE λ {lam:.3f} | 표본평균 {k.mean():.3f} | 표준오차 √(λ/n) {np.sqrt(lam / len(k)):.3f} | 분산/평균 {k.var() / k.mean():.2f}")''')
S["q5-info"] = sec("보증 사고를 가르는 질문으로 '신용점수 650점 이하', '업력 1년 이하', '수도권 여부' 중 무엇이 정보 이득이 큰지 엔트로피로 계산해요(결정나무가 고르는 방식).",
HG + '''
y = y12.astype(bool)
H = lambda p: -sum(q * np.log2(q) for q in (p, 1 - p) if 0 < q < 1)
def gain(mask): return H(y.mean()) - sum(m.mean() * H(y[m].mean()) for m in (mask, ~mask))
qs = {"신용점수 ≤ 650": (g.신용점수 <= 650).values, "업력 ≤ 1년": (g.업력 <= 1).values, "수도권": g.시도.isin(["서울", "경기", "인천"]).values}
print(f"전체 엔트로피 {H(y.mean()):.4f}비트 | 정보 이득: " + " | ".join(f"{k} {gain(m):.5f}" for k, m in qs.items()))''')
S["q5-test"] = sec("월별 카드 이용금액 집계 함수에 '합계 보존' 같은 성질 테스트를 붙여, K카드 데이터로 바로 검증해요.",
HK + '''
def monthly_amount(txns):
    ok = txns[(txns.txn_type == "승인") & ~txns.txn_id.isin(txns.orig_txn_id)]
    return ok.groupby(ok.approved_at.dt.to_period("M")).amount.sum()
m = monthly_amount(tx)
canc = tx.txn_id.isin(tx.orig_txn_id)
checks = {"합계 보존": bool(np.isclose(m.sum(), tx.amount[(tx.txn_type == "승인") & ~canc].sum())),
          "음수 없음": bool((m >= 0).all()), "빈 달 없음(2024)": len(m["2024-01":"2024-12"]) == 12,
          "취소 빠짐": bool(m.sum() < tx.amount[tx.txn_type == "승인"].sum())}
print(checks); print(f"마지막 세 달: {m.tail(3).round(-3).to_dict()}")''')

R_ = os.path.join(os.path.dirname(__file__), "q5_read.json")
if os.path.exists(R_):
    for k, v in json.load(open(R_, encoding="utf-8")).items(): S[k] = S[k].replace("{READ}", v)
