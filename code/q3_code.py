"""3권 실습 탭 코드: Bike Sharing → K1 카드소비 집계(+K3 거시), Telco → K2 정책금융 보증."""
K1 = '''import pandas as pd, numpy as np
import statsmodels.formula.api as smf
from kdata import make_card_region, make_macro      # kdata.py는 1권 '데이터 카드' 절 실습 탭 0단계에 있어요
R = make_card_region(seed=2026)                      # 월 × 시도 × 업종 × 성별 × 연령대 카드 이용 집계 (K1)
mon = R.groupby(["기준년월", "업종대분류"], as_index=False)[["이용금액", "이용건수"]].sum()
mon = mon.rename(columns={"업종대분류": "ind", "이용건수": "cnt"})
mon["amt"] = mon.이용금액 / 1e9                      # 이용금액 단위가 천원 → 조원
mon["ym"] = pd.PeriodIndex(mon.기준년월, freq="M")
mon["month"] = mon.ym.dt.month; mon["t"] = (mon.ym.dt.year - 2019) * 12 + mon.month - 1
mon["covid"] = ((mon.ym >= pd.Period("2020-03", "M")) & (mon.ym <= pd.Period("2021-12", "M"))).astype(int)'''
K2 = '''import pandas as pd, numpy as np
import statsmodels.formula.api as smf
from kdata import make_guarantee                     # kdata.py는 1권 '데이터 카드' 절 실습 탭 0단계에 있어요
g = make_guarantee(seed=2026)                        # 정책금융 보증 건 단위 (K2)
g = g[g.보증일자 < "2024-01-01"].copy()               # 보증 후 12개월을 다 지켜본 건만
g["y"] = g.사고여부
g["log_debt"] = np.log(g.부채비율.clip(lower=1)); g["neg"] = (g.부채비율 < 0).astype(int)'''
NEW = {}
NEW["q3-linreg"] = ("K1 카드소비 집계(교육용 가상, 공공데이터포털 지역·업종별 카드 이용 집계 형식)와 K2 정책금융 보증 데이터를 kdata.py로 만들어요.", [
 (K1 + '''
m = smf.ols("np.log(amt) ~ t + covid + C(ind) + C(month)", data=mon).fit()
print(m.params[["t", "covid"]].round(4), round(m.rsquared, 3))''',
  "월 × 업종 카드 이용금액(로그)을 추세(t, 월 단위)·감염병 시기(covid)·업종·달(계절)로 설명해요. C()는 범주형으로 처리하라는 뜻이에요."),
 ('''print(f"{np.exp(m.params['covid']) - 1:+.1%}", f"{np.exp(m.params['t'] * 12) - 1:+.1%}")''',
  "y에 로그를 취했으니 계수는 '배수'로 읽어요. exp(계수) − 1이 % 변화예요. 앞은 감염병 시기의 평균 변화(업종 평균), 뒤는 1년(12개월) 추세예요. 단위 확인이 해석의 절반이에요."),
])
NEW["q3-interact"] = ("", [
 ('''m2 = smf.ols("np.log(amt) ~ t + covid * C(ind) + C(month)", data=mon).fit()
print(m2.params.filter(like="covid").round(3))''',
  "covid * C(ind)는 두 변수와 그 곱(상호작용)을 모두 넣어요. 상호작용 계수는 '업종마다 감염병 시기의 영향이 얼마나 다른가'예요. 기준 업종은 가나다순 첫 번째인 교육이에요."),
 ('''for ind in ["교육", "여가", "온라인쇼핑", "음식"]:
    b = m2.params["covid"] + m2.params.get(f"covid:C(ind)[T.{ind}]", 0)
    print(ind, f"{np.exp(b) - 1:+.1%}")''',
  "상호작용이 있으면 '감염병 효과'는 하나의 숫자가 아니에요. 업종마다 효과를 따로 계산해서 보고해요. 여가는 크게 줄고, 온라인쇼핑은 다른 모양(계단식 증가)이라 이 단순 모형으로는 잘 안 잡혀요."),
])
NEW["q3-collinear"] = ("", [
 ('''M = make_macro(seed=2026).assign(ym=lambda d: pd.PeriodIndex(d.시점.astype(str), freq="M"))   # K3 거시 (기준금리는 실제 경로 근사, 나머지는 생성값)
nat = mon.groupby("ym", as_index=False).amt.sum().merge(M, on="ym")
from statsmodels.stats.outliers_influence import variance_inflation_factor as vif
X = nat[["기준금리", "주담대금리", "소비자물가지수", "실업률"]].assign(const=1)
print({c: round(vif(X.values, i), 1) for i, c in enumerate(X.columns) if c != "const"})''',
  "기준금리와 주담대금리는 거의 같이 움직여서 VIF가 커요. 10 이상이면 계수가 불안정하다는 신호예요."),
 ('''for f in ["amt ~ 기준금리 + 실업률", "amt ~ 기준금리 + 주담대금리 + 실업률"]:
    r = smf.ols(f, nat).fit(); print(f, r.params.round(2).to_dict(), r.bse.round(2).to_dict())''',
  "둘을 함께 넣으면 각각의 계수와 표준오차가 크게 흔들려요. 예측 성능은 비슷해도 해석은 망가져요. 하나를 고르거나 합쳐요. (생성 데이터라 금리와 카드 이용액의 관계는 심어 두지 않았어요. 여기서는 공선성의 '증상'만 봐요.)"),
])
NEW["q3-logit"] = ("", [
 (K2, "보증 후 12개월 안의 사고 여부가 목표 변수예요. 2024년 보증분은 아직 12개월이 안 지나 사고여부가 덜 익었으니 빼요(빼지 않으면 최근 사고율이 낮아 보이는 함정에 빠져요). 부채비율은 오른쪽으로 길게 치우치고 음수(자본잠식)도 있어서 로그와 표시 변수로 나눠요."),
 ('''lg = smf.logit("y ~ log_debt + neg + I(신용점수 / 100) + C(기업규모)", data=g).fit()
print(np.exp(lg.params).round(3))''',
  "로지스틱 회귀 계수에 exp를 취하면 오즈비예요. 신용점수(100점 단위)의 오즈비가 0.45면 100점 높을 때 사고 오즈가 55% 낮다는 뜻이에요. '확률이 55% 낮다'가 아니라 '오즈'라는 점을 지켜요."),
])
NEW["q3-poisson"] = ("", [
 ('''import statsmodels.api as sm
pm = smf.glm("cnt ~ t + covid + C(ind) + C(month)", data=mon, family=sm.families.Poisson()).fit()
print(pm.pearson_chi2 / pm.df_resid)''',
  "개수 데이터에는 포아송 회귀를 먼저 생각해요. 마지막 값(분산/평균 비율의 추정)이 1보다 훨씬 크면 과산포예요. 월 이용건수는 수천만 건이라 이 값이 어마어마하게 커요."),
 ('''nb = smf.glm("cnt ~ t + covid + C(ind) + C(month)", data=mon, family=sm.families.NegativeBinomial(alpha=0.05)).fit()
print(np.exp(nb.params[["t", "covid"]]).round(3))''',
  "과산포가 크면 음이항 회귀로 바꿔요. exp(계수)는 '배수'로 읽어요. 예를 들어 0.9면 이용건수가 10% 적다는 뜻이에요. alpha는 여기서는 고정값이고, 실무에서는 추정해요. 보증 사고처럼 칸마다 대상 수가 다르면 offset=np.log(대상 수)를 넣어 '비율'을 모델링해요."),
])
NEW["q3-classeval"] = ("", [
 ('''from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import confusion_matrix, precision_score, recall_score, roc_auc_score, average_precision_score
X = pd.get_dummies(g[["신용점수", "log_debt", "neg", "업력", "보증비율", "기업규모", "업종"]], drop_first=True, dtype=float).astype(float)
y = g["y"]
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, stratify=y, random_state=0)
p = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xtr, ytr).predict_proba(Xte)[:, 1]''',
  "확률을 먼저 예측해 두고, 임곗값은 따로 정해요. 보증 시점에 알 수 있는 변수만 넣었어요."),
 ('''for t in [0.1, 0.2]:
    pred = (p >= t).astype(int)
    print(t, confusion_matrix(yte, pred).ravel(), round(precision_score(yte, pred), 3), round(recall_score(yte, pred), 3))
print("ROC-AUC", roc_auc_score(yte, p), "PR-AUC", average_precision_score(yte, p))''',
  "사고율이 6% 안팎이라 0.5 같은 임곗값은 거의 아무도 고르지 않아요. 임곗값을 낮추면 재현율은 오르고 정밀도는 떨어져요. 임곗값은 '놓친 사고 1건의 손실 vs 불필요한 사후 점검 1건의 비용'으로 정해요. 개념 실험실 '분류 임곗값'에서 움직여 봐요."),
])
NEW["q3-aic"] = ("", [
 ('''fs = ["np.log(amt) ~ t", "np.log(amt) ~ t + C(ind)", "np.log(amt) ~ t + covid + C(ind) + C(month)", "np.log(amt) ~ t + C(month) + covid * C(ind)"]
for f in fs:
    r = smf.ols(f, mon).fit()
    print(f"{r.aic:9.1f} {r.bic:9.1f}  {f}")''',
  "AIC·BIC는 적합도에 변수 개수 벌점을 더한 값이라 낮을수록 좋아요. BIC는 벌점이 더 커서 작은 모형을 선호해요. 같은 데이터·같은 y(여기서는 모두 log(amt))끼리만 비교할 수 있어요."),
])
NEW["q3-regul"] = ("", [
 ('''from sklearn.linear_model import RidgeCV, LassoCV
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
Xb = pd.get_dummies(mon[["t", "covid", "ind", "month"]].astype({"month": "category"}), drop_first=True, dtype=float)
Xb = Xb.join(pd.get_dummies(mon.ind, prefix="covid", dtype=float).mul(mon.covid, axis=0))   # 업종별 감염병 효과
ridge = make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-3, 3, 30))).fit(Xb, np.log(mon.amt))
lasso = make_pipeline(StandardScaler(), LassoCV(cv=5, random_state=0)).fit(Xb, np.log(mon.amt))''',
  "정규화는 계수 크기에 벌점을 줘요. 벌점은 계수 크기에 걸리므로 표준화가 먼저예요. 업종 × 감염병 더미까지 넣어 변수를 일부러 늘렸어요."),
 ('''print(pd.DataFrame({"ridge": ridge[-1].coef_, "lasso": lasso[-1].coef_}, index=Xb.columns).round(3))''',
  "Ridge는 covid와 covid_업종처럼 겹치는 변수의 계수를 함께 줄여 나누고, Lasso는 일부를 정확히 0으로 만들어 변수를 골라요."),
])
NEW["q3-feature"] = ("", [
 ('''g2 = g.copy()
g2["debt_band"] = pd.cut(g2.부채비율, [-1e9, 0, 100, 200, 400, 1e9], labels=["자본잠식", "~100%", "~200%", "~400%", "400%~"])
g2["age_bin"] = pd.cut(g2.업력, [0, 2, 5, 10, 30, 50], labels=["~2년", "~5년", "~10년", "~30년", "30년~"])
g2["amt_to_sales"] = g2.보증금액 / g2.매출액          # 매출 대비 보증 규모 (매출 결측이면 결측으로 둬요)''',
  "도메인 지식으로 새 특성을 만들어요. 부채비율 구간, 업력 구간처럼 '심사역이 이해할 수 있는' 특성이 좋아요. 0이나 결측으로 나누는 경우는 결측으로 둬요."),
 ('''print(g2.groupby("age_bin", observed=True)["y"].agg(["mean", "size"]).round(4))''',
  "새 특성을 넣기 전에 목표와의 관계를 먼저 봐요. 사고율이 업력 2년 이하에 몰려 있다는 게 보여요. 직선 하나로는 이 모양을 못 잡으니 구간 변수가 도움이 돼요."),
])
NEW["q3-surv"] = ("준비: pip install lifelines", [
 ('''from lifelines import KaplanMeierFitter, CoxPHFitter
g["dur"] = np.where(g.y == 1, (g.사고일자 - g.보증일자).dt.days / 30.4, 12.0)   # 사고까지 개월 수, 사고 없으면 12개월에서 중도절단
kmf = KaplanMeierFitter()
for c in ["소상공인", "중기업"]:
    s = g[g.기업규모 == c]
    kmf.fit(s["dur"], event_observed=s["y"], label=c).plot_survival_function()''',
  "dur는 관측 기간, y는 사건(사고) 발생 여부예요. 12개월 동안 사고가 없던 보증(y=0)은 '중도절단'으로 정보를 살려서 써요."),
 ('''cox = CoxPHFitter().fit(g.assign(credit=g.신용점수 / 100)[["dur", "y", "log_debt", "credit"]], duration_col="dur", event_col="y")
cox.print_summary(decimals=3)''',
  "콕스 모형의 exp(coef)는 위험비예요. 1보다 크면 사고가 더 빨리 일어나요. check_assumptions로 비례위험 가정도 꼭 확인해요."),
])
NEW["q3-ts"] = ("", [
 ('''s = mon.groupby("ym").amt.sum(); s.index = s.index.to_timestamp()      # 전국 월별 카드 이용금액(조원)
train, test = s[:"2024-06"], s["2024-07":]
naive = pd.Series(train.iloc[-12:].values.tolist() * 2, index=pd.date_range(test.index[0], periods=24, freq="MS"))[:len(test)]''',
  "기준선부터 만들어요. '작년 같은 달 값'을 그대로 반복하는 계절성 단순 예측이에요."),
 ('''from statsmodels.tsa.holtwinters import ExponentialSmoothing
hw = ExponentialSmoothing(train, trend="add", seasonal="mul", seasonal_periods=12).fit()
fc = hw.forecast(len(test))
mae = lambda a, b: np.mean(np.abs(a.values - b.values))
print("naive", mae(test, naive), "holt-winters", mae(test, fc))''',
  "홀트-윈터스는 추세와 연간 계절성(12개월)을 함께 잡아요. 기준선보다 확실히 나아야 쓸 이유가 생겨요. 테스트 기간은 학습 뒤의 미래만 써요. 학습 기간에 감염병 시기 같은 충격이 있으면 추세가 흔들릴 수 있어요."),
])
NEW["q3-anom"] = ("K카드 일별 승인 건수로 연습해요.", [
 ('''import pandas as pd
from kdata import make_kcard
tx = make_kcard(seed=2026)["txns"]
s = tx[tx.txn_type == "승인"].groupby(tx.approved_at.dt.normalize()).size().asfreq("D", fill_value=0)
d = s.to_frame("cnt")
d["med"] = d["cnt"].rolling(28, center=False).median()
d["mad"] = (d["cnt"] - d["med"]).abs().rolling(28).median()
d["score"] = 0.6745 * (d["cnt"] - d["med"]) / d["mad"]''',
  "지난 28일의 중앙값·MAD를 기준선으로 써서, 오늘 값이 얼마나 벗어났는지 견고한 점수로 계산해요."),
 ('''alerts = d[(d["score"].abs() > 3.5) & (d["mad"] > 0)]      # MAD가 0이면(값이 계속 같으면) 점수를 못 믿어요
print(len(alerts)); print(alerts[["cnt", "med", "score"]].round(1).iloc[[0, 1, 2, -3, -2, -1]])''',
  "기준을 넘은 날을 알림 후보로 뽑아요. K카드에서는 2024년 11월 세일 주간(급증)과 2025년 8월 말 적재 중단(급감)이 잡혀야 해요. 적재가 끊긴 뒤 한 달쯤 지나면 기준선 자체가 0이 되어 MAD도 0이 되니, 알림이 '조용해졌다'고 정상으로 읽으면 안 돼요. 실무에서는 알림이 너무 많으면 무시되니까, 지난 기간 데이터로 '알림이 하루 몇 건 나오는지'를 먼저 확인하고 기준을 정해요."),
])
# 작은 수정: (id, old, new) — JSON 문자열 기준
EDIT = [
 ("q3-cv", '''from sklearn.model_selection import TimeSeriesSplit
for tr, va in TimeSeriesSplit(n_splits=3).split(bike):
    print(bike.dteday.iloc[tr].max(), "→", bike.dteday.iloc[va].min())''',
  '''from sklearn.model_selection import TimeSeriesSplit
gs = g.sort_values("보증일자")
for tr, va in TimeSeriesSplit(n_splits=3).split(gs):
    print("학습 ~", gs.보증일자.iloc[tr].max().date(), "| 검증", gs.보증일자.iloc[va].min().date(), "~", gs.보증일자.iloc[va].max().date())'''),
 ("q3-cv", "시간 순서가 있는 데이터는 미래로 과거를 맞히지 않게 시간 순서대로 나눠요.", "시간 순서가 있는 데이터는 미래로 과거를 맞히지 않게 시간 순서대로 나눠요. 보증처럼 시기마다 환경(금리)이 바뀌면 무작위 교차검증 점수가 운영 성능보다 좋게 나와요."),
 ("q3-cv", "scores = cross_val_score(LogisticRegression(max_iter=1000), X, y, cv=cv, scoring=\"roc_auc\")", "scores = cross_val_score(make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)), X, y, cv=cv, scoring=\"roc_auc\")"),
 ("q3-modelcmp", "Q3 이탈 예측의 X, y가 준비돼 있다고 가정해요.", "Q3 보증 사고 예측(분류 평가 절)의 X, y, Xtr, Xte가 준비돼 있다고 가정해요."),
 ("q3-modelcmp", "a = cross_val_score(LogisticRegression(max_iter=1000), X, y, cv=cv, scoring=\"roc_auc\")", "a = cross_val_score(make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)), X, y, cv=cv, scoring=\"roc_auc\")"),
 ("q3-modelcmp", "b = cross_val_score(LGBMClassifier(n_estimators=300, learning_rate=0.05), X, y, cv=cv, scoring=\"roc_auc\")", "b = cross_val_score(LGBMClassifier(n_estimators=300, learning_rate=0.05, verbose=-1), X, y, cv=cv, scoring=\"roc_auc\")"),
 ("q3-modelcmp", "rng = np.random.default_rng(0)\nyt = np.asarray(y_te)", "m_a = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xtr, ytr)\nm_b = LGBMClassifier(n_estimators=300, learning_rate=0.05, verbose=-1).fit(Xtr, ytr)\nX_te, y_te = Xte, yte\nrng = np.random.default_rng(0)\nyt = np.asarray(y_te)"),
 ("q3-leak", "예를 들어 '해지 처리일'은 이탈 뒤에 생기는 값이라 누수예요.", "예를 들어 '사고일자'나 '보증 후 연체 횟수'는 사고 뒤(또는 보증 뒤)에 생기는 값이라 누수예요."),
 ("q3-imbal", "lr_w = LogisticRegression(max_iter=1000, class_weight=\"balanced\")\nfor mdl in [LogisticRegression(max_iter=1000), lr_w]:", "lr_w = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, class_weight=\"balanced\"))\nfor mdl in [make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)), lr_w]:"),
 ("q3-imbal", "print(average_precision_score(yte, LogisticRegression(max_iter=1000).fit(Xtr, ytr).predict_proba(Xte)[:, 1]), yte.mean())", "print(average_precision_score(yte, make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xtr, ytr).predict_proba(Xte)[:, 1]), yte.mean())"),
 ("q3-explain", "PartialDependenceDisplay.from_estimator(gb, Xte, [\"tenure\", \"MonthlyCharges\"])", "PartialDependenceDisplay.from_estimator(gb, Xte, [\"신용점수\", \"log_debt\"])"),
 ("q3-predint", "Bike Sharing 일별 대여 수 예측을 예로 들어요.", "K1 월 × 업종 카드 이용금액(로그) 예측을 예로 들어요."),
 ("q3-predint", "평균 폭 {np.mean(hi - lo):.0f}대", "평균 폭 {np.mean(hi - lo):.3f}"),
]
