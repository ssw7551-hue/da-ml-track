#### corr
import numpy as np, pandas as pd
r = np.random.default_rng(20)
n = 300
wait = r.gamma(4, 5, n)                                       # 대기 시간(분)
d = pd.DataFrame({"대기": wait, "만족": np.clip(5 - .06 * wait + r.normal(0, .5, n), 1, 5), "나이": r.integers(20, 70, n)})
print("피어슨\n", d.corr().round(2).to_string())
print("스피어만 대기-만족", round(d.대기.corr(d.만족, method="spearman"), 2))
#### ols
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
r = np.random.default_rng(21)
n = 500
d = pd.DataFrame({"처리일": r.gamma(3, 2, n).round(1), "앱": r.integers(0, 2, n), "나이": r.integers(20, 70, n)})
d["만족도"] = 80 - 1.5 * d.처리일 + 3 * d.앱 + .05 * d.나이 + r.normal(0, 8, n)
m = smf.ols("만족도 ~ 처리일 + 앱 + 나이", d).fit(cov_type="HC3")
t = pd.concat([m.params, m.conf_int(), m.pvalues], axis=1); t.columns = ["계수", "하한", "상한", "p"]
print(t.round(3).to_string()); print("설명한 비율 R² =", round(m.rsquared, 2))
#### logit
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
r = np.random.default_rng(22)
n = 3000
d = pd.DataFrame({"연체이력": r.binomial(1, .15, n), "부채비율": r.normal(1, .4, n).clip(.1).round(2)})
z = -3.2 + 1.1 * d.연체이력 + .9 * d.부채비율
d["부도"] = r.binomial(1, 1 / (1 + np.exp(-z)))
m = smf.logit("부도 ~ 연체이력 + 부채비율", d).fit(disp=0)
o = np.exp(pd.concat([m.params, m.conf_int()], axis=1)); o.columns = ["오즈비", "하한", "상한"]
print(o.drop("Intercept").round(2).to_string())
new = pd.DataFrame({"연체이력": [0, 1], "부채비율": [1.0, 1.0]})
print("부채비율 1.0일 때 부도 확률: 이력 없음 {:.1%}, 있음 {:.1%}".format(*m.predict(new)))
#### poisson
import numpy as np, pandas as pd
import statsmodels.api as sm, statsmodels.formula.api as smf
r = np.random.default_rng(23)
n = 400
d = pd.DataFrame({"고객수": r.integers(500, 5000, n), "무인점포": r.integers(0, 2, n)})
mu = d.고객수 * .004 * np.exp(.35 * d.무인점포)
d["민원"] = r.poisson(mu * r.gamma(5, 1 / 5, n))              # 지점마다 분위기가 달라 더 흩어짐
p = smf.glm("민원 ~ 무인점포", d, family=sm.families.Poisson(), offset=np.log(d.고객수)).fit()
print("흩어짐 지표", round(p.pearson_chi2 / p.df_resid, 2), "(1보다 크게 넘으면 음이항으로)")
nb = smf.negativebinomial("민원 ~ 무인점포", d, offset=np.log(d.고객수)).fit(disp=0)
ci = np.exp(nb.conf_int().loc["무인점포"])
print(f"고객 1명당 민원이 {np.exp(nb.params['무인점포']):.2f}배, 95% 구간 ({ci[0]:.2f}, {ci[1]:.2f})")
#### vif
import numpy as np, pandas as pd
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor as vif
r = np.random.default_rng(24)
n = 300
income = r.normal(300, 60, n)
d = pd.DataFrame({"소득": income, "지출": income * .7 + r.normal(0, 8, n), "나이": r.normal(45, 10, n)})
y = 10 + .05 * d.소득 + r.normal(0, 5, n)
def show(cols):
    X = sm.add_constant(d[cols]); m = sm.OLS(y, X).fit()
    print(pd.DataFrame({"계수": m.params, "표준오차": m.bse, "VIF": [vif(X.values, i) for i in range(X.shape[1])]}).drop("const").round(3).to_string())
show(["소득", "지출", "나이"]); print("--- 지출을 뺀 뒤"); show(["소득", "나이"])
#### permimp
import numpy as np, pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.model_selection import train_test_split
r = np.random.default_rng(25)
n = 2000
X = pd.DataFrame({"연체이력": r.binomial(1, .2, n), "사용률": r.random(n), "나이": r.integers(20, 70, n), "무작위": r.random(n)})
y = r.binomial(1, 1 / (1 + np.exp(-(-3 + 1.6 * X.연체이력 + 2.5 * X.사용률))))
a, b, ya, yb = train_test_split(X, y, test_size=.3, random_state=0, stratify=y)
m = RandomForestClassifier(300, min_samples_leaf=20, random_state=0).fit(a, ya)
p = permutation_importance(m, b, yb, scoring="roc_auc", n_repeats=20, random_state=0)
print(pd.DataFrame({"AUC가 떨어진 양": p.importances_mean, "흔들림": p.importances_std}, index=X.columns).sort_values("AUC가 떨어진 양", ascending=False).round(3).to_string())
#### did
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
r = np.random.default_rng(30)
rows = []
for i in range(60):                                          # 지역 60곳 중 30곳에 지원 정책
    base = r.normal(100, 10)
    for t in range(8):
        treat, post = int(i < 30), int(t >= 4)
        rows.append([i, t, treat, post, base + 1.5 * t + 5 * treat * post + r.normal(0, 3)])
d = pd.DataFrame(rows, columns=["지역", "분기", "지원", "이후", "매출"])
print(d.pivot_table("매출", "지원", "이후").round(1).to_string())
m = smf.ols("매출 ~ 지원 * 이후", d).fit(cov_type="cluster", cov_kwds={"groups": d.지역})
b, ci = m.params["지원:이후"], m.conf_int().loc["지원:이후"]
print(f"정책 효과 {b:.1f}, 95% 구간 ({ci[0]:.1f}, {ci[1]:.1f})")
pre = smf.ols("매출 ~ 지원 * 분기", d[d.이후 == 0]).fit(cov_type="cluster", cov_kwds={"groups": d[d.이후 == 0].지역})
print(f"정책 전 추세 차이 {pre.params['지원:분기']:.2f}, p = {pre.pvalues['지원:분기']:.2f}")
#### psm
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import NearestNeighbors
r = np.random.default_rng(31)
n = 3000
size, age = r.normal(0, 1, n), r.normal(0, 1, n)              # 기업 규모, 업력(표준화)
treat = r.binomial(1, 1 / (1 + np.exp(-(-1 + .9 * size + .4 * age))))
y = 10 + 3 * size + 1 * age + 2 * treat + r.normal(0, 2, n)   # 진짜 효과 +2
X = np.column_stack([size, age])
ps = LogisticRegression().fit(X, treat).predict_proba(X)[:, 1]
lg = np.log(ps / (1 - ps)); T, C = np.flatnonzero(treat == 1), np.flatnonzero(treat == 0)
dist, j = NearestNeighbors(n_neighbors=1).fit(lg[C, None]).kneighbors(lg[T, None])
ok = dist[:, 0] < .2 * lg.std(); T2, C2 = T[ok], C[j[ok, 0]]
smd = lambda v, a, b: (v[a].mean() - v[b].mean()) / np.sqrt((v[T].var() + v[C].var()) / 2)
print(f"그냥 비교한 차이 {y[T].mean() - y[C].mean():.2f} | 짝지은 뒤 {y[T2].mean() - y[C2].mean():.2f}")
print(f"규모 차이(SMD) {smd(size, T, C):.2f} → {smd(size, T2, C2):.2f} | 짝을 찾은 기업 {ok.sum()} / {len(T)}곳")
#### rdd
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
r = np.random.default_rng(36)
n = 4000
s = r.uniform(500, 700, n)                                    # 심사 점수, 600점 이상이면 지원
d = pd.DataFrame({"x": s - 600, "지원": (s >= 600).astype(int)})
d["매출"] = 50 + .08 * d.x + 4 * d.지원 + r.normal(0, 6, n)
for h in (20, 40, 80):
    m = smf.ols("매출 ~ 지원 + x + 지원:x", d[d.x.abs() <= h]).fit(cov_type="HC1")
    ci = m.conf_int().loc["지원"]
    print(f"기준점에서 ±{h}점: 효과 {m.params['지원']:.2f}, 95% 구간 ({ci[0]:.2f}, {ci[1]:.2f}), {int(m.nobs)}곳")
print("기준 바로 아래 5점", int(((d.x >= -5) & (d.x < 0)).sum()), "곳 | 바로 위 5점", int(((d.x >= 0) & (d.x < 5)).sum()), "곳")
#### synth
import numpy as np
from scipy.optimize import minimize
r = np.random.default_rng(33)
T0, T = 16, 24                                               # 정책 전 16개월, 전체 24개월
f = np.cumsum(r.normal(0, 1, (T, 2)), axis=0)                 # 모든 지역이 함께 겪는 흐름
L = r.uniform(0, 1, (12, 2)); others = 50 + f @ L.T * 3 + r.normal(0, .4, (T, 12))
mine = others[:, [0, 3, 5]] @ [.5, .3, .2] + r.normal(0, .4, T); mine[T0:] += 3      # 정책 효과 +3
def fit(y, X):
    k = X.shape[1]
    o = minimize(lambda w: ((y[:T0] - X[:T0] @ w) ** 2).sum(), np.ones(k) / k, bounds=[(0, 1)] * k, constraints={"type": "eq", "fun": lambda w: w.sum() - 1})
    return y - X @ o.x
g = fit(mine, others)
print(f"정책 전 평균 오차 {np.abs(g[:T0]).mean():.2f} | 정책 뒤 평균 차이 {g[T0:].mean():.2f}")
ratio = lambda e: (e[T0:] ** 2).mean() / (e[:T0] ** 2).mean()
fake = [ratio(fit(others[:, i], np.delete(others, i, 1))) for i in range(12)]
print("가짜로 다른 지역에 적용했을 때 더 크게 튄 곳", int(sum(x >= ratio(g) for x in fake)), "/ 12")
#### panel
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
r = np.random.default_rng(34)
rows = []
for i in range(50):
    ability = r.normal(0, 5)                                  # 눈에 안 보이는 지점의 실력
    for t in range(6):
        train = 5 + .5 * ability + r.normal(0, 2)             # 잘하는 지점이 교육도 더 많이 함
        rows.append([i, t, train, 60 + ability + .4 * train + 1 * t + r.normal(0, 2)])
d = pd.DataFrame(rows, columns=["지점", "분기", "교육시간", "성과"])
cl = dict(cov_type="cluster", cov_kwds={"groups": d.지점})
a = smf.ols("성과 ~ 교육시간", d).fit(**cl); b = smf.ols("성과 ~ 교육시간 + C(지점) + C(분기)", d).fit(**cl)
for nm, m in (("그냥 회귀", a), ("지점·분기 고정효과", b)):
    ci = m.conf_int().loc["교육시간"]; print(f"{nm}: 교육 1시간당 {m.params['교육시간']:.2f}점, 95% 구간 ({ci[0]:.2f}, {ci[1]:.2f})")
