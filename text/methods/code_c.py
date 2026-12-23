#### regul
import numpy as np
from sklearn.linear_model import LinearRegression, RidgeCV, LassoCV
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
r = np.random.default_rng(40)
X = r.normal(size=(120, 60)); y = 3 * X[:, 0] - 2 * X[:, 1] + 1.5 * X[:, 2] + r.normal(0, 3, 120)   # 열 60개 중 진짜는 3개
for nm, m in (("규제 없음", LinearRegression()), ("릿지", RidgeCV(np.logspace(-2, 3, 30))), ("라쏘", LassoCV(cv=5, random_state=0))):
    p = make_pipeline(StandardScaler(), m)
    err = -cross_val_score(p, X, y, cv=5, scoring="neg_mean_absolute_error").mean()
    print(f"{nm}: 평균 오차 {err:.2f}, 남은 열 {int((np.abs(p.fit(X, y)[-1].coef_) > 1e-6).sum())}개")
#### rf
import numpy as np, pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score
r = np.random.default_rng(41)
n = 3000
X = pd.DataFrame({"사용률": r.random(n), "가입개월": r.integers(1, 120, n), "문의": r.poisson(1, n)})
risk = -2.5 + 2.5 * ((X.사용률 < .2) & (X.가입개월 < 24)) + .4 * X.문의      # 두 조건이 겹칠 때만 위험
y = r.binomial(1, 1 / (1 + np.exp(-risk)))
for nm, m in (("모두 같은 확률", DummyClassifier()), ("로지스틱 회귀", LogisticRegression(max_iter=1000)),
              ("랜덤포레스트", RandomForestClassifier(300, min_samples_leaf=20, random_state=0))):
    s = cross_val_score(m, X, y, cv=5, scoring="roc_auc"); print(f"{nm}: AUC {s.mean():.3f} (±{s.std():.3f})")
#### gbdt
import numpy as np, pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error as mae
from sklearn.model_selection import train_test_split
r = np.random.default_rng(42)
n = 4000
X = pd.DataFrame({"면적": r.uniform(20, 120, n), "역거리": r.uniform(.1, 3, n), "연식": r.integers(0, 40, n)})
y = 2 * X.면적 + 40 * np.exp(-X.역거리) * (X.면적 > 60) - .8 * X.연식 + r.normal(0, 8, n)
a, b, ya, yb = train_test_split(X, y, test_size=.25, random_state=0)
print("평균으로 찍기", round(mae(yb, np.full(len(yb), ya.mean())), 1))
print("선형회귀", round(mae(yb, LinearRegression().fit(a, ya).predict(b)), 1))
m = HistGradientBoostingRegressor(learning_rate=.05, max_iter=1000, early_stopping=True, random_state=0).fit(a, ya)
print("부스팅", round(mae(yb, m.predict(b)), 1), "| 나무", m.n_iter_, "그루에서 멈춤")
#### imbal
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, confusion_matrix
from sklearn.model_selection import train_test_split
r = np.random.default_rng(43)
n = 20000
X = r.normal(size=(n, 3)); y = r.binomial(1, 1 / (1 + np.exp(-(-5.2 + 1.3 * X[:, 0] + .9 * X[:, 1]))))
a, b, ya, yb = train_test_split(X, y, test_size=.5, random_state=0, stratify=y)
p = LogisticRegression().fit(a, ya).predict_proba(b)[:, 1]
print(f"부정사용 비율 {yb.mean():.2%} | 모두 정상이라고 하면 정확도 {1 - yb.mean():.2%} | PR-AUC {average_precision_score(yb, p):.3f}")
FN, FP = 100, 2                                              # 놓치면 100만 원, 헛확인은 2만 원
for th in (.5, .1, FP / (FN + FP)):
    tn, fp, fn, tp = confusion_matrix(yb, p >= th).ravel()
    print(f"기준 {th:.3f}: 잡음 {tp}, 놓침 {fn}, 헛확인 {fp} → 비용 {fn * FN + fp * FP:,}만 원")
#### cv
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GroupKFold, StratifiedKFold, cross_val_score
r = np.random.default_rng(44)
person = np.repeat(np.arange(200), 6)                        # 200명이 6줄씩
trait = r.normal(size=(200, 5))[person] + r.normal(0, .1, (1200, 5))
y = r.integers(0, 2, 200)[person]                            # 정답은 사람마다 무작위: 진짜 실력은 0.5
m = RandomForestClassifier(200, random_state=0)
a = cross_val_score(m, trait, y, cv=StratifiedKFold(5, shuffle=True, random_state=0), scoring="roc_auc")
b = cross_val_score(m, trait, y, cv=GroupKFold(5), groups=person, scoring="roc_auc")
print(f"줄을 섞어 나누면 AUC {a.mean():.2f} | 사람 단위로 나누면 AUC {b.mean():.2f}")
#### calib
import numpy as np, pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import brier_score_loss, roc_auc_score
from sklearn.model_selection import train_test_split
r = np.random.default_rng(45)
n = 8000
X = r.normal(size=(n, 4)); y = r.binomial(1, 1 / (1 + np.exp(-(-2 + X[:, 0] + .5 * X[:, 1]))))
a, b, ya, yb = train_test_split(X, y, test_size=.5, random_state=0, stratify=y)
raw = RandomForestClassifier(200, min_samples_leaf=5, class_weight="balanced", random_state=0)
fix = CalibratedClassifierCV(raw, method="isotonic", cv=5)
for nm, m in (("보정 전", raw), ("보정 후", fix)):
    p = m.fit(a, ya).predict_proba(b)[:, 1]
    hi = p >= np.quantile(p, .9)
    print(f"{nm}: AUC {roc_auc_score(yb, p):.3f}, 브라이어 {brier_score_loss(yb, p):.3f} | 상위 10%: 예측 {p[hi].mean():.0%}, 실제 {yb[hi].mean():.0%}")
#### ets
import numpy as np, pandas as pd, warnings
from statsmodels.tsa.holtwinters import ExponentialSmoothing
warnings.filterwarnings("ignore")
r = np.random.default_rng(50)
t = np.arange(60)
y = pd.Series(100 + .8 * t + 12 * np.sin(2 * np.pi * t / 12) + r.normal(0, 3, 60), index=pd.date_range("2021-01", periods=60, freq="MS"))
train, test = y[:48], y[48:]
naive = train[-12:].values                                   # 작년 같은 달을 그대로 씀
m = ExponentialSmoothing(train, trend="add", seasonal="add", seasonal_periods=12).fit()
err = lambda p: np.mean(np.abs(test.values - np.asarray(p)))
print(f"작년 같은 달 그대로: 평균 오차 {err(naive):.1f}")
print(f"지수평활: 평균 오차 {err(m.forecast(12)):.1f}")
print("앞으로 3달", m.forecast(3).round(1).tolist(), "| 실제", test[:3].round(1).tolist())
#### sarima
import numpy as np, pandas as pd, warnings
from statsmodels.tsa.stattools import adfuller
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.stats.diagnostic import acorr_ljungbox
warnings.filterwarnings("ignore")
r = np.random.default_rng(51)
e = r.normal(0, 1, 120); step = np.zeros(120)
for i in range(1, 120): step[i] = .5 * step[i - 1] + e[i]
y = pd.Series(100 + np.cumsum(step), index=pd.date_range("2015-01", periods=120, freq="MS"))
print("정상성 검정 p: 원래", round(adfuller(y)[1], 2), "| 한 번 뺀 뒤", round(adfuller(y.diff().dropna())[1], 4))
m = SARIMAX(y[:108], order=(1, 1, 0)).fit(disp=0)
f = m.get_forecast(12); ci = f.conf_int()
print("AR 계수", round(m.params.iloc[0], 2), "| 잔차 검정 p", round(acorr_ljungbox(m.resid[1:], lags=[12]).lb_pvalue.iloc[0], 2))
print(f"1달 뒤 {f.predicted_mean.iloc[0]:.1f} ({ci.iloc[0, 0]:.1f}~{ci.iloc[0, 1]:.1f}) | 12달 뒤 {f.predicted_mean.iloc[-1]:.1f} ({ci.iloc[-1, 0]:.1f}~{ci.iloc[-1, 1]:.1f})")
#### anomaly
import numpy as np, pandas as pd
r = np.random.default_rng(52)
day = pd.date_range("2025-01-01", periods=120)
y = pd.Series(1000 + np.where(day.dayofweek >= 5, -300, 0) + r.normal(0, 30, 120), index=day)
y.iloc[83] = 700                                             # 평일인데 주말만큼 떨어진 날
simple = (y - y.mean()).abs() > 3 * y.std()
g = y.groupby(y.index.dayofweek)                             # 요일끼리 비교
med = g.transform(lambda x: x.shift(1).rolling(8, min_periods=4).median())
res = y - med
mad = res.abs().rolling(56, min_periods=20).median().shift(1) * 1.4826
hit = res.abs() > 5 * mad
print("전체 평균 기준으로 찾은 날", simple.sum(), "일")
print("같은 요일 기준으로 찾은 날", [f"{d:%m-%d} {y[d]:.0f} (평소 {med[d]:.0f})" for d in y.index[hit]])
#### km
import numpy as np, pandas as pd
import statsmodels.api as sm
from statsmodels.duration.survfunc import survdiff
r = np.random.default_rng(53)
n = 400
plan = np.repeat(["기본", "멤버십"], n // 2)
life = r.exponential(np.where(plan == "기본", 14, 22))        # 떠날 때까지 걸린 달
watch = r.uniform(3, 30, n)                                   # 지켜본 달
t = np.minimum(life, watch).round(1); left = (life <= watch).astype(int)
print("아직 안 떠난 고객 비율", round(1 - left.mean(), 2), "| 떠난 고객만 평균", round(t[left == 1].mean(), 1), "달")
for p in ("기본", "멤버십"):
    s = sm.SurvfuncRight(t[plan == p], left[plan == p])
    at12 = s.surv_prob[s.surv_times <= 12][-1]
    print(f"{p}: 12달 뒤 남은 비율 {at12:.0%}, 절반이 떠나는 때 {s.quantile(.5):.1f}달")
print(f"두 곡선이 다른가 p = {survdiff(t, left, plan)[1]:.1e}")
#### cox
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
r = np.random.default_rng(54)
n = 1500
d = pd.DataFrame({"민원": r.poisson(.6, n), "자동이체": r.integers(0, 2, n)})
life = r.exponential(20 / np.exp(.4 * d.민원 - .6 * d.자동이체)); watch = r.uniform(3, 24, n)
d["달"] = np.minimum(life, watch); d["떠남"] = (life <= watch).astype(int)
m = smf.phreg("달 ~ 민원 + 자동이체", d, status=d.떠남).fit()
o = pd.DataFrame(np.exp(np.column_stack([m.params, m.conf_int()])), index=["민원 1건", "자동이체"], columns=["위험비", "하한", "상한"])
print(o.round(2).to_string())
#### kmeans
import numpy as np, pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler
r = np.random.default_rng(60)
c = np.array([[2, 10], [12, 15], [6, 80]])                    # 월 이용 횟수, 한 번 금액(천 원)
X = np.vstack([r.normal(m, [1.2, m[1] * .2], (150, 2)) for m in c])
Z = StandardScaler().fit_transform(X)
for k in range(2, 6): print(k, "개로 묶으면 실루엣", round(silhouette_score(Z, KMeans(k, n_init=10, random_state=0).fit_predict(Z)), 2))
lab = KMeans(3, n_init=10, random_state=0).fit_predict(Z)
d = pd.DataFrame(X, columns=["월 횟수", "한 번 금액"]).groupby(lab).agg(["mean"]).round(1); d.columns = ["월 횟수", "한 번 금액"]
d["사람"] = np.bincount(lab); print(d.sort_values("월 횟수").to_string(index=False))
print("시드를 바꿔도 같은 묶음인가", round(adjusted_rand_score(lab, KMeans(3, n_init=10, random_state=9).fit_predict(Z)), 2))
#### pca
import numpy as np, pandas as pd
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
r = np.random.default_rng(61)
n = 300
big, risk = r.normal(size=n), r.normal(size=n)                # 숨은 두 가지: 규모와 위험
d = pd.DataFrame({"매출": big, "자산": big, "직원수": big, "부채비율": risk, "연체일수": risk}) + r.normal(0, .4, (n, 5))
p = PCA().fit(StandardScaler().fit_transform(d))
print("축마다 담은 정보", p.explained_variance_ratio_.round(2).tolist())
w = pd.DataFrame(p.components_[:2].T, index=d.columns, columns=["1축", "2축"])
w *= np.sign(w.loc[["매출", "부채비율"]].values.diagonal())     # 부호를 보기 좋게 맞춤
print(w.round(2).to_string())
#### text
import numpy as np, pandas as pd
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
voc = ["앱 로그인 오류가 계속 나요", "로그인 오류 때문에 앱이 안 열려요", "앱 업데이트 뒤 로그인 오류",
       "환불 처리가 너무 늦어요", "환불 요청했는데 처리 언제 되나요", "취소했는데 환불 처리 지연",
       "상담 전화 연결이 안 돼요", "전화 상담 대기 너무 길어요", "상담 전화 대기 시간이 길어요"]
v = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 3)); X = v.fit_transform(voc)
lab = KMeans(3, n_init=20, random_state=0).fit_predict(X)
word = TfidfVectorizer(token_pattern=r"(?u)\b\w\w+\b"); W = word.fit_transform(voc).toarray(); names = word.get_feature_names_out()
for k in pd.unique(lab):
    top = names[W[lab == k].mean(0).argsort()[::-1][:3]].tolist()
    print(f"묶음 {(lab == k).sum()}건 | 자주 나온 말 {top} | 예: {voc[np.flatnonzero(lab == k)[0]]}")
#### woe
import numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
r = np.random.default_rng(70)
n = 10000
d = pd.DataFrame({"사용률": r.beta(2, 3, n), "연체": r.poisson(.3, n)})
bad = r.binomial(1, 1 / (1 + np.exp(-(-4 + 3 * d.사용률 + .8 * d.연체))))
cut = {"사용률": pd.cut(d.사용률, [0, .2, .4, .6, 1], include_lowest=True), "연체": pd.cut(d.연체, [-1, 0, 1, 99], labels=["0회", "1회", "2회+"])}
W = {}
for c, b in cut.items():
    t = pd.crosstab(b, bad); g, q = t[0] / t[0].sum(), t[1] / t[1].sum(); woe = np.log(g / q)
    print(f"{c} IV = {((g - q) * woe).sum():.2f}", {str(k): round(v, 2) for k, v in woe.items()}); W[c] = b.map(woe).astype(float)
X = pd.DataFrame(W); m = LogisticRegression(C=1e6).fit(X, bad)
factor = 20 / np.log(2); offset = 600 - factor * np.log(30)    # 우량:불량 30:1이면 600점, 20점마다 두 배
score = offset - factor * m.decision_function(X)
print("점수 구간별 불량률", pd.Series(bad).groupby(pd.qcut(score, 4, labels=["하위 25%", "중하", "중상", "상위 25%"], duplicates="drop")).mean().round(3).to_dict())
#### ks
import numpy as np
from sklearn.metrics import roc_auc_score, roc_curve
r = np.random.default_rng(71)
good, badp = r.normal(620, 40, 9500), r.normal(580, 40, 500)   # 우량·불량 고객의 점수
s = np.concatenate([good, badp]); y = np.r_[np.zeros(9500), np.ones(500)]
auc = roc_auc_score(y, -s)                                   # 점수가 낮을수록 위험
fpr, tpr, th = roc_curve(y, -s); k = np.argmax(tpr - fpr)
print(f"AUC {auc:.3f} | 지니 {2 * auc - 1:.3f} | KS {tpr[k] - fpr[k]:.3f} (점수 {-th[k]:.0f}점에서 가장 벌어짐)")
print(f"{-th[k]:.0f}점 이하를 거절하면 불량의 {tpr[k]:.0%}를 막고, 우량의 {fpr[k]:.0%}도 놓침")
#### psi
import numpy as np, pandas as pd
r = np.random.default_rng(72)
base = r.normal(600, 40, 20000)                               # 모델을 만들 때의 점수
edges = np.quantile(base, np.linspace(0, 1, 11)); edges[0], edges[-1] = -np.inf, np.inf
def psi(new):
    a = np.histogram(base, edges)[0] / len(base); b = np.clip(np.histogram(new, edges)[0] / len(new), 1e-4, None)
    return ((b - a) * np.log(b / a)).sum()
for nm, x in (("1월", r.normal(600, 40, 5000)), ("6월", r.normal(582, 42, 5000)), ("12월", r.normal(575, 50, 5000))):
    v = psi(x); print(f"{nm}: PSI {v:.3f} →", "안정" if v < .1 else "지켜보기" if v < .25 else "원인 확인")
#### vintage
import numpy as np, pandas as pd
r = np.random.default_rng(73)
rows = []
for i, (v, risk) in enumerate([("24년 1분기", .004), ("24년 2분기", .004), ("24년 3분기", .009), ("24년 4분기", .009)]):   # 3분기에 심사를 느슨하게 함
    n, badn = 5000, 0
    for m in range(3, 16 - 3 * i, 3):                         # 대출 뒤 3, 6, 9…개월
        badn += r.binomial(n - badn, risk); rows.append([v, m, badn / n])
t = pd.DataFrame(rows, columns=["취급 시기", "개월", "누적 연체율"]).pivot(index="취급 시기", columns="개월", values="누적 연체율")
print((t * 100).round(2).to_string(na_rep="-"))
#### ecl
import pandas as pd
d = pd.DataFrame({"단계": ["1단계(정상)", "2단계(위험 증가)", "3단계(부실)"], "잔액": [9000, 800, 200],      # 억 원
                  "PD": [.01, .12, 1.0], "LGD": [.4, .4, .5]})
d["기대손실"] = d.잔액 * d.PD * d.LGD
print(d.to_string(index=False)); print("충당금", round(d.기대손실.sum(), 1), "억 원 | 잔액 대비", f"{d.기대손실.sum() / d.잔액.sum():.2%}")
bad = {"나쁨": (.2, 1.6), "보통": (.6, 1.0), "좋음": (.2, .8)}     # 경기 시나리오: 확률, PD 배수
w = sum(p * (d.잔액 * (d.PD * k).clip(upper=1) * d.LGD).sum() for p, k in bad.values())
print("경기 시나리오를 섞은 충당금", round(w, 1), "억 원")
