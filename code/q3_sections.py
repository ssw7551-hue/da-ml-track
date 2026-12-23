"""3권 '데이터 분석에서는 이렇게 써요' 절: 회귀는 K카드 민원 만족도, 분류는 K2 정책금융 보증 사고. READ는 출력 확인 뒤 채운다."""
import json, os
HC = '''import pandas as pd, numpy as np, warnings
import statsmodels.formula.api as smf
from kdata import make_kcard
warnings.simplefilter("ignore"); pd.set_option("display.unicode.east_asian_width", True); pd.set_option("display.width", 110)
T = make_kcard(seed=2026); q, cards, customers = T["complaints"], T["cards"], T["customers"]
cs = (q[q.status == "처리완료"].drop_duplicates("complaint_id")
      .merge(cards[["card_id", "person_id", "product", "issue_channel"]], on="card_id")
      .merge(customers[["person_id", "age_band", "sido"]], on="person_id"))
cs["days"] = (cs.resolved_at - cs.received_at).dt.total_seconds() / 86400            # 처리일수
cs = cs[cs.days >= 0].copy()                                                          # 완료일 < 접수일 오류 행 제외
cs["late"] = ((cs.resolved_at - cs.due_at).dt.total_seconds() / 86400).clip(lower=0)  # 처리기한 초과일
cs["fraud"] = (cs.complaint_type == "부정사용").astype(int)
r = cs.dropna(subset=["satisfaction"])                                                # 만족도 응답자만'''
HG = '''import pandas as pd, numpy as np, warnings
from kdata import make_guarantee
warnings.simplefilter("ignore"); pd.set_option("display.unicode.east_asian_width", True); pd.set_option("display.width", 110)
g = make_guarantee(seed=2026)
g = g[g.보증일자 < "2024-01-01"].copy()                       # 보증 후 12개월을 다 지켜본 건만 (2024년분은 사고여부가 덜 익음)
g["y"] = g.사고여부
g["credit"] = g.신용점수 / 100                                  # 신용점수 100점 단위
g["log_debt"] = np.log(g.부채비율.clip(lower=1)); g["neg"] = (g.부채비율 < 0).astype(int)   # 자본잠식 표시
g["sales_na"] = g.매출액.isna().astype(int); g["log_sales"] = np.log(g.매출액).fillna(np.log(g.매출액).median())
g["age"] = g.업력; g["young"] = (g.업력 < 2).astype(int); g["old"] = (g.업력 > 30).astype(int)
g["hike"] = g.보증일자.between("2022-07-01", "2023-06-30").astype(int)   # 금리 인상기 보증분'''
ML = '''
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score
FEATS = ["credit", "log_debt", "neg", "age", "young", "old", "log_sales", "sales_na", "보증비율", "대표자연령"]
X, y = g[FEATS], g.y'''


def sec(intro, code, read="{READ}"):
    return f"\n### 데이터 분석에서는 이렇게 써요\n{intro}\n```python\n{code}\n```\n```output\n<<OUT>>\n```\n\n**읽기**: {read}\n"


S = {}
S["q3-linreg"] = sec('"민원 처리가 기한보다 하루 늦어질 때 만족도가 얼마나 떨어지나"를 다른 조건(민원 유형·카드 상품·발급 채널)을 고정한 채 추정해요. 데이터는 K카드 민원 중 만족도에 응답한 건이에요.',
HC + '''
m = smf.ols("satisfaction ~ late + fraud + C(product) + C(issue_channel)", r).fit()
print(m.summary().tables[1]); print(f"R² {m.rsquared:.3f} | n {int(m.nobs)} | 응답률 {len(r) / len(cs):.3f}")''')
S["q3-diag"] = sec("위 회귀의 잔차를 진단해요. 만족도는 1~5점으로 묶여 있어 가정이 깨지기 쉬워요.",
HC + '''
from statsmodels.stats.diagnostic import het_breuschpagan
m = smf.ols("satisfaction ~ late + fraud + C(product) + C(issue_channel)", r).fit()
bp = het_breuschpagan(m.resid, m.model.exog)
print(f"Breusch-Pagan p {bp[1]:.3f} | 잔차 왜도 {m.resid.skew():.2f} | 예측값 범위 {m.fittedvalues.min():.2f} ~ {m.fittedvalues.max():.2f}")
rob = m.get_robustcov_results(cov_type="HC3")
print(pd.DataFrame({"계수": m.params, "보통 SE": m.bse, "강건 SE(HC3)": rob.bse}, index=m.params.index).round(4).loc[["late", "fraud"]])''')
S["q3-interact"] = sec('"부채비율이 높은 기업은 금리 인상기에 더 타격을 받나?" K2 정책금융 보증 데이터에서 상호작용으로 확인해요.',
HG + '''
import statsmodels.formula.api as smf
m = smf.logit("y ~ log_debt * hike + credit", g).fit(disp=0)
print(np.exp(m.params).round(3).to_string()); print(f"상호작용 p {m.pvalues['log_debt:hike']:.3f} | n {int(m.nobs)} | 사고율 {g.y.mean():.4f}")''')
S["q3-collinear"] = sec("처리일수와 기한 초과일은 서로 얽혀 있어요. VIF로 공선성을 재 봐요.",
HC + '''
from statsmodels.stats.outliers_influence import variance_inflation_factor
X = r[["days", "late", "fraud"]].assign(const=1.0)
print(pd.Series([variance_inflation_factor(X.values, i) for i in range(X.shape[1] - 1)], index=X.columns[:-1]).round(2).to_string())
for f in ("satisfaction ~ late + fraud", "satisfaction ~ days + late + fraud"):
    m = smf.ols(f, r).fit(); print(f"{f:36s} late 계수 {m.params['late']:.4f} (SE {m.bse['late']:.4f})")''')
S["q3-biasvar"] = sec("보증 사고 예측에서 나무 깊이를 바꾸며 학습·검증 점수를 비교해 편향-분산을 눈으로 확인해요.",
HG + ML + '''
from sklearn.tree import DecisionTreeClassifier
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, stratify=y, random_state=0)
for d in (1, 3, 6, 12, None):
    t = DecisionTreeClassifier(max_depth=d, min_samples_leaf=5, random_state=0).fit(Xtr, ytr)
    print(f"깊이 {str(d):>4s} | 학습 AUC {roc_auc_score(ytr, t.predict_proba(Xtr)[:, 1]):.3f} | 검증 AUC {roc_auc_score(yte, t.predict_proba(Xte)[:, 1]):.3f}")''')
S["q3-logit"] = sec("보증 후 12개월 안에 사고가 날 확률을 로지스틱 회귀로 모델링하고 오즈비로 읽어요.",
HG + '''
import statsmodels.formula.api as smf
m = smf.logit("y ~ log_debt + neg + credit + young + old + C(업종, Treatment('제조업'))", g).fit(disp=0)
out = pd.DataFrame({"오즈비": np.exp(m.params), "95% 하한": np.exp(m.conf_int()[0]), "95% 상한": np.exp(m.conf_int()[1]), "p": m.pvalues}).round(3)
out.index = out.index.str.replace("C(업종, Treatment('제조업'))[T.", "업종:", regex=False).str.rstrip("]")
print(out.drop("Intercept")); print(f"사고율 {g.y.mean():.4f}")''')
S["q3-poisson"] = sec('"업종 × 분기별 사고 건수"는 셀 수 있는 숫자예요. 보증 건수가 칸마다 다르니 노출(offset)을 넣어 포아송·음이항으로 사고율을 비교해요.',
HG + '''
import statsmodels.formula.api as smf, statsmodels.api as sm
c = g.groupby(["업종", g.보증일자.dt.to_period("Q")]).agg(k=("y", "sum"), n=("y", "size"), hike=("hike", "max")).reset_index()
pm = smf.glm("k ~ hike + C(업종)", c, family=sm.families.Poisson(), offset=np.log(c.n)).fit()
nb = smf.glm("k ~ hike + C(업종)", c, family=sm.families.NegativeBinomial(alpha=0.05), offset=np.log(c.n)).fit()
print(f"칸 {len(c)}개 | 피어슨 χ²/df {pm.pearson_chi2 / pm.df_resid:.2f}")
for name, f in (("포아송", pm), ("음이항", nb)):
    lo, hi = np.exp(f.conf_int().loc["hike"])
    print(f"{name} 금리 인상기 사고율비 {np.exp(f.params['hike']):.3f} (95% {lo:.3f} ~ {hi:.3f})")''')
S["q3-classeval"] = sec("보증 사고 모형의 성능을 임계값별로 보고, '위험 상위 n%를 사후관리 담당자가 먼저 점검'하는 운영 기준으로 읽어요.",
HG + ML + '''
from sklearn.metrics import precision_score, recall_score, average_precision_score
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, stratify=y, random_state=0)
p = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xtr, ytr).predict_proba(Xte)[:, 1]
print(f"ROC-AUC {roc_auc_score(yte, p):.3f} | PR-AUC {average_precision_score(yte, p):.3f} (기저율 {yte.mean():.3f})")
for qq in (0.95, 0.90, 0.80):
    pred = p >= np.quantile(p, qq)
    print(f"상위 {1 - qq:.0%} 점검 | 정밀도 {precision_score(yte, pred):.3f} | 재현율 {recall_score(yte, pred):.3f}")''')
S["q3-modelcmp"] = sec("로지스틱과 부스팅의 AUC 차이가 진짜인지 같은 폴드에서 짝지어 비교해요.",
HG + ML + '''
from sklearn.ensemble import HistGradientBoostingClassifier
cv = StratifiedKFold(5, shuffle=True, random_state=0)
a = cross_val_score(make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)), X, y, cv=cv, scoring="roc_auc")
b = cross_val_score(HistGradientBoostingClassifier(max_depth=3, random_state=0), X, y, cv=cv, scoring="roc_auc")
d = b - a
print(f"로지스틱 {a.mean():.3f} | 부스팅 {b.mean():.3f} | 폴드별 차이 {np.round(d, 3).tolist()} | 평균 {d.mean():+.3f} ± {d.std():.3f}")''')
S["q3-cv"] = sec("같은 모형이라도 분할을 한 번만 하면 운에 따라 점수가 흔들려요. 분할 10번과 5겹 교차검증을 비교해요.",
HG + ML + '''
lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
one = [roc_auc_score(yte, lr.fit(Xtr, ytr).predict_proba(Xte)[:, 1]) for Xtr, Xte, ytr, yte in (train_test_split(X, y, test_size=0.3, stratify=y, random_state=s) for s in range(10))]
cvs = cross_val_score(lr, X, y, cv=StratifiedKFold(5, shuffle=True, random_state=0), scoring="roc_auc")
print(f"한 번 분할 10회: {min(one):.3f} ~ {max(one):.3f} | 5겹 CV 평균 {cvs.mean():.3f} ± {cvs.std():.3f}")''')
S["q3-aic"] = sec("업력과 사고의 관계가 직선인지, 곡선인지, 구간별로 다른지 AIC·BIC로 골라요.",
HG + '''
import statsmodels.formula.api as smf
for f in ("y ~ age", "y ~ age + I(age**2)", "y ~ C(pd.cut(age, [0, 2, 10, 30, 50]))"):
    m = smf.logit(f, g).fit(disp=0); print(f"{f:40s} AIC {m.aic:.1f} | BIC {m.bic:.1f} | 파라미터 {len(m.params)}")
print(g.groupby(pd.cut(g.age, [0, 2, 10, 30, 50]), observed=True).y.agg(["mean", "size"]).round(4).T.to_string())''')
S["q3-leak"] = sec("보증 사고 예측에 '사고일자가 있는지'를 넣으면 어떻게 될까요? 그리고 미래 보증분이 학습에 섞이는 시간 누수는 얼마나 조용한지 확인해요.",
HG + ML + '''
cv = StratifiedKFold(5, shuffle=True, random_state=0); lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
base = cross_val_score(lr, X, y, cv=cv, scoring="roc_auc").mean()
leak = cross_val_score(lr, X.assign(has_date=g.사고일자.notna().astype(int)), y, cv=cv, scoring="roc_auc").mean()
print(f"보증 시점 변수만 {base:.3f} | + 사고일자 유무 {leak:.3f}")
tr = g.보증일자 < "2022-01-01"; p = lr.fit(X[tr], y[tr]).predict_proba(X[~tr])[:, 1]
print(f"시간 분할(2019~21 학습 → 2022~23 평가) AUC {roc_auc_score(y[~tr], p):.3f} | 예측 사고율 {p.mean():.3f} vs 실제 {y[~tr].mean():.3f}")''')
S["q3-regul"] = sec("보증 시점 변수에 업종·시도·기업규모 더미까지 넣어 변수가 많을 때, L1(Lasso) 로지스틱이 무엇을 0으로 만드는지 봐요.",
HG + '''
from sklearn.linear_model import LogisticRegressionCV
from sklearn.preprocessing import StandardScaler
Xd = pd.get_dummies(g[["credit", "log_debt", "neg", "age", "young", "old", "log_sales", "보증비율", "대표자연령", "업종", "시도", "기업규모"]],
                    columns=["업종", "시도", "기업규모"], drop_first=True, dtype=float)
m = LogisticRegressionCV(Cs=10, cv=5, penalty="l1", solver="liblinear", scoring="roc_auc").fit(StandardScaler().fit_transform(Xd), g.y)
coef = pd.Series(m.coef_[0], Xd.columns)
print(f"C {m.C_[0]:.4f} | 0이 된 변수 {(coef == 0).sum()} / {len(coef)}"); print(coef[coef != 0].round(3).sort_values().to_string())''')
S["q3-tree"] = sec("깊이 2짜리 나무로 '어떤 보증이 사고가 나나'를 사람이 읽을 수 있는 규칙으로 뽑아요.",
HG + ML + '''
from sklearn.tree import DecisionTreeClassifier, export_text
t = DecisionTreeClassifier(max_depth=2, min_samples_leaf=200, random_state=0).fit(X, y)
print(export_text(t, feature_names=FEATS, show_weights=True))''')
S["q3-mlflow"] = sec("기준선 → 로지스틱 → 부스팅 순서로, 같은 분할에서 점수를 표로 기록해요. 테스트는 마지막에 한 번만 봐요.",
HG + ML + '''
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import HistGradientBoostingClassifier
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=0)
cv = StratifiedKFold(5, shuffle=True, random_state=0); log = []
for name, m in (("기준선(다수)", DummyClassifier()), ("로지스틱", make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))), ("부스팅", HistGradientBoostingClassifier(max_depth=3, random_state=0))):
    s = cross_val_score(m, Xtr, ytr, cv=cv, scoring="roc_auc"); log.append({"모형": name, "CV AUC": s.mean(), "표준편차": s.std()})
print(pd.DataFrame(log).round(3).to_string(index=False))
best = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000)).fit(Xtr, ytr)
print(f"고른 모형(로지스틱) 테스트 AUC {roc_auc_score(yte, best.predict_proba(Xte)[:, 1]):.3f}")''')
S["q3-feature"] = sec("원자료(부채비율·업력)를 그대로 넣을 때와, 도메인 지식으로 피처를 만들어 넣을 때 점수가 얼마나 달라지는지 확인해요.",
HG + ML + '''
cv = StratifiedKFold(5, shuffle=True, random_state=0); lr = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
G = g.assign(debt=g.부채비율)
for name, cols in (("원자료", ["credit", "debt", "age"]),
                   ("+ 로그 부채비율·자본잠식", ["credit", "log_debt", "neg", "age"]),
                   ("+ 업력 구간(2년 미만·30년 초과)", ["credit", "log_debt", "neg", "age", "young", "old"])):
    s = cross_val_score(lr, G[cols], y, cv=cv, scoring="roc_auc"); print(f"{name:22s} AUC {s.mean():.3f}")''')
S["q3-imbal"] = sec("보증 사고는 약 6%뿐이에요. 클래스 가중치를 주면 순위(AUC)는 그대로인데 확률이 어떻게 바뀌는지 봐요.",
HG + ML + '''
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, stratify=y, random_state=0)
for w in (None, "balanced"):
    p = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000, class_weight=w)).fit(Xtr, ytr).predict_proba(Xte)[:, 1]
    print(f"가중치 {str(w):8s} | AUC {roc_auc_score(yte, p):.3f} | 예측 확률 평균 {p.mean():.3f} (실제 {yte.mean():.3f}) | 0.5 넘는 비율 {(p > .5).mean():.3f}")''')
S["q3-explain"] = sec("부스팅 모형이 보증 사고를 예측할 때 무엇에 기대는지 순열 중요도로 봐요.",
HG + ML + '''
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.3, stratify=y, random_state=0)
m = HistGradientBoostingClassifier(max_depth=3, random_state=0).fit(Xtr, ytr)
pi = permutation_importance(m, Xte, yte, scoring="roc_auc", n_repeats=10, random_state=0)
print(pd.Series(pi.importances_mean, FEATS).sort_values(ascending=False).round(4).to_string())''')
S["q3-predint"] = sec('"이 민원은 며칠 안에 끝날까"를 점 하나가 아니라 90% 구간으로 알려 줘요(분할 conformal).',
HC + '''
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import train_test_split
cs["sale"] = cs.received_at.between("2024-11-01", "2024-11-15").astype(int)          # 세일 주간 접수
Xc = pd.get_dummies(cs[["complaint_type", "sale"]], dtype=float).assign(dow=cs.received_at.dt.dayofweek); yc = cs.days
Xtr, Xtmp, ytr, ytmp = train_test_split(Xc, yc, test_size=0.4, random_state=0); Xcal, Xte, ycal, yte = train_test_split(Xtmp, ytmp, test_size=0.5, random_state=0)
m = HistGradientBoostingRegressor(random_state=0).fit(Xtr, ytr)
qh = np.quantile(np.abs(ycal - m.predict(Xcal)), 0.9 * (1 + 1 / len(ycal)))
hit = np.abs(yte - m.predict(Xte)) <= qh
print(f"구간 반폭 ±{qh:.1f}일 | 테스트 커버리지 {hit.mean():.3f} | 세일 주간 접수 커버리지 {hit[Xte.sale == 1].mean():.3f} (n={int(Xte.sale.sum())})")''')
S["q3-influence"] = sec("처리가 아주 오래 걸린 몇몇 민원이 '기한 초과 → 만족도' 회귀 계수를 좌우하는지 쿡의 거리로 확인해요.",
HC + '''
m = smf.ols("satisfaction ~ late + fraud", r).fit()
cook = m.get_influence().cooks_distance[0]; th = 4 / len(r)
m2 = smf.ols("satisfaction ~ late + fraud", r[cook <= th]).fit()
print(f"쿡의 거리 > 4/n 인 민원 {(cook > th).sum()}건 (기한 초과 중앙값 {r.late[cook > th].median():.1f}일 vs 전체 {r.late.median():.1f}일)")
print(f"late 계수 {m.params['late']:.4f} → 제외 후 {m2.params['late']:.4f}")''')
S["q3-transform"] = sec("보증금액을 매출액으로 설명하는 회귀에서, 오른쪽으로 치우친 금액을 로그로 바꾸면 적합과 잔차가 어떻게 달라지는지 봐요.",
HG + '''
import statsmodels.formula.api as smf
d = g.dropna(subset=["매출액"]).rename(columns={"매출액": "sales", "보증금액": "amount"})   # 매출액 결측(신생 기업)은 제외
a = smf.ols("amount ~ sales", d).fit(); b = smf.ols("np.log(amount) ~ np.log(sales)", d).fit()
print(f"원 척도 R² {a.rsquared:.3f} | 잔차 왜도 {a.resid.skew():.2f}")
print(f"로그-로그 R² {b.rsquared:.3f} | 잔차 왜도 {b.resid.skew():.2f} | 탄력성(매출 1% ↑ → 보증금액 %) {b.params['np.log(sales)']:.3f}")''')
S["q3-ftest"] = sec("시도 더미 16개를 통째로 넣을 가치가 있는지 부분 F-검정으로 판단해요.",
HC + '''
small = smf.ols("satisfaction ~ late + fraud", r).fit()
full = smf.ols("satisfaction ~ late + fraud + C(sido)", r).fit()
f, p, k = full.compare_f_test(small)
print(f"추가 변수 {int(k)}개 | F {f:.2f} | p {p:.3f} | 조정 R² {small.rsquared_adj:.4f} → {full.rsquared_adj:.4f}")''')
S["q3-wls"] = sec("업종 × 분기별 '사고율'을 회귀할 때 칸마다 보증 건수가 달라요. 건수로 가중한 WLS와 OLS를 비교해요.",
HG + '''
import statsmodels.formula.api as smf
c = g.groupby(["업종", g.보증일자.dt.to_period("Q")]).agg(rate=("y", "mean"), n=("y", "size"), hike=("hike", "max")).reset_index()
ols = smf.ols("rate ~ hike", c).fit(); wls = smf.wls("rate ~ hike", c, weights=c.n).fit()
print(f"칸 {len(c)}개(보증 {c.n.min()} ~ {c.n.max()}건) | 금리 인상기 효과 OLS {ols.params['hike']:+.4f}(SE {ols.bse['hike']:.4f}) | WLS {wls.params['hike']:+.4f}(SE {wls.bse['hike']:.4f})")''')
R = json.load(open(os.path.join(os.path.dirname(__file__), "q3_read.json"), encoding="utf-8")) if os.path.exists(os.path.join(os.path.dirname(__file__), "q3_read.json")) else {}
for k, v in R.items(): S[k] = S[k].replace("{READ}", v)
