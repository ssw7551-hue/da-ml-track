"""6권 '데이터 분석에서는 이렇게 써요' 절: DA마켓 저점 리뷰 예측 → K2 보증 사고(12개월) 예측, 고객 군집·추천 → K카드."""
import json, os
PD = 'warnings.simplefilter("ignore"); pd.set_option("display.unicode.east_asian_width", True); pd.set_option("display.width", 110)'
HG = '''import pandas as pd, numpy as np, warnings, time
from kdata import make_guarantee
''' + PD + '''
g = make_guarantee(seed=2026).dropna(subset=["매출액"])
df = g[g.보증일자 < "2024-01-01"].copy()                                  # 보증 후 12개월을 다 지켜본 건만
df["bad"] = ((df.사고여부 == 1) & ((df.사고일자 - df.보증일자).dt.days <= 365)).astype(int)   # 분류 목표: 12개월 안 사고
df["log_sales"] = np.log(df.매출액); df["log_debt"] = np.log(df.부채비율.clip(lower=1)); df["neg"] = (df.부채비율 < 0).astype(int)
df["score"] = df.신용점수 / 100; df["age"] = df.업력; df["ceo"] = df.대표자연령
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
FEATS = ["score", "log_debt", "neg", "age", "log_sales", "ceo", "보증비율"]
X, y = df[FEATS].values.astype(float), df.bad.values
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, stratify=y, random_state=0)'''
HK = '''import pandas as pd, numpy as np, warnings, time
from kdata import make_kcard
''' + PD + '''
T = make_kcard(seed=2026); tx = T["txns"]
ok = tx[(tx.txn_type == "승인") & ~tx.txn_id.isin(tx.orig_txn_id) & (tx.approved_at < "2025-08-31")]   # 취소 안 된 승인, 적재 중단 전
x = ok.merge(T["cards"][["card_id", "person_id"]], on="card_id").merge(T["merchants"][["merchant_id", "industry_l", "industry_m"]], on="merchant_id")
c = x.groupby("person_id").agg(money=("amount", "sum"), n=("txn_id", "size"), last=("approved_at", "max"))
F = np.c_[np.log1p(c.money), c.n, (pd.Timestamp("2025-08-31") - c["last"]).dt.days]'''


def sec(intro, code, read="{READ}"):
    return f"\n### 데이터 분석에서는 이렇게 써요\n{intro}\n```python\n{code}\n```\n```output\n<<OUT>>\n```\n\n**읽기**: {read}\n"


S = {}
S["q6-scratch"] = sec("직접 구현한 로지스틱 회귀(경사하강)로 보증 사고(12개월 안)를 학습해, sklearn과 계수·AUC가 같은지 확인해요.",
HG + '''
from sklearn.linear_model import LogisticRegression
sc = StandardScaler().fit(Xtr); A_, B_ = sc.transform(Xtr), sc.transform(Xte)
w, b = np.zeros(A_.shape[1]), 0.0
for _ in range(3000):
    p = 1 / (1 + np.exp(-(A_ @ w + b))); w -= 0.5 * A_.T @ (p - ytr) / len(ytr); b -= 0.5 * np.mean(p - ytr)
sk = LogisticRegression(C=1e6, max_iter=5000).fit(A_, ytr)
print(f"직접 AUC {roc_auc_score(yte, B_ @ w + b):.4f} | sklearn AUC {roc_auc_score(yte, sk.decision_function(B_)):.4f} | 계수 최대 차이 {np.abs(w - sk.coef_[0]).max():.4f}")''')
S["q6-sklearn"] = sec("전처리를 Pipeline 밖에서 하면 생기는 누수를, 범주형(업종·시도·기업규모)까지 넣은 ColumnTransformer로 막아요.",
HG + '''
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.linear_model import LogisticRegression
num, cat = ["score", "log_debt", "neg", "age", "log_sales"], ["업종", "시도", "기업규모"]
pipe = Pipeline([("pre", ColumnTransformer([("n", StandardScaler(), num), ("c", OneHotEncoder(handle_unknown="ignore"), cat)])), ("m", LogisticRegression(max_iter=1000))])
s = cross_val_score(pipe, df[num + cat], df.bad, cv=StratifiedKFold(5, shuffle=True, random_state=0), scoring="roc_auc")
print(f"Pipeline 5겹 AUC {s.mean():.3f} ± {s.std():.3f} | 원-핫 후 열 수 {pipe.fit(df[num + cat], df.bad)['pre'].transform(df[num + cat].head()).shape[1]}")''')
S["q6-knn"] = sec("k-NN으로 보증 사고를 예측할 때 스케일링 여부와 k에 따라 성능이 어떻게 바뀌는지 봐요.",
HG + '''
from sklearn.neighbors import KNeighborsClassifier
for scale in (False, True):
    for k in (5, 50, 200):
        m = make_pipeline(StandardScaler(), KNeighborsClassifier(k)) if scale else KNeighborsClassifier(k)
        print(f"표준화 {str(scale):5s} k={k:3d} | AUC {roc_auc_score(yte, m.fit(Xtr, ytr).predict_proba(Xte)[:, 1]):.3f}")''')
S["q6-svm"] = sec("선형 SVM과 RBF 커널 SVM을 표본 4,000건으로 비교해요(사고가 6% 정도라 클래스 가중치를 줘요).",
HG + '''
from sklearn.svm import SVC
sub = np.random.default_rng(0).choice(len(Xtr), 4000, replace=False)
for kern in ("linear", "rbf"):
    t = time.perf_counter(); m = make_pipeline(StandardScaler(), SVC(kernel=kern, C=1.0, class_weight="balanced")).fit(Xtr[sub], ytr[sub])
    print(f"{kern:6s} | AUC {roc_auc_score(yte, m.decision_function(Xte)):.3f} | 지지벡터 {m[-1].n_support_.sum()}개")''')
S["q6-boost"] = sec("LightGBM을 조기 종료로 학습시켜, 나무 수를 검증 데이터가 정하게 해요.",
HG + '''
import lightgbm as lgb
Xa, Xv, ya, yv = train_test_split(Xtr, ytr, test_size=0.2, stratify=ytr, random_state=1)
m = lgb.LGBMClassifier(n_estimators=2000, learning_rate=0.03, num_leaves=15, verbose=-1, random_state=0, deterministic=True, force_row_wise=True)
m.fit(Xa, ya, eval_set=[(Xv, yv)], eval_metric="auc", callbacks=[lgb.early_stopping(100, verbose=False)])
print(f"멈춘 나무 수 {m.best_iteration_} | 검증 AUC {m.best_score_['valid_0']['auc']:.3f} | 테스트 AUC {roc_auc_score(yte, m.predict_proba(Xte)[:, 1]):.3f}")''')
S["q6-tune"] = sec("부스팅의 하이퍼파라미터를 무작위 탐색하고, 튜닝 점수가 얼마나 낙관적인지 중첩 교차검증으로 확인해요.",
HG + '''
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import RandomizedSearchCV
space = {"learning_rate": [0.02, 0.05, 0.1, 0.2], "max_depth": [2, 3, 4, 6], "min_samples_leaf": [20, 50, 100]}
inner = StratifiedKFold(3, shuffle=True, random_state=0); outer = StratifiedKFold(3, shuffle=True, random_state=1)
rs = RandomizedSearchCV(HistGradientBoostingClassifier(random_state=0), space, n_iter=8, cv=inner, scoring="roc_auc", random_state=0)
rs.fit(X, y); nested = cross_val_score(rs, X, y, cv=outer, scoring="roc_auc")
print(f"탐색 최고 점수 {rs.best_score_:.3f} {rs.best_params_} | 중첩 CV {nested.mean():.3f} ± {nested.std():.3f}")''')
S["q6-pca"] = sec("K카드 고객 특성(금액·횟수·최근성)에 업종별 이용 비중 열을 더한 표를 PCA로 줄이고, 몇 개 축으로 충분한지 봐요.",
HK + '''
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
sh = pd.crosstab(x.person_id, x.industry_l, normalize="index").reindex(c.index)     # 고객별 업종 비중
Z = StandardScaler().fit_transform(np.c_[F, sh.values])
p = PCA().fit(Z); cum = np.cumsum(p.explained_variance_ratio_)
print(f"고객 {Z.shape[0]:,}명 · 열 {Z.shape[1]}개 | 누적 설명 분산: 2축 {cum[1]:.3f}, 5축 {cum[4]:.3f}, 80% 도달 축 수 {np.searchsorted(cum, 0.8) + 1}")''')
S["q6-gmm"] = sec("고객 이용금액(로그)을 GMM으로 나눠 '소액·보통·고액' 집단이 몇 개인지 BIC로 정해요.",
HK + '''
from sklearn.mixture import GaussianMixture
xm = np.log1p(c.money.values[c.money.values > 0]).reshape(-1, 1)
bic = {k: GaussianMixture(k, n_init=3, random_state=0).fit(xm).bic(xm) for k in range(1, 6)}
best = min(bic, key=bic.get); gm = GaussianMixture(best, n_init=3, random_state=0).fit(xm)
o = np.argsort(gm.means_.ravel())
print({k: round(v) for k, v in bic.items()}); print(f"선택 k={best} | 성분 평균(원) {np.round(np.expm1(gm.means_.ravel()[o]), -3).astype(int).tolist()} | 비중 {np.round(gm.weights_[o], 3).tolist()}")''')
S["q6-calib"] = sec("부스팅이 낸 사고 확률을 그대로 'PD(부도 확률)'로 써도 되는지, 구간별 실제 비율과 Brier로 확인하고 보정해요.",
HG + '''
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.calibration import CalibratedClassifierCV
from sklearn.metrics import brier_score_loss
raw = HistGradientBoostingClassifier(max_depth=6, learning_rate=0.2, random_state=0).fit(Xtr, ytr)
cal = CalibratedClassifierCV(HistGradientBoostingClassifier(max_depth=6, learning_rate=0.2, random_state=0), method="isotonic", cv=3).fit(Xtr, ytr)
for name, m in (("원래", raw), ("보정", cal)):
    p = m.predict_proba(Xte)[:, 1]; top = p >= np.quantile(p, 0.95)
    print(f"{name} | Brier {brier_score_loss(yte, p):.4f} | 상위 5% 예측 평균 {p[top].mean():.3f} vs 실제 {yte[top].mean():.3f} | 전체 예측 평균 {p.mean():.3f} vs 실제 {yte.mean():.3f}")''')
S["q6-error"] = sec("보증 사고 모형이 어디서 틀리는지 세그먼트(업력·기업규모)별 AUC로 나눠 봐요.",
HG + '''
from sklearn.ensemble import HistGradientBoostingClassifier
idx_te = train_test_split(np.arange(len(df)), test_size=0.3, stratify=y, random_state=0)[1]
p = HistGradientBoostingClassifier(max_depth=3, random_state=0).fit(Xtr, ytr).predict_proba(Xte)[:, 1]
t = df.iloc[idx_te].assign(p=p)
for name, s in t.groupby([(t.업력 <= 3).map({True: "업력 3년 이하", False: "업력 3년 초과"}), (t.기업규모 == "소상공인").map({True: "소상공인", False: "소·중기업"})]):
    print(f"{name} | n {len(s):5d} | 사고 {s.bad.mean():.3f} | AUC {roc_auc_score(s.bad, s.p):.3f}")''')
S["q6-recsys"] = sec("'다음에 처음 쓸 업종(중분류)' 추천을 인기순 기준선과 비교해요. 시간으로 나눠 과거로 학습하고 미래 이용으로 평가해요.",
HK + '''
xm = x.dropna(subset=["industry_m"])                                   # 중분류가 빈 가맹점 제외
tr, te = xm[xm.approved_at < "2025-03-01"], xm[xm.approved_at >= "2025-03-01"]
pop = tr.industry_m.value_counts().index.tolist()
hist = tr.groupby("person_id").industry_m.agg(set); fut = te.groupby("person_id").industry_m.agg(set)
users = hist.index.intersection(fut.index); new = {u: fut[u] - hist[u] for u in users}; users = [u for u in users if new[u]]
co = pd.crosstab(tr.person_id, tr.industry_m).clip(upper=1); C = co.T @ co; np.fill_diagonal(C.values, 0)    # 업종 공동 이용 행렬
def by_co(u): return C.loc[list(hist[u])].sum().sort_values(ascending=False).index
def hit(rec): return np.mean([len(set([i for i in rec(u) if i not in hist[u]][:3]) & new[u]) > 0 for u in users])
print(f"미래에 새 업종을 쓴 고객 {len(users):,}명 | 적중률@3: 인기순 {hit(lambda u: pop):.3f} | 함께 쓴 업종(공동 이용) {hit(by_co):.3f}")''')
S["q6-compete"] = sec("가맹점 ID(범주 1,500개)를 '취소 비율'로 타깃 인코딩할 때, 교차 적합을 안 하면 점수가 얼마나 부풀어 보이는지 비교해요.",
'''import pandas as pd, numpy as np, warnings
from kdata import make_kcard
''' + PD + '''
from sklearn.model_selection import StratifiedKFold, train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
T = make_kcard(seed=2026); tx = T["txns"]
d = tx[tx.txn_type == "승인"].assign(canc=lambda s: s.txn_id.isin(tx.orig_txn_id).astype(int))   # 목표: 나중에 취소된 승인
tr, te = train_test_split(d, test_size=0.3, stratify=d.canc, random_state=0)
naive = tr.groupby("merchant_id").canc.mean(); tr_n = tr.merchant_id.map(naive)
oof = pd.Series(np.nan, index=tr.index)
for a, b in StratifiedKFold(5, shuffle=True, random_state=0).split(tr, tr.canc):
    oof.iloc[b] = tr.merchant_id.iloc[b].map(tr.iloc[a].groupby("merchant_id").canc.mean()).fillna(tr.canc.mean()).values
for name, enc in (("교차 적합 없음", tr_n), ("교차 적합", oof)):
    m = LogisticRegression().fit(enc.values.reshape(-1, 1), tr.canc)
    print(f"{name:10s} | 학습 AUC {roc_auc_score(tr.canc, enc):.3f} | 테스트 AUC {roc_auc_score(te.canc, m.predict_proba(te.merchant_id.map(naive).fillna(tr.canc.mean()).values.reshape(-1, 1))[:, 1]):.3f}")''')
S["q6-aidata"] = sec("명세 → 생성 → 회수 검증을 짧게 한 바퀴 돌려요. '할부 3개월 이상이면 연체 확률 +' 효과를 심고 다시 찾는지 봐요.",
'''import pandas as pd, numpy as np
import statsmodels.formula.api as smf
r = np.random.default_rng(7); n = 20000
d = pd.DataFrame({"inst": r.choice([0, 2, 3, 6, 12], n), "util": r.beta(2, 5, n)})          # 할부 개월, 한도 소진율
eta = -3.2 + 2.0 * d.util + 0.6 * (d.inst >= 3)                     # 숨은 정답: 할부 효과 0.6
d["dlq"] = (r.random(n) < 1 / (1 + np.exp(-eta))).astype(int)       # 다음 달 연체
m = smf.logit("dlq ~ util + I(inst >= 3)", d).fit(disp=0); lo, hi = m.conf_int().loc["I(inst >= 3)[T.True]"]
print(f"연체율 {d.dlq.mean():.3f} | 추정 {m.params['I(inst >= 3)[T.True]']:.3f} (95% {lo:.3f} ~ {hi:.3f}) | 심은 값 0.6 회수: {lo <= 0.6 <= hi}")''')
S["q6-choose"] = sec("K2 보증 사고 예측에 지도를 적용해요. 속성(표·행 2만여·사고 약 6%)을 보고 후보 셋을 같은 분할에서 비교해요.",
HG + '''
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
print(f"속성: 행 {len(y):,} · 열 {X.shape[1]} · 양성 {y.mean():.3f}")
cv = StratifiedKFold(5, shuffle=True, random_state=0)
for name, m in (("로지스틱", make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))), ("랜덤포레스트", RandomForestClassifier(200, min_samples_leaf=20, n_jobs=1, random_state=0)), ("부스팅", HistGradientBoostingClassifier(max_depth=3, random_state=0))):
    s = cross_val_score(m, X, y, cv=cv, scoring="average_precision"); print(f"{name:7s} PR-AUC {s.mean():.3f} ± {s.std():.3f}")''')
S["q6-choosecase"] = sec("실데이터 케이스의 순서(같은 분할 반복 비교 → 폴드별 승패)를 K2 보증 사고 예측에 그대로 적용해요.",
HG + '''
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.model_selection import RepeatedStratifiedKFold
rcv = RepeatedStratifiedKFold(n_splits=5, n_repeats=2, random_state=0)
a = cross_val_score(make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)), X, y, cv=rcv, scoring="roc_auc")
b = cross_val_score(HistGradientBoostingClassifier(max_depth=3, random_state=0), X, y, cv=rcv, scoring="roc_auc")
d = b - a; print(f"부스팅 − 로지스틱: 평균 {d.mean():+.3f} | 표준편차 {d.std():.3f} | 이긴 폴드 {(d > 0).sum()}/{len(d)}")''')
S["q6-choosedrill"] = sec("드릴의 '푸는 순서 1단계(열어 보기)'를 K2 보증 표에 적용해, 분할·지표를 정하는 근거 숫자를 뽑아요.",
'''import pandas as pd
from kdata import make_guarantee
g = make_guarantee(seed=2026)
print(f"날짜 열: {g.보증일자.min():%Y-%m} ~ {g.보증일자.max():%Y-%m} → 미래 예측이면 시간 분할(최근 1년은 12개월 성과가 덜 익음)")
print(f"같은 기업 반복: 보증번호 중복 {g.보증번호.duplicated().sum()}건 → 기업 ID가 따로 있으면 그룹 분할 검토")
print(f"양성(사고) 비율 {g.사고여부.mean():.4f} → 희귀 양성이면 PR-AUC | 연도별 사고율 {g.groupby(g.보증일자.dt.year).사고여부.mean().round(3).to_dict()}")''')

R_ = os.path.join(os.path.dirname(__file__), "q6_read.json")
if os.path.exists(R_):
    for k, v in json.load(open(R_, encoding="utf-8")).items(): S[k] = S[k].replace("{READ}", v)
